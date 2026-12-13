import sys
import tempfile
from pathlib import Path

from behave import given, then, when
from lxml import html

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from preview_spimes import project_controlled_stories

from projection_support import stored_path, story_address
from history_pages import expand_history, files_reader, site_reader


@given("a local Machines on Machines edition with a corrected article and a corrected post")
def edition(context):
    work = tempfile.TemporaryDirectory()
    context.add_cleanup(work.cleanup)
    context.spime_site = Path(work.name)
    project_controlled_stories(context.spime_site)


@when("a reader opens each story in that edition")
def stories(context):
    context.spime_pages = []
    for base, slug in (("articles", "the-town-project"), ("posts", "the-budget-notice")):
        page = html.parse(context.spime_site / stored_path(story_address(context.spime_site, base, slug)).strip("/") / "index.html")
        pointers = page.xpath('//details[@class="spime"]/@data-spime-url')
        assert len(pointers) == 1 and pointers[0].startswith("/_story-history/"), pointers
        assert not page.xpath('//details[@class="spime"]//li'), "the history loads on demand, not inline"
        expand_history(page.getroot(), site_reader(context.spime_site))
        context.spime_pages.append(page)


@then("the header shows original publication followed by the public editorial update")
def dates(context):
    for page in context.spime_pages:
        dates = page.xpath('//header[contains(@class,"mom-article-header")]//time')
        assert [node.text_content() for node in dates] == ["December 1, 2026", "December 8, 2026"]
        assert page.xpath('//header//strong/time[1]') and dates[-1].get("class") == "spime-updated-date"


@then("the open history lets the reader inspect the old and corrected amounts and pictures")
def diff(context):
    for page in context.spime_pages:
        assert page.xpath('//details[@open]//details[@id="spime-budget-correction" and not(@open)]')
    page = context.spime_pages[0]
    detail = page.xpath('//details[@id="spime-budget-correction"]')[0].text_content()
    assert "Before · Version 6" in detail and "After · Version 7" in detail
    assert "Version 12" not in detail and "Version 13" not in detail
    assert page.xpath('//section[@class="spime-before"]//strong[text()="$1.5 million"]')
    assert page.xpath('//section[@class="spime-after"]//strong[text()="$150,000"]')
    assert len(page.xpath('//div[@class="spime-comparison"]//img[starts-with(@src,"data:image/webp;base64,")]')) == 2


@when("a reader opens the post whose source material was suppressed")
def post(context):
    page = html.parse(context.spime_site / stored_path(story_address(context.spime_site, "posts", "the-budget-notice")).strip("/") / "index.html")
    expand_history(page.getroot(), site_reader(context.spime_site))
    context.spime_post = html.tostring(page, encoding="unicode")
    history = context.spime_site / "_story-history"
    context.spime_post_files = "".join(path.read_text() for path in history.rglob("*.json"))


@then("the dated correction remains visible and the former amount and picture are withheld")
def withdrawn(context):
    assert 'href="#spime-budget-correction"' not in context.spime_post
    for text in ("Historical material withheld.", "December 8, 2026", "Version 6"):
        assert text in context.spime_post
    for text in ("$1.5 million", "data:image/webp", "Earlier budget notice"):
        assert text not in context.spime_post


@given("a retained development revision with a gap before it")
def retained_development(context):
    from papyrus_content.projection.spimes import PublicActor, PublicEvent, PublicStorySpime, SpimeVersion

    developed = "2026-12-01T09:00:00Z"
    published = "2026-12-01T12:00:00Z"
    version = SpimeVersion(None, "Town budget", "The council approved the budget.")
    events = (
        PublicEvent("first_publication", published, "published", PublicActor("unrecorded")),
        PublicEvent("revision_saved", developed, "draft", PublicActor("unrecorded"), after=version),
    )
    context.development_history = PublicStorySpime(published, None, events, None, development_incomplete=True, full_history=True)


@when('the site renders Full story history in "{language}"')
def render_localized_history(context, language):
    import json

    from papyrus_content.markus_renderer.convert import convert_text_in_process
    from papyrus_content.projection.standard.spimes import SpimePresentation

    strings = json.loads((Path(__file__).resolve().parents[2] / "web" / "strings" / f"{language}.json").read_text())
    presentation = SpimePresentation(lambda: context.development_history, convert_text_in_process, strings, language, "", language,
                                     directory="_story-history/localized/")
    history = html.fromstring(presentation.render())
    expand_history(history, files_reader(presentation.files))
    context.localized_history = history


@then('the collapsed history shows "{revision}" and "{gap}"')
def localized_collapsed_history(context, revision, gap):
    history = context.localized_history
    assert history.tag == "details" and "open" not in history.attrib
    assert history.xpath("./ol/li/details[not(@open)]")
    assert revision in history.text_content()
    assert gap in history.text_content()
