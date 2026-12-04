# Visual page: Neutro moderno

The chosen system (2026-11-24) is modern, airy and neutral. Two earlier looks were rejected:
- warm paper with a serif or grotesk face, which read as vintage;
- crowded layouts with a permanent side column.

`assets/plantilla.html` is the worked example: Delfos explained with every component in use. Copy it and replace the content.

To explain a system or a flow in depth, use `assets/plantilla-recorrido.html` instead. It follows one real mission end to end with the declarative figure kit (`assets/figuras.css`, `assets/figuras.js`), which uses the same tokens and type. Its drawer is a native `<dialog>` fed by `<template>` elements, and it has no Send contract. When the page also needs answers, add a «Te toca responder» section from `plantilla.html`, or ask in the chat. The page spine and figure choice are in [estandar.md](estandar.md).

## Tokens

| Role | Value | Use |
|---|---|---|
| paper | `#ffffff` | page and node background |
| paper-2 | `#f4f4f5` | hover rows, self-assessment box, limits |
| ink / ink-2 | `#18181b` / `#3f3f46` | text, data bars |
| muted | `#52525b` | secondary text (7.7:1 on white) |
| line | `#a1a1aa` | diagram connectors |
| rule / rule-strong | `rgba(24,24,27,.10)` / `.22` | hairlines, control borders |
| accent | `#c2410c` (hover `#9a3412`) | **only** what you can click or act on (5.2:1 on white) |
| accent-tint | `rgba(194,65,12,.07)` | hover and selected background |

- Type is Geist only, bundled in `assets/fonts/geist.woff2`. Body text is 16/1.6. Headings are weight 650 with tracking -0.03em. Secondary text is at least 14px.
- Radii are 8px for controls, 10px for nodes and 12px for frames. There are no shadows except the drawer's.
- Icons are pixel symbols on a 16-cell grid (`assets/iconos.svg`). Draw them in `currentColor` with `shape-rendering: crispEdges`, at 32px in nodes and 16 to 20px as glyphs. Make new ones with `scripts/pixel.py`.

## Layout rules

- **Summary first.** A page head with the title and one lede sentence, then sections. One idea per section.
- **Sections are delimited.** Put a full rule between sections and 64px of padding. Each section ends with its comment link after a dashed rule, and the link says "(opcional)".
- **Left index: a map with summaries** (the user's pick, 2026-11-24). A sticky column of 236px with square markers on a rail.
  - Each section shows its title and one muted line of what is inside ("6 piezas y un pedido paso a paso").
  - The current section is filled in ink and expands its sub-parts (anchors inside the section); the visible sub-part is bold.
  - "Te toca responder" has a ringed black marker, a count, and one always-visible sub-item per required answer with its status.
  - A footer counts the comments written.
  - It is hidden below 1180px, where the black strip still carries the required answers.
- **Required answers vs optional comments are separate zones.**
  - "Te toca responder" is a gray panel with a black "Respuesta necesaria" tag. Each decision is a white card: recommendation first, then options as cards, the recommended one tagged in black above its title.
  - "Comentarios opcionales" carries an "Opcional" tag: the level chips (justo, más técnico, más simple), "¿Qué cambiarías?" and Send.
  - Send warns and offers "Enviar así" while a required answer is open. A black strip pinned under the top bar lists the open answers.
- **Walkthrough.** Its controls (title, "Paso n de m", square ticks, Anterior and Siguiente) sit in a bar **above** the diagram, with the step text under the bar. The active node gets a black "Paso n" chip. The step is saved in localStorage.
- **The drawer is a zoom, one level down.** Clicking a piece shows what is *inside* it, in the C4 sense: container to component.
  - Show one line on its role, then "Por dentro": 3 to 5 inner parts, each with a name, one line and its code path in small muted text. For a phase or process, show "Qué pasó adentro": its inner steps on a small rail.
  - Add one "Límite" line only when the limit matters.
  - Never put metadata there (tool counts, inputs and outputs already drawn as arrows, "medido con…"); the user called that noise (2026-11-24).
  - Pieces with nothing inside get no drawer and no glyph.
  - What opens shows a `px-plus` glyph in accent, tints on hover and sets `aria-expanded`. Nothing else uses the accent.
  - The drawer closes with Esc or its close button. Its comment box is a collapsed "Comentar esta pieza (opcional)" link.
- **Terms** sit behind a "Términos" button in the top bar.
- **Level:** a notch more technical than plain executive. Name the mechanism (process, protocol, module, path) and keep why it matters.
- **Never:** an eyebrow or kicker above a heading, side-stripe borders, nested cards inside cards (a decision card inside the answer panel is the one allowed zone), gradient text, emoji or unicode icons.

## Send contract

`scripts/serve.py <dir> [port] [timeout]` serves the directory on 127.0.0.1. It accepts only `POST /enviar` with JSON from the same origin, writes `respuesta.json`, prints it and exits. It exits with 0 when an answer arrives and 2 on timeout.

Payload shape:

```json
{"pagina":"<slug>","version":1,"enviado":"ISO",
 "respuestas":{"<id>":"<value>|null"},"respuestas_pendientes":[],
 "comentarios":{"nivel":"justo|mas-tecnico|mas-simple","cambiarias":"…",
   "por_seccion":{"<section>":"…"},"por_pieza":{"<node>":"…"}}}
```

If the POST fails, the page copies the JSON to the clipboard and asks the user to paste it in the chat.
