"""Shared core for decision documents (compra, comparativa): one JSON source, gates, common sheets, page injection.

A decision document is a list of options or items, filters each must pass, checks that flag errors, and the
common blocks every document carries (procedure, risks, messages, sources). Page types build on this module.
"""
import json
import os
import re
import sys

ESTADOS_FILTRO = ("pasa", "no", "por confirmar")
FSEV = {"pasa": "ok", "no": "bad", "por confirmar": "warn"}


# ---------------------------------------------------------------- data
def load(d, name):
    with open(os.path.join(d, name), encoding="utf-8") as f:
        return json.load(f)


def save(d, name, data):
    path = os.path.join(d, name)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, path)


def money(data):
    m = data.get("moneda") or {}
    return {"codigo": m.get("codigo", "MXN"), "simbolo": m.get("simbolo", "$"), "locale": m.get("locale", "es-MX")}


# ---------------------------------------------------------------- gates
def filtros_estado(entity, ids):
    """Gate result of one option or supplier against filter ids: (failed, pending, state).
    A failed filter counts only without a recorded `excepcion` (the user grants those, never the agent)."""
    vals = entity.get("filtros") or {}
    failed = [f for f in ids if vals.get(f) == "no"]
    pending = [f for f in ids if vals.get(f, "por confirmar") == "por confirmar"]
    if failed and not entity.get("excepcion"):
        state = "no"
    elif pending:
        state = "por confirmar"
    else:
        state = "pasa"
    return failed, pending, state


# ---------------------------------------------------------------- excel
def estilos(wb, data):
    cur = '"' + money(data)["simbolo"] + '"#,##0'
    wb.style("titulo", bold=True, size=16)
    wb.style("sub", color="52525b", wrap=True)
    wb.style("head", bold=True, color="ffffff", fill="18181b", wrap=True, valign="center")
    wb.style("cell", wrap=True, border="e4e4e7")
    wb.style("num", base="cell", numfmt="#,##0")
    wb.style("dec", base="cell", numfmt="#,##0.00")
    wb.style("w", base="cell", numfmt='#,##0" W"')
    wb.style("mm", base="cell", numfmt='#,##0" mm"')
    wb.style("mxn", base="cell", numfmt=cur + ".00")
    wb.style("mxn-b", base="mxn", bold=True, fill="f4f4f5")
    wb.style("total-label", base="cell", bold=True, fill="f4f4f5")
    wb.style("total-dec", base="dec", bold=True, fill="f4f4f5")
    wb.style("link", base="cell", color="c2410c", underline=True)
    wb.style("input", base="cell", fill="fff7ed", bold=True)
    wb.style("input-mxn", base="input", numfmt=cur + ".00")
    wb.style("ok", base="cell", fill="dcfce7")
    wb.style("warn", base="cell", fill="fef3c7")
    wb.style("bad", base="cell", fill="fee2e2", bold=True)
    wb.style("kpi", bold=True, size=14)
    wb.style("kpi-mxn", base="kpi", numfmt=cur)
    wb.style("label", color="52525b")


def link(text, url):
    return {"v": text, "link": url, "s": "link"} if url else {"v": text, "s": "cell"}


def hojas_comunes(wb, data, fotos_de=None):
    """Procedure, risks, messages and sources: the blocks every decision document carries."""
    if data.get("procedimiento"):
        ws = wb.sheet("Procedimiento", widths=[6, 18, 46, 46, 18, 16], freeze="A2")
        ws.row([{"v": h, "s": "head"} for h in ("Paso", "Fase", "Qué hacer", "Cómo sé que quedó", "Plazo", "Estado")], height=26)
        first = ws.next_row
        for n, p in enumerate(data["procedimiento"], 1):
            ws.row([{"v": n, "s": "num"}, {"v": p["fase"], "s": "cell"}, {"v": p["accion"], "s": "cell"},
                    {"v": p.get("criterio", ""), "s": "cell"}, {"v": p.get("plazo", ""), "s": "cell"},
                    {"v": "Pendiente", "s": "cell"}], height=62)
        ws.validation(f"F{first}:F{ws.next_row - 1}", ["Pendiente", "En curso", "Hecho", "Bloqueado"])

    if data.get("riesgos"):
        ws = wb.sheet("Riesgos", widths=[44, 13, 13, 60], freeze="A2")
        ws.row([{"v": h, "s": "head"} for h in ("Riesgo", "Probabilidad", "Impacto", "Mitigación")], height=26)
        sev = {"alta": "bad", "media": "warn", "baja": "ok"}
        for rk in data["riesgos"]:
            ws.row([{"v": rk["riesgo"], "s": "cell"}, {"v": rk["prob"], "s": sev.get(rk["prob"], "cell")},
                    {"v": rk["impacto"], "s": sev.get(rk["impacto"], "cell")}, {"v": rk["mitigacion"], "s": "cell"}], height=48)

    if data.get("mensajes"):
        ws = wb.sheet("Mensajes", widths=[26, 22, 100], freeze="A2")
        ws.row([{"v": h, "s": "head"} for h in ("Para", "Canal", "Mensaje listo para enviar")], height=26)
        for m in data["mensajes"]:
            ws.row([link(m["proveedor"], m.get("url")), {"v": m.get("canal", ""), "s": "cell"},
                    {"v": m["texto"], "s": "cell"}], height=max(60, 15 * (len(m["texto"]) // 95 + 2)))

    ws = wb.sheet("Fuentes", widths=[44, 80, 30], freeze="A2")
    ws.row([{"v": h, "s": "head"} for h in ("Fuente", "Enlace", "Para qué")], height=26)
    for f in data.get("fuentes", []):
        ws.row([{"v": f["nombre"], "s": "cell"}, {"v": f["url"], "link": f["url"], "s": "link"},
                {"v": f.get("uso", ""), "s": "cell"}])
    for it in fotos_de or []:
        ph = it.get("foto") or {}
        if ph.get("pagina") or ph.get("url"):
            ws.row([{"v": f"Foto: {it['nombre']}", "s": "cell"}, link(ph.get("pagina") or ph["url"], ph.get("pagina") or ph["url"]),
                    {"v": ph.get("licencia", "Foto del vendedor; uso de referencia"), "s": "cell"}])


def revisar_comunes(data):
    """Checks shared by every page type."""
    errors, warns = [], []
    for f in data.get("fuentes", []):
        if not f.get("url"):
            warns.append(f"Fuente sin enlace: {f.get('nombre', '')}")
    for r in data.get("riesgos", []):
        if not r.get("mitigacion"):
            warns.append(f"Riesgo sin mitigación: {r['riesgo']}")
    return errors, warns


# ---------------------------------------------------------------- page
def inyectar(d, data, script_id):
    page = os.path.join(d, "index.html")
    rx = re.compile(r'(<script type="application/json" id="' + re.escape(script_id) + r'">)(.*?)(</script>)', re.S)
    html = open(page, encoding="utf-8").read()
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    if not rx.search(html):
        sys.exit(f'index.html has no <script type="application/json" id="{script_id}"> block')
    html = rx.sub(lambda m: m.group(1) + payload + m.group(3), html, count=1)
    with open(page, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"  página: datos inyectados en {page}")


def report(errors, warns):
    for e in errors:
        print(f"  ERROR: {e}")
    for w in warns:
        print(f"  aviso: {w}")
    print(f"{len(errors)} errores, {len(warns)} avisos")
    return 1 if errors else 0
