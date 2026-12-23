import html
import re
from datetime import date
from types import SimpleNamespace

from behave import given, then, when

SECTION = re.compile(r'<section class="mom-section mom-stories-section" aria-label="([^"]*)" data-rank="(\d+)">(.*?)</section>', re.S)
CARD = re.compile(r'<a class="mom-story-card[^"]*"')


def _unescape(text):
    return text.replace("&amp;", "&")


def _sections(context):
    # Core's layout rules and fill script ride with the first front on the page; they are not the section's cards
    return [(_unescape(label), int(rank), re.sub(r'<(style|script) data-papyrus="prominence">.*?</\1>', "", body, flags=re.S)) for label, rank, body in SECTION.findall(context.page)]


def _section(context, label):
    found = [section for section in _sections(context) if section[0] == label]
    assert found, f"no section {label!r} on the page"
    return found[0]


@then("the page lists its sections in this order")
def step_section_order(context):
    expected = [row["section"] for row in context.table]
    assert [section[0] for section in _sections(context)] == expected, [section[0] for section in _sections(context)]


@then('in the section "{label}" "{first}" comes before "{second}"')
def step_story_order(context, label, first, second):
    body = _section(context, label)[2]
    one, two = body.find(first), body.find(second)
    assert one != -1 and two != -1 and one < two, f"{first!r} at {one}, {second!r} at {two}"


@then('the section "{label}" shows only minimum cards, with no lead and no feature')
def step_all_minimum(context, label):
    body = _section(context, label)[2]
    assert 'data-tier="lead"' not in body and 'data-tier="feature"' not in body, label
    assert 'data-tier="minimum"' in body and "papyrus-front-main" not in body and "papyrus-front-grid" in body, label


@then('the section "{label}" has a lead in its main column with minimum cards beside it')
def step_lead(context, label):
    body = _section(context, label)[2]
    main, rail = _front_columns(body)
    assert main.count('data-tier="lead"') == 1 and main.index('data-tier="lead"') == main.index("data-tier="), label
    assert 'data-tier="minimum"' in rail and 'data-tier="lead"' not in rail, label


@then('the section "{label}" has a feature and no lead')
def step_feature_only(context, label):
    body = _section(context, label)[2]
    main, _ = _front_columns(body)
    assert main.count('data-tier="feature"') == 1 and 'data-tier="lead"' not in body, label


def _front_columns(body):
    """The markup of a newspaper front's main column and its side column."""
    main = body.split('<div class="papyrus-front-main">', 1)[1].split('<div class="papyrus-front-rail">', 1)[0]
    rail = body.split('<div class="papyrus-front-rail">', 1)[1].split('<div class="papyrus-front-grid">', 1)[0]
    return main, rail


@then('the section "{label}" shows each story once')
def step_once(context, label):
    links = re.findall(r'<div class="papyrus-slot" data-tier="\w+"[^>]*><a class="[^"]*" href="([^"]*)"', _section(context, label)[2])
    assert len(links) == len(set(links)), links


@then("the page has {count:d} sections")
def step_section_count(context, count):
    assert len(_sections(context)) == count, len(_sections(context))


@then('the section "{label}" says it has "{text}"')
def step_says(context, label, text):
    assert f"{text}" in _section(context, label)[2].split("</header>")[0]


@then('the section "{label}" does not say how many stories it has')
def step_says_not(context, label):
    assert " stories" not in _section(context, label)[2].split("</header>")[0]


@then('the section "{label}" links to "{href}" and ends with "{text}"')
def step_links(context, label, href, text):
    head, rest = _section(context, label)[2].split("</header>", 1)
    assert f'<a class="mom-section-title-link" href="{href}"' in head, head
    foot = rest.rsplit("</div>", 1)[-1]
    assert f'<p class="mom-more"><a class="mom-more-link" href="{href}">{text}</a></p>' in _unescape(foot), foot


@then('the section "{label}" links its name to "{href}", its story count and "{text}" to "{list_href}"')
def step_links_to_list(context, label, href, text, list_href):
    head, rest = _section(context, label)[2].split("</header>", 1)
    assert f'<a class="mom-section-title-link" href="{href}"' in head, head
    assert f'<span class="papyrus-group-more"><a href="{list_href}">' in head, head
    foot = rest.rsplit("</div>", 1)[-1]
    assert f'<p class="mom-more"><a class="mom-more-link" href="{list_href}">{text}</a></p>' in _unescape(foot), foot


@then('the section "{label}" links to "{href}" and has no More link')
def step_links_without_more(context, label, href):
    head, rest = _section(context, label)[2].split("</header>", 1)
    assert f'href="{href}"' in head and "mom-more" not in rest, (head, rest)


@then('the section "{label}" has no link to a section page')
def step_no_link(context, label):
    head, rest = _section(context, label)[2].split("</header>", 1)
    assert "<a " not in head and "mom-more" not in rest, (head, rest)


@then("every row on the page is a whole row of one, two or three cards")
def step_rows(context):
    for label, _, body in _sections(context):
        for chunk in body.split('<div class="papyrus-row ')[1:]:
            kind, columns = re.match(r'papyrus-row--(\w+)[^"]*" data-columns="(\d)"', chunk).groups()
            slots = chunk.count('class="papyrus-slot"')
            spans = slots + (1 if kind == "feature" else 0)
            assert int(columns) in (1, 2, 3) and spans == int(columns), (label, kind, columns, slots)


@then('the page has no section named "{label}"')
def step_no_section(context, label):
    assert label not in [section[0] for section in _sections(context)], label


@then("the page has no featured card in any section")
def step_none_featured(context):
    drawn = re.sub(r'<(style|script) data-papyrus="prominence">.*?</\1>', "", context.page, flags=re.S)   # not core's layout rules
    assert 'data-tier="lead"' not in drawn and 'data-tier="feature"' not in drawn


@then('the file "{path}" contains "{text}"')
def step_file_contains(context, path, text):
    stored = __import__("projection_support").stored_path("/" + path).lstrip("/")
    assert text in (context.output_directory / stored).read_text(encoding="utf-8"), f"{path} lacks {text!r}"


@then('the page "{route}" was not projected')
def step_not_projected(context, route):
    assert not (context.output_directory / route.strip("/") / "index.html").exists(), route


@then('the file "{path}" does not contain "{text}"')
def step_file_lacks(context, path, text):
    stored = __import__("projection_support").stored_path("/" + path).lstrip("/")
    assert text not in (context.output_directory / stored).read_text(encoding="utf-8"), f"{path} has {text!r}"


@then('the navigation lists "{labels}" in that order')
def step_nav_order(context, labels):
    nav = context.page.split('class="mom-nav"', 1)[1].split("</nav>", 1)[0]
    shown = [html.unescape(label) for label in re.findall(r'<a class="[^"]*mom-nav-pill[^"]*"[^>]*>([^<]+)</a>', nav)]
    assert shown == labels.split(", "), shown


@then('the page redirects to "{href}"')
def step_redirects(context, href):
    assert f'<meta http-equiv="refresh" content="0; url={href}">' in context.page


@then('the page names "{href}" as its canonical address')
def step_canonical(context, href):
    assert f'<link rel="canonical" href="{href}">' in context.page


# ---- the ranking: Papyrus core's `rank_entries` (what `page.ranked` runs) applied to a small set of stories

WEEK_DAY = date(2026, 11, 8)


def _ranked_story(title, topic, day, kind, lineage):
    section = SimpleNamespace(is_type=False, label=topic, base=topic.lower())
    return SimpleNamespace(type=kind, title=title, url=f"/{lineage}/", topic=topic.lower().replace(" & ", "-"), updated=day, date=day, recency=day, section=section,
                           summary=SimpleNamespace(lineage_id=lineage))


def _kind(noun):
    return noun.strip()


@given('two {noun}s of "Math & Science" and two of "History" published this week, {rating}')
def step_ranked_set(context, noun, rating):
    kind = _kind(noun)
    context.story_kind = kind
    context.story_stars = {}
    context.stories = [
        _ranked_story("science-new", "Math & Science", "2026-11-08", kind, "science-new"),
        _ranked_story("science-old", "Math & Science", "2026-11-07", kind, "science-old"),
        _ranked_story("history-new", "History", "2026-11-06", kind, "history-new"),
        _ranked_story("history-old", "History", "2026-11-04", kind, "history-old"),
    ]
    if "five stars" in rating:
        context.story_stars = {"history-old": 5}


@when("the {noun}s are grouped for the {page_name} page")
def step_group_ranked(context, noun, page_name):
    from papyrus_content.projection.standard.story_order import rank_entries

    import hooks

    rank = lambda entries: rank_entries(entries, context.story_stars, "week", WEEK_DAY)
    original = hooks._topic_label
    hooks._topic_label = lambda entry, strings=None: entry.section.label
    try:
        context.grouped = [(label, [entry.title for entry in found]) for label, found in hooks._stories_by_section(context.stories, context.story_kind, rank)]
    finally:
        hooks._topic_label = original


@then('the first section is "{label}" and its first {noun} is the rated one')
def step_first_rated(context, label, noun):
    assert context.grouped[0] == (label, ["history-old", "history-new"]), context.grouped


@then('the first section is "{label}" and its first {noun} is the newest')
def step_first_newest(context, label, noun):
    assert context.grouped[0] == (label, ["science-new", "science-old"]), context.grouped


@then('the sections are "{labels}"')
def step_group_labels(context, labels):
    assert [label for label, _ in context.grouped] == labels.split(", "), context.grouped
