---
name: explicacion-ejecutiva · explicar
description: Neutro moderno. Geist only, white paper, zinc ink, one orange accent that marks what opens more information or acts.
colors:
  paper: "#ffffff"
  paper-2: "#f4f4f5"
  ink: "#18181b"
  ink-2: "#3f3f46"
  muted: "#52525b"
  line: "#a1a1aa"
  rule: "rgba(24, 24, 27, 0.10)"
  rule-strong: "rgba(24, 24, 27, 0.22)"
  mark: "rgba(24, 24, 27, 0.11)"
  accent: "#c2410c"
  accent-ink: "#9a3412"
  accent-tint: "rgba(194, 65, 12, 0.07)"
typography:
  display:
    fontFamily: "Geist, sans-serif"
    fontSize: "clamp(34px, 3.6vw, 50px)"
    fontWeight: 650
    lineHeight: 1.08
    letterSpacing: "-0.035em"
  headline:
    fontFamily: "Geist, sans-serif"
    fontSize: "clamp(25px, 2.2vw, 30px)"
    fontWeight: 650
    lineHeight: 1.2
    letterSpacing: "-0.03em"
  title:
    fontFamily: "Geist, sans-serif"
    fontSize: "16px"
    fontWeight: 650
    lineHeight: 1.35
    letterSpacing: "-0.01em"
  lede:
    fontFamily: "Geist, sans-serif"
    fontSize: "20px"
    fontWeight: 400
    lineHeight: 1.5
  answer:
    fontFamily: "Geist, sans-serif"
    fontSize: "19px"
    fontWeight: 500
    lineHeight: 1.55
  body:
    fontFamily: "Geist, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.6
  label:
    fontFamily: "Geist, sans-serif"
    fontSize: "14px"
    fontWeight: 500
    lineHeight: 1
  caption:
    fontFamily: "Geist, sans-serif"
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.45
rounded:
  xs: "4px"
  sm: "6px"
  control: "8px"
  node: "10px"
  frame: "12px"
  pill: "999px"
spacing:
  xs: "8px"
  sm: "12px"
  md: "16px"
  lg: "24px"
  xl: "40px"
  page: "56px"
components:
  button-primary:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.paper}"
    typography: "{typography.label}"
    rounded: "{rounded.control}"
    height: "36px"
    padding: "0 12px"
  button-primary-hover:
    backgroundColor: "{colors.accent-ink}"
  button-secondary:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.control}"
    height: "36px"
    padding: "0 12px"
  button-secondary-hover:
    backgroundColor: "{colors.paper-2}"
  depth-segment:
    backgroundColor: "{colors.paper-2}"
    rounded: "{rounded.node}"
    padding: "3px"
  depth-segment-selected:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "7px"
    height: "30px"
  node:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.node}"
    padding: "16px"
  node-focal:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.paper}"
    rounded: "{rounded.node}"
    padding: "16px"
  tooltip:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.frame}"
    padding: "16px"
    width: "392px"
  chip:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink-2}"
    rounded: "{rounded.pill}"
    height: "30px"
    padding: "0 11px"
  chip-selected:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.paper}"
  badge:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.paper}"
    rounded: "{rounded.sm}"
    height: "20px"
    padding: "0 6px"
  decision-panel:
    backgroundColor: "{colors.paper-2}"
    rounded: "{rounded.frame}"
    padding: "22px 24px"
  decision-option:
    backgroundColor: "{colors.paper}"
    textColor: "{colors.ink}"
    rounded: "{rounded.node}"
    padding: "14px 16px"
---

# Design System: explicacion-ejecutiva · explicar

## Overview

**Creative North Star: "The Annotated Page"**

An established world, Neutro moderno (chosen 2026-11-24, confirmed 2026-12-04 as the only look), documented after the build that extended it with an app layer (`complementos.css`, scoped under `body.ex`). White paper, zinc ink, hairline rules and a single orange accent. The page reads like a clean printed explanation that the reader can annotate: the surface stays short and quiet, depth and comments are one gesture away.

Variety comes from inside the system (more figure types, depth levels, tooltips, key points), never from new palettes or typefaces. Density is airy: one question per section, the answer first, detail one level down. Depth is carried by rules, tonal fills and ink inversion, not by shadows.

**Key Characteristics:**
- Geist only, pinned by PRODUCT.md; hierarchy from weight 650 and tight tracking, not from a second face.
- One accent, with a meaning: it opens more information or acts.
- Hairlines and tonal grey fills instead of cards and shadows; shadows only on floating layers.
- Ink (near-black) is the selection, focal and emphasis color; the accent is never used for emphasis.
- Pixel icons on a 16-cell grid, drawn in `currentColor`.
- Tooltips, not a permanent side column, carry detail and comments.

## Colors

A white-and-zinc palette with one orange, restrained to the few things that open or act.

### Primary
- **Burnt Signal Orange** (#c2410c): links, the "+" glyph on a piece with inner detail, the primary Enviar button, the dotted underline of a term with detail, «Más a fondo». Hover state is **Deep Rust** (#9a3412). A faint tint (`accent-tint`, 7% orange) fills the hover of these controls.

### Neutral
- **Paper White** (#ffffff): page, nodes, tooltips, drawer.
- **Cool Zinc Wash** (#f4f4f5): hover rows, the segmented depth control track, the subject column of a comparison, decision panels, risk cells (heat steps #e4e4e7, #d4d4d8).
- **Near-Black Ink** (#18181b): text, selected and focal states, badges, data bars, the key-points top rule.
- **Soft Ink** (#3f3f46): secondary body text, control labels.
- **Quiet Zinc** (#52525b): secondary text and captions (7.7:1 on white).
- **Connector Zinc** (#a1a1aa): diagram connectors and unvisited dots, never text.
- **Hairline** (`rule` rgba(24,24,27,.10) and `rule-strong` .22): section dividers, control and node borders.
- **Marker Tint** (`mark` rgba(24,24,27,.11)): the highlighter under a key passage.

### Named Rules
**The Opens-or-Acts Rule.** The accent means "opens more information or acts", not "clickable": since 2026-12-04 almost any content can be right-clicked to comment, so clickability is no longer a signal. Never put the accent on static text, labels, highlights or the «Términos» button.

**The Ink Emphasis Rule.** Emphasis, selection and "this is the one" use ink (#18181b) or its tint: key-passage marker, selected depth, focal node, badges. A reader should be able to find the orange and know it opens something.

**The No-Color-Alone Rule.** State is never carried by color only: yes / no / partial in comparisons are filled, hollow and half-filled squares; levels carry a text chip.

## Typography

**Display Font:** Geist (with sans-serif), bundled in `assets/fonts/geist.woff2`
**Body Font:** Geist
**Label/Mono Font:** none; code also uses Geist.

**Character:** One variable face doing everything: confident through weight 650 and tight negative tracking at large sizes, plain at body size. Geist is flagged by the detector as overused, but it is pinned in PRODUCT.md as the face; it is recorded here as the face, not as a defect.

### Hierarchy
- **Display** (650, clamp(34px, 3.6vw, 50px), 1.08, -0.035em): the page title; balanced wrapping.
- **Headline** (650, clamp(25px, 2.2vw, 30px), 1.2, -0.03em): each question, max 24em.
- **Answer** (500, 19px, 1.55): the one- or two-sentence answer under each question, max 62ch.
- **Lede** (400, 20px, 1.5, Soft Ink): the sentence under the title.
- **Title** (650, 16px, 1.35): tooltip and node titles.
- **Body** (400, 16px, 1.6): paragraphs, max 72ch.
- **Label** (500, 14px): buttons, chips, segmented control; chips and level labels go to 12-13px at weight 600.
- **Caption** (400, 14px, Quiet Zinc): figure captions with a bold conclusion; secondary text never below 14px, diagram text never below 13px.

### Named Rules
**The Weight-Not-Face Rule.** Hierarchy comes from size, weight 650 and tracking. No second family, no serif, no monospace.

**The Readable Floor Rule.** Secondary text at least 14px, diagram and index text at least 13px; pill-sized status labels (12px) are the only exception.

## Layout

A two-column shell: a sticky 272px question index (the table of contents, with a progress dot per question and comment counts) beside a main column (max 1480px shell, padding 44px 56px 120px 64px). Above it a sticky 56px top bar holds title, depth control, search, Términos, comment count and Enviar. The main column runs: head with lede, the «Lo importante» strip of 3-5 numbered takeaways (ink top rule, hairline bottom), then question sections (max 1040px, 48px top padding, hairline top border), then the end area.

Rhythm is generous and hairline-separated; figures use 56-84px gaps between nodes so connectors have room. Below 1100px the index hides and key points go two-up; below 760px the bar wraps, key points stack, tooltips become bottom sheets, comparison tables scroll with a sticky subject column. A 390px phone view must still work.

### Named Rules
**The Answer-First Rule.** Every section opens with the question and its answer at Resumen depth; mechanism and code paths arrive at deeper levels (`data-nivel` 2 and 3), never in the first paragraph.

**The Vary-the-Figure Rule.** Two consecutive sections never use the same figure type unless the question repeats.

## Elevation & Depth

Flat by default: depth is conveyed by hairlines, zinc fills and ink inversion (focal nodes, selected controls). Shadows exist only on floating layers, so that a layer above the page is the only thing that looks lifted.

### Shadow Vocabulary
- **Tooltip** (`box-shadow: 0 18px 48px -12px rgba(24,24,27,.28), 0 2px 6px rgba(24,24,27,.06)`): comment and detail tooltips.
- **Side sheet** (`box-shadow: -24px 0 60px -20px rgba(24,24,27,.25)`): the comments list sheet; the legacy drawer uses `-12px 0 40px rgba(0,0,0,.08)`.
- **Palette** (`0 30px 80px -20px rgba(24,24,27,.4)`) and **toast** (`0 18px 40px -16px rgba(24,24,27,.5)`).
- **Selected segment** (`0 1px 2px rgba(24,24,27,.10), 0 0 0 1px rule-strong`): the raised thumb in the depth control.
- **Commented / hovered halo** (`0 0 0 6px rgba(24,24,27,.035-.05)`): a ring, not a drop shadow, around commentable content.

### Named Rules
**The Floating-Only Rule.** No shadow on anything that sits in the page flow. Cards, nodes, figures and key points are flat.

## Shapes

Gently rounded and consistent by role: 8px controls (buttons, textareas), 10px nodes and the depth control track, 12px frames and tooltips, 14px the command palette, 5-6px badges and keys, pills only for chips. Borders are 1px `rule-strong`; selected is 2px ink. Nested containers are a diagram type, not cards in cards: containment is the meaning, inner frames are dashed and transparent, the outer frame is a solid 1.5px ink line. Pixel icons use `crispEdges`; the indicator squares (dots, check boxes, spectrum stops) are square, not round.

## Components

### Buttons
- **Shape:** 36px tall, 8px radius, 14px label weight 500, 12px side padding, 1px `rule-strong` border.
- **Primary:** Burnt Signal Orange fill, white label, weight 600; hover Deep Rust. Used once per screen region (Enviar).
- **Secondary:** white with border, hover Cool Zinc Wash and a stronger border. **Quiet:** borderless, same hover.
- **Deeper («Más a fondo»):** 34px, accent label, hover accent tint and accent border.
- **Disabled:** 45% opacity.

### Depth control
Segmented radiogroup (Resumen · Cómo funciona · Técnico) in a zinc track; the selected segment is a white thumb with its small shadow and weight 600. Keys 1 2 3; remembered between visits.

### Nodes (figure kit)
- **Style:** white, 1px `rule-strong`, 10px radius, 16px padding, icon + title + sub-line. Hover turns zinc with an ink border (the accent stays on the glyph). **Focal / active:** ink fill, white text. **Dashed border:** a new or proposed piece.
- **Detail:** a node with inner content shows the accent "+" glyph and opens a tooltip on left click; a node with nothing inside gets no glyph.

### Tooltips (comment and detail)
White, 12px radius, 392px, appears anchored to the clicked element. Comment: title naming what was clicked, kind and question, quick-mark chips, a textarea that saves as you type. Detail: role line, «Dentro» list, optional limit block, link to the section. On narrow screens it docks to the bottom.

### Chips and badges
Pill chips with 1px border, selected state is ink. Count badges are ink with white tabular numerals, placed on commented elements. Level chips (`ex-lv`) are small bordered labels with a square (ink for Técnico, muted for Cómo funciona).

### Key points («Lo importante»)
3-5 columns, ink top rule, a 28px tabular numeral from a counter, one sentence and a «Ver dónde» link in accent that raises the depth, scrolls and flashes the target.

### Key passage
A marker (`mark`) under the bottom 44% of the text with a small ink superscript number. Never the accent.

### Decisions and self-check
Zinc panel (12px radius) with white option cards; a selected option gets a 2px ink border. A required decision carries an ink «Requerida» tag. The self-check shows its explanation only after answering.

### Figure types in the app layer
Comparison table, spectrum, is / is-not, scroll-linked steps, roadmap (phases as columns, bars as work: ink filled done, 2px ink now, dashed later), risk matrix (zinc heat cells), success criteria (square boxes, ink filled when met). Gantt rows come from the figure kit: ink bars, grey for the second actor, and striped grey bars.

### Named Rules
**The Stripe-Is-Data Rule.** The striped (hatched) Gantt bar marks failed test runs. It encodes data in the figure; hatching is not decoration for other elements.

**The One-Level-Down Rule.** Every piece that can be opened zooms exactly one level down; at most 9 nodes per figure.

## Do's and Don'ts

### Do:
- **Do** set every new piece in Geist, weight 650 for headings with negative tracking, 16px body, and keep secondary text at 14px or more.
- **Do** reserve #c2410c for links, the "+" glyph, primary buttons and «Más a fondo»; use ink for emphasis, selection and focal states.
- **Do** separate content with 1px hairlines and zinc fills; use 8 / 10 / 12px radii by role.
- **Do** keep shadows on floating layers only (tooltip, sheet, palette, toast).
- **Do** draw icons as pixel symbols on a 16-cell grid in `currentColor`; make new ones with `scripts/pixel.py`.
- **Do** end each figure with a caption whose bold part states the conclusion with a number.
- **Do** honor reduced motion, keep a visible 2px ink focus ring, and keep text contrast at 4.5:1 or more.

### Don't:
- **Don't** use warm paper, serif or grotesk faces, monospace text or decorative numerals; they were rejected as vintage.
- **Don't** add a permanent side column of detail or put metadata (tool counts, "measured with...") in tooltips.
- **Don't** add side-stripe borders, nested cards, gradient text, emoji or unicode icons.
- **Don't** put the accent on static text, labels, highlights or the «Términos» button.
- **Don't** use hatching outside failed-run data encoding.
- **Don't** add a new palette or typeface to create variety; create it with figure types and depth.

<!-- Not canonized, defects the build carries: the tooltip, when placed beside its anchor, can cover a neighbouring node; node titles hyphenate even where a little space exists (`hyphens:auto` on `.pilot-node strong`); the figure kit (`figuras.css`, a verbatim copy of another project's kit) still carries its own orange hover tint (#fff7ed), `.meridian` grey bar variant and legacy drawer shadow, which the app layer overrides or leaves unused. -->
