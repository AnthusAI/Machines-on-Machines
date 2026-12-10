// Measure a section page as a browser draws it: the site title card, the side column (the conversations rail), the article, video and post cards, and the prominence
// rows (Papyrus epic PPY-3c4b68). Prints JSON.
//
//     node tools/measure_section_page.cjs http://127.0.0.1:8000 /security/ 1920
//
// `rows` has one record per prominence row (`.papyrus-row`): its pattern (lead, feature, solo or stream), how many columns it is across, whether its cards fill every
// column with no hole, whether its anchor (the lead or feature card) spans the columns and rows the pattern says, and the pictures of its cards. `images` has the height of
// every content picture on the page, with the rhythm unit it should be a multiple of (the designed 4px, which the 75% scale turns into 3px).
//
// Needs the `playwright` package (set PLAYWRIGHT_MODULE to its path). Used by features/section-pages.feature and features/prominence.feature, whose browser scenarios skip
// themselves without it.
const playwright = require(process.env.PLAYWRIGHT_MODULE || "playwright");
const [origin, route, width] = process.argv.slice(2);

function measure() {
  const box = (element) => {
    const found = element.getBoundingClientRect();
    return { left: found.left, top: found.top + scrollY, right: found.right, bottom: found.bottom + scrollY, width: found.width, height: found.height };
  };
  const shown = (element) => getComputedStyle(element).display !== "none" && element.getBoundingClientRect().width > 0;
  const sticker = document.querySelector(".mom-home-card .mom-sticker");
  const sideBoxes = [...document.querySelectorAll(".mom-home-rail *, .mom-home-purpose")].filter(shown).map(box);
  const lead = document.querySelector(".mom-home-lead > a");
  const rows = (boxes) => {
    const tops = [];
    for (const found of boxes) if (!tops.some((top) => Math.abs(top - found.top) < 40)) tops.push(found.top);
    return tops.sort((a, b) => a - b).map((top) => boxes.filter((found) => Math.abs(found.top - top) < 40).length);
  };
  const cardsOf = (selector, imageSelector = ".mom-card-image") => [...document.querySelectorAll(selector)].filter(shown).map((card) => ({ card: box(card), image: box(card.querySelector(imageSelector)) }));
  const rhythmProbe = document.createElement("div");
  rhythmProbe.style.cssText = "position:absolute;visibility:hidden;width:var(--rhythm)";
  document.body.appendChild(rhythmProbe);
  const rhythm = rhythmProbe.getBoundingClientRect().width;
  rhythmProbe.remove();
  // The minimum cards of the rows are the cards a reader compares: a lead and a feature are larger by design
  const minimum = (scope) => cardsOf(`${scope} .papyrus-slot[data-tier="minimum"] > a`);
  const articles = minimum(".mom-sf-cards");
  const posts = [...cardsOf(".mom-sf-post-grid > a"), ...minimum(".mom-sf-posts")];
  const videos = [...document.querySelectorAll(".mom-sf-videos .home-page-grid > li")].filter(shown).map(box);
  const prominenceRows = [...document.querySelectorAll(".papyrus-row")].filter(shown).map((row) => {
    const style = getComputedStyle(row);
    const tracks = style.gridTemplateColumns.split(" ").length;
    const rect = box(row);
    const gap = parseFloat(style.columnGap) || 0;
    const track = (rect.width - gap * (tracks - 1)) / tracks;
    const slots = [...row.children].map((slot) => ({ tier: slot.dataset.tier, ...box(slot) }));
    const covered = Array.from({ length: tracks }, (_, index) => {
      const from = rect.left + index * (track + gap);
      return slots.some((slot) => slot.left < from + track - 1 && slot.right > from + 1);
    });
    const pattern = (row.className.match(/papyrus-row--(\w+)/) || [])[1];
    const anchor = slots[0];
    const spans = (found) => Math.round((found.width + gap) / (track + gap));
    const stacked = slots.slice(1);
    return {
      pattern, tracks, tiers: slots.map((slot) => slot.tier), cards: slots.length, fills: covered.every(Boolean),
      anchorSpans: anchor ? spans(anchor) : 0,
      anchorCoversStack: pattern === "lead" && stacked.length > 0 ? anchor.top <= stacked[0].top + 1 && anchor.bottom >= stacked[stacked.length - 1].top : null,
      left: rect.left, right: rect.right, track, gap,
      edge: slots.length ? { left: Math.min(...slots.map((slot) => slot.left)), right: Math.max(...slots.map((slot) => slot.right)) } : null,
      images: [...row.querySelectorAll(".mom-card-image:not(.mom-card-image-square)")].filter(shown).map(box),
    };
  });
  const images = [...document.querySelectorAll(".papyrus-slot .mom-card-image:not(.mom-card-image-square)")].filter(shown).map(box);
  return {
    columns: Number(getComputedStyle(document.body).getPropertyValue("--mom-cols")) || 3,
    rhythm,
    sticker: sticker ? box(sticker) : null,
    sideBoxes,
    lead: lead ? { card: box(lead), image: box(lead.querySelector(".mom-card-image")) } : null,
    articles, posts,
    articleRows: rows(articles.map((found) => found.card)),
    postRows: rows(posts.map((found) => found.card)),
    videoRows: rows(videos),
    videoWidths: videos.map((found) => found.width),
    rows: prominenceRows,
    images,
    horizontalScroll: document.documentElement.scrollWidth > innerWidth + 1,
  };
}

(async () => {
  const browser = await playwright.chromium.launch();
  const page = await (await browser.newContext({ viewport: { width: Number(width), height: 1000 } })).newPage();
  await page.goto(origin + route, { waitUntil: "load" });
  await page.waitForTimeout(200);
  console.log(JSON.stringify(await page.evaluate(measure)));
  await browser.close();
})();
