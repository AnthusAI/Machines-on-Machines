"""Steps for features/reference-cards-unlabelled.feature: no public Reference card prints its stars or who accepted it."""

import json
import re

from behave import then, when

STAR_MARKS = ("mom-stars", "home-page-stars", "of 5 stars", 'data-icon="star"')
BADGE_WORDS = ("Accepted automatically", "Accepted by Cyclotron", "Accepted by AI", "Accepted by a rule", "home-page-actor", "mom-reference-status-machine",
               "Aceptado automáticamente", "自动接受")
CARD = re.compile(r'<(?:a|div) class="mom-reference-card.*?</(?:a|div)>|<a class="rh-brief rh-finding".*?</a>|<article class="home-page-(?:tile|brief)".*?</article>', re.S)


def _public_markup(root):
    found = []
    for path in sorted(root.rglob("*")):
        if path.suffix == ".html":
            found.append((str(path.relative_to(root)), path.read_text(encoding="utf-8")))
        elif path.suffix == ".json" and "reference-lists" in path.parts:
            found.append((str(path.relative_to(root)), json.loads(path.read_text(encoding="utf-8")).get("html", "")))
    return found


@when("I read every public HTML page and paged-list data file of the site")
def step_read_site(context):
    context.public_markup = _public_markup(context.output_directory)
    assert context.public_markup


@when("I read every public HTML page and paged-list data file of the case")
def step_read_case(context):
    context.public_markup = _public_markup(context.case_directory)
    assert any(CARD.search(markup) for _path, markup in context.public_markup), "the case draws no Reference card"


@then("none of them prints a star rating on a Reference card")
def step_no_stars(context):
    for path, markup in context.public_markup:
        for card in CARD.findall(markup):
            assert not any(mark in card for mark in STAR_MARKS), (path, card[:300])


@then("none of them carries a badge saying a Reference was accepted automatically, by Cyclotron, by AI or by a rule")
def step_no_badge(context):
    for path, markup in context.public_markup:
        main = markup.split("<main", 1)[-1]
        assert not any(word in main for word in BADGE_WORDS), (path, [word for word in BADGE_WORDS if word in main])
