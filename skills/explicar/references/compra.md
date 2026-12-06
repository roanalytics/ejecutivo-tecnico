# Purchase page

For "what do I buy, from whom, how much, and — when it applies — how does it fit, how much power and space": a bill of materials the user can act on, as an app page plus an Excel workbook built from the same data. Added in 1.4; generalised in 1.5; on the shared decision core since 1.6 (see [comparativa.md](comparativa.md#the-decision-core)).

## Modules and profiles

Only `items` and `lotes` are required. Every other block is a module: when `compra.json` has its data, the page shows its section, the workbook gets its sheet and `revisar` runs its checks; when it does not, they disappear (`calculo.modulos` says which are on).

| Module | Data | Page section / sheet |
|---|---|---|
| Suppliers | `proveedores` | `#proveedores` / Proveedores. Always fill it: [proveedores.md](proveedores.md). |
| Compatibility | `compatibilidad` | `#compat` / Compatibilidad |
| Power | `energia.escenarios` (+ `potencia` per item) | `#consumo` / Consumo |
| Space | `espacio.equipo` or any item `dim` | `#espacio` / Espacio |
| Assembly views | `ensamble.piezas` | `#armado` (3D, side, floor) |
| Procedure, risks, messages | `procedimiento`, `riesgos`, `mensajes` | `#pasos`, `#riesgos`, `#mensajes` |

| Profile | Typical modules | Notes |
|---|---|---|
| Computer, server, network rack | all | `ensamble` uses part types placa, gpu, psu, cooler, ram, nvme, ventilador, hdd. |
| Workshop machine, 3D printer, tools | suppliers, compatibility (materials, voltage), power, space, procedure | No `ensamble`; space with clearances for ventilation and access. |
| Vehicle accessories, emergency kit | suppliers, compatibility (fitment, weight, plug), space (trunk), risks | `energia` only for 12 V loads: use `circuito_v` 12 and the fuse in `circuito_a`. |
| Home appliance, solar or battery | suppliers, power (`tarifa`, profiles), space, procedure | Battery as `ups_w`; shared items across projects go in one lot and are counted once. |
| Simple purchase | suppliers only | One lot, a few items; the page is the comparison and the messages. |

Before removing a section by hand from the template, prefer leaving the data out: `compra.js` removes it before the index is built. Currency: `moneda {codigo, simbolo, locale}`, default MXN / "$" / es-MX.

## Files

| File | Role |
|---|---|
| `compra.json` | The only source. Everything on the page and in the workbook is read or computed from it. |
| `assets/plantilla-compra.html` | App page frame with placeholders (`#compra-bom`, `#compra-vistas`, `#compra-compat`, `#compra-consumo`, `#compra-perfiles`, `#compra-medidas`, `#compra-pasos`, `#compra-riesgos`, `#compra-mensajes`, `#compra-fuentes`, `#compra-totales`). You write the questions, answers, key points and depth text; `compra.js` fills the figures. |
| `assets/compra.js`, `assets/compra.css` | Renderer; load order `figuras.js`, `nucleo.js`, `compra.js`, `complementos.js`. `data-v="<path>|<fmt>"` on any element prints a computed value (`mxn`, `w`, `kwh`, `m2`, `mm`, `kg`, `n`), e.g. `data-v="lotes.nucleo.total|mxn"`. |
| `scripts/compra.py` | `calcular`, `fotos`, `vistas`, `excel`, `revisar`, `construir`. `construir` runs all and injects the JSON into `index.html`. Exit 1 when `revisar` finds a hard incompatibility. |
| `scripts/xlsx.py` | Standard-library .xlsx writer: styles, formulas, hyperlinks, frozen panes, filters, drop-down validations, embedded PNG/JPEG. |

## Where it lives

A purchase document is durable: it goes in the user's repository next to the project (e.g. `proyectos/<p>/compras/<nodo>/`), not in a temporary directory. Copy the template as `index.html` plus `assets/fonts/`, `figuras.*`, `complementos.*`, `nucleo.js` and `compra.*`.

## compra.json

- `slug`, `titulo`, `fecha` (date prices were seen), `lede`, optional `moneda`.
- `lotes`: `[{id, nombre, nota}]`. A lot is what is bought together; buy what must be tested together inside the shortest return window.
- `items`: `{id, lote, nombre, modelo, cantidad, precio, envio, importacion, proveedor, url, visto, estado, devolucion_dias, pago, rol, por_que, cargo_pendiente?, bloqueo?, potencia: {reposo, carga, inferencia?, fuente}, consume?: false, dim: {l, a, h, peso_kg, fuente}, foto: {url, pagina, licencia?}, alternativas: [{nombre, precio, estado, proveedor, url, nota}]}`. `estado` ∈ por-confirmar, listo-para-pagar, pagado, recibido, probado, devuelto.
- `compatibilidad`: `{a, b, requisito, estado (ok|confirmar|riesgo|no), medida?: {valor, limite, unidad, tipo: max|min, margen_min}, detalle, fuente: {nombre, url}}`. With `medida` the result is computed: over the limit is `no`, inside the limit but under `margen_min` is `riesgo`.
- `energia`: `eficiencia`, `tarifa` ($/kWh, 0 if unknown), `cop_ac`, `circuito_v`, `circuito_a`, `psu_w`, `ups_w`, `escenarios: [{id, nombre, modo, lotes, ajustes?, extras?, nota}]`, `perfiles: [{id, nombre, horas: [{escenario, horas}]}]`. Wall watts = DC ÷ efficiency; monthly kWh adds the air-conditioning cost (kWh ÷ COP).
- `espacio`: `equipo {nombre,l,a,h}`, `holguras {frente, atras, izq, der, arriba}`, `otros [{nombre,a,l}]`.
- `ensamble`: `gabinete {nombre,l,a,h}` and `piezas [{corto, nombre, tipo, x, y, z, l, h, a, futuro?, etiqueta?}]` in mm: x depth from the front, y height from the floor, z from the open side panel. `tipo` picks the tone (placa, gpu, psu, cooler, ram, nvme, ventilador, hdd).
- `proveedores`: `[{nombre, alias?, sitio, para, veredicto, filtros {F1..F7: pasa|no|por confirmar}, alertas, evidencia, condiciones, excepcion?, fuente, fuente_nombre, revisado}]`, see [proveedores.md](proveedores.md). `revisar` fails on `evitar`/`fraude`, any alert, or a failed filter without `excepcion`.
- `vistas_texto`, `procedimiento [{fase, accion, criterio, plazo}]`, `riesgos [{riesgo, prob, impacto, mitigacion}]`, `mensajes [{proveedor, canal, url, texto}]`, `fuentes [{nombre, url, uso}]`.

## Rules

- Every price has the date it was seen and a link; every spec has a source. Manufacturer first, then a review, then a store; anything else is `(sin verificar)` in `fuente`. Computed numbers (per-module watts from a datasheet's currents) say so.
- Photos: download them (`fotos`), never hotlink. Seller photos are reference only; say so in the Fuentes sheet. Prefer a licensed photo (e.g. Wikimedia CC0) when the listing has none, and say it shows the family, not the unit.
- Views are schematic **to scale**: piece sizes come from datasheets, positions are approximate unless the manual gives them. Say which in the caption.
- Vet every supplier before it goes on the list with [proveedores.md](proveedores.md); never recommend a transfer-only store or a no-returns policy unless the user records an exception.
- Nothing is bought or sent. Messages are drafts the user sends; the page says so.
- Run `construir`, then check the page at desktop and 390px and reopen the workbook with an independent reader before sending.
