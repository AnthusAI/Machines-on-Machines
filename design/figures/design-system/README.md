Machines on Machines Figures is the diagram system for machines-on-machines.anth.us. It covers software, AI/ML, information theory, and privacy & security, and it shares the site's faces (Anton, Archivo) and its cool ink-blue and seal-yellow palette. It is calm by default and uses colour and contrast only to point at the idea that matters. Fork it for other Anthus sites by swapping the colour tokens and families.

## Principles

- **Contrast is a budget.** Most of a figure sits at medium contrast: `ink` text, `stroke` lines, `surface-region` fills. Only the one thing the reader must take away gets `ink-strong`, `signal`, or `stroke-em`. If everything is emphasized, nothing is.
- **No stark extremes.** Grounds are never pure white or pure black, and text is never full black or full white. The strongest ink is ink blue (`ink-strong` #1f2a44 by day, #e8ecf2 by night).
- **Stand off the page.** Every figure sits in a `surface-frame` band that differs from the site page (`page`): darker by day, lighter by night. The inner `surface-canvas` matches the page, so the drawing reads as a window onto it. Never draw a figure straight on the page.
- **Group with fills, not rules.** Containers, lanes and trust zones are flat `surface-region` fills nested one step at a time. No outline boxes or hairline dividers. Thin rules appear only as chart gridlines and sequence lifelines.
- **Colour means something.** Neutral is the default. A hue appears only when its category matters to the argument, and it means the same thing in every figure.
- **Label directly.** Put names at line ends and beside shapes. Use a Legend only when direct labels cannot fit.
- **One idea per figure.** If you need two signal colours or three callouts, make two figures.

## Colour roles

Each category comes as a trio: the base (strokes, dots, small marks), `-tint` (fills), and `-ink` (text in that colour on `surface-canvas` or `surface-region`). Text on any `-tint` is `ink` or `ink-strong`.

| Role | Tokens | Means |
| --- | --- | --- |
| Signal | `signal`, `signal-tint`, `signal-ink` | The point of the figure: ink-blue marks on a seal-yellow highlight, as in the wordmark. |
| Machine | `machine`, `machine-tint`, `machine-ink` | Machine-made: data, systems, automated steps, messages in flight, the input X (the site's `machine` tint). |
| Human | `human`, `human-tint`, `human-ink` | People: editors, approvals, choices, controls a person enforces (the site's `human` tint). |
| Model | `model`, `model-tint`, `model-ink` | Learned components: models, embeddings, agents, scorers, the prediction Y. |
| Alert | `alert`, `alert-tint`, `alert-ink` | Sensitive or adversarial: PII, secrets, attacks, failures. A security finding is a heavy alert edge. |
| Ramp | `ramp-1` … `ramp-5` | Sequential magnitude in machine blue (attention, probability, similarity). Light to dark by day, dark to light by night. |

Surfaces: `page` (the site, reference only) → `surface-frame` (the band around a figure, always different from the page) → `surface-canvas` (the panel, same as the page) → `surface-region` → `surface-region-strong`. Text: `ink-strong` (titles, the key value), `ink` (default labels), `ink-muted` (captions, ticks, secondary). `ink-faint` is decorative only, never text.

Every text token holds at least 4.5:1 on the grounds its note names, in both themes. `stroke` and every category base hold at least 3:1 on `surface-canvas`.

## Light and dark

- Build every figure from tokens, so both themes come free: set `data-theme="light"` (Day) or `"dark"` (Night) on the figure root.
- **Make both** for anything on the web (Papyrus sites, docs, dashboards). Show them side by side when reviewing.
- **Light only** for print, PDF papers, slides with a fixed light background, and images pasted into tools that ignore theme.
- Light mode is always dark text on light grounds; dark mode is always light text on dark grounds. Never invert a region inside a figure: no dark discs with white numerals in light mode, and no white buttons in dark mode.
- In dark mode the tints darken and the bases and inks lighten. Never reuse light-mode hex values.

## Typography

The figures use the site's own faces, so a figure reads as part of the article.

- `figure-title` (Anton 30/32, uppercase) once per figure, in `ink-strong`, matching the site's section heads. `panel-title` (Anton 20/24, uppercase) for numbered panels and lanes.
- `label` (Archivo 14px, 600) for nodes, edges and axes; `label-small` (12px, 600) for ticks, legends and edge notes. Use Archivo 800 (`dg-t-strong`) for the key node label.
- `value` (Archivo 22px, 800) for the annotated number.
- `mono-label` / `mono-chip` (Geist Mono) for identifiers, endpoints, field names, tokens and bits.
- `math-var` (Newsreader italic) for H(X), I(X;Y), p(y|x). Always pair it with a plain-language label.
- `caption` (Archivo 14/21) goes below the frame, in `ink-muted`, max 68ch, and says what to notice.
- Uppercase only in Anton titles; everything else is sentence case. Anton and Archivo ship as files under `project/fonts/` (SIL OFL) for export.

## Layout

- Figure: `surface-frame` (never the page colour) with `space-8` padding and a `radius-lg` corner. The panel inside uses `radius-xl` and `space-6` padding.
- Nodes use `radius-md` and `space-3` padding, with `space-12` between columns (ranks) and `space-3`–`space-4` between siblings.
- Lines: `stroke-base` (1.5px) by default, `stroke-em` (2.5px) for the signal path, `stroke-hair` for gridlines only.
- Design at 1× around 880px wide and export at 2× (PNG) plus SVG.
- To push context back while one path is highlighted, apply `opacity-recede` to the rest instead of adding more colour.

## Which pattern for which explanation

- **Systems and software:** Architecture (C4 context/container/component), Sequence, Steps for pipelines.
- **AI/ML:** Node shapes (hexagon = model), Heatmap for attention, confusion and similarity matrices, Chart for loss and benchmark curves, Steps for training and eval loops.
- **Information theory:** Information (entropy as area, mutual information as overlap, distributions as tinted curves), with `math-var` plus plain labels.
- **Privacy and security:** DataFlow and Region (trust zones as fills, alert for sensitive data and the finding, human or machine for controls).

## Using it in code

- Load `project/tokens.css` and `project/components/bundle.css`. bundle.css imports Anton, Archivo, Geist Mono and Newsreader from Google Fonts and defines the `.dg-*` classes for SVG (`dg-node-*`, `dg-edge*`, `dg-region*`, `dg-t-*`, `dg-ramp-*`) and the HTML shell (`dg-figure`, `dg-panel`, `dg-caption`, `dg-pair`).
- Define arrow markers inside each SVG (see any preview). When both themes render on one page, give each theme's markers its own ids.
- Use class names or `var(--token)` in SVG. Never paste hex values.

## Iconography

Figures uses shapes, not icons: rectangles, cylinders, hexagons and pills carry the meaning. When a pictogram is unavoidable, use a single-weight 1.5px outline icon in `ink` or the category base colour, at 16–20px. No emoji and no illustrations of people.

## Don't

- No gradients, drop shadows, glows or 3D.
- No rainbow categorical palettes. Use five hues at most, and usually one or two.
- No outline-only containers, coloured left-border cards, or divider rules.
- Don't make an arrow the only carrier of a distinction that colour also encodes. Pair colour with dash, weight or a label.
