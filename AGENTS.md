# Agent guide: Machines on Machines

Read this before changing anything. Then read [`docs/handoff.md`](docs/handoff.md) for the decisions behind the design and the build plan.

## What this repository is

The publication repository for Machines on Machines, a Papyrus site. Papyrus is the application (the published `@anthusai/papyrus` package and the `papyrus` CLI); this repository is the publication: its design, its configuration, its theme and its hooks. Model the site layout on `AnthusAI/Shipped-web`, the reference Papyrus site, and follow the Papyrus repository's own `AGENTS.md` for engine rules.

## The design system and the design canvas exist; use them

Two design sources live in this repository. Build from them; do not invent new visual language.

### `design/system/`: the design system

The source of truth for how the site looks and writes.

- `README.md`: the brand book. Voice, the three color roles, type, shape and layout, page types (home, section, article, wiki term), the home page recipe, motion, and the wordmark. Read it first.
- `tokens.json`: every color (light "Day" and dark "Night"), type style, spacing, radius, angle and fixed size. `tokens.css` is generated from it by `python3 tools/build_tokens_css.py`; never edit `tokens.css` by hand (and `web/assets/mom-*.css` are generated from it, see below). Run with `--check` in CI.
- `components/bundle.js`, `bundle.css`, `index.d.ts`: the reference components under the `MoM` namespace (Wordmark, Sticker, Spine, LoopBand, StoryCard, ReferenceCard, ThreadCard, ProposalRow, ProvenanceChip, Button, NavPill, LanguageSwitcher, LanguageBanner, WireCard, WikiCard, PullQuote, PlaceholderArt). They are React and define the exact markup and `mom-` class names.
- `components/<Name>/README.md`: when and how to use each component, and which Papyrus data feeds it. `preview.html` shows it rendered.
- `design-system.json`: the index the published design system artifact reads.

- `../figures/`: how to draw diagrams, charts and illustrations. Read `design/figures/README.md` before drawing any figure. Each release publishes the figure design system and the site settings in `design/figures/settings.json` to Papyrus (`papyrus figures publish-design-system`, the `design-system` job in `.github/workflows/deploy.yml`); see "Published to Papyrus at each release" there.

Papyrus renders the public site in Python, not React. Port each component to the site's `web/hooks.py` (or page includes) by emitting the same markup and `mom-` classes, and ship `bundle.css` plus `tokens.css` as the site's stylesheets. Where a component README states an algorithm, such as `PlaceholderArt`'s seeded choice of art, the Python version must give the same result as the JavaScript.

### Published stylesheets are generated, and everything renders at 75% from 600px up

Owner decision (Ryan, 2026-11): on viewports 600px wide and up the whole site renders at 75% of its designed size; phones (narrower than 600px) keep the designed sizes. Each published stylesheet is one generated file holding both versions: `@media (max-width: 599px) { ...the source rules... }` and `@media (min-width: 600px) { ...the same rules with every px scaled by 0.75... }`. The scaled block also sets `html { font-size: 75% }`, which scales every `rem` on the page, including the core `papyrus-home-page.css` (Papyrus's, in rem, not ours to edit) and Papyrus's inline styles.

- Edit the sources, never the generated files: `design/system/tokens.json` (then `python3 tools/build_tokens_css.py`), `design/system/components/bundle.css`, and `web/css-src/site-theme.src.css` (the hand-written site stylesheet; Papyrus publishes only `web/css/` and `web/assets/`, so the source folder is not published).
- Then run `python3 tools/sync_design_assets.py`. It writes `web/assets/mom-tokens.css`, `web/assets/mom-components.css` and `web/css/site-theme.css`. CI runs it with `--check` and fails when a generated file is stale. Never edit those three files by hand.
- Text has a floor in rendered pixels: 18px reading text, 14px interface and card text, 13px micro-labels, set in `tools/scale_css.py` and enforced there and by `features/text-size.feature`; see "Minimum text size" in `design/system/README.md`. Never write a sized text rule that relies on being small.
- Images have one shape (16:9, `--ratio-media`) and heights snapped to `--rhythm` (4px, 3px scaled); see "Images and the vertical rhythm" in `design/system/README.md` before adding an image slot. `features/image-ratio.feature` has browser scenarios; run them with `PLAYWRIGHT_MODULE=<path to playwright> behave features/image-ratio.feature` (they skip without Playwright).
- Write sizes in the sources as designed (phone) sizes in px. Breakpoints are written as designed too; the tool scales them for the wide version. Do not write your own `@media (min-width: 600px)` rule and do not scale sizes by hand.
- To change the scale (Ryan may try 80% or 85%), change `SCALE` (and `PHONE_MAX`) in `tools/scale_css.py` and re-run the sync tool. That is the only place the factor lives. The scaler multiplies `px` numbers (and `rem` numbers in media queries); it leaves unitless numbers, hex colors, comments, strings and `url()` contents alone.
- Not scaled and not ours: sizes in inline `style` attributes the Python hooks emit (the loop band's `translateX(...px)` start offset in `web/mom_components.py`, `--mom-spine-characters`, the component gallery's `size="48px"`) and Papyrus's inline `<style>` blocks' px (the 2px border of the cookie banner). `web/assets/mom.js` moves bands by scroll distance in CSS pixels, which already follows the scaled layout.

### `design/canvas/`: the design artboards

The mockups behind the system, as Claude Design canvas files (`*.dc.html`), indexed by `canvas.json`. Pages in `canvas.json`:

- **Public newsroom** (launch page): the home page. `R10-Magazine.dc.html` ("B1, Magazine first") is the chosen home page. `R10-Clusters`, `R10-Column`, `R10-Explained` and the `R9-*` boards are the alternatives it was chosen over.
- **Final**: `F-Home`, `F-Section`, `F-Leaf` (article with the right-hand spine) and `F-Wiki` (wiki term page) in the final palette.
- **Neutral color**: the current palette. D, Ink blue (`NP-D-Ink-Blue`), won after launch; the B1 layout is unchanged.
- **Color**: the first palette rounds; N2 (pink-led, indigo-navy night) was used until launch and is now history.
- **Winners** and **Brainstorm**: earlier rounds, kept for history. Their wordmark and palette are out of date; do not build from them.

Every board shows Day and Night side by side. When a mockup and the design system disagree, the design system wins.

To change the design, edit these files and republish the artifacts (links in `README.md`), or ask Ryan; do not drift from them silently in the site code.

## Development policy (Ryan, 2026-11-04)

- Develop and verify on a local dev server: `npm run dev` (runs `papyrus-app sync`, then `next dev` on port 3001; it needs a backend's `amplify_outputs.json`, gitignored), or `python3 tools/preview_local.py /tmp/out` for the static publication with no backend. For the seeded console with no AWS, run `npm run dev:preview` in a Papyrus checkout. Do not deploy to see whether something works.
- **Merge** means merging a pull request into `develop`; that is where things are reviewed. `develop` builds nothing in Amplify.
- **Release** means merging `develop` into `main`, which deploys. Aim for once or twice a day, batching what is ready. An extra release needs Ryan's say-so.
- Papyrus version bumps go to this site's `develop` and ship in this site's release. A bump also regenerates `amplify.yml` (it is not hand-written): `npx papyrus-infra print-buildspec --site infra/site.json --app cms-production > amplify.yml`; `features/build-spec.feature` fails when it is stale. A Papyrus release can add a GSI and a deploy can add only one per table, so a site cannot skip a release that adds one.
- Say "merged to develop" or "released" precisely.
- Review over the network: the dev server runs on the M1 Mac and must be reachable from other machines, because Ryan usually reviews from an iPad or another computer. Bind all interfaces and give the Mac's LAN address (`ipconfig getifaddr en0`), never `localhost`: `npm run dev -- --hostname 0.0.0.0`, then `http://<LAN address>:3001`; for the seeded console, `PAPYRUS_PREVIEW_HOSTNAME=0.0.0.0 npm run dev:preview` in a Papyrus checkout, then `http://<LAN address>:3002/newsroom/work`. Do not write the address in the repository. Next 15.5 only warns about `allowedDevOrigins`; a future major version will require it, so add it then (no config change today).

## Languages

A page that exists in more than one language has a language switcher in the bar (and the same list in the full-page menu) and a welcoming banner for a visitor whose browser prefers another language the page exists in. See `design/system/components/LanguageSwitcher/README.md` and `features/language-switcher.feature`. Which languages a page exists in is Papyrus's, not ours (`docs/multilingual-serving.md` in the Papyrus repository): every page has `page.language`, `page.strings`, `page.primary_language`, `page.alternates` (`{tag, name, url}`, primary first, empty when the page exists in one language), `page.link_map` and `page.link_in_language(path)`, and the engine writes `<html lang>`, `hreflang`, `x-default`, the canonical address, `og:locale` and JSON-LD `inLanguage` itself. The language switcher is Papyrus's (`page.language_switcher`, core's component with the `markus-language-*` classes and script; the hook places it in the bar and `design/system/components/bundle.css` styles it). The hooks draw the banner and the menu's list from `page.alternates` and the words from `page.strings`. A language the page does not exist in is never offered, and no other page stands in for it.

The site serves languages through the editorial settings' `languages` (`primary`, `enabled`, `prefixes`, `public`, `slugs`, `segments`). With `public` unset the site serves English only and translations are invisible; setting it is a separate, deliberate step in the newsroom, never a change in this repository (`features/language-not-public.feature`). Other languages live under a URL prefix with the primary's structure (`/es/articulos/<slug>/`, `/zh/文章/...`; the path segments of sections, types and pages are the language's own, from the `languages.segments` table, percent-encoded in URLs; English keeps its addresses, Concepts are at `/es/conceptos/` and `/zh/概念/`, and every old English-segment address under a prefix redirects to its translated one; navigation targets come from `page.link_map`, never from a prefix plus the English path), drafted slugs and Unicode addresses are Papyrus's (`features/language-slugs.feature` covers what the site shows), and the engine renders only the home, section and type listings and Story pages of a language (no authored pages, so Findings, Videos, Conversations, About, Corrections and `llms.txt` exist in the primary language only, Findings, Videos and Conversations have a page in each language (`tools/sync_section_pages.py` writes `web/pages/<name>.<tag>.md` from `web/strings/<tag>.json`; the items are the same References and threads, their text marked `lang` of the primary language under a one-line notice; `features/language-lists.feature`), and a translated page's navigation, menu and footer list every destination, in the language, linking to the English page and marked as leaving the language until the page has a localization in the engine's link map: `features/language-navigation.feature`; Concepts go to the edition's index once a concept page exists in the language, else to `/wiki/`).

The words are one flat file per language in `web/strings/<tag>.json` (`en`, `es-419`, `zh-Hans`; Spanish and Chinese were drafted by a machine and are not native-reviewed). Papyrus requires every key of the primary language's file, plus `language.name`, `home.label`, `listing.pageSuffix`, `site.description`, `site.tagline`, `footer.text`, `section.<name>.label` and `.description` for each listing and `nav.<href>.label` for each navigation link a language keeps, in every language that is public, and refuses to serve a language that lacks one, naming the keys. The hooks read `page.strings`; `web/languages.py` reads the files itself only for the banner (the words of every language the page is offered in), and `translate_chrome` puts the fixed English the engine writes (skip link, share labels, cookie banner, bylines, dates, the empty-list sentence) into the page's language by exact text match until the engine takes a language's strings (PPY-bb4001). A link in a translated page's own words to a page with no localization (`page.link_in_language` says it leaves the language) keeps its destination and gets `lang`/`hreflang` and a Languages icon with a screen-reader name, no parentheses (`languages.localize_links`). See `features/language-chrome.feature` and `features/language-links.feature`.

Tests and the preview run a synthetic multilingual site through Papyrus's own projection (`tools/language_source.py`: a directory source whose Stories carry `language` and `languageGroup` in their front matter, with the editorial settings' `languages` given as JSON); `tests/language_cases.py` builds the case. They need a Papyrus that has `page.alternates` (release 5.111.0 or a checkout of its `develop`).

## Section pages are generated

Each newsroom section has a page (`/security/`, `/science/`, ...). They come from one list and one template: `web/sections.json` (id, label, description of each section, and how many articles, post lines and videos a page shows) and `web/pages/section.template.md`. Never edit `web/pages/sections/*.md` or the `section-*` entries in `pages` and the `*-articles` / `*-posts` entries in `collections` of `web/projection.json`: change the list or the template and run `python3 tools/sync_section_pages.py` (CI runs it with `--check`). The hooks in `web/hooks.py` (`_section_block`, `_section_front`, `_home_groups`) fill in what the engine cannot yet: the page header and counts, and the conversations of a section, which the engine's `threads` include cannot filter by section.

The Reference lists come from `web/pages/reference-list.template.md` the same way: `videos.md`, `findings.md` and each section's `<id>-videos.md` and `<id>-findings.md` (`/<id>/videos/`, `/<id>/findings/`). A list is a lead (the best four References in no section), then, on Videos and Findings only, a block per section (on Findings its best few as rows of cards; on Videos its best `VIDEOS_PER_SECTION` videos, two whole rows of the same card grid, then "More <section> videos…"; nothing on the page scrolls sideways), then one paged stream of the rest, none of it headed. A video the site can play (YouTube, Vimeo) is a click-to-play card everywhere (`reference_card(player=...)`, `assets/mom.js`): its picture is a Play button and no player loads until it is pressed, one player at a time; see `features/video-cards.feature`. `tools/preview_production.py --demo-video-sections` files untagged videos under sections in memory, for looking at the section rows before the data has sections. `_reference_list_page` in `web/hooks.py` draws that from the engine's stock tiles (Phase A, pinned engine 5.95.0: it lifts the lead out of the stream's first page and filters filed References and videos out of the stream and its data files) until Papyrus PPY-a9402d and PPY-2d9715 do it in the engine. A Reference whose section has no page here counts as in no section. The home page ends with a Findings grid (`select="confident" bucket="week"`, accepted References only; `_home_findings` in `web/hooks.py` drops videos until the engine has `notMedium`, which 5.95.0 lacks) that links to `/findings/`; no public page lists a Reference no editor accepted. Test cases for none, some, all, a few and no filed References are built at test time by `tests/reference_cases.py`; `tools/measure_reference_lists.cjs` measures the pages in a browser.

## The name is localized (Ryan, 2026-11-15)

The brand is localized in every language edition: **Machines on Machines** (English), **Máquinas Sobre Máquinas** (`es-419`), **机器论机器** (`zh-Hans`; 论 is the standard "on / treatise on" of Chinese titles, 机器 is "machines"; the Chinese name is a machine proposal pending a native reader). The earlier decision to keep the name in Latin script is reversed. The names are data in `web/strings/<tag>.json`: `site.name`, `brand.lead`, `brand.on`, `seo.defaultImage` and `seo.defaultImageAlt`. Papyrus uses `site.name` for the title suffix, `og:site_name`, the feeds, Markdown twins and structured data (with the other languages' names as `alternateName`, so search engines join the editions), and the hooks draw the wordmark lockup from `brand.lead` and `brand.on` everywhere (masthead pill, site card, spine, footer, loop bands). The English name stays discoverable: `alternateName` and the footer line "Edición en español de Machines on Machines". Change a name by editing the strings file; nothing else names it. The Chinese name is flagged for a native reader; the favicon stays the *ON* mark.

## House rules

- Attribution wording follows Papyrus: bylines, "Reviewed by <name>", author labels "AI" and "Editor". Content pages (articles, posts, wiki) carry no "Drafted by AI" or "Edited by AI" disclaimer: the whole site says it is drafted by AI. Never write the word "desk".
- The palette is Ink blue and stays neutral, like a newspaper: navy (`brand`) is the publication and the only strong color; a cool blue-gray tint (`machine`) marks what machines made or did, a warm gray tint (`human`) what people chose. The one exception is the wordmark's butter-yellow seal (`seal`), which nothing else uses. Color is never the only signal; every chip and badge carries words.
- No thin, high-contrast lines: separate things with fills and space, never hairline borders or rules.
- Every card has an image and a one-sentence blurb. Cards without an image draw `PlaceholderArt`, never a stock photo or a gray box.
- No more than three cards across at a 1280px page width.
- Mission and doctrine are backend data edited in the newsroom, not files the build reads.
- Never run `ampx pipeline-deploy` locally. Deploys go through CI, on a release.
- Behavior changes need tests and a Gherkin scenario in `features/`.
- Code: long, descriptive names instead of comments; comments only for high-level concepts.

## Project planning with Kanbus

Planning lives in the Kanbus board under `project/`, with issue prefix `MOM`. Read [`CONTRIBUTING_AGENT.md`](CONTRIBUTING_AGENT.md) for board commands. Use the Kanbus CLI to create, inspect and update issues and events; do not read or edit their JSON files directly.

Share planning-only changes on `develop`. Keep the branding plan as an epic with ordered tasks, rather than a milestone or behavior stories. Record outstanding design and copy decisions before implementing them. The branding epic is a handoff for Claude to implement and for subsequent review; filing its tasks does not complete or start them.
