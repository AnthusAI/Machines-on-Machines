# Figures

How Machines on Machines draws diagrams, charts and editorial illustrations. An agent should be able to draw a new figure from this folder alone.

| File | What it is |
| --- | --- |
| [`rules.md`](rules.md) | The rules, in role names. **Read it first.** |
| [`mapping.json`](mapping.json) | This publication's tokens, fonts and canvas sizes for those roles. |
| [`primitives.svg`](primitives.svg) | The glyphs, arrowhead and patterns every figure can use. |
| [`style-guide.md`](style-guide.md) | The `diagram-design` profile, generated from the three above. |
| [`gallery/`](gallery/) | The worked figures. Copy the closest one. |
| [`fonts/`](fonts/) | Anton and Archivo (SIL Open Font License) for export. |
| [`settings.json`](settings.json) | The site settings Papyrus stores with the design system. See "Published to Papyrus at each release". |

The pieces stay apart so another Papyrus publication could later keep `rules.md` and supply its own mapping. Tokens live in [`../system/tokens.json`](../system/tokens.json).

## Draw a figure

1. **Read** `rules.md`.
2. **Set up.** Install the renderer once:

   ```bash
   pip install playwright && playwright install chromium
   ```

   Google Chrome also works if it is installed.
3. **Make a folder** at `design/figures/gallery/<slug>/`. Copy `figure.svg` and `figure.json` from the closest gallery figure:

   | Drawing | Copy |
   | --- | --- |
   | Numbered steps, or panels with detail inside | `search-nobody-sees` |
   | Timeline | `wiped-board` |
   | Layers, walls, things in between | `walls-and-gaps` |
   | Chart or forecast | `wall-and-climb` |
   | Illustration | `parked-car` |
   | One thing connected to several | `cant-opt-out` |

4. **Write `figure.json` first.** Fill in `audience`, `shows`, `complements` and `surrounding_text` before you draw. If you can't, don't draw.
5. **Draw `figure.svg`**, with these conventions:
   - Colors are `{role}` names from `mapping.json` `figure_roles`, such as `fill="{inset}"`. Never a raw color.
   - Type is `class="t-label"` and so on, never a font attribute. Use `t-detail` for ticks, keys and notes.
   - Gridlines are `stroke="{grid}"`, outlines `stroke="{outline}" stroke-width="2"`.
   - The first children of the `<svg>` are `<title>`, `<desc>`, then the line `<!--primitives-->`.
   - One `<text>` per line, placed by hand on the canvas. Geometry goes on a 4px grid.
   - Glyphs: `<use href="#machine" x="" y="" width="28" height="28" color="{machine-mark}"/>`. Glyphs are outlined icons; draw them 26 to 40px wide..
   - Arrowheads: `marker-end="url(#arrow-head)"`. They take the line's color. Stop the line 6px short of its target.
6. **Render and check:**

   ```bash
   python3 tools/render_figures.py design/figures/gallery/<slug>
   ```

   This checks the source, then opens the figure in a real browser, in both themes, and fails on type below the article floor (12px at 630px wide), text past the margin or hanging over its fill, overlapping labels, low contrast, lines under 1.5px, a second focal mark, a missing stamp, navy outside an illustration, and raw colors. It writes `<slug>.png` and `<slug>.dark.png`. Fix every `PROBLEM`, and read every `note`.
7. **Look at it.** The tool can't judge whether it makes sense. View both PNGs at 630px wide (every word must read), at 343px (the point must read before zooming), and once in grayscale. Check that rings don't touch letters.
8. **Hand it to a person.** Show both pictures. When they approve, set `approved_by` in `figure.json` to their name.
9. **Put it in the Story.** Copy both PNGs into the draft's pictures folder and print the line for the draft:

   ```bash
   python3 tools/render_figures.py --print-directive design/figures/gallery/<slug>
   ```

   Then follow "Saving a draft with its pictures" in Papyrus's `docs/story-reporting.md`. Papyrus pairs the `.dark` file automatically and makes the web renditions. Never publish without the person's confirmation.

## Published to Papyrus at each release

Papyrus keeps the site's design system as backend data (Papyrus `docs/figures.md`, "The design system as backend data"). `papyrus figures render` draws with it when it is given no `--design-system` folder, and the newsroom reads the site settings from it. This folder is where it is edited; each release publishes it.

- [`settings.json`](settings.json) holds the site settings. `publishRequiresRating: true` means a Story needs an editor's star rating (`papyrus stories set-rating`) before it publishes or republishes (Papyrus `docs/story-procedure.md`, "The Rated step"). The other settings (`requireDarkFigures`, `illustrationRequiredTypes`, `illustrationRequireApprovalCredit`) are unset, so Papyrus's defaults apply.
- `python3 tools/build_design_system.py --out DIR` copies the pieces into the one folder Papyrus reads: `mapping.json`, the tokens from `design/system/tokens.json`, the fonts, `settings.json`, and each gallery figure's `figure.svg` and `figure.json` as `examples/NAME/`.
- After a release deploys, the `design-system` job in `.github/workflows/deploy.yml` builds that folder and runs `papyrus figures publish-design-system` with the site's GitHub CI role. An unchanged folder makes no new version.
- To preview what a release would store, sign in to the site and run `papyrus figures publish-design-system DIR --reason "preview" --dry-run`, which writes nothing. `papyrus figures show-design-system` prints what the site stores.

Changing `mapping.json`, the tokens, a font, a gallery figure or `settings.json` changes the stored design system at the next release.

## Install it as a `diagram-design` profile

Tested against `diagram-design` version 2.6, plugin build 2.6.141, commit `f24d98b05e2d7a5e68c2dedfe46e5b7173f50118`. Ask Ryan before installing the skill. The profile needs only:

```bash
mkdir -p ~/.diagram-design/profiles
```

```bash
cp design/figures/style-guide.md ~/.diagram-design/profiles/machines-on-machines.md
```

```bash
printf 'profile: machines-on-machines\n' > .diagram-design
```

Where they disagree, the profile's section "Where this overrides the skill" wins. Use the skill for choosing a form and its remove test, and export with `tools/render_figures.py`. After changing a rule, a token or the mapping, run:

```bash
python3 tools/build_figure_style_guide.py
```

`--check` fails if the guide is out of date, and CI runs it.

## Adopting this in another publication

Keep `rules.md`, `primitives.svg` and the tools. Write your own `mapping.json` that points to your tokens and fonts, then run the check. Nothing else names this brand.
