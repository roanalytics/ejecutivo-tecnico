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

| Type | Use it when | Meridian example |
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

### Types added for app pages (2026-12-04)

These live in `assets/complementos.css` (and `complementos.js` for scroll-linked steps); their markup is in the app templates.

| Type | Use it when | Do not use it when | Example |
|---|---|---|---|
| Comparison matrix (`.ex-compare`) | The reader asks how the subject differs from 2–3 alternatives on the same criteria | There is only one alternative: write one sentence | Change branch, worktree, clone |
| Spectrum (`.ex-spectrum`) | The options sit on one axis of more or less of something, and the subject's place on it is the point | The options differ on several axes at once: use the matrix | Separation from branch switch to a separate machine |
| Is / is not (`.ex-isnot`) | Common misreadings need correcting next to what the thing is | The page has no likely misreading | A worktree is not a backup or a sandbox |
| Scroll-linked steps (`.ex-scrolly`) | A process has 4–8 steps and each lights part of one figure | Steps are independent: use a list or lanes | Checking, review, repair, delivery |
| Roadmap (`.ex-roadmap`) | A plan's work spreads over phases and kinds of work, with done, current and later | There is one lane: use a timeline | This plan, phase by phase |
| Dependency graph (`.atlas-graph` with the critical path in ink) | The order is forced by what each task needs | Tasks are independent | Components before templates before docs |
| Risk matrix (`.ex-risk`) | 3–6 risks need ranking by likelihood and impact | One risk: state it in the text with its mitigation | Right click hard to discover |
| Success criteria (`.ex-criteria`) | The reader must know when the work counts as done, and what is already met | The goal is a single measurable number | S1–S11 of a feature |
| Decision cards (`.ex-decide`) | The reader must choose; recommendation first | Nothing is open | Batch or live comments |
| Self-check (`.ex-check`) | A concept page ends; 2–3 questions show what did not land | Plans and reports | Three worktree questions |

The last four figure-kit types, and declarative versions of the first eight, live in the figure kit (`assets/figuras.css`, `assets/figuras.js`) and are all used in `assets/plantilla-recorrido.html`. `assets/diagramas/*.html` are the older reference compositions for the first 8 types, re-skinned to Neutro. They still carry diagram-design's original labels, mono sublabels and numerals. Reuse only their layout, and apply the rules above when you rebuild them.
