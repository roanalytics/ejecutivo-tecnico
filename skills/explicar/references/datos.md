# Data report page

`assets/plantilla-datos.html` is the worked example: a synthetic report on what performs in a technical-outreach channel, with every data component in use. All names, titles and numbers are invented. Copy it as `index.html`, then replace `DATA` and the copy. It uses the same Neutro moderno tokens as [pagina.md](pagina.md).

## Before building

- **Compute first.** Every number comes from a script that writes JSON; charts render from `DATA`.
  - Copy prose numbers from that same JSON and grep the page against it before sending.
  - Use an absolute word ("único", "ninguno", "todos") only when the code returns exactly that.
- **Compare like with like.** When sources differ a lot (channels, teams, regions), compare each group against its own total.
  - A pooled number that one source dominates is not a finding.
  - Say so when two factors cannot be separated, for example duration and creator.
- **Show n on every mark.** Below 5, grey the mark and label it "poca muestra".
- **Separate readings from measurements.** Mark your interpretation as one ("mi lectura").
- **Decisions already taken** go in a read-only "Lo que ya decidiste" strip. Never ask them again.

## Components

| Component | Function | Rule |
|---|---|---|
| Pixel block columns | `pxColumns` | Magnitude around a baseline. Each block is 0.1x: gray up to 1x, blue above it, red outline for the gap below 1x, light gray for small n. |
| KPI tiles | `kpis` | Four headline numbers, each with a pixel icon, one line of meaning and its n. The text is built from `DATA`. |
| Heatmap with drill-down | `heatmap`, `showCell` | Diverging blue to red with a gray midpoint (bins at 0.5, 0.75, 0.9, 1.1, 1.5 and 2.5). A cell opens the drawer with thumbnails. |
| Timeline strip | `strip` | One dot per item on a log scale. Emphasis is blue and the rest gray. The tooltip shows the thumbnail. |
| Thumbnail wall | `walls`, `card` | The 6 best and 6 worst behind tabs. The badge color follows the value with the heatmap thresholds, never the row. Cards show the thumbnail and the value, with no link. |
| Dot pairs | `dumbbell` | With against without, on one shared axis, with square markers. When there is no contrast, the note goes under the row name. |
| Scatter | `engagement` | Two measures per category, with quadrant captions. Size is n. |
| Block bars | `demand` | Shares as rows of blocks (0.25 points each). Show one row per kind, plus the same source's total in gray. |
| Candidate cards | `candidates` | Thumbnail, language chip, stats, why and estimated cost. |

## Thumbnails

- **The example draws inline placeholders:** `thumb(id)` returns a neutral SVG data URI, so the page makes no network requests.
  - To show real images, point `thumb(id)` at local files. Never hotlink: screenshots and offline viewing need local files.
  - Cards carry no link; add an `href` only if the source is yours to share.
- **Missing images** remove themselves through `onerror`, and the gray frame stays.
- **Make no claims about thumbnail design.** Show the thumbnails and let the reader judge.

## Look

- **Pixel accents carry data or name a section:**
  - section icons from `scripts/pixel.py`, rendered with `crispEdges`;
  - block charts;
  - square markers.
  - No decorative pixel art.
- **Accent orange** stays for what you can click: tabs, cards on hover and comment links.
- **Check before sending:** chart text is at least 13px. At 1440px wide, take one screenshot per chart section and look for label collisions.
