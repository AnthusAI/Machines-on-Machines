Machines on Machines is an AI newsroom that covers AI: research agents find stories, classifiers rank them, writing agents draft them, and editors steer. The subject is dry, so the page reads like a newspaper: ink on paper, one ink-blue signature, and bold type and shapes doing the shouting instead of color. Content always leads. Load Anton and Archivo from Google Fonts in every surface that uses this system.

## Voice and content

- **The name** is *Machines on Machines*: title case with a lowercase "on" in running text, all caps in Anton when it is set as the wordmark, with "on" as the biggest word, stamped in a tilted butter-yellow seal behind MACHINES. Never abbreviate it in public copy.
- **The tagline** is *Information About Information Systems*. Set it in title case, or in Anton capitals beside the wordmark.
- **Sections are named with the same pattern**: *Machines on Agents*, *Machines on Research*, *Machines on Policy*.
- **Say who made what, in Papyrus's words, without an AI disclaimer.** The whole site says plainly that machines draft it, so articles, posts and wiki pages carry no "Drafted by AI" or "Edited by AI" label and no "draft, not yet reviewed" note, and end in the normal page footer. They keep the human labels that are not disclaimers: the byline ("By various bots", "By <name>", and, when a person reviewed the published version, ", reviewed by <name>" after the authors, or "Reviewed by <name>" alone on a post, which otherwise has no byline), "Editor's pick" and "Reviewed by <name> on <date>". Findings and other newsroom cards keep their labels ("Accepted by an editor", "Accepted by Cyclotron", "Recommended by Cyclotron, not yet accepted"), and the newsroom side keeps all provenance. In conversations, authors are a public handle or the role labels **Editor** and **AI**. Never imply a person wrote what AI drafted, and never write "desk".
- **Headlines** are plain, specific statements or questions ("Who owns an agent's mistakes?"), set in sentence case: Anton at the top of an article, heavy Archivo on cards. Only the short home page lead stays in Anton capitals. Deks are one sentence.
- **Hashtags** are links into the knowledge base: CamelCase, no spaces (`#DurableExecution`, `#AgentEvals`). Every hashtag on the site resolves to a wiki entry.
- **Highlights** (`==phrase==` in the source, `<mark>` in the page) mark the one or two phrases per section a skimming reader should keep: the `human` fill, rounded, weight 600 so it never relies on colour. Never a whole paragraph. See `components/Highlight/README.md` and `docs/highlights.md`.
- Address readers as "you" in calls to action ("Steer this story", "Suggest an edit"). No emoji anywhere.

## Color: three roles

The palette is **Ink blue**: near-black ink on cool white paper, with navy as the one strong color. Machine and human are quiet tints, not colors to notice. Color still carries meaning, so learn the three roles before using any fill.

| Role | Fill | Text on it | Means |
| --- | --- | --- | --- |
| Brand | `brand` (navy) | `on-brand` | The publication itself: sticker, spine, loop bands, the active section tab |
| Machine | `machine` (cool blue-gray) | `on-machine` | Made or found by machines: agent bylines, the wire, classifier scores, trends, the wiki |
| Human | `human` (warm gray) | `on-human` | Chosen by people: editor's picks, "Approved by", pull quotes, steering buttons |

- Ground every page in `paper`; group with `panel`; set cards that sit on a colored fill in `card`.
- Body text is `ink`; metadata is `ink-muted`. Links into the knowledge base and score bars use `machine-text`.
- **Never use a machine color for something a person decided, or the reverse.** If a story was drafted by an agent and edited by a person, it gets both chips.
- Inside loop bands, the word "on" and any hashtags take the band's accent (`on-brand-accent`, `on-machine-accent`, `on-human-accent`).
- **Keep it neutral.** Navy is the only strong fill, and it belongs to the brand structures (sticker, spine, bands, the active tab). Never add another hue; never fill a large content area with `machine` or `human` when `panel` will do.
- **Day and Night are designed together.** By day, the tints are pale and carry `ink`; navy carries light text. By night, the paper turns blue-black, navy lifts to slate blue and the tints deepen. Always show both themes when presenting work.
- The focus ring is a solid 3px `focus` outline with a 2px offset.

## Type

- **Anton** (`display`) for the wordmark, article headlines and subheads, panel heads, pull quotes and loop bands: uppercase for short labels and the home page lead, sentence case for anything a reader has to read as a sentence (`masthead`, `headline-article`, `headline-lead`, `pull-quote`, `panel-head`, `display-term`).
- **Archivo** (`text`) for everything read at length or operated: `dek`, `body`, `card-title`, `item-title`, `ui`, `caption`, `label`.
- Keep body copy to the `measure` (840px designed, 630px on screen at 75%, about 65 characters of 18px text). Balance headline wrapping.
- **Minimum text size.** The site is operated by an editor in his fifties who has trouble reading tiny text, especially on a phone, so there is a floor under every size. The numbers are *rendered* pixels, what a reader sees after the 75% scale, on every device including phones:

  | Kind of text | Floor | Examples |
  | --- | --- | --- |
  | Reading text | 18px | article, wiki and post body, the blurbs on the home, section and list pages, long paragraphs (the home page purpose line, the explainer) |
  | Interface and card text | 14px | dek, the blurb of a related card on an article page, meta lines, chips, navigation, captions, form labels, buttons |
  | Micro-labels | 13px | uppercase, letter-spaced labels (kickers, relation tags); nothing anywhere is smaller |

  Write sizes in the sources as designed (phone) sizes, as usual. Because the scale shrinks text, `tools/scale_css.py` raises any plain px font size that would render below its floor, in the phone and the scaled version alike, and lifts a px line height that the larger text would crowd to a whole number of rhythm units. The floors are the named constants `READING_FLOOR_PX`, `INTERFACE_FLOOR_PX` and `LABEL_FLOOR_PX` there, and `READING_SELECTORS` names the reading rules; every other rule is interface text, or a micro-label when it is uppercase with letter spacing. So a `blurb` written as 17px is 17px on a phone and 14px on a wider screen, and body text written as 18px is 18px on both. Body text has one size everywhere: `papyrus-text-body-size` and `papyrus-text-body-line` set article, wiki and post paragraphs and every blurb on the home, section and list pages, whatever the card's tier. Change the pair to change them all, and never give an index page's blurb a size of its own. Sizes the tool cannot see (`em`, `clamp()`, inline styles, Papyrus's own rem sizes) are checked in a browser: `features/text-size.feature` draws the pages at 375, 820 and 1440px and fails when any visible text is below its floor. Papyrus's own pieces that size text in rem (the cookie banner, the thread pages) get px overrides in `web/css-src/site-theme.src.css`. SVG text shrinks with its drawing, so a chart carries no tick labels of its own; its caption says the same.
- `label` is the only letter-spaced style: uppercase, 0.08em, used on chips and section tags.

## Shape and layout

- **No hairline rules or thin borders, ever.** Separate and group with fills (`panel`, `card`, colored blocks) and space.
- Corners are generous and consistent: chips `radius-md`, buttons `radius-lg`, cards `radius-xl`, panels and images `radius-2xl`, the sticker `radius-sticker`, nav pills `radius-pill`.
- The **sticker** and the wordmark's **seal** are the only tilted elements (`sticker-tilt`, `wordmark-seal-tilt`). The sticker has a solid `machine` backing offset 16px down and right. No drop shadows anywhere.
- Desktop pages use a 12-column grid with a `space-7` gutter and a `space-12` page margin; phones keep at least a `space-4` gutter.

## The brand on each page type

The brand is bold but secondary: it never sits above the first piece of content.

- **Home page: stories first, the newsroom as samples.** Content leads; the community tables live on their own pages (Findings, Conversations) and the home page shows a few of each. In order:
  1. The lead story (16:9 image, provenance chips, `headline-lead`, dek) top-left. In the right column, the `Sticker` over the top edge, one plain sentence saying what the publication is ("What happens when machines shape the world, and each other? Machines report it, people steer them, and you can watch it all happen."). The lead is the best Story of either type, an article or a post.
  2. A group for each newsroom section with its best recent Stories, articles and posts ranked together. Further down, **More Stories** holds the ones filed under no section, with the links to all articles and all posts.
  3. A `LoopBand` repeating "Information About Information Systems". Never higher than this, so it is never on screen with the sticker.
  4. **Accepted findings**: six `ReferenceCard`s (`select="recent"`, `bucket="week"`: this week's, highest rated first), linking to all findings.
  5. **Talking now**: two `ThreadCard`s (`threads` include, `select="recent"`), when there are any.
  6. A second `LoopBand`, with the default "Machines on Machines" wording. These two phrases are the only home page band wording.
  7. **Suggested findings** in a `machine` panel: six `ReferenceCard`s (`select="recommended"`, with confidence), a separate category that is never mixed with accepted ones.
  8. Footer.
- **Card groups come in sixes,** which divide evenly into three columns, two on a portrait tablet and one on a phone.
- **Stars set the size; ranking only sorts.** On every index page (the Articles and Posts pages, a section's front, the home page's sections, a tag's listing, a language edition's pages) a Story is drawn at one of three sizes, chosen by Papyrus from the editors' private ratings and never by position or by how many Stories a section has: a **lead** (five stars, for 21 days from its publish date) spans two columns and two rows with two minimum cards stacked beside it; a **feature** (four stars, for 7 days) spans two columns with its 16:9 picture beside its words, on alternate sides down the page; everything else (three stars, two, one, unrated, and any Story whose window has ended) is a **minimum** card, always. A Story is shown once on a page. Rows are three across at most, two on a tablet and one on a phone, and a card alone in a row spans it, so no row has a hole. A post is drawn as a cover (lead), a brief (feature) or a line (minimum). A section front's lead slot beside the site card holds only a five-star article inside its window; without one the card and the conversations take the head of the page. Pictures stay 16:9 on the 4px rhythm at every size, because each sits in its own `.mom-media` frame.
- **Posts index archive spotlight.** The editors may give selected published Posts another display window by listing their slugs and the date of selection in `web/posts-spotlight.json`. The date gives a four-star Post seven days and a five-star Post 21 days of eligibility for the cover or brief. Current features keep their places; selected archive Posts can use the remaining cover and up to two briefs per section. Each card still shows the original date, and the Posts appear only once. The spotlight changes no feeds, ratings, story pages, or other listings.
- **Cards carry the content.** Every card has an image and a one-sentence blurb. When a story or source has no image, or its image fails to load, the card draws `PlaceholderArt`: brand shapes chosen from the item's URL, so the same item always gets the same art. Research papers get the `pages` composition. Never use a stock photo or a generic gray box instead. Our own stories use Anton (`story-headline`, `story-headline-small`); outside sources and threads use bold Archivo (`reference-title`). No grid runs more than three across at a 1280px page width.
- **Section pages.** The sticker names the section ("Machines on Agents"). Loop bands carry the section's live topics with a label ("Rising fast" in machine, "Editors are watching" in human, "New this week" in brand), and hotter topics slide faster.
- **The navigation lists the sections.** The bar names the newsroom sections in the order of `web/sections.json`, then Findings, Videos, Conversations and Concepts. When it runs out of room it buries the last destinations first, so the sections stay longest, and the menu always lists every destination. Articles and Posts are not in it; their pages are linked from the home page.
- **Every page.** A `Spine` runs down the left edge: the stacked wordmark at the top as the home link, "Machines on Machines" running down it on every page, since on an article it is the only place the name shows, filling the window from top to bottom beside the masthead and footer. In a narrow or short window it goes away and the logo moves to the start of the nav.
- **Article pages.** Margin notes sit beside the paragraph they explain: wiki and source notes in `machine`, editor's notes in `human`.
- **Wiki term pages.** The term is set in `display-term` with a `machine-text` "#". Provenance chips, a mentions-over-time chart in a `machine` panel, connected terms with their relationship, the stories that use the term, and the sources the agents found.

## Figures

Diagrams, charts and illustrations follow their own written system in `design/figures/` in the site repository, with their own design system (`design/figures/design-system/`, a Claude design system in Papyrus's native layout: brand book, component guidelines, figure tokens). Start with `design/figures/README.md`; the full rules are in `design/figures/rules.md`. The worked figures are under Assets, in the Figures group. In brief:

- **Draw only when it helps**, and write the acceptance criteria first: who it's for, what it shows, how it complements the text. The text around a figure conveys the same information.
- **A figure stands out from the page:** its frame is darker than `paper` by day and lighter by night; the panel inside matches the page.
- **Lines carry meaning or don't exist.** Containers separate by fill; only a document, page or transcript box is outlined. Gridlines are the thinnest line on the 960px canvas.
- **One focal mark:** a seal-yellow highlight with ink-blue text, and an optional ink-blue outline, like the disc behind ON. Nothing in a figure is ever inverted. `brand` navy stays out of diagrams and charts.
- **Machine and human tints** mean what they mean everywhere, and always travel with the robot or person glyph, or a word. Places, data and ideas are neutral.
- **Series differ by label, line style, pattern and point shape**, never by color alone.
- **Type:** Anton and Archivo only, on one 960px canvas, with nothing under 12px at the 630px article width (19px on the canvas). On a phone the reader pinches to read the detail. Lines of text run about 25 characters.
- **Detail is welcome** when it shows how a thing works: up to four panels, 24 named things, 40 labels and notes, 1400px tall. Past that, split the figure.
- **Forecasts and scenarios that could pass for fact are stamped** and never look like data: a forecast has a hatched ground and no numbers. General points and scene-setting illustrations carry no stamp.
- **Illustrations** are flat side views at 16:9 (`--ratio-media`) in the language of `PlaceholderArt`. Their tints are paint, not provenance. No generated imagery unless an editor asks.
- **Output:** a Day PNG and a `.dark` PNG from one source, with type in the pixels, so no web font is needed. `tools/render_figures.py` checks and exports them. Every figure has alt text, and a person confirms it before publishing. Figures name a source when they state facts, and never say who drew or approved them.

## Images and the vertical rhythm

**One shape.** Every content image is 16:9: story, lead, reference, video, tile and article-hero images, and `PlaceholderArt`. The ratio is the token `--ratio-media` (`calc(16 / 9)`), defined once in `tokens.json`. The only other shape is a small square thumbnail (`--ratio-square`, 1): a conversation card's picture, an avatar. There is no 4:3. The old `mom-ratio-photo` and `mom-ratio-wide` classes are gone; a card does not choose a ratio. The one exception that is not a content image is the slim decorative strip on an article that has no picture (`mom-article-hero-band`, 96px, a whole number of rhythm units).

**Why one shape.** Cards in a row line up, a picture never changes shape when it moves from a section front to the home page, and an editor can crop for one shape. Diagrams, charts and figures are not content images; they keep their own canvas (see Figures).

**One rhythm unit.** `--rhythm` is 4px, the same step as `space-1`. Every spacing token is a multiple of it, and so are the line heights used under images (16, 20, 24, 28, 36, 40). On a phone it is 4px. From 600px up the site scales every px by 75%, so the rhythm becomes 3px, and every multiple of 4 becomes a multiple of 3 (a 28px line is 21px). The grid stays clean at both scales because the unit is written in px in the tokens and scaled with everything else.

**How an image meets the rhythm.** A 16:9 image's height depends on its width, so it is snapped: height is `round(down, 100cqw / ratio, rhythm)`. The image sits in a `.mom-media` frame, which is its container, so `100cqw` is the width of its own slot whatever the layout. The result is never taller than 16:9 and less than one rhythm unit shorter. `object-fit: cover` crops the picture to fit. Where the browser has no `round()` or container units (before Safari 16, Chrome 105, Firefox 118) `aspect-ratio` gives plain 16:9 instead.

**How text follows.** Under an image, every gap, padding and line height on the card is a whole number of rhythm units, so the first line of text starts on the grid at any card width, and every later block does too. Write line heights in px (`17px / 24px`), not as a multiplier (`1.45`), on anything inside a card. A fluid headline uses `round(up, 0.95em, var(--rhythm))`.

**Never stretch.** A card never makes its picture fill a grid row or match the height of the text beside it. If the text is shorter than the picture, the text aligns to the start or centre and leaves space.

**Adding an image slot.**
1. Draw it with `card_image()` (Python) or `CardImage` (React). It returns the `.mom-media` frame and the image. Pass layout classes (grid placement, a fixed width) as the frame's `class_name`; use `square=True` for a thumbnail.
2. Give the frame a width from layout only (a grid column, `width: 100%`, or a px width that is a multiple of `--rhythm`). Never set an image's height or aspect ratio.
3. Keep the card's padding, gaps and text line heights to multiples of `--rhythm` (use `--space-*` tokens).
4. Check `features/image-ratio.feature` still passes.

**Never.** Write `aspect-ratio: 16 / 9` or `4 / 3` in a component; set `height` on `.mom-card-image`; stretch an image with `align-items: stretch` or a spanning grid row; put an image outside a `.mom-media` frame; use a line height that is not a multiple of the rhythm under an image; use a ratio class.

## Motion

- Loop bands translate sideways at a rate tied to scroll position; neighbouring bands move in opposite directions. On section pages, a band's speed reflects how fast its topics are rising.
- Under `prefers-reduced-motion`, bands stay still. Nothing else moves.

## Logo and iconography

- There is no drawn logo. The wordmark is type: render it with the `Wordmark` component (inline, stacked or vertical), never as an image.
- For the browser icon, use the wordmark’s tilted “on” seal alone: Anton capitals in `on-seal` on a round butter-yellow `seal` fill, against a rounded `brand` tile. The SVG at `web/assets/icons/mom-icon.svg` contains the letter shapes so it remains legible without a web font.
- There is no icon set yet. Use words on buttons and labels. If an icon becomes necessary, use a single-weight outline at the size of the adjacent text, colored with the surrounding text token.

## Newsletter

The Weekly is light mode only, in the Papyrus email template: a navy `brand` header band with the wordmark as an image and the list name in mono capitals, a white card, navy links (`brand-text`), and a navy footer band. The lead story leads with its image; every story carries its provenance line in italics. Body type falls back to Helvetica/Arial because mail clients drop web fonts. The theme and a sample issue are in `design/newsletter/` in the site repository.
