---
name: explicar
description: "Trigger: explícamelo, explícame, no entendí, en qué vamos, cómo vamos, qué falta, reporte de avance, diagrama, página visual. Technical-executive explanations, progress reports and visual pages."
license: MIT
metadata:
  author: "ejecutivo-tecnico"
  version: "1.0"
---

## Activation Contract

Use when explaining a project, system or concept to the user, when they ask how the work is going, or when a diagram or visual page would explain better than text. Skip for one-line answers.

## Hard Rules

- Technical-executive level: real names of technologies, components and protocols, each defined in one line with why it matters. No analogies unless asked. No hashes, internal ids or task codes in chat.
- Recommendation first. A decision you need from the user is marked required at the top and where it applies, never only at the end.
- Never invent time or token numbers: measure them with `scripts/tiempo.py`.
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
| A choice only the user can make | Recommendation, comparison table, then options (AskUserQuestion, or options in the page). |

## Execution Steps (visual page)

1. Ask: "¿Te armo un documento visual o te respondo rápido en el chat?" Stop and wait.
2. Pages are temporary only (the user's choice, 2026-11-24): never save them to the vault, a repository or any durable folder. In a new `mktemp -d` directory, copy `assets/plantilla.html` as `index.html` and `assets/fonts/` as `assets/fonts/`. The page already inlines its icons; take new ones from `assets/iconos.svg` or `scripts/pixel.py`.
3. Replace the content. Choose the diagram type with `references/diagramas.md`; at most 9 nodes, every node clickable into the drawer.
4. Run `python3 -I scripts/serve.py <dir> 8765 7200` in the background and open `http://127.0.0.1:8765/`.
5. Take one desktop screenshot, fix what it shows, and send the link. Do not start a review loop.
6. When the server exits, read the JSON it printed and act on the decisions.

## Output Contract

Required decisions first, then the answer, report or page link. Replies in es-MX with "tú", as a direct colleague.

## References

- [references/reporte.md](references/reporte.md): progress report format and time accounting.
- [references/pagina.md](references/pagina.md): page system, components and the Send contract.
- [references/diagramas.md](references/diagramas.md): diagram rules and type guide.
- [assets/diagramas/](assets/diagramas/): reference compositions adapted from diagram-design (MIT, [references/LICENSE-diagram-design.txt](references/LICENSE-diagram-design.txt)).
