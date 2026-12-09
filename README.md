# Machines on Machines

**Information About Information Systems.** An AI/ML publication about AI/ML, run as a semi-supervised automated newsroom on [Papyrus](https://github.com/AnthusAI/papyrus).

Machines on Machines is its own Papyrus site, with its own backend, newsroom app and corpus. It takes over the knowledge base and articles that were going to be published at read.p.apyr.us, and read.p.apyr.us will redirect here.

## Status

Phase 1 of the site is built: the theme, the components, the pages and the fixtures. It is not deployed; the app shell does not exist yet (see [`infra/README.md`](infra/README.md)).

- `papyrus.config.ts`, `publication/`, `amplify/`: the Papyrus site definition (backend plugin `home-page`).
- `web/`: the publication. `projection.json`, `hooks.py` (the named hooks), `mom_components.py` (the design components in Python), `pages/` (home, wire, conversations, proposals, components), `css-src/site-theme.src.css` (the hand-written site stylesheet, not published), `css/site-theme.css` and `assets/mom-*.css` (generated; never edit them), `assets/`.
- `design/system/`: the design system. `tools/sync_design_assets.py` generates the published stylesheets from it and from `web/css-src/`: designed sizes below 600px wide, 75% from 600px up (`SCALE` in `tools/scale_css.py`).
- `design/figures/`: how figures are drawn: the rules, the `diagram-design` style guide and a worked gallery. Start with its `README.md`.
- `tests/`, `features/`: Python tests and Gherkin scenarios. Fixtures are in `tests/fixtures/`.
- `docs/handoff.md`: the decisions and the build and migration plan.

## How a change reaches production

Merge pull requests into `develop` (nothing builds in Amplify). A release, which is `develop` merged into `main`, deploys; aim for once or twice a day. See the development policy in [`AGENTS.md`](AGENTS.md).

## Preview locally

```bash
python3 tools/preview_local.py /tmp/out   # writes only to that directory
python3 -m unittest discover -s tests && behave features
```

Needs `pip install -r requirements-publication.txt behave`. Stories carry provenance in front matter (`drafting: {by: agent}`, `approval: {status: approved, by: Name}`, `editorsPick`, `authors`); quote the key `"on"` in YAML (`review: {actor: ai, "on": 2026-10-28}`) because an unquoted `on` is a boolean.

### Review a story’s published history

With the spime-capable Papyrus engine installed, run:

```bash
python3 tools/preview_spimes.py /tmp/mom-spimes
python3 -m http.server --bind 0.0.0.0 --directory /tmp/mom-spimes 5493
```

Open `/articles/reading-the-calibration-chart/` on that server. The town project article links to it too. The calibration chart story shows six publications from December 1 through December 7, including the uploaded picture and its replacement. A private draft saved December 8 leaves the displayed update at December 7. The older town project article and budget notice illustrate a rollout baseline and a suppressed correction.

To recapture the calibration story, run the following from the matching Papyrus engine checkout. Copy the records and media back to this site’s test fixtures.

```bash
capture=$(mktemp -d)
PYTHONPATH=src:. python3 -m features_backend.fixtures.spime_forward --output "$capture"
cp -R "$capture/fixture.json" "$capture/retained" "$capture/assets" /path/to/Machines-on-Machines/tests/fixtures/forward-spime/
```

## Viewing the design

- Design system, published: https://claude.ai/artifact/LGfY72em5iEuK4s75RrBH3
- Design canvas, published: https://claude.ai/artifact/7F8o1vLBgeBJAY6gnHSUrN

Both links are private to Anthus. The files here are the source of both.

Built by [Anthus AI Solutions](https://anth.us). MIT licensed.

## Preview a branch on the real content

`python3 tools/preview_production.py` renders this checkout on the production stories (read only, with the editors' star ratings) and serves it on your network at port 5492. Add `--papyrus-src ~/Projects/Papyrus/src` to preview a Papyrus branch with it. Add `--public-language es-419` to render that enabled language's pages (under `/es/`) as if it were public, in memory, so translations can be read before the owner makes the language public; the stored setting is never changed. Nothing is uploaded, saved or purged.
