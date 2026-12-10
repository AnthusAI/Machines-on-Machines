"""Steps for features/home-sections.feature.

The scenarios on the projected fixtures read the home page the engine draws. The scenarios that need a particular set of topic sections, videos or concepts (the
fixtures name none of the sections the home page lists) build the markup the engine hands the hooks and call the hooks on it.
"""

import re
import sys
from types import SimpleNamespace

from behave import given, then, when

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2] / "web"))

import hooks  # noqa: E402

SECTION_OPENING = '<section class="mom-section'
GROUP = re.compile(r'<section class="papyrus-group[^>]*data-section="([^"]*)"[^>]*data-count="(\d+)"[^>]*>(.*?)</section>', re.S)
VIDEO_NUMBER = re.compile(r"https://video\.example/(\d+)")


def _section(html: str, marker: str) -> str:
    start = html.index(marker)
    return html[start:html.index("</section>", start)]


def _numbers(markup: str) -> list[int]:
    return [int(number) for number in VIDEO_NUMBER.findall(markup)]


# ---------------------------------------------------------------------------------------------- the projected home page

@then("the home page's top row has the lead and the site title card and no conversations")
def step_top_row(context):
    html = context.page
    top = html[html.index('class="mom-home-top'):html.index('<div class="rh-features">')]
    assert "mom-home-lead" in top and "mom-sticker" in top
    assert "Conversations" not in top and "mom-thread-card" not in top and "home-page-thread" not in top and "mom-post-line" not in top, top[:600]


@then('these home page sections come in this order: "{markers}"')
def step_section_order(context, markers):
    position = 0
    for marker in markers.split(", "):
        found = context.page.find(marker, position)
        assert found != -1, f"{marker!r} does not come after the one before it"
        position = found + 1


@then("the Concepts section is the last section of the home page")
def step_concepts_last(context):
    html = context.page
    main = html[html.index("<main"):html.index("</main>")] if "</main>" in html else html[html.index("<main"):]
    last = main.rindex(SECTION_OPENING)
    assert main[last:].startswith('<section class="mom-section rh-concepts"'), main[last:last + 120]


@then('the home page section "{title}" has the heading with the link "{text}" to "{href}"')
def step_standard_heading(context, title, text, href):
    heading = re.search(
        rf'<div class="mom-section-head"><h2 id="mom-home-[a-z]+" class="mom-section-title">{re.escape(title)}</h2><a class="mom-section-link" href="{re.escape(href)}">{re.escape(text)}</a></div>',
        context.page,
    )
    assert heading, f"no standard heading for {title}"


@then("the Videos section shows at most {count:d} video cards, each once on the page")
def step_videos_section(context, count):
    section = _section(context.page, '<section class="mom-section rh-videos"')
    links = re.findall(r'<a class="mom-reference-card" href="([^"]*)"', section)
    assert 0 < len(links) <= count, links
    for link in links:
        assert context.page.count(f'<a class="mom-reference-card" href="{link}"') == 1, f"{link} is on the page more than once"


@then("the Conversations section shows between {fewest:d} and {most:d} thread cards")
def step_conversations_section(context, fewest, most):
    section = _section(context.page, '<section class="mom-section rh-conversations"')
    cards = section.count('class="mom-thread-card"')
    assert fewest <= cards <= most, cards


@then("the Concepts section is a concept grid with at most {most:d} cards, the most associated first")
def step_concepts_section(context, most):
    section = _section(context.page, '<section class="mom-section rh-concepts"')
    assert '<div class="mom-wiki-grid mom-home-concepts">' in section
    cards = re.findall(r'<a class="mom-wiki-card"[^>]*>', section)
    assert 0 < len(cards) <= most, len(cards)
    counts = [int(found.group(1)) if (found := re.search(r'data-associations="(\d+)"', card)) else -1 for card in cards]
    assert counts == sorted(counts, reverse=True), counts
    index = re.search(r'<div class="mom-wiki-grid">(.*?)</div>', __import__("projection_support").page_text(context.output_directory, "/wiki/"), re.S)
    if index:
        index_links = re.findall(r'<a class="mom-wiki-card" href="([^"]*)"', index.group(1))
        assert re.findall(r'<a class="mom-wiki-card" href="([^"]*)"', section) == index_links[:len(cards)], "not the order of the concept index"


def _outside_groups(html: str) -> str:
    return GROUP.sub("", html)


@then('no "Worth Watching" card is outside a topic section')
def step_no_floating_card(context):
    assert "mom-worth-watching" not in _outside_groups(context.page)
    assert "home-page-heading\">Worth Watching" not in context.page


@then('every "Worth Watching" card holds one or two videos')
def step_cards_hold_videos(context):
    for _name, _count, inside in GROUP.findall(context.page):
        if "mom-worth-watching" in inside:
            assert 1 <= len(re.findall(r'<li>', _section_div(inside))) <= hooks.HOME_WORTH_WATCHING_VIDEOS


@then('the home page asks for the best {count:d} videos filed under each section of "{path}", in that order, before the Videos section\'s videos')
def step_home_asks_section_videos(context, count, path):
    root = __import__("pathlib").Path(__file__).resolve().parents[2]
    sections = __import__("json").loads((root / path).read_text(encoding="utf-8"))["sections"]
    template = (root / "web/pages/home.md").read_text(encoding="utf-8")
    asked = re.findall(r'<!--home:section-videos:([a-z0-9-]+)-->\s*::endraw\s*::include\{kind="references" select="confident" bucket="week" medium="video" section="([^"]*)" count="(\d+)"\}\s*::raw\s*<!--/home:section-videos-->', template)
    assert asked == [(section["id"], section["label"], str(count)) for section in sections], asked
    assert count == hooks.HOME_WORTH_WATCHING_VIDEOS
    assert template.rindex("<!--/home:section-videos-->") < template.index("<!--home:videos-->")


def _section_div(inside: str) -> str:
    start = inside.index('<div class="mom-worth-watching"')
    return inside[start:inside.index("</ul>", start)]


@then('the stylesheet "{path}" draws the Worth Watching card as a flat panel across the columns of its section')
def step_stylesheet(context, path):
    text = (context.output_directory / path.lstrip("/")).read_text()
    rule = re.search(r"\.rh-group > \.mom-worth-watching \{([^}]*)\}", text)
    assert rule, "no rule for the card"
    assert "grid-column: 1 / -1" in rule.group(1) and "background: var(--panel)" in rule.group(1) and "border-radius" in rule.group(1)
    assert "border:" not in rule.group(1) and "outline" not in rule.group(1) and "box-shadow" not in rule.group(1)


@then('the stylesheet "{path}" gives the Worth Watching card the width of the front\'s main column from 2400px designed until the sections go two across')
def step_worth_watching_width(context, path):
    text = (context.output_directory / path.lstrip("/")).read_text()
    rule = ".rh-group > .mom-worth-watching { width: calc((100% - var(--space-8)) * 2 / 3); box-sizing: border-box; justify-self: start; }"
    found = [match.start() for match in re.finditer(re.escape(rule), text)]
    assert sorted(_media_before(text, position) for position in found) == ["@media (min-width: 1800px) and (max-width: 2399.25px)", "@media (min-width: 2400px) and (max-width: 3199px)"], [_media_before(text, p) for p in found]


@then('the stylesheet "{path}" draws every Worth Watching panel in the quiet panel tone, not the brand colour')
def step_worth_watching_quiet(context, path):
    text = (context.output_directory / path.lstrip("/")).read_text()
    rules = re.findall(r"([^{}]*(?:mom-worth-watching|\.rh-mosaic \.home-page-references)[^{}]*)\{([^}]*)\}", text)
    assert rules, "no Worth Watching rules"
    for selector, body in rules:
        assert "var(--brand)" not in body and "var(--on-brand" not in body, (selector, body)
    panels = [body for selector, body in rules if selector.strip().endswith((".rh-group > .mom-worth-watching", ".rh-mosaic .home-page-references")) and "background" in body]
    assert len(panels) >= 2 and all("background: var(--panel)" in body for body in panels), panels


def _media_before(text: str, position: int) -> str:
    """The media query a rule at `position` sits in: the last @media prelude before it whose block is still open."""
    depth, index = 0, position
    while index > 0:
        index -= 1
        if text[index] == "}":
            depth += 1
        elif text[index] == "{":
            if depth == 0:
                start = text.rfind("@media", 0, index)
                return text[start:index].strip() if start != -1 and "}" not in text[start:index] else ""
            depth -= 1
    return ""


@then('the stylesheet "{path}" sets the sections in two columns only from 3200px designed, 2400 real pixels')
def step_two_columns_very_wide(context, path):
    text = (context.output_directory / path.lstrip("/")).read_text()
    for rule in (".rh-features { display: block; column-count: 2;", ".mom-stories { column-count: 2;",
                 ".mom-js .mom-home-posts { grid-column: 3;", ".mom-page:has(> .mom-page-top > .mom-halftone) { --mom-page-card-columns: 4; }"):
        found = [match.start() for match in re.finditer(re.escape(rule), text)]
        assert found, rule
        # The generated file holds each rule twice: as designed (phones) and at 75% (wider screens)
        assert sorted(_media_before(text, position) for position in found) == ["@media (min-width: 2400px)", "@media (min-width: 3200px)"], (rule, [_media_before(text, p) for p in found])
    three = [match.start() for match in re.finditer(re.escape(".rh-home:not(.mom-section-front) > .mom-home-top { grid-template-columns: repeat(3, minmax(0, 1fr)); }"), text)]
    assert sorted(_media_before(text, position) for position in three) == ["@media (min-width: 1134px) and (max-width: 2399.25px)", "@media (min-width: 1512px) and (max-width: 3199px)"], [_media_before(text, p) for p in three]


@then('the stylesheet "{path}" flows the topic sections into two balanced columns and never splits a section')
def step_two_columns(context, path):
    text = (context.output_directory / path.lstrip("/")).read_text()
    columns = re.search(r"\.rh-features \{[^}]*column-count: ?2[^}]*\}", text)
    assert columns, "the wide display does not use two columns"
    assert "display: grid" not in columns.group(0)
    assert re.search(r"\.rh-features > \* \{[^}]*break-inside: avoid", text), "a section can split across the columns"


# ---------------------------------------------------------------------------------------------- a home page made for the scenario

def _group_markup(name: str, cards: int) -> str:
    stories = "".join(f'<a class="mom-story-card" href="/articles/{name}-{number}/">{name} story {number}</a>' for number in range(1, cards + 1))
    return (
        f'<section class="papyrus-group rh-group papyrus-has-lead" data-section="{name}" data-label="{name}" data-index="0" data-count="{cards}">'
        f'<header class="papyrus-group-head"><h2 class="papyrus-group-title">{name}</h2></header>{stories}<p class="mom-more"><a class="mom-more-link" href="/{name}/">More {name}…</a></p></section>'
    )


def _tile(number: int) -> str:
    return (
        f'<li><article class="home-page-tile" data-status="accepted"><h3 class="home-page-title"><a href="https://video.example/{number}">Video {number}</a></h3></article></li>'
    )


@given('a home page with the topic sections "{sections}"')
def step_home_page(context, sections):
    context.group_names = []
    context.groups = ""
    for entry in sections.split(", "):
        name, _, cards = entry.partition(":")
        context.group_names.append(name)
        context.groups += _group_markup(name, int(cards or 2))
    context.videos = 0
    context.own_videos = {}
    context.rest_videos = None


@given("the engine offers {count:d} videos, best first")
def step_engine_videos(context, count):
    context.videos = count


def _numbers_of(text: str) -> list[int]:
    return [] if text.strip() in ("", "none") else [int(number) for number in text.split()]


@given('the engine offers the sections\' own videos "{own}" and the best of the rest "{rest}"')
def step_engine_own_videos(context, own, rest):
    context.own_videos = {} if own == "none" else {name.strip(): _numbers_of(numbers) for name, _, numbers in (entry.partition(":") for entry in own.split(", "))}
    context.rest_videos = _numbers_of(rest)
    context.videos = max([0, *context.rest_videos, *(number for numbers in context.own_videos.values() for number in numbers)])


@given("the site has no advertisements")
def step_no_ads(context):
    original = hooks._advertisements
    hooks._advertisements = lambda: []
    context.add_cleanup(setattr, hooks, "_advertisements", original)


def _references(numbers) -> str:
    return f'<section class="home-page-references"><ul class="home-page-grid">{"".join(_tile(number) for number in numbers)}</ul></section>'


def _home_markup(context) -> str:
    rest = range(1, context.videos + 1) if context.rest_videos is None else context.rest_videos
    own = "".join(f'<!--home:section-videos:{name}-->{_references(numbers)}<!--/home:section-videos-->' for name, numbers in context.own_videos.items())
    return f'<div class="rh-features">{context.groups}</div>{own}<!--home:videos-->{_references(rest)}<!--/home:videos-->'


@when("the home page's videos are placed")
def step_place_videos(context):
    context.html = hooks._home_videos(_home_markup(context))


@then('the "Worth Watching" cards are in "{names}" with videos "{videos}"')
def step_cards(context, names, videos):
    placed = {name: _numbers(_section_div(inside)) for name, _count, inside in GROUP.findall(context.html) if "mom-worth-watching" in inside}
    expected_names = [] if names == "none" else [name for name in names.split(", ") if name]
    expected_videos = [] if videos == "none" else [[int(number) for number in group.split()] for group in videos.split(", ") if group.strip()]
    assert list(placed) == expected_names, placed
    assert [placed[name] for name in expected_names] == expected_videos, placed
    assert all(1 <= len(found) <= hooks.HOME_WORTH_WATCHING_VIDEOS for found in placed.values())


@then('the Videos section shows videos "{videos}"')
def step_videos_shown(context, videos):
    expected = [] if videos == "none" else [int(number) for number in videos.split()]
    if not expected:
        assert "rh-videos" not in context.html
        return
    assert _numbers(_section(context.html, '<section class="mom-section rh-videos"')) == expected
    assert 'id="mom-home-videos"' in context.html and ">All videos<" in context.html


@then("every video is on the page once")
def step_once(context):
    numbers = _numbers(context.html)
    assert len(numbers) == len(set(numbers)), numbers
    assert set(numbers) <= set(range(1, context.videos + 1))


@then('the page has no "Worth Watching" card')
def step_no_card(context):
    assert "mom-worth-watching" not in context.html and "home:section-videos" not in context.html


@then('the page has no "Worth Watching" card and no Videos section')
def step_nothing(context):
    assert "mom-worth-watching" not in context.html and "rh-videos" not in context.html and "Worth Watching" not in context.html
    assert "<!--home:videos-->" not in context.html and "@@home-videos@@" not in context.html


@when("the home page's advertisement cards are placed")
def step_place_ads(context):
    context.html = hooks._home_ad_cards(context.groups, SimpleNamespace(path="/"))


@then('an advertisement card is in "{names}" and nowhere else, and each of those sections has {columns:d} columns')
def step_ads(context, names, columns):
    expected = names.split(", ")
    with_ad = {name: count for name, count, inside in GROUP.findall(context.html) if 'data-ad=' in inside}
    assert sorted(with_ad) == sorted(expected), with_ad
    assert all(int(count) == columns for count in with_ad.values()), with_ad
    assert context.html.count('data-ad=') == len(expected)


@then("no advertisement card is on the page")
def step_no_ad(context):
    assert "data-ad=" not in context.html and "mom-ad" not in context.html


@when("the home page's conversations are made from a page with no conversations")
def step_conversations_none(context):
    context.html = hooks._home_conversations('<!--home:conversations--><section class="home-page-threads"><p class="home-page-empty">None</p></section><!--/home:conversations-->')


# ---------------------------------------------------------------------------------------------- concepts

@given("a site with {count:d} concepts")
def step_concepts_site(context, count):
    concepts = [
        SimpleNamespace(type=hooks.WIKI_TYPE, url=f"/wiki/concept-{number}/", title=f"Concept {number}", summary_text="" if number % 3 == 0 else f"What concept {number} means.", tags=[], data={})
        for number in range(count)
    ]
    context.use_counts = {number: (number * 7) % 11 for number in range(count)}
    stories = []
    for number, uses in context.use_counts.items():
        stories += [SimpleNamespace(type="article", url=f"/articles/s-{number}-{use}/", title=f"S {number} {use}", tags=[f"Concept {number}"], data={}) for use in range(uses)]
    context.page_for_concepts = SimpleNamespace(entries=concepts + stories, site=None)


@when("the home page's Concepts section is made")
def step_make_concepts(context):
    context.html = hooks._home_concepts(context.page_for_concepts)


@then('it holds {count:d} concept cards, the most associated first, and the link "{text}" to "{href}"')
def step_concepts_made(context, count, text, href):
    cards = re.findall(r'<a class="mom-wiki-card" href="([^"]*)"', context.html)
    expected = [f"/wiki/concept-{number}/" for number, _uses in sorted(context.use_counts.items(), key=lambda item: -item[1])][:count]
    assert cards == expected, (cards, expected)
    assert f'<a class="mom-section-link" href="{href}">{text}</a>' in context.html


@then("the cards without a definition have no definition text")
def step_no_definition(context):
    for number in range(20):
        card = re.search(rf'<a class="mom-wiki-card" href="/wiki/concept-{number}/"[^>]*>.*?</a>', context.html, re.S)
        if card:
            assert ("mom-wiki-card-definition" in card.group(0)) == (number % 3 != 0), card.group(0)


@then("the section is not drawn")
def step_not_drawn(context):
    assert getattr(context, "html", "") == "" or context.html.strip() == ""


# ---------------------------------------------------------------------------------------------- footer variants

@then("the page has the {variant} footer and only that one")
def step_footer_variant(context, variant):
    other = "content" if variant == "index" else "index"
    assert f'class="mom-footer mom-footer-{variant}"' in context.page, f"no {variant} footer on {context.route}"
    assert f"mom-footer-{other}" not in context.page


@then('the footer variant of a page of kind "{kind}" is "{variant}"')
def step_footer_variant_of_kind(context, kind, variant):
    assert hooks._footer_variant(SimpleNamespace(kind=kind)) == variant


@then('the stylesheet "{path}" gives the index footer the width of the index pages and the content footer the article column')
def step_footer_css(context, path):
    text = (context.output_directory / path.lstrip("/")).read_text()
    assert ".mom-footer-content { max-width: calc(690px - 2 * var(--space-12)); }" in text
    assert ".mom-footer-index { max-width: 1344px; }" in text or ".mom-footer-index { max-width: 1008px; }" in text
    assert re.search(r"\.mom-footer-index \{ max-width: none; \}", text)
    rules = re.findall(r"\.mom-footer-(?:index|content)[^{]*\{[^}]*\}", text)
    assert rules and not any("border" in rule or "outline" in rule for rule in rules), rules


# ---------------------------------------------------------------------------------------------- the featured sections in two columns

def _featured_section(name: str, rank: int, shown: int, reserved: int, panel: bool) -> str:
    card = lambda number: f'<a class="mom-story-card mom-story-card-large" href="/articles/{name}-{number}/">{name} {number}</a>'
    shown_cards = "".join(card(number) for number in range(1, shown + 1))
    reserve = "".join(card(number) for number in range(shown + 1, shown + reserved + 1))
    return (
        f'<section class="papyrus-group rh-group papyrus-has-lead" data-section="{name}" data-label="{name}" data-index="{rank}" data-count="{shown + reserved}">'
        f'<header class="papyrus-group-head"><h2 class="papyrus-group-title">{name}</h2></header>{shown_cards}{reserve}'
        + ('<div class="mom-worth-watching"></div>' if panel else "") + f'<p class="mom-more"><a class="mom-more-link" href="/{name}/">More {name}</a></p></section>'
    )


@given('the featured sections "{sections}"')
def step_featured_sections(context, sections):
    """`name:cards shown:cards in reserve`; a section's Worth Watching panel is given to the last one. The page asks the engine for the shown and the reserved stories together."""
    entries = [entry.split(":") for entry in sections.split(", ")]
    context.featured_names = [entry[0] for entry in entries]
    context.featured_started_with = {name: int(shown) for name, shown, _ in entries}
    context.featured = '<div class="rh-features">' + "".join(
        _featured_section(name, rank, int(shown), int(reserved), panel=rank == len(entries) - 1) for rank, (name, shown, reserved) in enumerate(entries)
    ) + "</div>"


@when("the featured sections are put into columns")
def step_columns(context):
    import hooks
    context.featured_html = hooks._home_columns(hooks._home_reserve_stories(context.featured))


def _written_names(html: str) -> list[str]:
    return re.findall(r'data-section="([^"]*)"', html)


@then('the sections are written in the order "{order}" and "{start}" is where the second column starts')
def step_written_order(context, order, start):
    assert _written_names(context.featured_html) == order.split(", "), _written_names(context.featured_html)
    assert re.search(rf'<section class="[^"]*" data-section="{start}"[^>]*data-column-start="true"', context.featured_html), context.featured_html


@then("every section still carries its rank so a narrow window shows them in rank order")
def step_ranks(context):
    ranks = dict(zip(_written_names(context.featured_html), (int(rank) for rank in re.findall(r"--mom-rank: (\d+)", context.featured_html))))
    assert [ranks[name] for name in context.featured_names] == list(range(len(context.featured_names))), ranks


def _section_html(html: str, name: str) -> str:
    return re.search(rf'<section[^>]*data-section="{name}".*?</section>', html, re.S).group(0)


@then('the section "{name}" shows {count:d} stories, the ones after its first {first:d} in ranked order')
def step_grown(context, name, count, first):
    cards = re.findall(r'href="/articles/[a-z]+-(\d+)/"', _section_html(context.featured_html, name))
    assert cards == [str(number) for number in range(1, count + 1)], cards


@then("no section holds a reserve of stories on the page")
def step_no_reserve(context):
    assert "rh-reserve" not in context.featured_html


@then("every section shows the stories it started with")
def step_unchanged(context):
    for name, shown in context.featured_started_with.items():
        assert len(re.findall(r'class="mom-story-card', _section_html(context.featured_html, name))) == shown, name
