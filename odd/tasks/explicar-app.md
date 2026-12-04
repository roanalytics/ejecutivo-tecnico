# explicar: varied, app-like explanation pages inside Neutro moderno

Objective: give the `explicar` skill several purpose-built templates (plan, complex concept, flow) and add-on components that make pages app-like, pedagogical and fast, designed with the impeccable skill, without leaving the Neutro moderno look.
Branch: `feat/explicar-app` (worktree `../ejecutivo-tecnico-app`). Delivery: single branch, merged locally; push only with its own yes. Test runner: none (static HTML); checks are rendered screenshots, `impeccable detect`, the estandar.md comprehension check and one finish review.

## Specs

- **S1. Templates by purpose, not one for everything.** «quiero hacerla mas completa, con mas estilos, que no sea siempre la misma plantilla para todo» … «distintas plantillas y complementos que sirvan principalmente para explicar de forma super visual y pedagogica planes, conceptos complejos, flujos, etc..»
- **S2. Stay inside Neutro moderno.** «dentro del neutro, quiero mas bien darle mas variedad dentro de este estilo»
- **S3. More diagrams, and when to use each.** «mas diagramas cuando usar cada uno»
- **S4. Side panels.** «la estructura e info que se muestra en los sides»
- **S5. App-like UX/UI, accessibility and scrolling.** «UX/UI, accesibilidad, desplazamiento, que sea casi una webapp super estilizada»
- **S6. Pedagogical depth.** «con enfoque pedagogico que cualquier explicacion sea super entendible, que puedas profundizar mas en ciertos puntos, detectar puntos importantes, entender flujos, pasos, procesos»
- **S7. Fast navigation.** «que la navegacion sea rapida»
- **S8. Intuitive operator comments.** «que los comentarios que hace el operador a cada cosa sean muy intuitivos»
- **S9. Designed with impeccable.** «utiliza impecable para generar distintas plantillas y complementos»
- **S10. Shell and click model (steer on the decision page).** «me gusta la guia por niveles, con el recuadro que le pueda dar click a cualquier cosa y poner ahi el comentario» … «me gusta tambien de las notas al margen de los libros tecnicos, que si le doy click a algo salga el detalle de eso (si es que lo tiene), e identificar a los que les puedo dar click para ver mas info. y que el clicl derecho abra mas info y el izquiero el de comentario y que esto venga como tool tip»
- **S10a. Click model, corrected.** «solo invierte las acciones del click derecho e izquierdo y listo»: a left click opens more info, a right click opens the comment.
- **S11. Comments name what was clicked.** «y que se referencie al chat lo que le di click»

## Tasks

| ID | Specs | Route | Status | Evidence |
|---|---|---|---|---|
| T1 | S9 | inline | done | PRODUCT.md written from the init round |
| T2 | S1, S5, S7, S9, S10 | inline | done | three rendered sketches; the user steered a fusion (L4) |
| T3 | S9 | inline | done | `.impeccable/surfaces/skills-explicar-assets-plantilla-concepto-html.md`, six blocks verified |
| T4 | S4–S8, S10, S11 | inline | prototype served, waiting for the user's comments | components file (`complementos.css/js`) plus `plantilla-concepto` as the clickable prototype; the user tries it and sends one comment before T6 |
| T5 | S3 | inline | pending | new diagram types and the when-to-use guide |
| T6 | S1, S3, S6 | delegated (two parallel writers, disjoint files) | pending | `plantilla-flujo`, `plantilla-plan` on the component contract in pagina.md |
| T7 | S1–S8 | inline | pending | SKILL.md v1.3, estandar.md, pagina.md, diagramas.md, README |
| T8 | all | inline + one reviewer | pending | desktop and 390px shots, detect, comprehension check, finish review, DESIGN.md |

## Log

- **L1 (2026-12-04, request):** «quiero mejorar la skill de explicar, quiero hacerla mas completa, con mas estilos, que no sea siempre la misma plantilla para todo, utiliza impecable para generar distintas plantillas y complementos que sirvan principalmente para explicar de forma super visual y pedagogica planes, conceptos complejos, flujos, etc..»
- **L2 (2026-12-04, answer to "how far may styles change"):** «dentro del neutro, quiero mas bien darle mas variedad dentro de este estilo, mas diagramas cuando usar cada uno, la estructura e info que se muestra en los sides, UX/UI, accesibilidad, desplazamiento, que sea casi una webapp super estilizada, con enfoque pedagogico que cualquier explicacion sea super entendible, que puedas profundizar mas en ciertos puntos, detectar puntos importantes, entender flujos, pasos, procesos, que la navegacion sea rapida, que los comentarios que hace el operador a cada cosa sean muy intuitivos,»
- **L3:** Work happens in a separate worktree because `~/.claude/skills/explicar` is a symlink to the main checkout: edits there go live in every session at once. Variety is structural (purpose-built spines, figure mix, panels), not paint. New components go in their own file so `figuras.css/js` stays a clean copy of the atlas kit.
- **L4 (2026-12-04, steer on the decision page, re-roll pressed):** «me gusta la guia por niveles, con el recuadro que le pueda dar click a cualquier cosa y poner ahi el comentario, y que se referencie al chat lo que le di click.y me gusta tambien de las notas al margen de los libros tecnicos, que si le doy click a algo salga el detalle de eso (si es que lo tiene), e identificar a los que les puedo dar click para ver mas info. y que el clicl derecho abra mas info y el izquiero el de comentario y que esto venga como tool tip»
- **L5:** The steer is a pin, not a request for new options: the shell is the question guide with depth levels, plus margin-style detail. Gaps the steer leaves open, filled for accessibility: the "more info" glyph also opens info on a plain click (keyboard and touch have no right click); comment-on-click applies to content, not to links or controls; no comment opens while text is selected; the native context menu stays on elements without info. The accent now means "opens more info or acts", because nearly everything can be clicked to comment.
- **L6 (prototype checks):** Playwright on a staged copy reported no console errors and 0 px horizontal overflow at 1440 and 390. A left click on a paragraph opens the comment tooltip, named after the element and its question. A right click on a node opens its detail. «Ver dónde» on a key point at Resumen raises that section to the level it needs before jumping. The palette finds pieces and terms. Send posts `version: 2` with `por_elemento` (id, kind, label, section, question, depth, marks, text, quote), plus the legacy `por_pieza` and the self-check answers.
- **L7 (2026-12-04, after trying the prototype):** «solo invierte las acciones del click derecho e izquierdo y listo». The first Send from the page arrived empty (level Técnico, no comments). A comment typed without pressing «Guardar» was lost on clicking away. Fixed: comments now save as you type, and an empty Send asks first. Clicks swapped: a left click opens info on pieces with the + glyph, and a right click or long-press comments on anything. Verified with Playwright: a left click on a node opens info, a right click on a paragraph opens the comment, and text typed then clicked away arrives in the Send.
