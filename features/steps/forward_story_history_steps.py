import base64
import json
from datetime import date
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from behave import then, when
from lxml import html
from PIL import Image, ImageChops

from projection_support import stored_path, story_address
from history_pages import expand_history, site_reader

ROOT = Path(__file__).resolve().parents[2]
FIXTURE = ROOT / "tests/fixtures/forward-spime"


@when("the reader follows the town project article's link to the calibration chart story")
def follow(context):
    context.forward = json.loads((FIXTURE / "fixture.json").read_text())
    target = story_address(context.spime_site, "articles", context.forward["story"]["slug"])
    start = html.parse(context.spime_site / stored_path(story_address(context.spime_site, "articles", "the-town-project")).strip("/") / "index.html")
    assert start.xpath('//a[@href=$target]', target=target)
    context.forward_route = target
    context.forward_page = html.parse(context.spime_site / stored_path(target).strip("/") / "index.html")
    pointers = context.forward_page.xpath('//details[@class="spime"]/@data-spime-url')
    assert len(pointers) == 1 and pointers[0].startswith("/_story-history/"), pointers
    assert not context.forward_page.xpath('//details[@class="spime"]//li'), "the history loads on demand, not inline"
    context.forward_history_files = expand_history(context.forward_page.getroot(), site_reader(context.spime_site))


@then("its published history runs from the latest change back to first publication")
def chronology(context):
    timeline, = context.forward_page.xpath('//details[@class="spime" and @open]')
    summaries = timeline.xpath('./ol/li/details/summary')
    assert len(summaries) == 6
    times = [node.xpath("string(.//time/@datetime)") for node in summaries]
    assert times == sorted(times, reverse=True), times
    assert times[0] == context.forward["story"]["updatedAt"]
    assert times[-1] == context.forward["story"]["publishedAt"]
    assert "First published" in summaries[-1].text_content()
    for summary, number in zip(summaries[:-1], (6, 5, 4, 3, 2)):
        assert f"Version {number}" in summary.text_content()
    assert not timeline.xpath('./ol/li/details[@open]')
    header = context.forward_page.xpath('//header[contains(@class,"mom-article-header")]//time')
    assert [node.get("datetime") for node in header] == [times[-1][:10], times[0]]
    assert [node.text_content() for node in header] == ["December 1, 2026", "December 7, 2026"]
    visible_dates = [date.fromisoformat(instant[:10]) for instant in times]
    assert len(set(visible_dates)) == len(times)
    for node, day in zip(summaries, visible_dates):
        assert node.xpath('string(.//time)') == f"{day:%B} {day.day}, {day.year}"
    private = context.forward["checkpoints"][-1]
    assert private["step"] == "Unpublished working draft" and private["at"][:10] == "2026-12-08"
    assert private["readerUpdatedAt"] == times[0]
    assert "December 8, 2026" not in timeline.text_content()


@then("the reader can see the published byline change")
def byline(context):
    before = context.forward_page.xpath('//section[@class="spime-before"]//dt[text()="Byline"]/following-sibling::dd[1]/text()')
    after = context.forward_page.xpath('//section[@class="spime-after"]//dt[text()="Byline"]/following-sibling::dd[1]/text()')
    by_version = {row["number"]: row["byline"] for row in context.forward["snapshots"]}
    assert before == [by_version[2]] and after == [by_version[3]] and before != after


@then("the historical comparisons show the original upload and its replacement")
def comparison(context):
    encoded = context.forward_page.xpath('//div[@class="spime-comparison"]//img/@src')
    visible = {base64.b64decode(src.split(",", 1)[1]) for src in encoded if src.startswith("data:image/webp;base64,")}
    retained = {(FIXTURE / image["file"]).read_bytes()
                for snapshot in context.forward["snapshots"] for image in snapshot["media"].values()}
    assert len(retained) >= 2 and retained == visible


@then("the current article displays the final published image from the site")
def current_image(context):
    sources = context.forward_page.xpath('//article//img[not(ancestor::details)]/@src')
    final_source, = context.forward["assets"]
    stem = Path(final_source).stem
    found = [urljoin(stored_path(context.forward_route), src) for src in sources if stem in src]   # relative to where the page is stored (`/articles/<id>/`), which is where the renderer counted from
    assert found, sources
    for url in found:
        address = urlsplit(url)
        assert not address.netloc and address.path.startswith("/assets/")
        with Image.open(context.spime_site / address.path.lstrip("/")) as rendition, Image.open(FIXTURE / context.forward["assets"][final_source]) as uploaded:
            assert rendition.size == uploaded.size
            assert ImageChops.difference(rendition.convert("RGB"), uploaded.convert("RGB")).getbbox() is None
    body = context.forward_page.xpath('string(//div[@class="mom-article-body"])')
    assert "The reference sensor stayed at 21 °C throughout the warm-up." in body


@then("the local site's public files omit the private editorial record")
def private_history(context):
    marker = b"CALIBRATION-PRIVATE-37"
    assert marker in (FIXTURE / "fixture.json").read_bytes()
    assert not tuple(context.spime_site.rglob("fixture.json"))
    for path in context.spime_site.rglob("*"):
        if path.is_file() and path.suffix in {".html", ".md", ".xml", ".json", ".txt"}:
            assert marker not in path.read_bytes(), path.relative_to(context.spime_site)
