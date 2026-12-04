# Diagram rules

These rules adapt cathrynlavery/diagram-design (MIT, see LICENSE-diagram-design.txt) to the user's feedback from 2026-11-24, given on the gallery of 8 types:
- monospace text was illegible;
- the numerals were noise;
- legends were too small;
- icons were wanted for quick scanning, and detail on click.

## Rules

1. **Delete first.** Every node must earn its place. Use at most 9 nodes; split the diagram if it needs more.
2. **Text:** Geist only, with no monospace and no serif. Node names are 16px semibold and descriptions 14px; nothing in a diagram goes below 13px. Paths such as `src/core` go in plain text inside the drawer, not in the node.
3. **No decoration that carries no data:** no watermark numerals, no type tags such as EXT or ORIG, no dotted grids.
4. **Icons:** every node has a pixel icon in `currentColor` so it can be scanned without reading.
5. **Click to zoom:** a node that has internals is a `<button>`. It opens the drawer one level down (its inner parts or steps), carries a `px-plus` glyph in accent and tints on hover. Static elements never use the accent.
6. **Connectors:** orthogonal paths in the line color, 1.5px, with an arrowhead on the receiving end. Fan-out goes through one vertical bus. Labels are short verbs in 13px muted text on a paper background ("pide", "lanza").
7. **Zones:** column labels in 14px semibold muted text, never boxes around boxes. The exception is nested containers, where containment is the meaning: a process inside the one that launched it.
8. **Legend:** HTML under the diagram at 14px. It explains the glyph, the line and the step chip, and nothing else.
9. **Build** nodes in HTML with a CSS grid. Draw connectors in an absolutely positioned SVG, recomputed with a ResizeObserver; `plantilla.html` has a hand-wired `wire()` function; the figure kit (`figuras.js`) draws connectors from `data-edges`, `data-buses` and `data-messages` attributes instead. On narrow screens, stack the columns and hide the connectors.
10. **Vary the figure.** Choose the type by the question it answers ([estandar.md](estandar.md)). Two consecutive sections do not repeat a type unless the question repeats, and a grid of identical cards is not a diagram.
11. **Subtitles carry meaning.** A node's description says what it does or gives a measured fact, never a build status or a provider, unless that is the point of a comparison.

## Type guide

| Type | Use it when | Delfos example |
|---|---|---|
| Architecture | What pieces exist and who talks to whom | Operator, core, orchestrator, workers |
| Loop | A cycle that repeats and leaves a record | A mission from request to delivery |
| Swimlane | Who does what, step by step | Orchestrator, core and workers during a mission |
| Sequence | Ordered messages between pieces | Host and core protocol |
| State | Which states something goes through and what moves it | A task's life cycle |
| Flowchart | Questions with yes or no paths | How a request gets sized |
| Layers | What sits on top of what | Core, verticals, workshops |
| Timeline or bars | What happened and when, or where time went | Progress by phase |
| Build-up | How something is assembled, one piece per step on one figure | Model → harness → workers → orchestrator → core → checks → operator |
| Nested containers | What runs inside what, and where data lives | Machine → core → host → workers and tests |
| Minute timeline (Gantt) | When each thing ran, measured: overlap, failures, waits | A mission, minute by minute |
| Artifact chain | Who produces what and what the next step consumes | Plan → commits → receipts → mission card |

The last four types, and declarative versions of the first eight, live in the figure kit (`assets/figuras.css`, `assets/figuras.js`) and are all used in `assets/plantilla-recorrido.html`. `assets/diagramas/*.html` are the older reference compositions for the first 8 types, re-skinned to Neutro. They still carry diagram-design's original labels, mono sublabels and numerals. Reuse only their layout, and apply the rules above when you rebuild them.
