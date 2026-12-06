#!/usr/bin/env python3
"""Build a purchase and assembly document from one compra.json: page data, photos, scale views and Excel.

Usage: python3 -I compra.py <comando> <dir>

  calcular  <dir>   recompute totals, power and space into compra.json["calculo"]
  fotos     <dir>   download each item's photo into assets/fotos/<id>.jpg (skips existing)
  vistas    <dir>   draw to-scale SVG views (side, cabinet 3D, floor) into assets/vistas/
  excel     <dir>   write <slug>.xlsx with every sheet the page shows
  revisar   <dir>   check sources, fits, power and space; exit 1 on errors
  construir <dir>   all of the above, then inject the data into index.html

Standard library only. On macOS, sips converts and shrinks photos and qlmanage rasterises the
SVG views to PNG for the workbook; elsewhere those steps are skipped with a warning.
The schema is documented in references/compra.md.
"""
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xlsx import Workbook, ref  # noqa: E402

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131 Safari/537.36"
MAX_PHOTO = 8 * 1024 * 1024
ESTADOS = ["por-confirmar", "listo-para-pagar", "pagado", "recibido", "probado", "devuelto"]
ESTADO_TXT = {"por-confirmar": "Por confirmar", "listo-para-pagar": "Listo para pagar", "pagado": "Pagado",
              "recibido": "Recibido", "probado": "Probado", "devuelto": "Devuelto"}
VEREDICTO = {"aprobado": "Aprobado", "aprobado-con-condiciones": "Aprobado con condiciones", "confiable": "Confiable",
             "riesgo": "Riesgo", "riesgo-medio": "Riesgo medio", "riesgo-alto": "Riesgo alto",
             "evitar": "Evitar", "fraude": "Fraude probable"}
VEREDICTO_SEV = {"aprobado": "ok", "confiable": "ok", "aprobado-con-condiciones": "warn", "riesgo-medio": "warn",
                 "riesgo": "warn", "riesgo-alto": "bad", "evitar": "bad", "fraude": "bad"}
BLOQUEA = ("evitar", "fraude")
FILTROS = ["F1", "F2", "F3", "F4", "F5", "F6", "F7"]
COMPAT_TXT = {"ok": "Compatible", "confirmar": "Por confirmar", "riesgo": "Riesgo", "no": "No compatible"}
DAYS_MONTH = 30.4


# ---------------------------------------------------------------- data
def load(d):
    with open(os.path.join(d, "compra.json"), encoding="utf-8") as f:
        return json.load(f)


def save(d, data):
    path = os.path.join(d, "compra.json")
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, path)


def money(data):
    m = data.get("moneda") or {}
    return {"codigo": m.get("codigo", "MXN"), "simbolo": m.get("simbolo", "$"), "locale": m.get("locale", "es-MX")}


def item_total(it):
    return round(it.get("cantidad", 1) * (it.get("precio") or 0) + (it.get("envio") or 0)
                 + (it.get("importacion") or 0), 2)


def fit_state(c):
    """A compatibility row with a numeric check gets its state from the numbers."""
    m = c.get("medida")
    if not m:
        return c.get("estado", "confirmar")
    v, lim, kind = m["valor"], m["limite"], m.get("tipo", "max")
    ok = v <= lim if kind == "max" else v >= lim
    if not ok:
        return "no"
    margin = (lim - v) if kind == "max" else (v - lim)
    return "riesgo" if margin < m.get("margen_min", 0) else c.get("estado", "ok")


def calcular(data):
    items = data["items"]
    lots = {l["id"]: {"nombre": l["nombre"], "total": 0.0, "items": 0, "pendientes": 0, "sin_costo_final": 0}
            for l in data["lotes"]}
    for it in items:
        it["total"] = item_total(it)
        lot = lots[it["lote"]]
        lot["total"] = round(lot["total"] + it["total"], 2)
        lot["items"] += 1
        lot["pendientes"] += it.get("estado") == "por-confirmar"
        lot["sin_costo_final"] += bool(it.get("cargo_pendiente"))
    compat = data.get("compatibilidad", [])
    for c in compat:
        c["resultado"] = fit_state(c)
    counts = {k: sum(c["resultado"] == k for c in compat) for k in COMPAT_TXT}

    e = data.get("energia") or {}
    eff = e.get("eficiencia", 1)
    scen = []
    for s in e.get("escenarios", []):
        rows, dc = [], 0.0
        for it in items:
            p = it.get("potencia")
            if not p or it["lote"] not in s.get("lotes", [l["id"] for l in data["lotes"]]):
                continue
            mode, qty = s["modo"], it.get("cantidad", 1)
            if it["id"] in s.get("ajustes", {}):
                mode, qty = s["ajustes"][it["id"]][0], s["ajustes"][it["id"]][1]
            w = round((p.get(mode, p.get("carga")) or 0) * qty, 1)
            if w:
                rows.append({"id": it["id"], "nombre": it["nombre"], "modo": mode, "cantidad": qty, "w": w,
                             "fuente": p.get("fuente", "estimado")})
            dc += w
        for extra in s.get("extras", []):
            rows.append(extra)
            dc += extra["w"]
        wall = round(dc / eff, 1)
        scen.append({"id": s["id"], "nombre": s["nombre"], "dc": round(dc, 1), "pared": wall,
                     "detalle": rows, "nota": s.get("nota", "")})
    circuit = (e.get("circuito_v") or 0) * (e.get("circuito_a") or 0)
    caps = {"psu": e.get("psu_w"), "ups": e.get("ups_w"), "circuito": circuit or None,
            "circuito_continuo": round(circuit * 0.8) or None}
    sc_by = {s["id"]: s for s in scen}
    profiles = []
    for prof in e.get("perfiles", []):
        wh = sum(sc_by[h["escenario"]]["pared"] * h["horas"] for h in prof["horas"])
        kwh = round(wh / 1000 * DAYS_MONTH, 1)
        ac = round(kwh / e["cop_ac"], 1) if e.get("cop_ac") else 0
        profiles.append({"id": prof["id"], "nombre": prof["nombre"], "kwh_dia": round(wh / 1000, 2),
                         "kwh_mes": kwh, "kwh_ac": ac, "kwh_total": round(kwh + ac, 1),
                         "costo_mes": round((kwh + ac) * e["tarifa"], 0) if e.get("tarifa") else None})

    sp = data.get("espacio") or {}
    foot = None
    if sp.get("equipo"):
        g, h = sp["equipo"], {"frente": 0, "atras": 0, "izq": 0, "der": 0, "arriba": 0, **sp.get("holguras", {})}
        foot = {"ancho": g["a"] + h["izq"] + h["der"], "fondo": g["l"] + h["frente"] + h["atras"],
                "alto": g["h"] + h["arriba"]}
        foot["area_m2"] = round(foot["ancho"] * foot["fondo"] / 1e6, 2)
        extra_area = sum(x["a"] * x["l"] for x in sp.get("otros", [])) / 1e6
        foot["area_total_m2"] = round(foot["area_m2"] + extra_area, 2)
    weight = sum(((it.get("dim") or {}).get("peso_kg") or 0) * it.get("cantidad", 1) for it in items
                 if it["lote"] in sp.get("lotes_peso", [l["id"] for l in data["lotes"]]))

    data["calculo"] = {"lotes": lots, "compat": counts, "escenarios": scen, "capacidades": caps,
                       "perfiles": profiles, "espacio": foot, "peso_kg": round(weight, 1),
                       "total_general": round(sum(l["total"] for l in lots.values()), 2),
                       "modulos": modulos(data)}
    return data


def modulos(data):
    """Optional parts of the document: a module shows (page section, Excel sheet, checks) only with its data."""
    return {"proveedores": bool(data.get("proveedores")),
            "compatibilidad": bool(data.get("compatibilidad")),
            "consumo": bool((data.get("energia") or {}).get("escenarios")),
            "espacio": bool((data.get("espacio") or {}).get("equipo")) or any(i.get("dim") for i in data["items"]),
            "armado": bool((data.get("ensamble") or {}).get("piezas")),
            "procedimiento": bool(data.get("procedimiento")), "riesgos": bool(data.get("riesgos")),
            "mensajes": bool(data.get("mensajes"))}


# ---------------------------------------------------------------- photos
def _download(url):
    if urllib.parse.urlsplit(url).scheme not in ("http", "https"):
        raise ValueError("only http(s) photo URLs")
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "image/*"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = r.read(MAX_PHOTO + 1)
    if len(body) > MAX_PHOTO:
        raise ValueError("photo larger than 8 MB")
    if not (body[:3] == b"\xff\xd8\xff" or body[:8] == b"\x89PNG\r\n\x1a\n"
            or (body[:4] == b"RIFF" and body[8:12] == b"WEBP") or body[:4] == b"GIF8"):
        raise ValueError("response is not an image")
    return body


def fotos(d, data):
    out = os.path.join(d, "assets", "fotos")
    os.makedirs(out, exist_ok=True)
    sips = shutil.which("sips")
    status = []
    for it in data["items"]:
        ph = it.get("foto")
        if not ph or not ph.get("url"):
            status.append((it["id"], "sin foto"))
            continue
        dest = os.path.join(out, f"{it['id']}.jpg")
        if os.path.exists(dest):
            ph["archivo"] = f"assets/fotos/{it['id']}.jpg"
            status.append((it["id"], "ya estaba"))
            continue
        try:
            body = _download(ph["url"])
        except (OSError, ValueError) as exc:
            status.append((it["id"], f"falló: {exc}"))
            continue
        with tempfile.TemporaryDirectory() as tmp:
            raw = os.path.join(tmp, "raw")
            with open(raw, "wb") as f:
                f.write(body)
            if sips:
                r = subprocess.run([sips, "-s", "format", "jpeg", "-s", "formatOptions", "82", "-Z", "900", raw,
                                    "--out", dest], capture_output=True)
                if r.returncode or not os.path.exists(dest):
                    status.append((it["id"], "falló al convertir"))
                    continue
            elif body[:3] == b"\xff\xd8\xff":
                shutil.copy(raw, dest)
            else:
                status.append((it["id"], "sin sips: solo JPEG"))
                continue
        ph["archivo"] = f"assets/fotos/{it['id']}.jpg"
        status.append((it["id"], "descargada"))
    for k, v in status:
        print(f"  foto {k}: {v}")
    return data


# ---------------------------------------------------------------- views
INK, INK2, MUTED, LINE, PAPER2, ACCENT = "#18181b", "#3f3f46", "#52525b", "#a1a1aa", "#f4f4f5", "#c2410c"
TONES = {"placa": "#e4e4e7", "gpu": "#3f3f46", "psu": "#52525b", "cooler": "#a1a1aa", "ram": "#71717a",
         "nvme": "#27272a", "ventilador": "#d4d4d8", "hdd": "#a1a1aa", "otro": "#d4d4d8"}


def _svg(w, h, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" width="{w:.0f}" height="{h:.0f}" '
            f'role="img" aria-label="{title}" font-family="Geist, Helvetica, Arial, sans-serif">'
            f'<rect width="100%" height="100%" fill="#ffffff"/>{body}</svg>')


def _dim(x1, y1, x2, y2, label, off=0, vertical=False):
    """A dimension line with ticks and a centred label."""
    if vertical:
        x1 = x2 = x1 + off
        tick = f'<path d="M{x1 - 5} {y1}h10M{x1 - 5} {y2}h10" stroke="{MUTED}"/>'
        tx, ty = x1 - 8, (y1 + y2) / 2
        text = (f'<text x="{tx}" y="{ty}" font-size="13" fill="{INK2}" text-anchor="middle" '
                f'transform="rotate(-90 {tx} {ty})">{label}</text>')
    else:
        y1 = y2 = y1 + off
        tick = f'<path d="M{x1} {y1 - 5}v10M{x2} {y1 - 5}v10" stroke="{MUTED}"/>'
        text = f'<text x="{(x1 + x2) / 2}" y="{y1 - 8}" font-size="13" fill="{INK2}" text-anchor="middle">{label}</text>'
    return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{MUTED}"/>{tick}{text}'


def vista_lateral(data):
    """Side view through the open panel: depth left to right (front at left), height up."""
    ens = data["ensamble"]
    case = ens["gabinete"]
    k = ens.get("escala_px_mm", 1.25)
    pad = 70
    W, H = case["l"] * k + pad * 2 + 260, case["h"] * k + pad * 2
    oy = pad + case["h"] * k

    def X(mm):
        return pad + mm * k

    def Y(mm):
        return oy - mm * k
    body = [f'<rect x="{X(0)}" y="{Y(case["h"])}" width="{case["l"] * k}" height="{case["h"] * k}" rx="6" '
            f'fill="{PAPER2}" stroke="{INK}" stroke-width="2"/>',
            f'<text x="{X(4)}" y="{Y(case["h"]) - 12}" font-size="14" font-weight="600" fill="{INK}">'
            f'{case["nombre"]} · vista lateral, panel abierto</text>',
            f'<text x="{X(0)}" y="{oy + 22}" font-size="13" fill="{MUTED}">Frente</text>',
            f'<text x="{X(case["l"])}" y="{oy + 22}" font-size="13" fill="{MUTED}" text-anchor="end">Atrás</text>']
    legend = []
    for p in sorted(ens["piezas"], key=lambda p: p.get("capa", 0)):
        tone = TONES.get(p.get("tipo", "otro"), TONES["otro"])
        dark = tone in ("#3f3f46", "#52525b", "#27272a", "#71717a")
        x, y, w, h = X(p["x"]), Y(p["y"] + p["h"]), p["l"] * k, p["h"] * k
        dash = ' stroke-dasharray="6 4"' if p.get("futuro") else ""
        fill = "none" if p.get("futuro") else tone
        body.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="3" fill="{fill}" '
                    f'stroke="{INK}" stroke-width="1.2"{dash}><title>{p["nombre"]}</title></rect>')
        if p.get("etiqueta", True) and w > 34 and h > 18:
            color = "#ffffff" if dark and not p.get("futuro") else INK
            body.append(f'<text x="{x + 6:.1f}" y="{y + 17:.1f}" font-size="13" fill="{color}">{p["corto"]}</text>')
        legend.append(p)
    lx = X(case["l"]) + 30
    body.append(f'<text x="{lx}" y="{Y(case["h"]) + 4}" font-size="14" font-weight="600" fill="{INK}">Piezas a escala</text>')
    for i, p in enumerate(legend):
        ly = Y(case["h"]) + 30 + i * 24
        tone = "none" if p.get("futuro") else TONES.get(p.get("tipo", "otro"), TONES["otro"])
        dash = ' stroke-dasharray="3 2"' if p.get("futuro") else ""
        body.append(f'<rect x="{lx}" y="{ly - 12}" width="14" height="14" rx="2" fill="{tone}" stroke="{INK}"{dash}/>'
                    f'<text x="{lx + 22}" y="{ly}" font-size="13" fill="{INK2}">{p["corto"]}: '
                    f'{p["l"]:.0f}×{p["h"]:.0f} mm{" (futuro)" if p.get("futuro") else ""}</text>')
    body.append(_dim(X(0), oy, X(case["l"]), oy, f'{case["l"]} mm de fondo', off=44))
    body.append(_dim(X(0), Y(0), X(0), Y(case["h"]), f'{case["h"]} mm de alto', off=-26, vertical=True))
    return _svg(W, H + 40, "".join(body), f'Vista lateral a escala de {case["nombre"]}')


def vista_3d(data):
    """Cabinet oblique projection: front face true scale, depth receding up-right at half scale."""
    ens = data["ensamble"]
    case = ens["gabinete"]
    k = ens.get("escala_px_mm", 1.25) * 0.95
    ang, half = math.radians(35), 0.5
    pad = 60

    def P(x, y, z):  # x: depth from front, y: up, z: width from open side
        return (pad + x * k + z * half * k * math.cos(ang),
                pad + (case["h"] - y) * k + (case["a"] - z) * half * k * math.sin(ang) - case["a"] * half * k * math.sin(ang)
                + case["a"] * half * k * math.sin(ang))

    W = pad * 2 + case["l"] * k + case["a"] * half * k * math.cos(ang)
    H = pad * 2 + case["h"] * k + case["a"] * half * k * math.sin(ang)

    def proj(x, y, z):
        px = pad + x * k + z * half * k * math.cos(ang)
        py = pad + case["a"] * half * k * math.sin(ang) + (case["h"] - y) * k - z * half * k * math.sin(ang)
        return px, py

    def poly(pts, fill, stroke=INK, width=1.1, op=1, dash=""):
        d = " ".join(f"{a:.1f},{b:.1f}" for a, b in pts)
        return (f'<polygon points="{d}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" '
                f'stroke-width="{width}" stroke-linejoin="round"{dash}/>')

    def box(x, y, z, l, h, a, fill, op=1, dash=""):
        # visible faces for a viewer at the open side (z=0), slightly above and to the right
        front = [proj(x, y, z), proj(x + l, y, z), proj(x + l, y + h, z), proj(x, y + h, z)]
        top = [proj(x, y + h, z), proj(x + l, y + h, z), proj(x + l, y + h, z + a), proj(x, y + h, z + a)]
        side = [proj(x + l, y, z), proj(x + l, y, z + a), proj(x + l, y + h, z + a), proj(x + l, y + h, z)]
        return (poly(side, shade(fill, -18), op=op, dash=dash) + poly(top, shade(fill, 18), op=op, dash=dash)
                + poly(front, fill, op=op, dash=dash))

    body = []
    L, Hh, A = case["l"], case["h"], case["a"]
    # far panel and floor of the case
    body.append(poly([proj(0, 0, A), proj(L, 0, A), proj(L, Hh, A), proj(0, Hh, A)], PAPER2, LINE))
    body.append(poly([proj(0, 0, 0), proj(L, 0, 0), proj(L, 0, A), proj(0, 0, A)], "#fafafa", LINE))
    body.append(poly([proj(L, 0, 0), proj(L, 0, A), proj(L, Hh, A), proj(L, Hh, 0)], "#f4f4f5", LINE))
    pieces = sorted(ens["piezas"], key=lambda p: (-(p.get("z", 0) + p.get("a", 10)), p["y"]))
    for p in pieces:
        tone = TONES.get(p.get("tipo", "otro"), TONES["otro"])
        dash = ' stroke-dasharray="5 4"' if p.get("futuro") else ""
        body.append(box(p["x"], p["y"], p.get("z", 0), p["l"], p["h"], p.get("a", 10),
                        "#ffffff" if p.get("futuro") else tone, op=0.55 if p.get("futuro") else 1, dash=dash))
    # open-side frame and top edge drawn last so the case reads as a box
    body.append(f'<path d="M{" L".join(f"{a:.1f} {b:.1f}" for a, b in [proj(0, 0, 0), proj(L, 0, 0), proj(L, Hh, 0), proj(0, Hh, 0), proj(0, 0, 0)])}" '
                f'fill="none" stroke="{INK}" stroke-width="2"/>')
    body.append(f'<path d="M{" L".join(f"{a:.1f} {b:.1f}" for a, b in [proj(0, Hh, 0), proj(0, Hh, A), proj(L, Hh, A), proj(L, Hh, 0)])}" '
                f'fill="none" stroke="{INK}" stroke-width="2"/>')
    body.append(f'<path d="M{proj(L, Hh, A)[0]:.1f} {proj(L, Hh, A)[1]:.1f} L{proj(L, 0, A)[0]:.1f} {proj(L, 0, A)[1]:.1f}" '
                f'stroke="{INK}" stroke-width="2"/>')
    for p in pieces:
        if p.get("etiqueta", True):
            cx, cy = proj(p["x"] + p["l"] / 2, p["y"] + p["h"], p.get("z", 0))
            body.append(f'<text x="{cx:.1f}" y="{cy - 6:.1f}" font-size="13" fill="{INK}" text-anchor="middle" '
                        f'paint-order="stroke" stroke="#ffffff" stroke-width="4">{p["corto"]}</text>')
    fx, fy = proj(0, 0, 0)
    body.append(f'<text x="{fx}" y="{fy + 24}" font-size="13" fill="{MUTED}">Frente · panel lateral abierto · '
                f'{L}×{A}×{Hh} mm a escala</text>')
    return _svg(W, H + 30, "".join(body), f'Vista 3D esquemática a escala de {case["nombre"]}')


def shade(hexcolor, amount):
    if not hexcolor.startswith("#") or len(hexcolor) != 7:
        return hexcolor
    rgb = [max(0, min(255, int(hexcolor[i:i + 2], 16) + amount)) for i in (1, 3, 5)]
    return "#" + "".join(f"{c:02x}" for c in rgb)


def vista_planta(data):
    """Floor plan: equipment footprint, airflow clearances and anything else that sits beside it."""
    sp = data["espacio"]
    g, h = sp["equipo"], sp["holguras"]
    others = sp.get("otros", [])
    k = sp.get("escala_px_mm", 0.55)
    gap = sp.get("separacion", 150)
    width_mm = h["izq"] + g["a"] + h["der"] + sum(gap + o["a"] for o in others)
    depth_mm = max([h["frente"] + g["l"] + h["atras"]] + [o["l"] + 2 * gap for o in others])
    pad = 70
    W, H = width_mm * k + pad * 2, depth_mm * k + pad * 2 + 20
    X = lambda mm: pad + mm * k  # noqa: E731
    Y = lambda mm: pad + mm * k  # noqa: E731
    body = [f'<rect x="{X(0)}" y="{Y(0)}" width="{width_mm * k:.1f}" height="{depth_mm * k:.1f}" fill="none" '
            f'stroke="{LINE}" stroke-dasharray="4 4"/>',
            f'<text x="{X(0)}" y="{Y(0) - 14}" font-size="14" font-weight="600" fill="{INK}">Planta: espacio en el piso, '
            f'vista desde arriba</text>']
    # clearance zone then the case on top
    body.append(f'<rect x="{X(0)}" y="{Y(0)}" width="{(h["izq"] + g["a"] + h["der"]) * k:.1f}" '
                f'height="{(h["frente"] + g["l"] + h["atras"]) * k:.1f}" fill="{PAPER2}" stroke="{LINE}"/>')
    cx, cy = X(h["izq"]), Y(h["frente"])
    body.append(f'<rect x="{cx}" y="{cy}" width="{g["a"] * k:.1f}" height="{g["l"] * k:.1f}" rx="4" fill="{INK2}"/>')
    body.append(f'<text x="{cx + g["a"] * k / 2:.1f}" y="{cy + g["l"] * k / 2:.1f}" font-size="13" fill="#fff" '
                f'text-anchor="middle" transform="rotate(-90 {cx + g["a"] * k / 2:.1f} {cy + g["l"] * k / 2:.1f})">'
                f'{g["nombre"]}</text>')
    body.append(f'<text x="{X(0) + 6}" y="{Y(0) + 18}" font-size="13" fill="{INK2}">Frente: {h["frente"]} mm libres para aire</text>')
    body.append(f'<text x="{X(0) + 6}" y="{Y(h["frente"] + g["l"] + h["atras"]) - 8}" font-size="13" fill="{INK2}">'
                f'Atrás: {h["atras"]} mm para escape y cables</text>')
    body.append(_dim(cx, cy + g["l"] * k, cx + g["a"] * k, cy + g["l"] * k, f'{g["a"]} mm', off=h["atras"] * k + 22))
    ox = h["izq"] + g["a"] + h["der"]
    for o in others:
        ox += gap
        body.append(f'<rect x="{X(ox):.1f}" y="{Y(gap):.1f}" width="{o["a"] * k:.1f}" height="{o["l"] * k:.1f}" rx="4" '
                    f'fill="{TONES["psu"]}"/>')
        body.append(f'<text x="{X(ox) + o["a"] * k / 2:.1f}" y="{Y(gap) - 8:.1f}" font-size="13" fill="{INK2}" '
                    f'text-anchor="middle">{o["nombre"]}</text>')
        body.append(f'<text x="{X(ox) + o["a"] * k / 2:.1f}" y="{Y(gap + o["l"]) + 18:.1f}" font-size="13" fill="{MUTED}" '
                    f'text-anchor="middle">{o["a"]}×{o["l"]} mm</text>')
        ox += o["a"]
    body.append(_dim(X(0), Y(depth_mm), X(width_mm), Y(depth_mm), f'{width_mm:.0f} mm de ancho total', off=46))
    body.append(_dim(X(width_mm), Y(0), X(width_mm), Y(depth_mm), f'{depth_mm:.0f} mm de fondo', off=26, vertical=True))
    return _svg(W + 30, H + 40, "".join(body), "Planta a escala del espacio que ocupa el equipo")


CHROME = ("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
          "/Applications/Chromium.app/Contents/MacOS/Chromium")


def _chrome():
    for c in CHROME:
        if os.path.exists(c):
            return c
    return shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")


def _raster(svg_path):
    """SVG -> PNG at 2x with headless Chrome; Quick Look as fallback (macOS, may crop to a square)."""
    final = svg_path[:-4] + ".png"
    m = re.search(r'width="(\d+)" height="(\d+)"', open(svg_path, encoding="utf-8").read(400))
    chrome = _chrome()
    if chrome and m:
        with tempfile.TemporaryDirectory() as prof:
            subprocess.run([chrome, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={prof}",
                            "--force-device-scale-factor=2", f"--window-size={m.group(1)},{m.group(2)}",
                            f"--screenshot={final}", "file://" + os.path.abspath(svg_path)],
                           capture_output=True, timeout=90)
        if os.path.exists(final):
            return final
    ql = shutil.which("qlmanage")
    if not ql:
        return None
    subprocess.run([ql, "-t", "-s", "1600", "-o", os.path.dirname(svg_path), svg_path], capture_output=True, timeout=60)
    made = svg_path + ".png"
    if not os.path.exists(made):
        return None
    os.replace(made, final)
    return final


def vistas(d, data):
    if not (data.get("ensamble") or {}).get("piezas"):
        data["vistas"] = {}
        print("  vistas: sin ensamble, se omiten")
        return data
    out = os.path.join(d, "assets", "vistas")
    os.makedirs(out, exist_ok=True)
    made = {}
    for name, fn in (("lateral", vista_lateral), ("3d", vista_3d), ("planta", vista_planta)):
        path = os.path.join(out, f"{name}.svg")
        with open(path, "w", encoding="utf-8") as f:
            f.write(fn(data))
        png = _raster(path)
        made[name] = {"svg": f"assets/vistas/{name}.svg", "png": f"assets/vistas/{name}.png" if png else None}
        print(f"  vista {name}: svg{' + png' if png else ' (sin png: falta qlmanage)'}")
    data["vistas"] = made
    return data


# ---------------------------------------------------------------- checks
def revisar(data):
    errors, warns = [], []
    c = data["calculo"]
    for it in data["items"]:
        name = it["nombre"]
        if not it.get("url"):
            errors.append(f"{name}: falta enlace del proveedor")
        if not it.get("visto"):
            warns.append(f"{name}: falta la fecha en que se vio el precio")
        if it.get("precio") in (None, 0):
            warns.append(f"{name}: sin precio")
        if it.get("cargo_pendiente"):
            warns.append(f"{name}: falta {it['cargo_pendiente']}")
        if not (it.get("foto") or {}).get("archivo"):
            warns.append(f"{name}: sin foto local")
        if c["modulos"]["consumo"] and it.get("potencia") is None and it.get("consume", True):
            warns.append(f"{name}: sin consumo declarado")
    errors_pv, warns_pv = revisar_proveedores(data)
    errors += errors_pv
    warns += warns_pv
    for k in data.get("compatibilidad", []):
        if k["resultado"] == "no":
            errors.append(f"No encaja: {k['a']} con {k['b']} ({k['requisito']})")
        elif k["resultado"] == "riesgo":
            warns.append(f"Riesgo: {k['a']} con {k['b']} ({k['requisito']})")
        if not k.get("fuente"):
            warns.append(f"Compatibilidad sin fuente: {k['a']} con {k['b']}")
    caps = c["capacidades"]
    for s in c["escenarios"]:
        if caps.get("psu") and s["dc"] > caps["psu"] * 0.9:
            warns.append(f"{s['nombre']}: {s['dc']:.0f} W de carga pasan del 90 % de la fuente")
        if caps.get("circuito_continuo") and s["pared"] > caps["circuito_continuo"]:
            errors.append(f"{s['nombre']}: {s['pared']:.0f} W en la pared pasan del 80 % del circuito")
        if caps.get("ups") and s["pared"] > caps["ups"]:
            warns.append(f"{s['nombre']}: {s['pared']:.0f} W en la pared pasan la capacidad del no-break")
    return errors, warns


def revisar_proveedores(data):
    """Supplier gate (references/proveedores.md): a blocked verdict or a failed filter without a recorded
    exception is an error; an item from a supplier nobody reviewed is a warning."""
    errors, warns = [], []
    pvs = data.get("proveedores", [])
    if not pvs:
        return errors, ["Sin revisión de proveedores: llena compra.json → proveedores (references/proveedores.md)"]
    by_name = {}
    for pv in pvs:
        for n in [pv["nombre"]] + pv.get("alias", []):
            by_name[n] = pv
    for it in data["items"]:
        pv = by_name.get(it.get("proveedor"))
        if pv is None:
            if it.get("estado") in ("listo-para-pagar", "pagado"):
                warns.append(f"{it['nombre']}: el proveedor «{it.get('proveedor', '')}» no está en la revisión")
            continue
        if pv["veredicto"] in BLOQUEA:
            errors.append(f"{it['nombre']}: el proveedor {pv['nombre']} está marcado «{pv['veredicto']}»")
        failed = [f for f in FILTROS if (pv.get("filtros") or {}).get(f) == "no"]
        if failed and not pv.get("excepcion"):
            errors.append(f"{it['nombre']}: {pv['nombre']} no pasa {', '.join(failed)} y no hay excepción registrada")
        pending = [f for f in FILTROS if (pv.get("filtros") or {}).get(f) == "por confirmar"]
        if pending and it.get("estado") == "listo-para-pagar":
            warns.append(f"{it['nombre']}: listo para pagar con {', '.join(pending)} por confirmar en {pv['nombre']}")
        if pv.get("alertas"):
            errors.append(f"{pv['nombre']}: alertas {pv['alertas']} (cualquiera descarta)")
    return errors, warns


# ---------------------------------------------------------------- excel
def excel(d, data):
    c = data["calculo"]
    slug = data["slug"]
    wb = Workbook(data["titulo"], "explicar")
    mon = money(data)
    cur = '"' + mon["simbolo"] + '"#,##0'
    mods = c["modulos"]
    wb.style("titulo", bold=True, size=16)
    wb.style("sub", color="52525b", wrap=True)
    wb.style("head", bold=True, color="ffffff", fill="18181b", wrap=True, valign="center")
    wb.style("cell", wrap=True, border="e4e4e7")
    wb.style("num", base="cell", numfmt="#,##0")
    wb.style("w", base="cell", numfmt='#,##0" W"')
    wb.style("mm", base="cell", numfmt='#,##0" mm"')
    wb.style("mxn", base="cell", numfmt=cur + ".00")
    wb.style("mxn-b", base="mxn", bold=True, fill="f4f4f5")
    wb.style("total-label", base="cell", bold=True, fill="f4f4f5")
    wb.style("link", base="cell", color="c2410c", underline=True)
    wb.style("input", base="cell", fill="fff7ed", bold=True)
    wb.style("input-mxn", base="input", numfmt=cur + ".00")
    wb.style("ok", base="cell", fill="dcfce7")
    wb.style("warn", base="cell", fill="fef3c7")
    wb.style("bad", base="cell", fill="fee2e2", bold=True)
    wb.style("kpi", bold=True, size=14)
    wb.style("kpi-mxn", base="kpi", numfmt=cur)
    wb.style("label", color="52525b")
    state_style = {"ok": "ok", "confirmar": "warn", "riesgo": "warn", "no": "bad",
                   "por-confirmar": "warn", "listo-para-pagar": "ok", "pagado": "ok", "recibido": "ok",
                   "probado": "ok", "devuelto": "bad"}

    def link(text, url):
        return {"v": text, "link": url, "s": "link"} if url else {"v": text, "s": "cell"}

    # -- Resumen
    ws = wb.sheet("Resumen", widths=[34, 22, 70], tab="18181b", landscape=False)
    ws.row([{"v": data["titulo"], "s": "titulo"}], height=26)
    ws.row([{"v": data.get("lede", ""), "s": "sub"}], height=48)
    ws.merge("A2", "C2")
    ws.row([{"v": f"Precios vistos el {data['fecha']}. Revalidar antes de pagar; nada aquí está comprado.", "s": "label"}])
    ws.blank()
    first_kpi = ws.next_row
    kpis = []
    for lid, lot in c["lotes"].items():
        kpis.append((f"Total {lot['nombre']}", {"v": lot["total"], "s": "kpi-mxn"},
                     f"{lot['items']} partidas · {lot['pendientes']} por confirmar · "
                     f"{lot['sin_costo_final']} con cargos pendientes"))
    for s in c["escenarios"]:
        kpis.append((f"Consumo: {s['nombre']}", {"v": s["pared"], "s": "kpi"}, f"W en la pared ({s['dc']:.0f} W DC)"))
    sp = c["espacio"]
    if sp:
        kpis.append(("Espacio en piso con holguras", {"v": sp["area_m2"], "s": "kpi"},
                     f"m²: {sp['ancho']} × {sp['fondo']} mm; alto libre {sp['alto']} mm"))
    if c["peso_kg"]:
        kpis.append(("Peso total", {"v": c["peso_kg"], "s": "kpi"}, "kg aprox. (suma de fichas)"))
    cc = c["compat"]
    if mods["compatibilidad"]:
        kpis.append(("Compatibilidades", {"v": f"{cc['ok']} ok · {cc['confirmar']} por confirmar · "
                                              f"{cc['riesgo']} riesgo · {cc['no']} no", "s": "kpi"}, "ver hoja Compatibilidad"))
    for label, val, note in kpis:
        ws.row([{"v": label, "s": "label"}, val, {"v": note, "s": "sub"}], height=22)
    ws.blank()
    ws.row([{"v": "Hojas", "s": "head"}, {"v": "", "s": "head"}, {"v": "Qué contiene", "s": "head"}])
    sheets = (("Compras", "Lista por lote con foto, cantidad, precios, total, proveedor, estado y pago", True),
              ("Proveedores", "Filtros F1–F7, alertas, veredicto y cómo comprar seguro con cada vendedor", mods["proveedores"]),
              ("Cotizaciones", "Alternativas vistas por pieza y por qué no se eligieron", True),
              ("Compatibilidad", "Cada par que debe encajar, con su medida y fuente", mods["compatibilidad"]),
              ("Consumo", "Watts por escenario contra fuente, respaldo y circuito; costo mensual editable", mods["consumo"]),
              ("Espacio", "Medidas de cada pieza, holguras y vistas a escala", mods["espacio"]),
              ("Procedimiento", "Pasos en orden con criterio de aceptación y plazo", mods["procedimiento"]),
              ("Riesgos", "Qué puede salir mal y cómo se mitiga", mods["riesgos"]),
              ("Mensajes", "Textos listos para pedir confirmación a cada proveedor", mods["mensajes"]),
              ("Fuentes", "Fichas y páginas usadas", True))
    for name, what, on in sheets:
        if not on:
            continue
        ws.row([{"v": name, "s": "cell"}, {"v": "", "s": "cell"}, {"v": what, "s": "cell"}])
    del first_kpi

    # -- Compras
    ws = wb.sheet("Compras", widths=[18, 5, 26, 30, 6, 13, 11, 12, 14, 22, 16, 13, 26, 34], freeze="D2", tab="c2410c")
    head = ["Foto", "#", "Componente", "Modelo / part number", "Cant.", "Precio unit.", "Envío", "Importación",
            "Total", "Proveedor", "Estado", "Devolución", "Pago y garantía", "Notas"]
    ws.row([{"v": h, "s": "head"} for h in head], height=30)
    state_rows = []
    for lid, lot in c["lotes"].items():
        ws.row([{"v": f"{lot['nombre']}", "s": "total-label"}] + [{"v": "", "s": "total-label"}] * 13, height=20)
        start = ws.next_row
        for n, it in enumerate([i for i in data["items"] if i["lote"] == lid], 1):
            r = ws.next_row
            ws.row([{"v": "", "s": "cell"}, {"v": n, "s": "num"}, {"v": it["nombre"], "s": "cell"},
                    {"v": it.get("modelo", ""), "s": "cell"}, {"v": it.get("cantidad", 1), "s": "num"},
                    {"v": it.get("precio") or 0, "s": "mxn"}, {"v": it.get("envio") or 0, "s": "mxn"},
                    {"v": it.get("importacion") or 0, "s": "mxn"},
                    {"f": f"E{r}*F{r}+G{r}+H{r}", "v": it["total"], "s": "mxn-b"},
                    link(it.get("proveedor", ""), it.get("url")),
                    {"v": ESTADO_TXT.get(it.get("estado"), it.get("estado", "")), "s": state_style.get(it.get("estado"), "cell")},
                    {"v": f"{it['devolucion_dias']} días" if it.get("devolucion_dias") else "", "s": "cell"},
                    {"v": it.get("pago", ""), "s": "cell"},
                    {"v": " ".join(x for x in (it.get("notas", ""), f"Falta: {it['cargo_pendiente']}." if it.get("cargo_pendiente") else "") if x), "s": "cell"}],
                   height=78)
            state_rows.append(r)
            photo = (it.get("foto") or {}).get("archivo")
            if photo and os.path.exists(os.path.join(d, photo)):
                ws.image(os.path.join(d, photo), r, 1, max_w=116, max_h=92)
        end = ws.next_row - 1
        ws.row([{"v": "", "s": "total-label"}] * 7 + [{"v": f"Total {lot['nombre']}", "s": "total-label"},
                {"f": f"SUM(I{start}:I{end})", "v": lot["total"], "s": "mxn-b"}] + [{"v": "", "s": "total-label"}] * 5)
    ws.blank()
    ws.row([{"v": "Estados: Por confirmar → Listo para pagar → Pagado → Recibido → Probado. Cambia la columna Estado "
                  "conforme avances; Total recalcula si editas precio, envío o importación.", "s": "sub"}], height=34)
    ws.merge(f"A{ws.next_row - 1}", f"N{ws.next_row - 1}")
    if state_rows:
        ws.validation(f"K{min(state_rows)}:K{max(state_rows)}", [ESTADO_TXT[s] for s in ESTADOS])
    ws.autofilter("A1", f"N{ws.next_row - 3}")

    # -- Proveedores
    if data.get("proveedores"):
        ws = wb.sheet("Proveedores", widths=[26, 20, 16] + [7] * 7 + [10, 52, 34, 30, 12], freeze="B2")
        ws.row([{"v": h, "s": "head"} for h in ["Proveedor", "Para qué", "Veredicto"] + FILTROS +
                ["Alertas", "Evidencia", "Cómo comprar seguro / excepción", "Fuente", "Revisado"]], height=26)
        fsev = {"pasa": "ok", "no": "bad", "por confirmar": "warn"}
        for pv in data["proveedores"]:
            fl = pv.get("filtros") or {}
            cond = " ".join(x for x in (pv.get("condiciones", ""), f"Excepción: {pv['excepcion']}" if pv.get("excepcion") else "") if x)
            ws.row([link(pv["nombre"], pv.get("sitio")), {"v": pv.get("para", ""), "s": "cell"},
                    {"v": VEREDICTO.get(pv["veredicto"], pv["veredicto"]), "s": VEREDICTO_SEV.get(pv["veredicto"], "cell")}] +
                   [{"v": fl.get(f, ""), "s": fsev.get(fl.get(f), "cell")} for f in FILTROS] +
                   [{"v": pv.get("alertas", ""), "s": "bad" if pv.get("alertas") else "cell"},
                    {"v": pv.get("evidencia", ""), "s": "cell"}, {"v": cond, "s": "cell"},
                    link(pv.get("fuente_nombre") or pv.get("fuente", ""), pv.get("fuente")),
                    {"v": pv.get("revisado", data.get("fecha", "")), "s": "cell"}], height=80)

    # -- Cotizaciones
    ws = wb.sheet("Cotizaciones", widths=[26, 30, 14, 16, 24, 46], freeze="A2")
    ws.row([{"v": h, "s": "head"} for h in ("Componente", "Opción", "Precio", "Estado", "Proveedor", "Por qué sí o no")], height=26)
    for it in data["items"]:
        ws.row([{"v": it["nombre"], "s": "total-label"}, {"v": f"Elegida: {it.get('modelo', '')}", "s": "total-label"},
                {"v": it.get("precio") or 0, "s": "mxn-b"}, {"v": "Elegida", "s": "ok"},
                link(it.get("proveedor", ""), it.get("url")), {"v": it.get("por_que", ""), "s": "cell"}], height=34)
        for alt in it.get("alternativas", []):
            ws.row([{"v": "", "s": "cell"}, {"v": alt["nombre"], "s": "cell"},
                    {"v": alt.get("precio") or "", "s": "mxn"}, {"v": alt.get("estado", ""), "s": "cell"},
                    link(alt.get("proveedor", ""), alt.get("url")), {"v": alt.get("nota", ""), "s": "cell"}], height=34)

    # -- Compatibilidad
    if mods["compatibilidad"]:
        excel_compat(wb, data, link, state_style)
    if mods["consumo"]:
        excel_consumo(wb, data, c)
    if mods["espacio"]:
        excel_espacio(wb, d, data, c)
    excel_resto(wb, data, link)
    path = os.path.join(d, f"{slug}.xlsx")
    wb.save(path)
    print(f"  excel: {path}")
    return path


def excel_compat(wb, data, link, state_style):
    ws = wb.sheet("Compatibilidad", widths=[24, 24, 34, 12, 12, 9, 16, 40, 26], freeze="A2")
    ws.row([{"v": h, "s": "head"} for h in ("Pieza A", "Pieza B", "Requisito", "Medida", "Límite", "Unidad",
                                            "Resultado", "Detalle", "Fuente")], height=26)
    for k in data.get("compatibilidad", []):
        r = ws.next_row
        m = k.get("medida")
        res = {"v": COMPAT_TXT[k["resultado"]], "s": state_style[k["resultado"]]}
        if m:
            op = "<=" if m.get("tipo", "max") == "max" else ">="
            res["f"] = f'IF(D{r}{op}E{r},"{COMPAT_TXT[k.get("estado", "ok")]}","No compatible")' \
                if k["resultado"] != "riesgo" else None
            if res["f"] is None:
                del res["f"]
        src = k.get("fuente") or {}
        ws.row([{"v": k["a"], "s": "cell"}, {"v": k["b"], "s": "cell"}, {"v": k["requisito"], "s": "cell"},
                {"v": m["valor"], "s": "num"} if m else {"v": k.get("valor", ""), "s": "cell"},
                {"v": m["limite"], "s": "num"} if m else {"v": "", "s": "cell"},
                {"v": m.get("unidad", "") if m else "", "s": "cell"}, res,
                {"v": k.get("detalle", ""), "s": "cell"}, link(src.get("nombre", ""), src.get("url"))], height=48)



def excel_consumo(wb, data, c):
    ws = wb.sheet("Consumo", widths=[34, 14, 10, 14, 30, 20], freeze="A2")
    e = data["energia"]
    ws.row([{"v": "Supuestos editables (celdas naranjas)", "s": "head"}] + [{"v": "", "s": "head"}] * 5)
    r_eff = ws.row([{"v": "Eficiencia de la fuente", "s": "cell"}, {"v": e["eficiencia"], "s": "input"},
                    {"v": "", "s": "cell"}, {"v": "", "s": "cell"}, {"v": e.get("eficiencia_nota", ""), "s": "sub"}])
    r_tar = ws.row([{"v": "Tarifa eléctrica marginal con impuestos (por kWh)", "s": "cell"},
                    {"v": e.get("tarifa") or 0, "s": "input-mxn"}, {"v": "", "s": "cell"}, {"v": "", "s": "cell"},
                    {"v": "Cópiala de tu recibo; con 0 no se calcula costo", "s": "sub"}])
    r_cop = ws.row([{"v": "COP del aire acondicionado", "s": "cell"}, {"v": e.get("cop_ac") or 3, "s": "input"},
                    {"v": "", "s": "cell"}, {"v": "", "s": "cell"}, {"v": "Cada kWh de calor cuesta 1/COP kWh de AC", "s": "sub"}])
    ws.blank()
    ws.row([{"v": h, "s": "head"} for h in ("Escenario y pieza", "Modo", "Cant.", "Watts DC", "Origen del dato", "")])
    scen_rows = {}
    for s in c["escenarios"]:
        ws.row([{"v": s["nombre"], "s": "total-label"}] + [{"v": "", "s": "total-label"}] * 5)
        start = ws.next_row
        for row in s["detalle"]:
            ws.row([{"v": row["nombre"], "s": "cell"}, {"v": row.get("modo", ""), "s": "cell"},
                    {"v": row.get("cantidad", ""), "s": "num"}, {"v": row["w"], "s": "w"},
                    {"v": row.get("fuente", ""), "s": "cell"}, {"v": "", "s": "cell"}])
        end = ws.next_row - 1
        r_dc = ws.row([{"v": "Total DC", "s": "total-label"}, {"v": "", "s": "total-label"}, {"v": "", "s": "total-label"},
                       {"f": f"SUM(D{start}:D{end})", "v": s["dc"], "s": "w"}, {"v": "", "s": "total-label"},
                       {"v": "", "s": "total-label"}])
        r_wall = ws.row([{"v": "En la pared (DC ÷ eficiencia)", "s": "total-label"}, {"v": "", "s": "total-label"},
                         {"v": "", "s": "total-label"}, {"f": f"D{r_dc}/$B${r_eff}", "v": s["pared"], "s": "w"},
                         {"v": s.get("nota", ""), "s": "sub"}, {"v": "", "s": "total-label"}], height=30)
        scen_rows[s["id"]] = r_wall
    ws.blank()
    caps = c["capacidades"]
    ws.row([{"v": "Capacidad", "s": "head"}, {"v": "Watts", "s": "head"}, {"v": "", "s": "head"},
            {"v": "Pico vs capacidad", "s": "head"}, {"v": "Lectura", "s": "head"}, {"v": "", "s": "head"}])
    peak_row = max(scen_rows.values(), key=lambda r: r)
    peak = max(c["escenarios"], key=lambda s: s["pared"])
    for label, val, note in (("Fuente (DC)", caps.get("psu"), "Mantener la carga DC bajo 80-90 %"),
                             ("No-break (W)", caps.get("ups"), "Si el pico la pasa, limitar GPUs o subir capacidad"),
                             ("Circuito 80 % continuo", caps["circuito_continuo"],
                              f"{e['circuito_v']} V × {e['circuito_a']} A × 0.8; el AC va en otro circuito")):
        if not val:
            continue
        r = ws.next_row
        ws.row([{"v": label, "s": "cell"}, {"v": val, "s": "w"}, {"v": "", "s": "cell"},
                {"f": f"D{scen_rows[peak['id']]}/B{r}", "v": round(peak["pared"] / val, 3), "s": "pct"
                 if False else "cell"}, {"v": note, "s": "sub"}, {"v": "", "s": "cell"}])
    del peak_row
    ws.blank()
    ws.row([{"v": h, "s": "head"} for h in ("Perfil de uso", "kWh al día", "", "kWh al mes (+AC)", "Costo al mes", "")])
    for p in c["perfiles"]:
        prof = next(x for x in e["perfiles"] if x["id"] == p["id"])
        parts = "+".join(f"D{scen_rows[h['escenario']]}*{h['horas']}" for h in prof["horas"])
        r = ws.next_row
        ws.row([{"v": p["nombre"], "s": "cell"}, {"f": f"({parts})/1000", "v": p["kwh_dia"], "s": "cell"},
                {"v": "", "s": "cell"},
                {"f": f"B{r}*{DAYS_MONTH}*(1+1/$B${r_cop})", "v": p["kwh_total"], "s": "num"},
                {"f": f"IF($B${r_tar}>0,D{r}*$B${r_tar},\"Captura tarifa\")",
                 "v": p["costo_mes"] if p["costo_mes"] is not None else "Captura tarifa", "s": "mxn"},
                {"v": "", "s": "cell"}])



def excel_espacio(wb, d, data, c):
    sp = c["espacio"]
    ws = wb.sheet("Espacio", widths=[30, 12, 12, 12, 10, 40], freeze="A2")
    ws.row([{"v": h, "s": "head"} for h in ("Pieza", "Largo mm", "Ancho mm", "Alto mm", "Peso kg", "Fuente / nota")], height=26)
    for it in data["items"]:
        dm = it.get("dim")
        if not dm:
            continue
        ws.row([{"v": it["nombre"], "s": "cell"}, {"v": dm.get("l", ""), "s": "num"}, {"v": dm.get("a", ""), "s": "num"},
                {"v": dm.get("h", ""), "s": "num"}, {"v": dm.get("peso_kg", ""), "s": "cell"},
                {"v": dm.get("fuente", ""), "s": "sub"}], height=30)
    ws.blank()
    if sp:
        h = {"frente": 0, "atras": 0, "izq": 0, "der": 0, "arriba": 0, **data["espacio"].get("holguras", {})}
        ws.row([{"v": "Huella con holguras", "s": "head"}] + [{"v": "", "s": "head"}] * 5)
        for label, val in (("Frente libre (mm)", h["frente"]), ("Atrás libre (mm)", h["atras"]),
                           ("Lados libres (mm)", f"{h['izq']} / {h['der']}"), ("Arriba libre (mm)", h["arriba"])):
            ws.row([{"v": label, "s": "cell"}, {"v": val, "s": "input"}])
        ws.row([{"v": "Ancho total (mm)", "s": "total-label"}, {"v": sp["ancho"], "s": "num"}])
        ws.row([{"v": "Fondo total (mm)", "s": "total-label"}, {"v": sp["fondo"], "s": "num"}])
        ws.row([{"v": "Área en piso (m²)", "s": "total-label"}, {"v": sp["area_m2"], "s": "cell"}])
        ws.row([{"v": "Área con equipo adicional (m²)", "s": "total-label"}, {"v": sp["area_total_m2"], "s": "cell"}])
        ws.blank()
    for name, label in (("lateral", "Vista lateral a escala"), ("3d", "Vista 3D esquemática a escala"),
                        ("planta", "Planta a escala")):
        png = ((data.get("vistas") or {}).get(name) or {}).get("png")
        if png and os.path.exists(os.path.join(d, png)):
            r = ws.row([{"v": label, "s": "kpi"}])
            ws.image(os.path.join(d, png), r + 1, 1, max_w=900, max_h=520)
            for _ in range(27):
                ws.row([])



def excel_resto(wb, data, link):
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
        ws.row([{"v": h, "s": "head"} for h in ("Proveedor", "Canal", "Mensaje listo para enviar")], height=26)
        for m in data["mensajes"]:
            ws.row([link(m["proveedor"], m.get("url")), {"v": m.get("canal", ""), "s": "cell"},
                    {"v": m["texto"], "s": "cell"}], height=max(60, 15 * (len(m["texto"]) // 95 + 2)))

    ws = wb.sheet("Fuentes", widths=[44, 80, 30], freeze="A2")
    ws.row([{"v": h, "s": "head"} for h in ("Fuente", "Enlace", "Para qué")], height=26)
    for f in data.get("fuentes", []):
        ws.row([{"v": f["nombre"], "s": "cell"}, {"v": f["url"], "link": f["url"], "s": "link"},
                {"v": f.get("uso", ""), "s": "cell"}])
    for it in data["items"]:
        ph = it.get("foto") or {}
        if ph.get("pagina") or ph.get("url"):
            ws.row([{"v": f"Foto: {it['nombre']}", "s": "cell"}, link(ph.get("pagina") or ph["url"], ph.get("pagina") or ph["url"]),
                    {"v": ph.get("licencia", "Foto del vendedor; uso de referencia"), "s": "cell"}])


# ---------------------------------------------------------------- page
DATA_RE = re.compile(r'(<script type="application/json" id="compra-datos">)(.*?)(</script>)', re.S)


def inyectar(d, data):
    page = os.path.join(d, "index.html")
    html = open(page, encoding="utf-8").read()
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    if not DATA_RE.search(html):
        sys.exit('index.html has no <script type="application/json" id="compra-datos"> block')
    html = DATA_RE.sub(lambda m: m.group(1) + payload + m.group(3), html, count=1)
    with open(page, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"  página: datos inyectados en {page}")


# ---------------------------------------------------------------- main
def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("calcular", "fotos", "vistas", "excel", "revisar", "construir"):
        sys.exit(__doc__)
    cmd, d = sys.argv[1], sys.argv[2]
    data = calcular(load(d))
    if cmd in ("fotos", "construir"):
        data = fotos(d, data)
    if cmd in ("vistas", "construir"):
        data = vistas(d, data)
    save(d, data)
    if cmd in ("excel", "construir"):
        excel(d, data)
    if cmd == "construir":
        inyectar(d, data)
    errors, warns = revisar(data)
    for w in warns:
        print(f"  aviso: {w}")
    for e in errors:
        print(f"  ERROR: {e}")
    print(f"{len(errors)} errores, {len(warns)} avisos")
    return 1 if errors and cmd in ("revisar", "construir") else 0


if __name__ == "__main__":
    sys.exit(main())
