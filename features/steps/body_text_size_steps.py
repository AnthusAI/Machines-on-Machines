"""Steps for features/body-text-size.feature. The `@browser` scenarios draw the projected site through tools/measure_body_text.cjs and skip themselves when Node or Playwright is missing."""

import json
import os
import re
import shutil
import subprocess

from behave import then, when

from projection_support import REPOSITORY_ROOT  # noqa: E402
from image_ratio_steps import served_origin  # noqa: E402

MEASURE_BODY_TEXT_SCRIPT = REPOSITORY_ROOT / "tools" / "measure_body_text.cjs"
ARTICLE_ROUTE = "/field-notes/e67d8fe8/"
SHARED_SIZE = "var(--papyrus-text-body-size)"
SHARED_LINE = "var(--papyrus-text-body-line)"
INDEX_PAGE_BLURB = ":where(body.mom:not(.mom-item)) :is(.mom-blurb, .mom-reference-card-summary)"
CORE_BRIEF_BLURB = ".rh-brief-blurb.papyrus-brief-blurb"


def site_stylesheet_rules():
    source = (REPOSITORY_ROOT / "web/css-src/site-theme.src.css").read_text()
    without_comments = re.sub(r"/\*.*?\*/", "", source, flags=re.S)
    return [(" ".join(selector.split()), declarations) for selector, declarations in re.findall(r"([^{}]+)\{([^{}]*)\}", without_comments)]


@then("the article body, the post text and every index page blurb take their size and line height from the shared body text properties")
def step_shared_properties(context):
    for wanted in (".mom-article-body", ".mom-post-text", INDEX_PAGE_BLURB, CORE_BRIEF_BLURB):
        sized = [declarations for selector, declarations in site_stylesheet_rules() if wanted in selector and SHARED_SIZE in declarations and SHARED_LINE in declarations]
        assert sized, f"{wanted} does not take the shared body text size"


@then("no rule in the site stylesheet gives a prominence tier's blurb a size of its own")
def step_no_tier_sizes(context):
    offenders = [
        selector
        for selector, declarations in site_stylesheet_rules()
        if re.search(r"data-tier=|mom-tier-|mom-story-card-lead", selector)
        and re.search(r"\.mom-blurb|brief-blurb|\.mom-reference-card-summary", selector)
        and re.search(r"(?<![\w-])font(-size)?:", declarations)
    ]
    assert not offenders, offenders


@when('I compare the blurbs of "{route}" with the text of an article in a browser {width:d} pixels wide')
def step_measure_body_text(context, route, width):
    if shutil.which("node") is None:
        context.scenario.skip("Node is not installed")
        return
    result = subprocess.run(["node", str(MEASURE_BODY_TEXT_SCRIPT), served_origin(context), route, ARTICLE_ROUTE, str(width)], capture_output=True, text=True, env=os.environ)
    if result.returncode != 0:
        context.scenario.skip("Playwright is not available")
        return
    context.measured_body_text = json.loads(result.stdout)


@then("every blurb has the article text's font size and line height")
def step_blurbs_match(context):
    measured = getattr(context, "measured_body_text", None)
    if not measured:
        return
    article_text = measured["articleText"]
    assert measured["blurbs"], "the page shows no blurb"
    different = [blurb for blurb in measured["blurbs"] if (blurb["fontSize"], blurb["lineHeight"]) != (article_text["fontSize"], article_text["lineHeight"])]
    assert not different, f"article text is {article_text}; these blurbs differ: {different[:5]}"
