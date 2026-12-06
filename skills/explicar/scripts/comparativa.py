#!/usr/bin/env python3
"""Build a comparison document (technologies, stacks, services, providers) from one comparativa.json.

Usage: python3 -I comparativa.py <comando> <dir>

  calcular  <dir>   gates, weighted scores, ranking and weight sensitivity into comparativa.json["calculo"]
  excel     <dir>   write <slug>.xlsx: ranking, requirements, editable weighted matrix, metrics, options
  revisar   <dir>   check scores, sources, gates and how fragile the winner is; exit 1 on errors
  construir <dir>   all of the above, then inject the data into index.html

Standard library only. Schema in references/comparativa.md; shared core in nucleo.py.
"""
import os
import sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xlsx import Workbook, col_letter, ref  # noqa: E402
import nucleo  # noqa: E402
from nucleo import link  # noqa: E402

FILE = "comparativa.json"
SCALE = (1, 5)
TIPO_METRICA = {"medido": "Medido aquí", "publicado": "Publicado", "estimado": "Estimado"}


def score(op, crits, weights):
    total = sum(weights[c["id"]] for c in crits)
    if not total:
        return 0.0
    return round(sum(weights[c["id"]] * ((op.get("puntajes") or {}).get(c["id"], {}).get("valor") or 0)
                     for c in crits) / total, 3)


def calcular(data):
    reqs = [r["id"] for r in data.get("requisitos", [])]
    crits = data.get("criterios", [])
    base = {c["id"]: c.get("peso", 1) for c in crits}
    rows = []
    for op in data["opciones"]:
        failed, pending, state = nucleo.filtros_estado(op, reqs) if reqs else ([], [], "pasa")
        rows.append({"id": op["id"], "nombre": op["nombre"], "requisitos": state, "fallan": failed,
                     "pendientes": pending, "puntaje": score(op, crits, base)})
    eligible = sorted([r for r in rows if r["requisitos"] != "no"], key=lambda r: -r["puntaje"])
    for n, r in enumerate(eligible, 1):
        r["lugar"] = n
    winner = eligible[0]["id"] if eligible else None
    margin = round(eligible[0]["puntaje"] - eligible[1]["puntaje"], 3) if len(eligible) > 1 else None

    # sensitivity: does the winner change when one weight is halved, raised by half or removed?
    flips = []
    ops = {o["id"]: o for o in data["opciones"]}
    for c in crits:
        for factor, label in ((0, "sin peso"), (0.5, "mitad"), (1.5, "+50 %")):
            w = dict(base, **{c["id"]: base[c["id"]] * factor})
            best = max(eligible, key=lambda r: score(ops[r["id"]], crits, w), default=None)
            if best and best["id"] != winner:
                flips.append({"criterio": c["id"], "nombre": c["nombre"], "cambio": label, "gana": best["nombre"]})
    metricas = []
    for e in data.get("escenarios", []):
        vals = [(o["id"], (o.get("metricas") or {}).get(e["id"])) for o in data["opciones"]]
        vals = [(i, m) for i, m in vals if m and m.get("valor") is not None]
        best = (max if e.get("mayor_es_mejor", True) else min)(vals, key=lambda x: x[1]["valor"], default=None)
        metricas.append({"id": e["id"], "mejor": best[0] if best else None, "n": len(vals),
                         "medidos": sum(m.get("tipo") == "medido" for _, m in vals)})
    data["calculo"] = {"opciones": {r["id"]: r for r in rows}, "ranking": [r["id"] for r in eligible],
                       "ganador": winner, "margen": margin, "sensibilidad": flips, "metricas": metricas,
                       "pesos_total": sum(base.values())}
    return data


def revisar(data):
    errors, warns = [], []
    c = data["calculo"]
    crits = data.get("criterios", [])
    if crits and not c["pesos_total"]:
        errors.append("Todos los criterios tienen peso 0")
    for op in data["opciones"]:
        for cr in crits:
            p = (op.get("puntajes") or {}).get(cr["id"])
            if not p or p.get("valor") is None:
                warns.append(f"{op['nombre']}: sin puntaje en «{cr['nombre']}»")
                continue
            if not SCALE[0] <= p["valor"] <= SCALE[1]:
                errors.append(f"{op['nombre']}: puntaje {p['valor']} fuera de {SCALE[0]}–{SCALE[1]} en «{cr['nombre']}»")
            if not p.get("razon"):
                warns.append(f"{op['nombre']}: puntaje sin razón en «{cr['nombre']}»")
        for eid, m in (op.get("metricas") or {}).items():
            if not m.get("fuente") and m.get("tipo") != "medido":
                warns.append(f"{op['nombre']}: métrica {eid} sin fuente")
    rec = (data.get("recomendacion") or {}).get("opcion")
    if rec:
        st = c["opciones"].get(rec)
        if st is None:
            errors.append(f"La recomendación «{rec}» no es una opción")
        elif st["requisitos"] == "no":
            errors.append(f"La recomendación {st['nombre']} no pasa {', '.join(st['fallan'])}")
        elif st["requisitos"] == "por confirmar":
            warns.append(f"La recomendación {st['nombre']} tiene requisitos por confirmar: {', '.join(st['pendientes'])}")
        if c["ganador"] and rec != c["ganador"]:
            warns.append(f"La recomendación no es la primera de la matriz ({c['opciones'][c['ganador']]['nombre']}); explica por qué")
    if c["sensibilidad"]:
        warns.append("El ganador cambia con los pesos: " + "; ".join(
            f"{f['nombre']} {f['cambio']} → {f['gana']}" for f in c["sensibilidad"][:4]))
    if c["margen"] is not None and c["margen"] < 0.25:
        warns.append(f"Empate técnico: el primero gana por {c['margen']:.2f} puntos de 5")
    for m in c["metricas"]:
        if m["n"] and not m["medidos"]:
            warns.append(f"Escenario {m['id']}: ninguna métrica medida localmente, solo publicadas o estimadas")
    try:
        age = (date.today() - date.fromisoformat(data["fecha"])).days
        if age > 90:
            warns.append(f"Datos de hace {age} días: revalidar versiones y precios")
    except (KeyError, ValueError):
        warns.append("Falta la fecha (AAAA-MM-DD) en que se revisaron los datos")
    return errors, warns


def excel(d, data):
    c = data["calculo"]
    reqs, crits, escs = data.get("requisitos", []), data.get("criterios", []), data.get("escenarios", [])
    ops = data["opciones"]
    wb = Workbook(data["titulo"], "explicar")
    nucleo.estilos(wb, data)
    gsev = {"pasa": "ok", "no": "bad", "por confirmar": "warn"}

    # -- Resumen
    ws = wb.sheet("Resumen", widths=[30, 16, 14, 70], tab="18181b", landscape=False)
    ws.row([{"v": data["titulo"], "s": "titulo"}], height=26)
    ws.row([{"v": data.get("pregunta") or data.get("lede", ""), "s": "sub"}], height=48)
    ws.merge("A2", "D2")
    ws.row([{"v": f"Datos revisados el {data['fecha']}. Puntajes de {SCALE[0]} a {SCALE[1]}; los pesos se editan en la hoja Matriz.", "s": "label"}])
    ws.blank()
    ws.row([{"v": h, "s": "head"} for h in ("Opción", "Requisitos", "Puntaje", "Lectura")], height=24)
    for oid in c["ranking"] + [o["id"] for o in ops if o["id"] not in c["ranking"]]:
        r = c["opciones"][oid]
        op = next(o for o in ops if o["id"] == oid)
        note = f"#{r['lugar']}" if r.get("lugar") else f"Descartada: no pasa {', '.join(r['fallan'])}"
        ws.row([link(r["nombre"], op.get("url")), {"v": r["requisitos"], "s": gsev[r["requisitos"]]},
                {"v": r["puntaje"], "s": "dec"}, {"v": " · ".join(x for x in (note, op.get("resumen", "")) if x), "s": "cell"}], height=34)
    rec = data.get("recomendacion") or {}
    if rec:
        ws.blank()
        ws.row([{"v": "Recomendación", "s": "kpi"}, {"v": c["opciones"].get(rec.get("opcion"), {}).get("nombre", ""), "s": "kpi"}])
        for k, label in (("condicion", "Con esta condición"), ("revisar_si", "Revisar si")):
            if rec.get(k):
                ws.row([{"v": label, "s": "label"}, {"v": rec[k], "s": "sub"}], height=34)
                ws.merge(f"B{ws.next_row - 1}", f"D{ws.next_row - 1}")
    if c["sensibilidad"]:
        ws.blank()
        ws.row([{"v": "El ganador cambia si…", "s": "head"}] + [{"v": "", "s": "head"}] * 3)
        for f in c["sensibilidad"]:
            ws.row([{"v": f["nombre"], "s": "cell"}, {"v": f["cambio"], "s": "cell"}, {"v": "", "s": "cell"}, {"v": f"gana {f['gana']}", "s": "warn"}])

    # -- Requisitos
    if reqs:
        ws = wb.sheet("Requisitos", widths=[34, 40] + [16] * len(ops), freeze="C2")
        ws.row([{"v": "Requisito", "s": "head"}, {"v": "Qué exige", "s": "head"}] +
               [{"v": o["nombre"], "s": "head"} for o in ops], height=30)
        for rq in reqs:
            ws.row([{"v": f"{rq['id']} · {rq['nombre']}", "s": "cell"}, {"v": rq.get("descripcion", ""), "s": "sub"}] +
                   [{"v": (o.get("filtros") or {}).get(rq["id"], "por confirmar"),
                     "s": nucleo.FSEV.get((o.get("filtros") or {}).get(rq["id"], "por confirmar"), "cell")} for o in ops], height=40)
        ws.row([{"v": "Resultado", "s": "total-label"}, {"v": "", "s": "total-label"}] +
               [{"v": c["opciones"][o["id"]]["requisitos"], "s": gsev[c["opciones"][o["id"]]["requisitos"]]} for o in ops])
        exc = [o for o in ops if o.get("excepcion")]
        for o in exc:
            ws.row([{"v": f"Excepción: {o['nombre']}", "s": "warn"}, {"v": o["excepcion"], "s": "sub"}], height=34)

    # -- Matriz ponderada (pesos editables, fórmulas vivas)
    if crits:
        ncol = len(ops)
        ws = wb.sheet("Matriz", widths=[34, 10] + [14] * ncol + [50], freeze="C3", tab="c2410c")
        ws.row([{"v": "Cambia los pesos (naranja) y los puntajes; el total y el lugar se recalculan.", "s": "sub"}], height=30)
        ws.merge("A1", ref(1, 3 + ncol))
        ws.row([{"v": "Criterio", "s": "head"}, {"v": "Peso", "s": "head"}] + [{"v": o["nombre"], "s": "head"} for o in ops] +
               [{"v": "Cómo se mide", "s": "head"}], height=30)
        first = ws.next_row
        for cr in crits:
            ws.row([{"v": cr["nombre"], "s": "cell"}, {"v": cr.get("peso", 1), "s": "input"}] +
                   [{"v": (o.get("puntajes") or {}).get(cr["id"], {}).get("valor") or 0, "s": "input"} for o in ops] +
                   [{"v": cr.get("descripcion", ""), "s": "sub"}], height=40)
        last = ws.next_row - 1
        tot = ws.next_row
        ws.row([{"v": "Puntaje ponderado (0–5)", "s": "total-label"}, {"f": f"SUM(B{first}:B{last})", "v": c["pesos_total"], "s": "total-dec"}] +
               [{"f": f"IF(SUM($B${first}:$B${last})=0,0,SUMPRODUCT($B${first}:$B${last},{ref(first, 3 + i)}:{ref(last, 3 + i)})/SUM($B${first}:$B${last}))",
                 "v": c["opciones"][o["id"]]["puntaje"], "s": "total-dec"} for i, o in enumerate(ops)] +
               [{"v": "Opciones que no pasan requisitos no entran al lugar", "s": "sub"}])
        absr = f"${col_letter(3)}${tot}:${col_letter(2 + ncol)}${tot}"
        ws.row([{"v": "Lugar", "s": "total-label"}, {"v": "", "s": "total-label"}] +
               [{"v": "Descartada", "s": "bad"} if c["opciones"][o["id"]]["requisitos"] == "no" else
                {"f": f"RANK({ref(tot, 3 + i)},{absr})", "v": c["opciones"][o["id"]].get("lugar") or "", "s": "num"}
                for i, o in enumerate(ops)] + [{"v": "", "s": "cell"}])
        ws.blank()
        ws.row([{"v": "Razones de cada puntaje", "s": "head"}] + [{"v": "", "s": "head"}] * (ncol + 2))
        for cr in crits:
            for o in ops:
                p = (o.get("puntajes") or {}).get(cr["id"]) or {}
                if p.get("razon"):
                    ws.row([{"v": cr["nombre"], "s": "cell"}, {"v": p.get("valor", ""), "s": "num"},
                            {"v": o["nombre"], "s": "cell"}, {"v": p["razon"], "s": "cell"}] +
                           ([link(p.get("fuente_nombre") or "Fuente", p["fuente"])] if p.get("fuente") else []), height=34)

    # -- Métricas por escenario
    if escs:
        ws = wb.sheet("Métricas", widths=[30, 26, 14, 12, 16, 46, 30], freeze="A2")
        ws.row([{"v": h, "s": "head"} for h in ("Escenario", "Opción", "Valor", "Unidad", "Tipo", "Condiciones", "Fuente")], height=26)
        best = {m["id"]: m["mejor"] for m in c["metricas"]}
        for e in escs:
            ws.row([{"v": e["nombre"], "s": "total-label"}] + [{"v": e.get("descripcion", ""), "s": "total-label"}] +
                   [{"v": "", "s": "total-label"}] * 5, height=30)
            for o in ops:
                m = (o.get("metricas") or {}).get(e["id"])
                if not m:
                    continue
                ws.row([{"v": "", "s": "cell"}, {"v": o["nombre"], "s": "ok" if best.get(e["id"]) == o["id"] else "cell"},
                        {"v": m.get("valor") if m.get("valor") is not None else "sin dato", "s": "dec"},
                        {"v": e.get("unidad", ""), "s": "cell"},
                        {"v": TIPO_METRICA.get(m.get("tipo"), m.get("tipo", "")), "s": "warn" if m.get("tipo") == "estimado" else "cell"},
                        {"v": m.get("nota", ""), "s": "sub"}, link(m.get("fuente_nombre") or m.get("fuente", ""), m.get("fuente"))], height=34)

    # -- Opciones
    ws = wb.sheet("Opciones", widths=[24, 16, 16, 44, 44, 34], freeze="B2")
    ws.row([{"v": h, "s": "head"} for h in ("Opción", "Versión", "Licencia", "A favor", "En contra", "Enlace")], height=26)
    for o in ops:
        ws.row([{"v": o["nombre"], "s": "total-label"}, {"v": o.get("version", ""), "s": "cell"}, {"v": o.get("licencia", ""), "s": "cell"},
                {"v": "\n".join("• " + x for x in o.get("pros", [])), "s": "cell"},
                {"v": "\n".join("• " + x for x in o.get("contras", [])), "s": "cell"}, link(o.get("url", ""), o.get("url"))],
               height=max(40, 16 * max(len(o.get("pros", [])), len(o.get("contras", [])), 1) + 10))

    nucleo.hojas_comunes(wb, data)
    path = os.path.join(d, f"{data['slug']}.xlsx")
    wb.save(path)
    print(f"  excel: {path}")
    return path


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("calcular", "excel", "revisar", "construir"):
        sys.exit(__doc__)
    cmd, d = sys.argv[1], sys.argv[2]
    data = calcular(nucleo.load(d, FILE))
    nucleo.save(d, FILE, data)
    if cmd in ("excel", "construir"):
        excel(d, data)
    if cmd == "construir":
        nucleo.inyectar(d, data, "comparativa-datos")
    errors, warns = revisar(data)
    e2, w2 = nucleo.revisar_comunes(data)
    code = nucleo.report(errors + e2, warns + w2)
    return code if cmd in ("revisar", "construir") else 0


if __name__ == "__main__":
    sys.exit(main())
