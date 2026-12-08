import sys
import tempfile
from pathlib import Path

from behave import given, then, when
from lxml import html

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from preview_spimes import project_controlled_stories


@given("a local Machines on Machines edition with a corrected article and a corrected post")
def edition(context):
    work = tempfile.TemporaryDirectory()
    context.add_cleanup(work.cleanup)
    context.spime_site = Path(work.name)
    project_controlled_stories(context.spime_site)


@when("a reader opens each story in that edition")
def stories(context):
    context.spime_pages = [html.parse(context.spime_site / route / "index.html")
                           for route in ("articles/the-town-project", "posts/the-budget-notice")]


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
    context.spime_post = (context.spime_site / "posts/the-budget-notice/index.html").read_text()


@then("the dated correction remains visible and the former amount and picture are withheld")
def withdrawn(context):
    assert 'href="#spime-budget-correction"' not in context.spime_post
    for text in ("Historical material withheld.", "December 8, 2026", "Version 6"):
        assert text in context.spime_post
    for text in ("$1.5 million", "data:image/webp", "Earlier budget notice"):
        assert text not in context.spime_post
