# Ejecutivo-Técnico

A way for coding agents to explain work to a technical executive:
- real names, recommendation first;
- the decisions the agent needs are marked as required up front;
- progress reports measured from the session transcript, not estimated;
- visual pages for anything with flows or architecture.

Replies are in Mexican Spanish ("tú"). Code and documentation stay in English.

## What is inside

| Path | What it is |
|---|---|
| `output-styles/ejecutivo-tecnico.md` | Claude Code output style: tone, level, shape of replies, decisions, progress. |
| `skills/explicar/` | Agent skill: chat explanations, progress reports and visual pages. |
| `skills/explicar/scripts/tiempo.py` | Time and tokens per operator prompt from a Claude Code transcript. It excludes idle time and the wait for answers, and counts subagent tokens. |
| `skills/explicar/scripts/serve.py` | Local server for a page's **Enviar** button: same-origin `POST /enviar`, prints the JSON and exits. |
| `skills/explicar/assets/plantilla.html` | Worked example page in the Neutro moderno system: index map, walkthrough, architecture diagram with a zoom drawer, time by phase, required answers and optional comments. |
| `skills/explicar/assets/plantilla-datos.html` | Worked example of a data report: pixel block charts, KPI tiles, heatmap with drill-down, thumbnail tooltips and walls, dot pairs, scatter and candidate cards. |
| `skills/explicar/assets/plantilla-recorrido.html` | Worked example of a story page: one real case end to end with build-up, nested containers, vertical lanes, sequence, states, decision flow, minute timeline, artifact chain and bars. |
| `skills/explicar/assets/plantilla-concepto.html`, `plantilla-flujo.html`, `plantilla-plan.html` | App pages for a concept, a flow and a plan: questions with three depth levels, «Lo importante», detail on left click and comments on right click, quick navigation and Send. |
| `skills/explicar/assets/complementos.css`, `complementos.js` | The app layer those pages load: depth levels, tooltips, palette, comment list, scroll-linked steps, and the comparison, spectrum, is/is-not, roadmap, risk, criteria, decision and self-check figures. |
| `skills/explicar/assets/figuras.css`, `figuras.js` | Declarative figure kit for story pages: connectors from data attributes, walkthrough and build-up modes, drawers from templates. |
| `skills/explicar/assets/plantilla-compra.html`, `compra.css`, `compra.js` | Purchase page for any kind of purchase: bill of materials with photos, lots and states, supplier review, and optional modules (to-scale views, compatibilities, power and monthly cost, space, procedure, risks, messages) that appear only when `compra.json` has their data. |
| `skills/explicar/assets/plantilla-comparativa.html`, `comparativa.css`, `comparativa.js` | Comparison page (technologies, stacks, cloud or service providers): requirements that discard, weighted criteria with live weight sliders, sensitivity of the winner, metrics per scenario, options for and against. |
| `skills/explicar/scripts/comparativa.py` | Builds that page and an Excel workbook whose weighted matrix recalculates with formulas. |
| `skills/explicar/scripts/nucleo.py`, `assets/nucleo.js` | Shared decision core for purchase and comparison pages: JSON load/save, filters with user exceptions, common sheets and sections, page injection. |
| `skills/explicar/scripts/compra.py` | Builds that page from `compra.json`: totals, power and space, downloads photos, draws the to-scale views, writes the Excel workbook and flags incompatibilities and suppliers that fail the due diligence of `references/proveedores.md`. |
| `skills/explicar/scripts/xlsx.py` | Standard-library .xlsx writer: styles, live formulas, hyperlinks, frozen headers, filters, drop-downs and embedded images. |
| `skills/explicar/scripts/thumbs.py` | Downloads only the YouTube thumbnails a page uses, so pages never hotlink. |
| `skills/explicar/references/` | The explanation standard, page system, data reports, diagram rules and the progress-report format. |
| `codex/` | The same tone for Codex, applied to the persona block of `~/.codex/AGENTS.md`. |

## Install

```sh
./install.sh
```

The script installs three things:
- **Claude Code:** `~/.claude/skills/explicar` and `~/.claude/output-styles/ejecutivo-tecnico.md` become symlinks to this repo.
- **Codex:** it gets a copy of the skill. Re-run the script after changes.
- **Codex persona:** the sections Personality, Language, Tone and Behavior of the persona block in its `AGENTS.md` are replaced, after a backup. Every other section is kept.

To make the style the default, set `"outputStyle": "Ejecutivo-Técnico"` in Claude Code's `settings.json`. If gentle-ai manages your persona, switch it to `custom` first so its sync does not put its own style back.

Set `CLAUDE_DIR` or `CODEX_DIR` to install somewhere other than the defaults.

## Requirements

Python 3 (standard library only) and a browser. Pages are self-contained HTML with a bundled font and no network calls.

## Credits

- Diagram rules and the reference compositions in `skills/explicar/assets/diagramas/` are adapted from [diagram-design](https://github.com/cathrynlavery/diagram-design) by Cathryn Lavery (MIT). Its license is in `skills/explicar/references/LICENSE-diagram-design.txt`.
- The Geist typeface is by The Geist Project Authors, under the SIL Open Font License 1.1 (`skills/explicar/assets/fonts/OFL.txt`).

See [THIRD_PARTY.md](THIRD_PARTY.md).

## License

MIT, see [LICENSE](LICENSE). Third-party parts keep their own licenses.
