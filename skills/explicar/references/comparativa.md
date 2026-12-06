# Comparison page

For "which one should we use": technologies, stacks, libraries, cloud or service providers, vendors, contractors. Requirements that discard, weighted criteria the reader can re-weigh, measured metrics per scenario, a ranking and whether the winner survives a change of priorities. App page plus an Excel workbook with live formulas, built from one `comparativa.json`. Added in 1.6 (2026-12-05).

## The decision core

Purchases and comparisons share one core (`scripts/nucleo.py`, `assets/nucleo.js`): a JSON source, options or items, **filters** each must pass (`pasa` / `no` / `por confirmar`; a failed filter only counts without a user-recorded `excepcion`), checks that flag errors, and the blocks every decision carries — procedure, risks, messages, sources. A page type adds its own data and sections on top:

| Page type | Options are | Filters are | Adds |
|---|---|---|---|
| `compra` | items to buy | supplier due diligence F1–F7 ([proveedores.md](proveedores.md)) | lots, totals, compatibility, power, space, assembly views |
| `comparativa` | technologies, services, providers | `requisitos` R1…Rn chosen per decision | weighted criteria, sensitivity, metrics per scenario |

A new page type should only exist when a real case needs data the two above cannot hold.

## Files

| File | Role |
|---|---|
| `comparativa.json` | The only source. |
| `assets/plantilla-comparativa.html` | Frame: `#decision` (`#cmp-recomendacion`, `#cmp-ranking`), `#requisitos`, `#matriz` (`#cmp-pesos` sliders, `#cmp-matriz`), `#sensibilidad`, `#metricas`, `#opciones`, `#pasos`, `#riesgos`, `#mensajes`, `#cmp-fuentes`. Sections without data are removed before the index is built. |
| `assets/comparativa.js`, `comparativa.css` | Renderer. Load order: `figuras.js`, `nucleo.js`, `comparativa.js`, `complementos.js`; styles `figuras.css`, `complementos.css`, `compra.css`, `comparativa.css`. |
| `scripts/comparativa.py` | `calcular`, `excel`, `revisar`, `construir`. Sheets: Resumen, Requisitos, Matriz (editable weights and scores, `SUMPRODUCT` and `RANK`), Métricas, Opciones, then Procedimiento, Riesgos, Mensajes, Fuentes. |

## comparativa.json

- `slug`, `titulo`, `fecha` (when the data was checked), `lede`, `pregunta` (the decision in one sentence), optional `moneda`.
- `requisitos`: `[{id: "R1", nombre, descripcion}]`: things an option must have. Choose them per decision (runs on our hardware, licence allows our use, works offline, data residency, SLA…). Keep them few and truly eliminatory; preferences are criteria.
- `criterios`: `[{id: "C1", nombre, peso, descripcion}]`. `peso` 0–5; `descripcion` says how a 1 and a 5 look.
- `escenarios`: `[{id, nombre, descripcion, unidad, mayor_es_mejor}]`: workloads to measure (tokens/s at 4 users, monthly cost at 1 TB, p95 latency…).
- `opciones`: `[{id, nombre, version, licencia, url, resumen, filtros {R1: pasa|no|por confirmar}, excepcion?, puntajes {C1: {valor 1–5, razon, fuente?, fuente_nombre?}}, metricas {esc: {valor, tipo: medido|publicado|estimado, nota, fuente, fuente_nombre}}, pros [], contras []}]`.
- `mapa`: `{x: "C1", y: "C3"}`, optional. Two criteria as axes of a 5×5 map; pick the two where the leading options differ most, so complementary options land in opposite corners. Options may carry `corto`, a short name for the map and the sensitivity grid.
- `recomendacion`: `{opcion, condicion, revisar_si}`: the recommendation may differ from the top of the matrix, but then `revisar` asks for the reason.
- `procedimiento` (the trial or proof of concept), `riesgos`, `mensajes`, `fuentes`: as in the core.

## What `calcular` and `revisar` do

- Score = Σ peso × valor ÷ Σ peso, on a 0–5 scale; options failing a requirement get no place.
- Sensitivity: each weight is removed, halved and raised 50 %; any change of winner is listed. A margin under 0.25 between first and second is reported as a technical tie.
- Errors: a score outside 1–5, all weights at 0, a recommendation that fails a requirement or is not an option.
- Warnings: missing scores or reasons, metrics without a source, scenarios with no locally measured value, a fragile winner, data older than 90 days.

## Visuals

Every comparison page carries figures, not only tables (user feedback 2026-12-05: "no vienen diagramas visuales que eso me ayuda mucho"):

| Figure | Where | Built from |
|---|---|---|
| Ranking bars | `#cmp-ranking` | scores, live with the weights |
| How it would be set up | optional `#arquitectura` section, hand-written `atlas-graph` (≤9 nodes) | who calls which option and what it runs on; include it whenever the answer is "use two" or the options plug into existing pieces |
| Criteria map | `#cmp-mapa` | `mapa` |
| Heatmap matrix | `#cmp-matriz` | scores, one-hue sequential (darker = better) |
| Sensitivity grid | `#cmp-sensibilidad` | winner per criterion at weight 0, ×0.5, ×1.5; dark cell = winner changes |
| Metric bars | `#cmp-metricas` | `escenarios`; striped = estimated |

## Rules

- Every score has a reason a reader can check; every metric says whether it was measured here, published (with version, hardware and conditions) or estimated. Never present a published benchmark on other hardware as ours.
- Weights are the user's priorities: propose them, say so, and let the sliders and the Matriz sheet change them.
- A comparison ends in a trial: `procedimiento` lists what to measure locally before committing, with the acceptance criterion.
- Providers that will be paid (cloud, SaaS, contractors) also pass [proveedores.md](proveedores.md); record it in `requisitos` or link the review.
