"""Steps for features/prominence.feature: the site projected with the editors' private star ratings (tests/project_with_stars.py)."""

import atexit
import re
import shutil
import tempfile
from datetime import date, timedelta
from pathlib import Path

from behave import given, then

from preview_local import CONTENT_DIRECTORY, project_fixture_site
from projection_support import page_text
from sectioned_page_steps import _section, _sections

SLUG = re.compile(r"[^a-z0-9]+")


def _slug(title):
    return SLUG.sub("-", title.lower()).strip("-")


def _write(content: Path, row) -> str:
    stamp = (date.today() - timedelta(days=int(row["age in days"]))).isoformat()
    path = content / row["section"] / f"{_slug(row['story'])}.md"
    path.write_text(
        f"---\ntype: {row['kind']}\ntitle: {row['story']}\ndek: A fictional dek for {row['story']}.\ndate: {stamp}\nupdated: {stamp}\nauthors: [Sam Rivera]\ntags: [Machines]\n---\n\nA fictional body.\n",
        encoding="utf-8",
    )
    return f"{row['section']}/{path.name}"


_PROJECTED: dict = {}


def _project(rows, rate_science):
    """The projected site for these ratings, made once for the whole run (a projection takes a few seconds)."""
    key = (tuple(tuple(row.cells) for row in rows), rate_science)
    if key in _PROJECTED:
        return _PROJECTED[key]
    scratch = Path(tempfile.mkdtemp(prefix="mom-prominence-"))
    atexit.register(shutil.rmtree, scratch, True)
    content = scratch / "content"
    shutil.copytree(CONTENT_DIRECTORY, content)
    ratings = {_write(content, row): int(row["stars"]) for row in rows}
    if rate_science:
        ratings.update({f"science/{path.name}": 3 for path in (content / "science").glob("*.md")})
    output = scratch / "out"
    result = project_fixture_site(output, content_directory=content, ratings=ratings)
    assert result.returncode == 0, result.stdout + result.stderr
    _PROJECTED[key] = output
    return output


@given("the site is projected with these ratings")
def step_rated_site(context):
    context.rated_rows = list(context.table)


@given("every science article is rated three stars")
def step_science_threes(context):
    context.output_directory = _project(context.rated_rows, True)   # set for this scenario only: behave drops it when the scenario ends


def _slot_rows(body):
    """`[(pattern, columns, [tier, ...])]` of every prominence row in the markup, in reading order."""
    found = []
    for chunk in body.split('<div class="papyrus-row ')[1:]:
        pattern, columns = re.match(r'papyrus-row--(\w+)[^"]*" data-columns="(\d)"', chunk).groups()
        row = chunk.split('<div class="papyrus-row ')[0]
        found.append((pattern, int(columns), re.findall(r'class="papyrus-slot" data-tier="(\w+)"', row)))
    return found


def _articles_block(context):
    start = context.page.index('<div class="mom-sf-cards">')
    return context.page[start:context.page.index("</main>")]


@then('the section page\'s lead slot holds "{title}"')
def step_lead_slot(context, title):
    slot = context.page.split('<div class="mom-home-lead">', 1)[1].split('<div class="mom-home-side">', 1)[0]
    assert "mom-story-card-lead" in slot and title in slot, slot[:300]


@then('"{title}" is drawn once on the page')
def step_drawn_once(context, title):
    assert len(re.findall(rf'<span class="mom-story-card-headline">{re.escape(title)}</span>', context.page)) == 1


@then('the first row of the section\'s articles is a feature of "{title}" with one minimum card beside it')
def step_first_feature_row(context, title):
    block = _articles_block(context)
    pattern, columns, tiers = _slot_rows(block)[0]
    assert (pattern, columns, tiers) == ("feature", 3, ["feature", "minimum"]), (pattern, columns, tiers)
    first = block.split('data-tier="feature"', 1)[1]
    assert title in first.split('data-tier="minimum"', 1)[0]


@then("the section's articles are all minimum cards")
def step_all_minimum_cards(context):
    block = _articles_block(context)
    assert 'data-tier="lead"' not in block and 'data-tier="feature"' not in block and 'data-tier="minimum"' in block


@then('the section "{label}" is not the first section')
def step_not_first(context, label):
    assert _sections(context)[0][0] != label


@then('the first section of the page is "{label}"')
def step_first_section(context, label):
    assert _sections(context)[0][0] == label, _sections(context)[0][0]


@then('the posts section "{label}" has the cover "{cover}", the brief "{brief}" and lines for the rest')
def step_post_tiers(context, label, cover, brief):
    body = _section(context, label)[2]
    slots = re.findall(r'<div class="papyrus-slot" data-tier="(\w+)">(<a class="[^"]*")', body)
    assert slots[0][0] == "lead" and "rh-brief-cover" in slots[0][1], slots[:3]
    assert slots[1][0] != "feature" or "rh-brief" in slots[1][1]
    features = [found for found in slots if found[0] == "feature"]
    assert len(features) == 1 and "rh-brief" in features[0][1] and "rh-brief-cover" not in features[0][1]
    assert all("mom-post-line" in found[1] for found in slots if found[0] == "minimum"), slots
    assert cover in body and brief in body


@then('the home page group of the section "{name}" has a feature of "{title}"')
def step_home_group_feature(context, name, title):
    groups = re.findall(r'<section class="papyrus-group [^"]*" data-section="([^"]*)"[^>]*>(.*?)</section>', context.page, re.S)
    found = [body for section, body in groups if section == name]
    assert found, [section for section, _ in groups]
    body = re.sub(r"<style.*?</style>", "", found[0], flags=re.S)   # the layout rules Papyrus carries name the tiers too
    assert body.count('data-tier="feature"') == 1 and 'data-tier="lead"' not in body
    assert title in body.split('data-tier="feature"', 1)[1].split('data-tier="minimum"', 1)[0]


@then("no story is shown twice on the page")
def step_no_story_twice(context):
    links = re.findall(r'<a class="mom-story-card[^"]*" href="([^"]*)"', context.page)
    assert links and len(links) == len(set(links)), sorted(link for link in set(links) if links.count(link) > 1)
