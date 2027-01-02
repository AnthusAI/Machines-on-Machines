// Print, as JSON, the font size and line height of an article's paragraphs and of every visible blurb on an index page, as a browser draws them.
//
//     node tools/measure_body_text.cjs http://127.0.0.1:8000 /articles/ /field-notes/<id>/<slug>/ 1280
//
// Needs the `playwright` package (set PLAYWRIGHT_MODULE to its path). Used by features/body-text-size.feature, which skips itself without Playwright.
const playwright = require(process.env.PLAYWRIGHT_MODULE || "playwright");
const [origin, indexRoute, articleRoute, width] = process.argv.slice(2);

const visibleTextStyles = (selector) =>
  [...document.querySelectorAll(selector)]
    .filter((element) => element.getBoundingClientRect().width > 0 && element.textContent.trim())
    .map((element) => {
      const style = getComputedStyle(element);
      return { className: element.className, fontSize: style.fontSize, lineHeight: style.lineHeight };
    });

(async () => {
  const browser = await playwright.chromium.launch();
  const page = await browser.newPage({ viewport: { width: Number(width), height: 900 } });
  await page.goto(origin + articleRoute, { waitUntil: "load" });
  const [articleText] = await page.evaluate(visibleTextStyles, ".mom-article-body p:not([class])");
  await page.goto(origin + indexRoute, { waitUntil: "load" });
  const blurbs = await page.evaluate(visibleTextStyles, "main :is(.mom-blurb, .rh-brief-blurb, .mom-reference-card-summary, .home-page-excerpt)");
  await browser.close();
  console.log(JSON.stringify({ articleText, blurbs }));
})().catch((error) => {
  console.error(error);
  process.exit(1);
});
