---
version: 1
slug: "skills-explicar-assets-plantilla-concepto-html"
primary_target: "skills/explicar/assets/plantilla-concepto.html"
related_targets: ["skills/explicar/assets/plantilla-flujo.html","skills/explicar/assets/plantilla-plan.html","skills/explicar/assets/complementos.css","skills/explicar/assets/complementos.js"]
---

# explicar pages: question guide with depth levels

Scope: the explicar page family (concept, flow and plan templates) and the shared components file. Visitor mode: read. Code-led.

Audience and job: one technical executive who must understand a plan, a complex concept or a flow on first read, go deeper only where they care, find the important points without reading everything, and comment on any piece in one gesture so the agent knows exactly what they meant.

## Direction contract

THESIS: Every section answers a question the reader would ask, and the reader sets how deep the answer goes. It refuses the long report with a permanent drawer and one card grid for everything.

OWN-WORLD: Neutro moderno, unchanged: Geist only, white paper, zinc ink, hairline rules, pixel icons, radii 8/10/12, one accent (#c2410c) that now means "opens more info or acts". Signature pieces: a segmented depth control (Resumen · Cómo funciona · Técnico) in the top bar, a numbered «Lo importante» strip, key passages set with an ink-tinted marker, and anchored tooltip cards for comments and detail.

STORY: The reader learns the idea at summary depth in a minute, raises the depth on the question they care about, follows a key point to where it is explained, and leaves comments that name what they clicked. The agent receives each comment with its element, section and depth.

FIRST VIEWPORT: top bar with title, depth control, Términos, comment count and Enviar in accent; a left question index with progress; title and one-sentence lede; the «Lo importante» strip of 3–5 numbered takeaways with «Ver dónde»; the first question opening below with its figure.

FORM: question guide with depth levels, fused with margin-book detail as tooltips. seed: none (pinned) — «me gusta la guia por niveles, con el recuadro que le pueda dar click a cualquier cosa y poner ahi el comentario» … «que si le doy click a algo salga el detalle de eso (si es que lo tiene)» … «que el clicl derecho abra mas info y el izquiero el de comentario y que esto venga como tool tip». Shown seed reference: seed:ee609a0d3ccbf393.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance

## Accepted exceptions

- Nested containers are a diagram type, not cards in cards: containment is the meaning (`references/diagramas.md`, rule 7). Inner frames are dashed and transparent; the outer frame is solid ink.
- Geist is pinned (PRODUCT.md, Brand Commitments). The striped Gantt bars mark failed test runs: they carry data.

## Unresolved

- Whether comments should reach the chat one by one, live, or as today in one Send. The prototype round settles it.
