# Visual page: Neutro moderno

The system is modern, airy and neutral (chosen 2026-11-24, confirmed 2026-12-04 as the only look). Two earlier looks were rejected:
- warm paper with a serif or grotesk face, which read as vintage;
- crowded layouts with a permanent side column.

Variety comes from inside the system, not from new palettes: a template per kind of explanation, the figure type each question needs ([diagramas.md](diagramas.md)), depth on demand and per-piece comments.

## Templates

| Explanation | Template | Spine |
|---|---|---|
| A complex concept | `assets/plantilla-concepto.html` | What it is → how it differs → how it is used here → what it is not → self-check |
| A flow, process or sequence of steps | `assets/plantilla-flujo.html` | The whole path → step by step → who does what → what if it fails → how long it took |
| A plan | `assets/plantilla-plan.html` | Goal and success → phases → what depends on what → risks → what you decide |
| One real case followed end to end | `assets/plantilla-recorrido.html` | The story spine in [estandar.md](estandar.md) |
| Metrics, rankings, comparisons | `assets/plantilla-datos.html` | [datos.md](datos.md) |
| Which one to use: technologies, services, providers | `assets/plantilla-comparativa.html` (app page) | [comparativa.md](comparativa.md) |
| What to buy and from whom; how it fits, power and space when they apply | `assets/plantilla-compra.html` (app page) | [compra.md](compra.md) |

The first three are **app pages**: they load `assets/figuras.css` + `assets/complementos.css` and `assets/figuras.js` + `assets/complementos.js`. `plantilla.html` is the earlier system page (drawer and section comment links); keep it for reference, build new pages on the app templates.

## Tokens

| Role | Value | Use |
|---|---|---|
| paper | `#ffffff` | page and node background |
| paper-2 | `#f4f4f5` | hover rows, limits, the subject column of a comparison |
| ink / ink-2 | `#18181b` / `#3f3f46` | text, data bars, selected and focal states |
| muted | `#52525b` | secondary text (7.7:1 on white) |
| line | `#a1a1aa` | diagram connectors |
| rule / rule-strong | `rgba(24,24,27,.10)` / `.22` | hairlines, control and node borders |
| mark | `rgba(24,24,27,.11)` | the marker under a key passage |
| accent | `#c2410c` (hover `#9a3412`) | **only** what opens more information or acts: links, the + glyph, primary buttons |

- Since 2026-12-04 almost any content can be right-clicked to comment, so the accent no longer means "clickable": it means "opens more" or "acts". Never put it on static text, labels, highlights or the «Términos» button.
- Type is Geist only, bundled in `assets/fonts/geist.woff2`. Body 16/1.6; headings weight 650, tracking -0.03em; secondary text at least 14px; diagram text at least 13px. Code uses Geist too.
- Radii: 8px controls, 10px nodes, 12px frames and tooltips. Shadows only on floating layers (tooltips, side sheet, palette, toast).
- Icons are pixel symbols on a 16-cell grid (`assets/iconos.svg`, or a page's inline sprite), drawn in `currentColor` with `shape-rendering: crispEdges`. Make new ones with `scripts/pixel.py`.

## App page contract (complementos)

Copy one of the three app templates and keep its frame: the top bar, the index, the head, «Lo importante», the question sections and the end area. Replace the content.

| Piece | Markup | Behaviour |
|---|---|---|
| Page | `<body class="ex" data-pagina="<slug>">` | Scopes every component; the slug keys localStorage and the Send payload |
| Top bar | `.ex-bar` with `.ex-brand`, the depth control, `[data-ex-open=buscar|terminos|comentarios]`, `[data-ex-count]`, `[data-ex-send]` | Sticky; the comment count updates itself |
| Depth control | `.ex-seg[role=radiogroup]` with `button[data-nivel-set=1|2|3]` | Resumen, Cómo funciona, Técnico; keys 1 2 3; remembered |
| Index | `nav.ex-index` with an empty `<ol>` and `[data-ex-pos]` | Built from each `.ex-q` (its `h2` plus `data-resumen`, the short answer, not a restatement); scroll spy, visited marks, comment counts |
| Key points | `section.ex-key` with `--keys:<n>`, an `<ol>` of 3–5 takeaways, each with `<a class="ex-see" href="#k-…">Ver dónde</a>` | The link raises the depth if the target is deeper, scrolls and flashes it |
| Key passage | `<span class="ex-mark" id="k-…">…<sup>n</sup></span>` | Ink-tinted marker with its number; never the accent |
| Question | `<section class="ex-q" id="…" data-resumen="…">` with `h2` (the reader's question) and `p.ex-a` (the answer in one or two sentences) | One question per section |
| Depth | `data-nivel="2"` or `"3"` on any block, led by `<span class="ex-lv" data-l="2|3"><i></i>Cómo funciona|Técnico</span>` | Shown when the section's level reaches it; a «Más a fondo» button is added per section automatically |
| Figure | `figure.pilot.ex-fig` (figure kit) or a new type below, ending in `figcaption` with a bold conclusion | The caption states the «so what» with a number |
| Piece detail | `data-info="<template id>"` on a node or any element, plus `<template id data-title data-more="<section id>">` with `.ex-role`, `.ex-in`, a `<ul>` of `<li><b>name</b>line</li>`, optional `.ex-limit` | Left click (or the + glyph, or key i) opens it as a tooltip |
| Terms | `<template id="ex-terminos"><dl>…</dl></template>` | Opened from the top bar and the palette |
| Decision | `.ex-decide[data-required="<id>"]` with `.ex-option` labels around radio inputs (`name` = id) | Send warns while a required answer is open |
| Self-check | `.ex-check` with `fieldset[id]`, radio labels, `data-ok` on the right one, `.ex-why` with `.ex-verdict` | The explanation appears after answering; answers travel in the payload |
| End | `section.ex-end`: level chips (`name="ex-nivel-lectura"`), `#ex-cambiarias`, review and Send | |

### Click model (the user's choice, 2026-12-04)

- **Left click** on a piece with the accent **+** glyph opens its detail as a tooltip. Pieces with nothing inside get no glyph and no `data-info`.
- **Right click** on any content opens a comment tooltip: its title names what was clicked («Comentar «Plan»»), the line under it says the kind and the question, then quick marks (No entendí, Más simple, Más técnico, Importante, No es así, De acuerdo) and a text field. It saves as you type; «Listo» or Esc closes it.
- Touch: tap the + for detail; long-press anything to comment. Keyboard: Enter on a node opens its detail, `c` comments the focused element or the current question, `i` opens detail.
- Commentable content is found automatically (lede, key points, question titles, answers, paragraphs, list items, nodes, table rows, captions, plan bars, risks). Add `data-c="<id>"` and `data-c-label` to anything else, or `data-no-c` to exclude a block.
- A commented element shows a small ink badge; the top-bar counter opens the list, grouped by question, and each entry jumps back to its element.
- A hover hint teaches the model the first few times and then stops.

### Navigation

`/` or ⌘K opens a palette over questions, key points, pieces and terms. `J`/`K` move between questions, `?` lists the shortcuts, Esc closes. Returning to a page offers «Seguir ahí» at the last question read.

### Layout rules

- **Answer first.** Each section opens with the question and its one- or two-sentence answer at Resumen; deeper levels add mechanism and then code paths, commands and limits.
- **Vary the figure.** Two consecutive sections never use the same type unless the question repeats.
- **Never:** an eyebrow or kicker above a heading, side-stripe borders, nested cards, gradient text, emoji or unicode icons, metadata in the detail tooltip (tool counts, inputs and outputs already drawn, "medido con…").

## Send contract

`scripts/serve.py <dir> [port] [timeout]` serves the directory on 127.0.0.1. It accepts only `POST /enviar` with JSON from the same origin, writes `respuesta.json`, prints it and exits: 0 when an answer arrives, 2 on timeout.

App pages send `version: 2`; it only adds keys to version 1, so older readers keep working:

```json
{"pagina":"<slug>","version":2,"enviado":"ISO","nivel_lectura":"resumen|como-funciona|tecnico",
 "respuestas":{"<id>":"<value>|null"},"respuestas_pendientes":[],
 "autoevaluacion":{"<fieldset id>":{"elegida":"<value>","correcta":true}|null},
 "comentarios":{"nivel":"justo|mas-tecnico|mas-simple|null","cambiarias":"…",
   "por_seccion":{"<section>":"…"},"por_pieza":{"<node>":"…"},
   "por_elemento":[{"id":"…","tipo":"pieza de la figura","etiqueta":"Plan","seccion":"<section id>",
     "pregunta":"<question>","nivel":"como-funciona","marcas":["No entendí"],"texto":"…","cita":"…"}]}}
```

When you relay comments in the chat, name each one by its `etiqueta` and `pregunta` («En "Plan", de ¿Cómo lo usa Delfos?, marcaste No entendí: …»), so the user sees exactly what they clicked. If the POST fails, the page copies the JSON to the clipboard and asks the user to paste it in the chat.
