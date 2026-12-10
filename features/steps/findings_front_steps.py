"""Steps for features/findings-fronts.feature: Findings and a section's Findings page drawn as newspaper fronts (`_findings_fronts` in web/hooks.py)."""

import re

from behave import then

import hooks
from reference_list_steps import CARD_ADDRESS, LEAD, _blocks, _reached

FEATURED = re.compile(r'<div class="papyrus-slot" data-tier="(lead|feature)"><a class="mom-reference-card mom-tier-(lead|feature)" href="([^"]*)"')
BRIEF = re.compile(r'<div class="papyrus-slot" data-tier="minimum"><a class="rh-brief rh-finding" href="([^"]*)"')
BRIEF_CARD = re.compile(r'<a class="rh-brief rh-finding".*?</a>', re.S)


def _top(context):
    found = LEAD.search(context.page)
    assert found, "no top front"
    return found.group(1)


def _columns(markup):
    """`(main, rail, grid)` of a front's markup."""
    if '<div class="papyrus-front-main">' in markup:
        main, rest = markup.split('<div class="papyrus-front-main">', 1)[1].split('<div class="papyrus-front-rail">', 1)
        return main, rest, ""
    return "", "", markup.split('<div class="papyrus-front-grid">', 1)[1] if '<div class="papyrus-front-grid">' in markup else ""


def _finding(context, number):
    return f"https://example.org/{context.case_name}/finding/{number}"


@then("the top front's main column holds findings {first:d} and {second:d} of the case as features, in that order")
def step_top_features(context, first, second):
    context.case_name = re.search(r"example\.org/(\w+)/finding/", context.page).group(1)
    main, _rail, _grid = _columns(_top(context))
    found = [(tier, address) for tier, _class_tier, address in FEATURED.findall(main)]
    assert found == [("feature", _finding(context, first)), ("feature", _finding(context, second))], found


@then("the top front's side column holds the next unfiled findings of the first page, best first, as briefs")
def step_top_rail(context):
    main, rail, _grid = _columns(_top(context))
    featured = [address for _tier, _class_tier, address in FEATURED.findall(main)]
    expected = [address for address in context.expected["findings"]["unfiled"] if address not in featured][:hooks.FINDINGS_TOP_BRIEFS]
    assert BRIEF.findall(rail) == expected, (BRIEF.findall(rail), expected)


@then("the lead and the list reach every unfiled finding exactly once")
def step_reach_unfiled(context):
    lead, first, more = _reached(context)
    reached = lead + first + more
    assert len(reached) == len(set(reached)) and sorted(reached) == sorted(context.expected["findings"]["unfiled"])


@then('the "{label}" front is a grid of {count:d} briefs')
def step_section_grid(context, label, count):
    body = next(body for name, _rank, _tier, body in _blocks(context.page) if name == label)
    main, rail, grid = _columns(body)
    assert not main and not rail and len(BRIEF.findall(grid)) == count, (len(BRIEF.findall(grid)), count)


@then("the top front is a grid of both unfiled findings")
def step_top_few(context):
    _main, _rail, grid = _columns(_top(context))
    assert BRIEF.findall(grid) == context.expected["findings"]["unfiled"] and len(context.expected["findings"]["unfiled"]) == 2


@then("the top front is a grid of {count:d} briefs")
def step_top_grid(context, count):
    main, _rail, grid = _columns(_top(context))
    assert not main and len(BRIEF.findall(grid)) == count


@then("every brief opens its source in a new tab with the external-link icon")
def step_brief_new_tab(context):
    briefs = BRIEF_CARD.findall(context.page)
    assert briefs
    for brief in briefs:
        assert 'target="_blank" rel="noopener noreferrer"' in brief and 'data-icon="external-link"' in brief, brief


@then("no brief or featured card prints a star rating or says who accepted it")
def step_brief_unlabelled(context):
    cards = BRIEF_CARD.findall(context.page) + re.findall(r'<a class="mom-reference-card mom-tier-\w+".*?</a>', context.page, re.S)
    assert cards
    for card in cards:
        assert "mom-stars" not in card and "of 5 stars" not in card and "mom-reference-status" not in card and "Accepted" not in card, card


@then("every brief's blurb carries the class core clamps and fills")
def step_brief_blurb(context):
    briefs = BRIEF_CARD.findall(context.page)
    assert briefs and all('class="rh-brief-blurb papyrus-brief-blurb mom-finding-summary"' in brief for brief in briefs)


@then("every featured finding is a Reference card with its summary and the class of its tier")
def step_featured_cards(context):
    cards = re.findall(r'<div class="papyrus-slot" data-tier="(lead|feature)">(<a class="mom-reference-card mom-tier-(\w+)".*?</a>)', context.page, re.S)
    assert cards
    for tier, card, class_tier in cards:
        assert tier == class_tier and 'class="mom-reference-card-summary"' in card, card


@then("the front adds layout names only: no star value and no window in its attributes")
def step_layout_names(context):
    for front in re.findall(r'<div class="papyrus-rows papyrus-front".*?(?=<section|</main>)', context.page, re.S):
        assert not re.search(r'data-(?:stars|dwell|window|rating)=', front)
        assert set(re.findall(r'data-tier="(\w+)"', front)) <= {"lead", "feature", "minimum"}


@then("the page carries core's front rules once")
def step_rules_once(context):
    assert context.page.count('<style data-papyrus="prominence">') == 1 and context.page.count('<script data-papyrus="prominence">') == 1
    assert CARD_ADDRESS.search(context.page)
