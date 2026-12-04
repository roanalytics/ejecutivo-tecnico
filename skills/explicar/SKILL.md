---
name: explicar
description: "Trigger: explícamelo, explícame, no entendí, en qué vamos, cómo vamos, qué falta, reporte de avance, diagrama, página visual. Technical-executive explanations, progress reports and visual pages."
license: MIT
metadata:
  author: "ejecutivo-tecnico"
  version: "1.2"
---

## Activation Contract

Use when explaining a project, system or concept to the user, when they ask how the work is going, or when a diagram or visual page would explain better than text. Skip for one-line answers.

## Hard Rules

- Technical-executive level: real names of technologies, components and protocols, each defined in one line with why it matters. No analogies unless asked. No hashes, internal ids or task codes in chat.
- Recommendation first. A decision you need from the user is marked required at the top and where it applies, never only at the end.
- Never invent time or token numbers: measure them with `scripts/tiempo.py`.
- Depth, not decoration ([references/estandar.md](references/estandar.md)): one real case with measured numbers, one figure type per question, and its comprehension check before sending.
- Cheap options before polish: show options or sketches before building. At most one independent review, at the end, on the option they chose.
- Visual pages use the Neutro moderno system only ([references/pagina.md](references/pagina.md)) and the diagram rules in [references/diagramas.md](references/diagramas.md): Geist only, no monospace, diagram text at least 13px, no decorative numerals, accent means clickable.

## Decision Gates

| The user says or needs | Do |
|---|---|
| "explícamelo", a concept or system | Chat: answer, then one-line definitions, then a table if comparing. Offer a page when flows or architecture matter. |
| "no entendí", "más simple" | Go one step down and offer to go back up. |
| "más técnico" | Go one step up. |
| "en qué vamos", "cómo vamos", long work | Progress report: [references/reporte.md](references/reporte.md). |
| Flows, architecture, many moving parts | Ask one question: visual document or quick chat answer. |
| How a system is built or a flow runs, in depth | Story page `assets/plantilla-recorrido.html`, spine in `references/estandar.md`. |
| Document or analyse a system the user owns | Durable docs in that repository, not a temporary page. |
| Metrics, rankings or comparisons to show | Data report page: [references/datos.md](references/datos.md). |
| A choice only the user can make | Recommendation, comparison table, then options (AskUserQuestion, or options in the page). |

## Execution Steps (visual page)

1. Ask: "¿Te armo un documento visual o te respondo rápido en el chat?" Stop and wait.
2. Answers and decisions are temporary pages (2026-11-24): never in the vault or a repository; requested documentation goes to its repository. In a new `mktemp -d` directory, copy as `index.html` `assets/plantilla-recorrido.html` (in-depth system or flow), `assets/plantilla.html` (decisions and feedback) or `assets/plantilla-datos.html` (data), plus `assets/fonts/` and, for the story page, `assets/figuras.css` and `assets/figuras.js`. The page already inlines its icons; take new ones from `assets/iconos.svg` or `scripts/pixel.py`.
3. Replace all the content. Measure the real case first, then follow the spine and the question-to-figure table in `references/estandar.md`; at most 9 nodes, every node clickable into the drawer. For a data report, compute every number with a script first, then run `python3 -I scripts/thumbs.py <dir>` if it shows YouTube videos.
4. Run `python3 -I scripts/serve.py <dir> 8765 7200` in the background and open `http://127.0.0.1:8765/`. If the port is taken (exit 1), another session may be serving its page there: pick a free port.
5. Take one desktop screenshot and one at 390px, run the comprehension check in `references/estandar.md` once, fix what they show, and send the link. Do not start a review loop.
6. When the server exits, read the JSON it printed and act on the decisions.

## Output Contract

Required decisions first, then the answer, report or page link. Replies in es-MX with "tú", as a direct colleague.

## References

- [references/reporte.md](references/reporte.md): progress report format and time accounting.
- [references/pagina.md](references/pagina.md): page system, components and the Send contract.
- [references/estandar.md](references/estandar.md): anti-patterns, the story spine, question to figure, comprehension check.
- [references/diagramas.md](references/diagramas.md): diagram rules and type guide.
- [assets/plantilla-recorrido.html](assets/plantilla-recorrido.html) with [assets/figuras.css](assets/figuras.css) and [assets/figuras.js](assets/figuras.js): the story page and its declarative figure kit.
- [references/datos.md](references/datos.md): data report components, chart rules and thumbnails.
- [assets/diagramas/](assets/diagramas/): reference compositions adapted from diagram-design (MIT, [references/LICENSE-diagram-design.txt](references/LICENSE-diagram-design.txt)).
