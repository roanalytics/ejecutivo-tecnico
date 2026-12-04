# Explanation standard: depth, not decoration

Written on 2026-12-03, after the user read a 22-page visual atlas and said they did not understand it. They also said everything this skill generated felt superficial and repetitive. The cure was one page that follows a real case end to end. Its worked example is `assets/plantilla-recorrido.html`.

## Why output felt superficial and repetitive

| Pattern | What it looked like | Instead |
|---|---|---|
| Categories instead of a story | A master diagram of 8 abstract boxes («Evidencia y operación») | Follow one real case from start to finish |
| Status where meaning should be | Every node subtitle read «Construido · Delfos» | The subtitle says what the piece does, or gives a measured fact |
| One figure type for everything | States, entities and flows all drawn as the same card grid | One type per question (table below) |
| Titles that argue with a reviewer | «La tarea no tiene estado "integrated"» | The title states the idea; the exact rule goes in the body or the drawer |
| Audit trail on every figure | Status legends, provider lines, code paths, "Ilustra:" lists | Metadata goes in the drawer; one «Para bajar al detalle» line stays |
| The system explained in its own words | Code type names and English states as labels | Plain Spanish first; the code name goes in the drawer |
| Volume as rigor | 7–12k words per page | 2–3 sentences per section; detail in drawers |

Exhaustive and accurate is not the same as understandable. Accuracy is required, but it is not the product.

## The spine of an explanatory page

Answer one question. Build it around one real case with measured numbers, and use this order unless the topic forces another:

1. **What it is, built up.** One figure that gains one piece per step (build-up), anchored in something the reader already knows (a «En el artículo» or «Se parece a» box).
2. **Where it runs.** Nested containers: what runs inside what, and where the data lives.
3. **The whole path.** Vertical swimlanes with one column per responsible party and time going down. Each box carries what happens and its measured time.
4. **One section per step.** For each step, use the figure type its question needs (table below), the real artifact (a request, a plan table, a verdict) and a caption that states the conclusion with a number.
5. **The clock.** A timeline in relative minutes. It shows parallel work, failures, waits and repairs that prose hides.
6. **What each step produces.** An artifact chain: who works on the top row, what they leave on the bottom row.
7. **Where the reader decides.** A table: moment, what you decide, what happens if you do not answer.
8. **Where the time or money goes.** Bars of measured work by stage, with wall time and work time labelled separately.
9. **Glossary and go deeper.** About 10 plain definitions, then the detailed pages listed by question.

Short answers do not need the whole spine. Use the steps the question needs, but always keep the real case and the right figure type.

## Question → figure type

| The reader asks | Figure | Kit component |
|---|---|---|
| What is it made of, and how is it built up? | Build-up: one figure that grows step by step | `.pilot-walk[data-build]` over an `.atlas-graph` |
| What runs inside what? | Nested containers | `.nest`, `.nest-title`, `.nest-grid` |
| What sits on top of what? | Layers | `.atlas-graph.atlas-layers` |
| Who does what, in what order? | Vertical swimlanes | `.atlas-graph.vlanes` + `.vl-head`, `down` edges |
| Who sends what to whom? | Sequence | `.pilot-sequence` + `data-messages` |
| Which states does it pass through? | States | `.atlas-graph.atlas-states`, `.terminal` |
| How is the choice made? | Decision flow | `.atlas-graph.atlas-flow`, `.decision` |
| What does each step leave behind? | Artifact chain (two rows) | `.atlas-graph.compact`, `down` + `right` edges |
| When did each thing happen? | Timeline in relative minutes | `.gantt`, `.gantt-bar` with `--from`/`--to` |
| Where did time or money go? | Bars with unit and total | `.size-chart` |
| What repeats? | Cycle | `.atlas-graph.atlas-cycle` |
| How does it differ from X? | Comparison table or side-by-side layers | `table`, `.pilot-article` |
| Who fans out to whom? | Architecture with a bus | `data-buses` |
| Where does it sit among the alternatives? | Spectrum, or comparison matrix when several criteria matter | `.ex-spectrum`, `.ex-compare` |
| What is it not? | Is / is not | `.ex-isnot` |
| What happens at each step of this process? | Scroll-linked steps over one figure | `.ex-scrolly` |
| What gets done when, and what is done already? | Roadmap | `.ex-roadmap` |
| What could go wrong, and how bad? | Risk matrix | `.ex-risk` |
| When does this count as done? | Success criteria | `.ex-criteria` |
| Did the reader get it? | Self-check | `.ex-check` |

The kit is `assets/figuras.css` and `assets/figuras.js`. They are declarative: nodes are buttons in a CSS grid, connectors are JSON attributes, and the walk and drawers are wired for you. Every composition above is used in `assets/plantilla-recorrido.html`.

## Depth levels (app pages)

Write every section at three depths: Resumen answers the question in one or two sentences plus its figure, Cómo funciona adds the mechanism, Técnico adds commands, paths, rules and limits. The reader chooses the depth for the whole page or for one section; key points jump to their passage at the depth it needs. A page that only makes sense at Técnico has its answer in the wrong place.

## Rules that keep it from repeating

- **Vary the figure.** Two consecutive sections never use the same type unless the question is the same. A page of six or more sections uses at least four types. A grid of identical cards is not a diagram.
- **Every box earns its text.** Title: the name in plain words. Subtitle: what it does, or a measured fact. Never a build status, a provider or a code type as the subtitle, unless the provider is the point of a comparison.
- **Every figure ends with a «so what».** The caption states the conclusion with a number: «Escribir tomó 5 de 90 minutos; el resto fue planear y comprobar».
- **One real case, honestly framed.** Say who sent it, what was unusual about it (a test run, a busy machine) and which numbers are wall time and which are work time. Never invent a number, date or duration; measure with a script.
- **Credit the real provider.** Separate what the system does itself from what its tools, its workers or the user's own setup provide.
- **The drawer is one level down.** Put the role, then 3–5 inner parts, then a limit. Code paths, status and provider go here.
- **Durable when asked for documentation.** When the user asks to document or analyse a system they own, the deliverable is durable docs in that repository. Write them with neutral wording: no quotes, no ids, no personal paths. Temporary pages are for answers and decisions.

## Comprehension check before sending

Answer each question with evidence from the page, not from memory of writing it.

1. From the first screen alone, could a newcomer retell what this is and how it works in three sentences?
2. Does each figure answer a question a newcomer would ask, and is it the type the table above gives for that question?
3. Does any section repeat the previous one's figure type or text?
4. Is every number measured, labelled with its unit and source, and marked as wall time or work time?
5. Is every capability credited to its real provider?
6. Does every caption state a conclusion instead of describing the figure?
7. Is visible text short enough? Count visible words against words in drawers. As a guide, keep under about 2,500 visible words for a full page.

If any answer is no, fix it before you send the link. This check is not a review loop: run it once.
