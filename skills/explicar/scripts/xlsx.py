#!/usr/bin/env python3
"""Minimal .xlsx writer using only the Python standard library.

Writes real Office Open XML workbooks that Excel, Numbers, LibreOffice and Google Sheets open:
inline strings, numbers, formulas with cached values, named styles, column widths, row heights,
frozen panes, autofilter, merged cells, external hyperlinks, list validations and embedded
PNG/JPEG images. It does not read workbooks.

    from xlsx import Workbook
    wb = Workbook()
    wb.style("head", bold=True, fill="18181b", color="ffffff")
    ws = wb.sheet("Compras", widths=[6, 30, 14], freeze="A2")
    ws.row(["#", "Componente", "Precio"], style="head")
    ws.row([1, "Placa", {"v": 14899.26, "s": "money"}])
    ws.row(["", "Total", {"f": "SUM(C2:C2)", "v": 14899.26, "s": "money"}])
    wb.save("compra.xlsx")

A cell is a plain value (str, int, float, bool, None) or a dict with any of:
v (value), f (formula without "="), s (style name), link (URL), as_text (force string).
"""
import datetime
import os
import re
import struct
import zipfile
from xml.sax.saxutils import escape

EMU_PER_PX = 9525
_BAD_SHEET = re.compile(r"[\[\]:*?/\\]")
_ILLEGAL_XML = re.compile("[\x00-\x08\x0b\x0c\x0e-\x1f]")


def col_letter(n):
    """1 -> A, 27 -> AA."""
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def ref(row, col):
    return f"{col_letter(col)}{row}"


def _x(text):
    return escape(_ILLEGAL_XML.sub("", str(text)), {'"': "&quot;"})


def image_size(path):
    """Pixel width and height of a PNG or JPEG, read from its header."""
    with open(path, "rb") as f:
        head = f.read(26)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", head[16:24])
        if head[:2] != b"\xff\xd8":
            raise ValueError(f"{path}: only PNG and JPEG images are supported")
        f.seek(2)
        while True:
            marker = f.read(2)
            if len(marker) < 2 or marker[0] != 0xFF:
                raise ValueError(f"{path}: JPEG size not found")
            if marker[1] in (0xD8, 0x01) or 0xD0 <= marker[1] <= 0xD7:
                continue
            length = struct.unpack(">H", f.read(2))[0]
            if 0xC0 <= marker[1] <= 0xCF and marker[1] not in (0xC4, 0xC8, 0xCC):
                f.read(1)
                h, w = struct.unpack(">HH", f.read(4))
                return w, h
            f.seek(length - 2, 1)


class Sheet:
    def __init__(self, wb, name, widths=None, freeze=None, tab=None, landscape=True):
        clean = _BAD_SHEET.sub("-", name)[:31]
        if clean in {s.name for s in wb.sheets}:
            raise ValueError(f"duplicate sheet name: {clean}")
        self.wb, self.name, self.freeze, self.tab, self.landscape = wb, clean, freeze, tab, landscape
        self.widths = list(widths or [])
        self.rows = []          # list of (cells, style, height)
        self.merges = []
        self.links = []         # (cell_ref, url)
        self.images = []        # (path, row, col, w_px, h_px)
        self.validations = []   # (sqref, options)
        self.filter = None

    @property
    def next_row(self):
        return len(self.rows) + 1

    def row(self, cells, style=None, height=None):
        """Append a row and return its 1-based number."""
        self.rows.append((list(cells), style, height))
        return len(self.rows)

    def blank(self, n=1):
        for _ in range(n):
            self.row([])

    def merge(self, first, last):
        self.merges.append(f"{first}:{last}")

    def autofilter(self, first, last):
        self.filter = f"{first}:{last}"

    def validation(self, sqref, options):
        """Drop-down list; the joined options must stay under 255 characters."""
        joined = ",".join(options)
        if len(joined) > 255 or any('"' in o or "," in o for o in options):
            raise ValueError("validation options must be short and contain no quotes or commas")
        self.validations.append((sqref, joined))

    def image(self, path, row, col, max_w=120, max_h=90):
        """Anchor an image at a cell, scaled to fit max_w x max_h pixels."""
        w, h = image_size(path)
        k = min(max_w / w, max_h / h, 1)
        self.images.append((path, row, col, max(1, int(w * k)), max(1, int(h * k))))

    # -- serialisation -------------------------------------------------
    def _cell(self, r, c, cell, row_style):
        if not isinstance(cell, dict):
            cell = {"v": cell}
        style = self.wb.style_id(cell.get("s", row_style))
        attr = f' r="{ref(r, c)}"' + (f' s="{style}"' if style else "")
        if cell.get("link"):
            self.links.append((ref(r, c), cell["link"]))
        v, f = cell.get("v"), cell.get("f")
        if f:
            if isinstance(v, bool):
                return f'<c{attr} t="b"><f>{_x(f)}</f><v>{int(v)}</v></c>'
            if isinstance(v, (int, float)):
                return f"<c{attr}><f>{_x(f)}</f><v>{v}</v></c>"
            if v is None:
                return f"<c{attr}><f>{_x(f)}</f></c>"
            return f'<c{attr} t="str"><f>{_x(f)}</f><v>{_x(v)}</v></c>'
        if v is None or v == "":
            return f"<c{attr}/>" if style else ""
        if isinstance(v, bool):
            return f'<c{attr} t="b"><v>{int(v)}</v></c>'
        if isinstance(v, (int, float)) and not cell.get("as_text"):
            return f"<c{attr}><v>{v}</v></c>"
        return f'<c{attr} t="inlineStr"><is><t xml:space="preserve">{_x(v)}</t></is></c>'

    def xml(self, drawing_rid):
        out = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
               '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
               'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">']
        if self.tab:
            out.append(f'<sheetPr><tabColor rgb="FF{self.tab}"/><pageSetUpPr fitToPage="1"/></sheetPr>')
        else:
            out.append('<sheetPr><pageSetUpPr fitToPage="1"/></sheetPr>')
        out.append('<sheetViews><sheetView workbookViewId="0" zoomScale="110">')
        if self.freeze:
            m = re.fullmatch(r"([A-Z]+)(\d+)", self.freeze)
            col = sum((ord(ch) - 64) * 26 ** i for i, ch in enumerate(reversed(m.group(1)))) - 1
            row = int(m.group(2)) - 1
            split = (f' xSplit="{col}"' if col else "") + (f' ySplit="{row}"' if row else "")
            pane = "bottomRight" if col and row else ("bottomLeft" if row else "topRight")
            out.append(f'<pane{split} topLeftCell="{self.freeze}" activePane="{pane}" state="frozen"/>'
                       f'<selection pane="{pane}" activeCell="{self.freeze}" sqref="{self.freeze}"/>')
        out.append('</sheetView></sheetViews><sheetFormatPr defaultRowHeight="16"/>')
        if self.widths:
            out.append("<cols>" + "".join(
                f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>'
                for i, w in enumerate(self.widths, 1) if w) + "</cols>")
        out.append("<sheetData>")
        self.links = []
        for r, (cells, style, height) in enumerate(self.rows, 1):
            body = "".join(self._cell(r, c, cell, style) for c, cell in enumerate(cells, 1))
            ht = f' ht="{height}" customHeight="1"' if height else ""
            if body or ht:
                out.append(f'<row r="{r}"{ht}>{body}</row>')
        out.append("</sheetData>")
        if self.filter:
            out.append(f'<autoFilter ref="{self.filter}"/>')
        if self.merges:
            out.append(f'<mergeCells count="{len(self.merges)}">' +
                       "".join(f'<mergeCell ref="{m}"/>' for m in self.merges) + "</mergeCells>")
        if self.validations:
            out.append(f'<dataValidations count="{len(self.validations)}">' + "".join(
                f'<dataValidation type="list" allowBlank="1" showErrorMessage="1" sqref="{s}">'
                f'<formula1>"{_x(o)}"</formula1></dataValidation>' for s, o in self.validations)
                + "</dataValidations>")
        if self.links:
            out.append("<hyperlinks>" + "".join(
                f'<hyperlink ref="{c}" r:id="rIdL{i}"/>' for i, (c, _) in enumerate(self.links, 1))
                + "</hyperlinks>")
        out.append('<pageMargins left="0.4" right="0.4" top="0.5" bottom="0.5" header="0.3" footer="0.3"/>')
        out.append(f'<pageSetup orientation="{"landscape" if self.landscape else "portrait"}" '
                   'fitToWidth="1" fitToHeight="0"/>')
        if drawing_rid:
            out.append(f'<drawing r:id="{drawing_rid}"/>')
        out.append("</worksheet>")
        return "".join(out)


class Workbook:
    def __init__(self, title="", author=""):
        self.title, self.author = title, author
        self.sheets = []
        self.fonts = ['<font><sz val="11"/><color rgb="FF18181B"/><name val="Calibri"/><family val="2"/></font>']
        self.fills = ['<fill><patternFill patternType="none"/></fill>',
                      '<fill><patternFill patternType="gray125"/></fill>']
        self.borders = ['<border><left/><right/><top/><bottom/><diagonal/></border>']
        self.numfmts = {}
        self.xfs = ['<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>']
        self.styles = {}
        self.style("money", numfmt='"$"#,##0.00')
        self.style("int", numfmt="#,##0")
        self.style("pct", numfmt="0%")

    def sheet(self, name, **kw):
        s = Sheet(self, name, **kw)
        self.sheets.append(s)
        return s

    STYLE_DEFAULTS = dict(bold=False, italic=False, underline=False, size=11, color="18181b", fill=None,
                          border=None, wrap=False, halign=None, valign="top", numfmt=None)

    def style(self, name, base=None, **kw):
        """Register a named cell style. base copies another style's options, then kw overrides them.

        Options: bold, italic, underline, size, color (hex), fill (hex), border (hex), wrap,
        halign (left|center|right), valign (top|center|bottom), numfmt (Excel format code).
        """
        unknown = set(kw) - set(self.STYLE_DEFAULTS)
        if unknown:
            raise TypeError(f"unknown style options: {sorted(unknown)}")
        opts = dict(self.styles[base][1]) if base else dict(self.STYLE_DEFAULTS)
        opts.update(kw)
        font = (f'<font>{"<b/>" if opts["bold"] else ""}{"<i/>" if opts["italic"] else ""}'
                f'{"<u/>" if opts["underline"] else ""}<sz val="{opts["size"]}"/>'
                f'<color rgb="FF{opts["color"]}"/><name val="Calibri"/><family val="2"/></font>')
        self.fonts.append(font)
        fill_id = 0
        if opts["fill"]:
            self.fills.append(f'<fill><patternFill patternType="solid"><fgColor rgb="FF{opts["fill"]}"/>'
                              '<bgColor indexed="64"/></patternFill></fill>')
            fill_id = len(self.fills) - 1
        border_id = 0
        if opts["border"]:
            side = f'<{{0}} style="thin"><color rgb="FF{opts["border"]}"/></{{0}}>'
            self.borders.append("<border>" + "".join(side.format(s) for s in ("left", "right", "top", "bottom"))
                                + "<diagonal/></border>")
            border_id = len(self.borders) - 1
        fmt_id = 0
        if opts["numfmt"]:
            builtin = {"0": 1, "0.00": 2, "#,##0": 3, "#,##0.00": 4, "0%": 9, "0.00%": 10}
            fmt_id = builtin.get(opts["numfmt"]) or self.numfmts.setdefault(opts["numfmt"], 164 + len(self.numfmts))
        align = ""
        if opts["wrap"] or opts["halign"] or opts["valign"]:
            align = ("<alignment" + (f' horizontal="{opts["halign"]}"' if opts["halign"] else "")
                     + (f' vertical="{opts["valign"]}"' if opts["valign"] else "")
                     + (' wrapText="1"' if opts["wrap"] else "") + "/>")
        self.xfs.append(f'<xf numFmtId="{fmt_id}" fontId="{len(self.fonts) - 1}" fillId="{fill_id}" '
                        f'borderId="{border_id}" xfId="0" applyFont="1"'
                        + (' applyFill="1"' if fill_id else "") + (' applyBorder="1"' if border_id else "")
                        + (' applyNumberFormat="1"' if fmt_id else "")
                        + (f' applyAlignment="1">{align}</xf>' if align else "/>"))
        self.styles[name] = (len(self.xfs) - 1, opts)
        return name

    def style_id(self, name):
        if not name:
            return 0
        if name not in self.styles:
            raise KeyError(f"unknown style: {name}")
        return self.styles[name][0]

    def _styles_xml(self):
        fmts = "".join(f'<numFmt numFmtId="{i}" formatCode="{_x(c)}"/>' for c, i in self.numfmts.items())
        return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
                + (f'<numFmts count="{len(self.numfmts)}">{fmts}</numFmts>' if self.numfmts else "")
                + f'<fonts count="{len(self.fonts)}">{"".join(self.fonts)}</fonts>'
                + f'<fills count="{len(self.fills)}">{"".join(self.fills)}</fills>'
                + f'<borders count="{len(self.borders)}">{"".join(self.borders)}</borders>'
                + '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
                + f'<cellXfs count="{len(self.xfs)}">{"".join(self.xfs)}</cellXfs>'
                + '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>'
                + "</styleSheet>")

    def _drawing_xml(self, images, media_ids):
        parts = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                 '<xdr:wsDr xmlns:xdr="http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing" '
                 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
                 'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">']
        for n, ((path, row, col, w, h), rid) in enumerate(zip(images, media_ids), 1):
            name = _x(os.path.basename(path))
            parts.append(
                f'<xdr:oneCellAnchor><xdr:from><xdr:col>{col - 1}</xdr:col><xdr:colOff>{4 * EMU_PER_PX}</xdr:colOff>'
                f'<xdr:row>{row - 1}</xdr:row><xdr:rowOff>{4 * EMU_PER_PX}</xdr:rowOff></xdr:from>'
                f'<xdr:ext cx="{w * EMU_PER_PX}" cy="{h * EMU_PER_PX}"/>'
                f'<xdr:pic><xdr:nvPicPr><xdr:cNvPr id="{n + 1}" name="{name}" descr="{name}"/>'
                '<xdr:cNvPicPr><a:picLocks noChangeAspect="1"/></xdr:cNvPicPr></xdr:nvPicPr>'
                f'<xdr:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></xdr:blipFill>'
                f'<xdr:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{w * EMU_PER_PX}" cy="{h * EMU_PER_PX}"/></a:xfrm>'
                '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></xdr:spPr></xdr:pic><xdr:clientData/>'
                '</xdr:oneCellAnchor>')
        parts.append("</xdr:wsDr>")
        return "".join(parts)

    def save(self, path):
        if not self.sheets:
            raise ValueError("a workbook needs at least one sheet")
        rel = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
        ct = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
              '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
              '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
              '<Default Extension="xml" ContentType="application/xml"/>'
              '<Default Extension="png" ContentType="image/png"/>'
              '<Default Extension="jpeg" ContentType="image/jpeg"/>'
              '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
              '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
              '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
              '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>']
        media, media_n, drawing_n = {}, 0, 0
        tmp = path + ".tmp"
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
            for i, sh in enumerate(self.sheets, 1):
                ct.append(f'<Override PartName="/xl/worksheets/sheet{i}.xml" '
                          'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>')
                drawing_rid = "rIdD1" if sh.images else None
                z.writestr(f"xl/worksheets/sheet{i}.xml", sh.xml(drawing_rid))
                rels = [f'<Relationship Id="rIdL{n}" Type="{rel}/hyperlink" Target="{_x(url)}" TargetMode="External"/>'
                        for n, (_, url) in enumerate(sh.links, 1)]
                if sh.images:
                    drawing_n += 1
                    rels.append(f'<Relationship Id="rIdD1" Type="{rel}/drawing" Target="../drawings/drawing{drawing_n}.xml"/>')
                    ct.append(f'<Override PartName="/xl/drawings/drawing{drawing_n}.xml" '
                              'ContentType="application/vnd.openxmlformats-officedocument.drawing+xml"/>')
                    drels, rids = [], []
                    for j, (img, *_rest) in enumerate(sh.images, 1):
                        if img not in media:
                            media_n += 1
                            ext = "png" if open(img, "rb").read(4) == b"\x89PNG" else "jpeg"
                            media[img] = f"image{media_n}.{ext}"
                            z.write(img, f"xl/media/{media[img]}")
                        drels.append(f'<Relationship Id="rIdI{j}" Type="{rel}/image" Target="../media/{media[img]}"/>')
                        rids.append(f"rIdI{j}")
                    z.writestr(f"xl/drawings/drawing{drawing_n}.xml", self._drawing_xml(sh.images, rids))
                    z.writestr(f"xl/drawings/_rels/drawing{drawing_n}.xml.rels",
                               '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                               '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                               + "".join(drels) + "</Relationships>")
                if rels:
                    z.writestr(f"xl/worksheets/_rels/sheet{i}.xml.rels",
                               '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                               '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                               + "".join(rels) + "</Relationships>")
            ct.append("</Types>")
            z.writestr("[Content_Types].xml", "".join(ct))
            z.writestr("_rels/.rels",
                       '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                       '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                       f'<Relationship Id="rId1" Type="{rel}/officeDocument" Target="xl/workbook.xml"/>'
                       '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
                       f'<Relationship Id="rId3" Type="{rel}/extended-properties" Target="docProps/app.xml"/>'
                       "</Relationships>")
            def absolute(rng):
                return re.sub(r"([A-Z]+)(\d+)", r"$\1$\2", rng)
            filters = "".join(
                f'<definedName name="_xlnm._FilterDatabase" localSheetId="{i}" hidden="1">'
                f"'{_x(s.name)}'!{absolute(s.filter)}</definedName>"
                for i, s in enumerate(self.sheets) if s.filter)
            z.writestr("xl/workbook.xml",
                       '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                       '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
                       f'xmlns:r="{rel}"><bookViews><workbookView activeTab="0"/></bookViews><sheets>'
                       + "".join(f'<sheet name="{_x(s.name)}" sheetId="{i}" r:id="rId{i}"/>'
                                 for i, s in enumerate(self.sheets, 1))
                       + "</sheets>" + (f"<definedNames>{filters}</definedNames>" if filters else "")
                       + '<calcPr calcId="191029" fullCalcOnLoad="1"/></workbook>')
            z.writestr("xl/_rels/workbook.xml.rels",
                       '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                       '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                       + "".join(f'<Relationship Id="rId{i}" Type="{rel}/worksheet" Target="worksheets/sheet{i}.xml"/>'
                                 for i in range(1, len(self.sheets) + 1))
                       + f'<Relationship Id="rId{len(self.sheets) + 1}" Type="{rel}/styles" Target="styles.xml"/>'
                       "</Relationships>")
            z.writestr("xl/styles.xml", self._styles_xml())
            now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            z.writestr("docProps/core.xml",
                       '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                       '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
                       'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
                       'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
                       f"<dc:title>{_x(self.title)}</dc:title><dc:creator>{_x(self.author)}</dc:creator>"
                       f'<dcterms:created xsi:type="dcterms:W3CDTF">{now}</dcterms:created>'
                       f'<dcterms:modified xsi:type="dcterms:W3CDTF">{now}</dcterms:modified></cp:coreProperties>')
            z.writestr("docProps/app.xml",
                       '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                       '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
                       "<Application>explicar</Application></Properties>")
        os.replace(tmp, path)
        return path
