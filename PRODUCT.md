# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

One technical executive who directs software and AI-agent projects. They read explanations an agent generates about their own systems, plans and work in progress, usually right after asking "explícamelo" or "en qué vamos". They want to understand what sits behind the work (technologies, architecture, protocols) from an executive angle, so they can direct it and decide. Some pages become durable documentation in a repository, read later by newcomers to that system.

## Product Purpose

ejecutivo-tecnico is an output style plus the `explicar` skill. The skill turns an explanation into a self-contained visual page: plans, complex concepts, flows, steps and processes. Success is that the reader understands on first read, can go deeper on exactly the point they care about, sees what matters without hunting for it, and answers or comments on any piece in one gesture.

## Positioning

The pages explain one real case with measured numbers, not a generic diagram gallery. Every piece the reader can open zooms one level down, and every comment or decision flows back to the agent as structured JSON through a local Send contract, so the page is a two-way working surface, not a static report.

## Operating Context

- The agent copies a template into a temporary directory, replaces the content and serves it on 127.0.0.1 with `scripts/serve.py`; the page posts answers and comments back and the agent acts on them.
- Pages are temporary by default. Durable documentation is written only when the user asks for it, into that repository.
- Read on a desktop browser first; a 390px phone view must still work.

## Capabilities and Constraints

- Self-contained HTML that opens as a local file and needs no network: fonts, icons and scripts ship beside it.
- Spanish (es-MX) content; code, comments and skill references in English.
- Numbers are measured with scripts, never invented; synthetic demonstration content is labelled as such.
- Diagram text is at least 13px; at most 9 nodes per figure; every node with internals opens a drawer one level down.
- Existing building blocks: `assets/figuras.css` and `assets/figuras.js` (a verbatim copy of the Delfos atlas kit, re-copied when the atlas changes), the Send contract in `references/pagina.md`, and the explanation standard in `references/estandar.md`.

## Brand Commitments

- The visual system is **Neutro moderno**, chosen 2026-11-24 and confirmed 2026-12-04 as the only look: Geist only, white paper, zinc ink, one accent (`#c2410c`) that marks only what opens more information or acts (links, primary actions, the "more info" glyph); since 2026-12-04 nearly any content can be clicked to comment, so the accent no longer means "clickable", pixel icons, no shadows except the drawer's.
- Variety comes from inside that system: more diagram types with clear rules for when to use each, richer side panels, app-like navigation, depth on demand, highlighted key points, and intuitive per-piece comments. Not from new palettes or typefaces.
- Rejected before: warm paper with serif or grotesk faces (read as vintage), crowded layouts with a permanent side column, monospace text, decorative numerals, metadata in drawers.

## Evidence on Hand

- `skills/explicar/assets/plantilla-recorrido.html`: a real AI-agent mission followed end to end with measured times and costs.
- `skills/explicar/assets/plantilla.html` and `plantilla-datos.html`: worked examples of the system page and the data report.
- No testimonials, customers or usage metrics exist; none may be invented.

## Product Principles

1. Understanding over coverage: one real case, the right figure per question, detail one level down.
2. Depth on demand: the surface stays short; the reader chooses where to go deeper.
3. The important thing is findable without reading everything.
4. Every piece can be answered: a comment or decision is one gesture away and reaches the agent intact.
5. Fast to move through: keyboard, index and step controls get the reader anywhere in a second.

## Accessibility & Inclusion

WCAG 2.2 AA: text contrast at least 4.5:1, full keyboard operation with visible focus, the drawer as a native dialog with focus return, reduced-motion respected, no information carried by color alone.
