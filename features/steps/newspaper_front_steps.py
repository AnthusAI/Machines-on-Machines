"""Steps for features/newspaper-fronts.feature: `_newspaper_fronts` in web/hooks.py, the side column's CSS and the site script that fills it."""

import re
from types import SimpleNamespace

from behave import given, then, when

import hooks
from projection_support import REPOSITORY_ROOT

SITE_CSS = (REPOSITORY_ROOT / "web" / "css-src" / "site-theme.src.css").read_text(encoding="utf-8")
SITE_SCRIPT = (REPOSITORY_ROOT / "web" / "assets" / "mom.js").read_text(encoding="utf-8")
HOME_PAGE = (REPOSITORY_ROOT / "web" / "pages" / "home.md").read_text(encoding="utf-8")


def _card(name):
    return f'<a class="rh-brief" href="/articles/{name}/"><span class="rh-brief-title">{name}</span></a>'


def _rows(lead, features, minimum):
    slots = [("lead", name) for name in lead] + [("feature", name) for name in features] + [("minimum", name) for name in minimum]
    body = "".join(f'<div class="papyrus-slot" data-tier="{tier}">{_card(name)}</div>' for tier, name in slots)
    return f'<main><div class="papyrus-rows" data-block="group"><div class="papyrus-row papyrus-row--lead" data-columns="3">{body}</div></div><a class="mom-more">More</a></main>'


def _names(markup):
    return re.findall(r'<span class="rh-brief-title">([^<]*)</span>', markup)


def _between(html, start, end):
    if start not in html:
        return ""
    rest = html.split(start, 1)[1]
    return rest.split(end, 1)[0] if end in rest else rest


@given('prominence rows of a lead "{lead}", a feature "{feature}" and the minimum Stories "{minimum}"')
def step_rows(context, lead, feature, minimum):
    context.html = _rows([lead], [feature], minimum.split(", "))


@given('prominence rows of only the minimum Stories "{minimum}"')
def step_minimum_rows(context, minimum):
    context.html = _rows([], [], minimum.split(", "))


@given("a page with no prominence rows")
def step_no_rows(context):
    context.html = '<main><div class="mom-home-lead"><a class="mom-story-card">A card</a></div></main>'


@when("the page is finished")
def step_finish(context):
    context.finished = hooks._newspaper_fronts(context.html)


@then('the main column holds "{names}"')
def step_main(context, names):
    assert _names(_between(context.finished, '<div class="mom-front-main">', '<div class="mom-front-rail">')) == names.split(", ")


@then('the side column holds "{names}"')
def step_rail(context, names):
    assert _names(_between(context.finished, '<div class="mom-front-rail">', "</main>")) == names.split(", ")


@then("nothing is set below the main column")
def step_nothing_below(context):
    assert "mom-front-more" not in context.finished


@then("the block has no main column and no side column")
def step_no_columns(context):
    assert "mom-front-main" not in context.finished and "mom-front-rail" not in context.finished


@then('the grid below holds "{names}"')
def step_grid(context, names):
    assert _names(_between(context.finished, '<div class="mom-front-more">', "</main>")) == names.split(", ")


@then("the page is unchanged")
def step_unchanged(context):
    assert context.finished == context.html


@given('a minimum Story "{title}" with the blurb "{blurb}"')
def step_minimum_story(context, title, blurb):
    context.entry = SimpleNamespace(title=title, url="/articles/brief-story/", link=None, image=None, image_dark=None, date="2026-12-01", summary_text=blurb)


@when("its card is drawn")
def step_draw(context):
    page = SimpleNamespace(strings=None, language=None, primary_language=None)
    context.card = hooks._tier_card(context.entry, page, None, "minimum", 0)


@then('it is a brief with the headline "{title}", a date and the blurb "{blurb}"')
def step_brief(context, title, blurb):
    assert context.card.startswith('<a class="rh-brief"'), context.card[:80]
    assert f'<span class="rh-brief-title">{title}</span>' in context.card
    assert 'class="mom-card-date"' in context.card
    assert f'<span class="rh-brief-blurb">{blurb}</span>' in context.card


def _rule(selector):
    found = re.findall(re.escape(selector) + r"\s*\{([^}]*)\}", SITE_CSS)
    assert found, selector
    return " ".join(found)


@then("from a tablet up the side column is as tall as the main column and adds no height of its own")
def step_rail_height(context):
    assert "align-items: stretch" in _rule(".mom-front-top")
    assert "contain: size" in _rule(".mom-front-rail")


@then("the side column wraps the briefs that do not fit into a column that is clipped, so none is cut")
def step_rail_wraps(context):
    rule = _rule(".mom-front-rail")
    assert "flex-wrap: wrap" in rule and "overflow: hidden" in rule
    assert "width: 100%" in _rule(".mom-front-rail > .papyrus-slot")


@then("a brief's blurb shows three lines at most unless the page marks it whole")
def step_clamp(context):
    assert "line-clamp: 3" in _rule(".rh-brief-blurb")
    assert "line-clamp: none" in _rule(".rh-brief-blurb[data-whole]")


@then("the site script marks a shown brief's blurb whole only while every shown brief still fits")
def step_script(context):
    body = SITE_SCRIPT.split("function fillFrontRail(rail)", 1)[1].split("function fillFrontRails()", 1)[0]
    assert 'setAttribute("data-whole"' in body and 'removeAttribute("data-whole")' in body and "railItemFits(rail, lastShown)" in body
    assert "setUpFrontRails();" in SITE_SCRIPT


@then("a brief's blurb sets no color of its own")
def step_color(context):
    assert "color" not in _rule(".rh-brief-blurb").replace("line-clamp", "")


@then("the home page's section include asks for {count:d} Stories per section in prominence rows of {rows:d} stream rows")
def step_home_include(context, count, rows):
    include = re.search(r'::include\{kind="listing" type="article" sections="\d+"[^}]*\}', HOME_PAGE).group(0)
    assert f'per="{count}"' in include and 'prominence="group"' in include and f'streamRows="{rows}"' in include, include
