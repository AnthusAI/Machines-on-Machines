# Figure rules

These rules say how a Papyrus publication draws diagrams, charts and editorial illustrations. They name **roles**, never colors or fonts. A publication supplies the values in its own design system (here, `design-system/figures.json` and `design-system/tokens.json`; the brand book `design-system/README.md` and the component guidelines under `design-system/components/` say what each colour means and how figures are composed). Where the brand book and these rules differ, these rules win. Sizes are for the 960px canvas unless stated.

The reader is an educated person with no background in the subject, in light or dark mode, and possibly colorblind. Most read on a wide screen, where an inline figure shows at about 630px; on a phone it shows at 343px and the reader pinches to read the detail. A figure may carry as much detail as the reader needs, as long as every word reads at article width and the point reads on a phone before zooming.

## 1. Decide whether to draw

Draw only when a figure helps. Write the acceptance criteria first, in `figure.json`:

- `audience`: who it is for.
- `shows`: what it shows and leaves out.
- `complements`: what it adds to the text beside it.
- `surrounding_text`: the text in the article that conveys the same information.

Do not draw if a sentence or a small table would do, or if the text around it can't carry the same information on its own. A figure never fixes confusing text. Rewrite the text first.

Each figure answers one question. A person confirms each figure before it is published.

## 2. Choose a form

| To show | Use | Layout |
| --- | --- | --- |
| Steps in order | Numbered steps | Top to bottom, a numeral beside each step |
| One thing connected to several | Tiles on a rail | Top to bottom, the one thing first, a vertical rail joining the rest |
| What happened when | Timeline | Top to bottom, one equal row per time unit, empty units left in |
| What stands between things | Layers | Top to bottom, walls as bars across the canvas |
| A process with parts | Panels | Two to four panels side by side, each with a numeral and a heading; a full-width panel below for the result |
| A change in amount | Line or bar chart | A plain title, an axis line with ticks and units, soft gridlines, data points, direct labels, up to four series |
| Shares of a whole | Treemap or stacked bar | Tiles sized by value, each labelled with its value and name |
| A place or a moment | Illustration | Flat side view, 16:9 |

Panels and charts run left to right across the canvas. Inside a panel, run time and flow **top to bottom**, with labels to the right of the shape they name. Show the inside of things where it helps: a mock page with faint lines for its text, a transcript as a stack of turns, a grid of many alike.

## 3. The shape vocabulary

Shapes and lines have fixed meanings. Don't use them for anything else, and don't add one without changing this table.

| Shape | Means | Primitive |
| --- | --- | --- |
| Rounded tile | A thing, place, step or event | `<rect rx="8">` to `rx="10"`; `rx="16"` for a panel that holds other tiles |
| Outlined box | A document, page, record or transcript | `<rect rx="10" stroke="{outline}" stroke-width="2">` on `{ground}` or `{inset}` |
| Faint bars | Text in a mock page, not meant to be read | `<rect height="8" rx="4" fill="{grid}">` |
| Head and shoulders in a ring | A person | `<use href="#person">`, 26 to 40px |
| Robot head | A machine or AI agent | `<use href="#machine">`, 26 to 40px |
| Page with a cut corner | Files or private data | `<use href="#file">` |
| Globe | The outside world, the internet | `<use href="#globe">` |
| Check or cross badge | Passed or failed, appropriate or not | `<use href="#check">` or `<use href="#cross">`, 20 to 28px, always beside a word or a key that says which |
| Row of identical tiles | Many alike | Repeat the tile |
| Highlighted tile | The one thing to look at | See section 5 |
| Bar with a break | A wall and its gap | `<rect height="10">` either side of a break of at least 48px |
| Ring | Look closely here | `<circle fill="none" stroke-width="3">`; it never crosses a letter |
| Dot on a line | A measured value | `<circle r="6">` in the series color; a hollow dot with a 3px stroke for a marked event |
| Numeral | Order of steps | `t-numeral` |
| Stamp | Could be mistaken for a record of fact, and isn't | Tile in `{hatch}` with `t-stamp` text |

| Line | Means |
| --- | --- |
| Solid with arrowhead | This leads to that |
| Solid without arrowhead | These are connected; or a time rail or axis |
| Dashed with arrowhead | Unseen, or not yet real. Always say which in a label or the caption |
| Thick solid, no arrowhead | Fixed: a chart series that does not change |
| Arrowheads at both ends | A distance or a gap between two things |
| Thin solid, `{grid}` | A gridline or tick: where to read a value, never data |

Connectors are straight and run horizontally or vertically. Only chart series may curve or slant. Draw connectors before the shapes they join, and keep labels off them.

## 4. Lines and containers

- **A figure stands out from the page.** `{ground}` is a frame that differs from the page (`{page}`): darker by day, lighter by night. `{inset}` panels inside it match the page. Never draw a figure straight onto the page colour.
- **Containers separate by fill first.** Layer `{ground}`, then `{inset}` panels, then tiles (`{region}` for a neutral group inside a panel). Outline only a box that stands for a document, page, record or transcript, in `{outline}` at 2px, and the focal mark in `{focal-mark}`. Never draw a divider.
- **Contrast is a budget.** Default text is `{ink}`; `{ink-strong}` is for the one label the reader must take away and for text on tints. No role is pure white or pure black.
- **Lines exist only where they carry meaning**: a flow, a time rail, an axis, a gridline, a wall, a data series, a ring, an outline.
- **Weights** on the 960px canvas: gridlines and ticks 1.5px (the minimum), outlines 2px, connectors, axes and rails 3px, chart series 4px, fixed-value series 7px, walls 10px.
- Gridlines and ticks use `{grid}`; outlines use `{outline}`; everything else uses `{ink}` or `{ink-muted}` at full strength. There's no opacity anywhere.
- Dashes are `stroke-dasharray="10 7"`. A third chart series uses `"0.5 9"` with `stroke-linecap="round"`.
- Stop a connector 6px short of its target; the open arrowhead takes the line's color.

## 5. The focal mark

The focal mark is a **highlighted tile**: `{focal}` fill (seal yellow, like the disc behind ON in the wordmark) with `{on-focal}` for everything on it, plus `data-focal="true"`. It may carry a `{focal-mark}` outline (ink blue, 2 to 4px), and the one path that leads to it may be drawn in `{focal-mark}`. **Nothing is ever inverted**: by day text is darker than its fill, by night lighter, so there is no dark tile with light text in a Day picture. The highlight is told apart by its tint and its outline together, so it survives colorblindness. Each figure has **at most one**. If two things seem focal, the figure has no point yet, or it's two figures.

In a chart, the focal mark is the label tile of the series the figure is about, and that series is drawn in `{focal-mark}`. In an illustration, it is the single subject in `{focal}`, with `data-focal="true"` on its group.

No hue is added beyond the roles in `figures.json`. `{brand}` belongs to the publication's own furniture, so it never appears in a diagram or chart.

## 6. Who made what

| Fill | Mark and text | Use when |
| --- | --- | --- |
| `{machine-fill}` | `{machine-mark}`, `{on-machine}` | The thing was made, found or done by a machine: an agent, a model, an automated post |
| `{human-fill}` | `{human-mark}`, `{on-human}` | The thing was chosen or done by people: a person, a decision, an approval |
| `{inset}` or `{ground}` | `{ink}`, `{ink-muted}` | Neither: places, data, the internet, ideas, walls, axes, dates |

- Neutral is the default. Use a tint only when who acted is part of the point.
- Machine and human tints are nearly the same lightness, so **the tint alone says nothing**. Each tinted tile also carries the `#machine` or `#person` glyph, or a word that says who.
- If people and machines share a figure and the labels don't make clear who acted, add a key.
- Illustrations are exempt: their tints are paint, not provenance (section 11).
- Two more categories exist for explanatory figures: `{model-fill}` with `{model-mark}` and `{on-model}` (violet) for learned components, and `{alert-fill}` with `{alert-mark}` and `{on-alert}` (muted red) for sensitive data, attacks and failures. Use one only when that meaning is the point; at most two category tints in one figure, each with a word or glyph that says what it is.

## 7. Telling series apart

Never use color alone to tell things apart. Series may differ in tone (`{ink}`, `{machine-mark}`, `{human-mark}`), but each also differs by one of these, in this order:

1. **Direct labels** on a tile beside the series. No legend if labels fit.
2. **Line style**: thick solid, then dashed, then dotted.
3. **Pattern** on bars and areas: solid `{ink-muted}`, `url(#hatch-pattern)`, `url(#dots-pattern)`.
4. **Shape** of the points: a filled dot, a hollow dot, a square.

At most four series. A key is a row at the top or bottom of the chart with no border; it explains shapes and never adds new information.

## 8. Words and type

Set type only with these classes. Each is a role in the mapping. Sizes scale with canvas width.

| Class | Use | Size | In an article | On a phone |
| --- | --- | --- | --- | --- |
| `t-numeral` | Step numbers, the one big figure in a panel | 40 | 26 | 14 |
| `t-head` | Dates, column heads | 26, uppercase | 17 | 9 |
| `t-statement` | Panel headings, names, one-line steps | 26, heavy | 17 | 9 |
| `t-label` | Labels, values, series names, notes | 22 | 14 | 8 |
| `t-detail` | Ticks, axis titles, sublabels, keys; the smallest type | 19 | 12.5 | 7 |
| `t-stamp` | Stamps | 19, uppercase, tracked | 12.5 | 7 |

- **Nothing is smaller than 12px in an article** (19px on the canvas). On a phone the detail reads with a pinch; the headings and the focal mark must read without one.
- A line of text is about 25 characters, 30 at most. Split longer text over two or three `<text>` lines, 30px apart for `t-label` and 26px for `t-detail`. A note in a panel may run to three lines.
- Write sentence case, in plain words a lay reader knows. Spell out abbreviations.
- Text sits on one solid fill. Don't let text cross an edge, a line or a pattern.
- A diagram or an illustration carries no title, caption or source inside it. These go in the `::image{}` line. The exception is a stamp.
- A data chart carries one plain title, in `t-statement` at the top-left, saying what is measured and in which unit. It also has an axis line, ticks, units and direct labels (section 7). A caption or source still goes in the `::image{}` line, never inside the chart. A forecast chart keeps its title but none of the ticks, units or numbers (section 10).
- No italics, no serif, no monospace, no vertical text.

## 9. Density

| Limit | Value |
| --- | --- |
| Questions answered | 1 |
| Panels | 4 |
| Named things (repeated tiles count once) | 24 |
| Labels and notes | 40 |
| Connectors | 12 |
| Focal marks | 1 |
| Chart series | 4 |
| Bars or tiles in a chart | 20 |
| Steps | 6 |
| Height of a figure | 1400px |

**Split into two figures** when any limit is passed, or when the caption needs "and" to say what it shows. Detail is welcome when it shows how a thing works; it is clutter when it repeats a label or decorates. Before finishing, try removing each shape, line and label. If the figure still works, leave it out.

## 10. Forecasts and invented scenarios

A forecast or invented scenario must never look like data or a documented event. A stamp goes on a figure only when, shared alone, it could be mistaken for a record of fact. A general point or a scene setter needs none: the text around it says what it is.

- Set `labelled_as` to `forecast` or `invented`, and carry the exact stamp: `FORECAST, NOT DATA` or `INVENTED EXAMPLE`. Otherwise set it to `none`. Put the stamp first, at the top-left.
- A forecast chart sits on `url(#hatch-pattern)` and has **no numbers, tick marks, gridlines, units or data points**. Its axes are words, such as "Today" and "Five years out". Whatever is projected is dashed.
- The alt text says in words what the figure is.
- Only real measurements get numbers, and they name a source in the credit.

## 11. Illustrations

An illustration is for a place or a moment, not an explanation. It shares its language with the placeholder art: flat shapes, large discs, generous corners.

- **Canvas**: 960×540 (16:9), full bleed, no rounded ground. The shared 960px width keeps diagrams and illustrations at one scale.
- **View**: flat side elevation. No perspective, no ground shadow, no gradient, no texture, no outlines.
- **Shapes**: rectangles with corners of at least 12px, discs and simple curves. People are silhouettes with no faces; use the person glyph's proportions.
- **One large disc** cropped by the canvas edge, as in the placeholder art's `eclipse` and `moon` compositions.
- **Palette**: `{ground}`, `{inset}`, `{machine-fill}`, `{human-fill}`, `{human-mark}`, `{brand}`, `{structure}`, and `{focal}` with `{on-focal}` and `{focal-mark}` on the subject only. No more than six in one figure. Draw the setting (walls, doors, furniture) in `{structure}`, so it stays visible in both themes without competing. Anything the reader must pick out, at night too, needs at least 3:1 against what is behind it: use `{focal}`, `{human-mark}` or `{ink-muted}`, not `{brand}` or `{human-fill}`. Here the fills are paint and say nothing about provenance. Don't put machine or human glyphs in an illustration.
- **Subject**: exactly one in `{focal}`, in the lower third.
- **Words**: only what a real sign would say, in `t-head`. An illustration carries no stamp.
- It never depicts a real person, a real place or a real brand. No generated imagery unless an editor asks for it.

## 12. Alt text, credit and caption

- `alt`: what it shows, then why it's there. Say what the reader would get from looking, including which element is focal and any stamp. Don't narrate geometry.
- `caption`: optional. If present it says something about the article in one sentence. Never a label for the kind of picture ("An imagined scene."); leave it out instead. An absent caption is valid and the image line carries no `caption=`.
- `credit`: only `Source: <name>.` for facts or `Illustrative; no data.` for a forecast; otherwise leave it out (an absent or empty `credit` is valid and the image line carries no `credit=`). Our own drawn images carry no visible credit. A figure never says who drew or approved it. `approved_by` in `figure.json` records the person who confirmed it and is never shown.
- `<title>` and `<desc>` in the SVG source hold the short name and one sentence.

## 13. Output

- **Format**: PNG at twice the canvas size, exported from Chromium with the fonts embedded in the page. Text is pixels, so nothing depends on a web font at display time.
- **Two files**: `<slug>.png` and `<slug>.dark.png`, from one source, so the shapes and ratio always match.
- Figures are static.
- Outside a figure's rounded ground, corners are transparent.
- Don't use GIF or SVG. An `<img>` SVG can't reach a web font, and mail and feed readers often refuse SVG.

## 14. Before you hand it over

1. The acceptance criteria were written first and the figure meets them.
2. `surrounding_text` holds the same information as the picture.
3. The tool reports `ok` with no problems. Read its notes.
4. View both pictures at 630px wide: can you read every word? Then at 343px: does the point come across before zooming? Do they make sense with color removed?
5. One focal mark or none, highlighted and never inverted. Does the frame stand out from the page in both pictures?
6. Forecast or invented? Stamped.
7. Ask a person to confirm, then fill in `approved_by`.
