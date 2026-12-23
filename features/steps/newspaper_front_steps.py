"""Steps for features/newspaper-fronts.feature: the front a hook page draws (`_rows_markup` in web/hooks.py), the brief card, and the site's own rules.
Papyrus core draws the front of an include and carries the fitting, the clamp and the fill script; this site keeps type, colour and picture rules."""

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


def _placements(lead, features, minimum):
    tiers = [("lead", name) for name in lead] + [("feature", name) for name in features] + [("minimum", name) for name in minimum]
    return [SimpleNamespace(entry=name, tier=tier, featured=tier != "minimum") for tier, name in tiers]


def _names(markup):
    return re.findall(r'<span class="rh-brief-title">([^<]*)</span>', markup)


def _between(html, start, end):
    if start not in html:
        return ""
    rest = html.split(start, 1)[1]
    return rest.split(end, 1)[0] if end in rest else rest


@given('a hook page block of a lead "{lead}", a feature "{feature}" and the minimum Stories "{minimum}"')
def step_rows(context, lead, feature, minimum):
    context.placed = _placements([lead], [feature], minimum.split(", "))


@given('a hook page block of only the minimum Stories "{minimum}"')
def step_minimum_rows(context, minimum):
    context.placed = _placements([], [], minimum.split(", "))


@given("a hook page that draws two fronts")
def step_two_fronts(context):
    placed = _placements(["L"], [], ["m1", "m2"])
    context.hook_page = SimpleNamespace(prominent=lambda entries, **options: placed, strings=None)


@when("the fronts are drawn")
def step_draw_fronts(context):
    original = hooks.card
    hooks.card = lambda entry, page, variant=None, index=0, count=None, tier=None: _card(entry)
    context.add_cleanup(setattr, hooks, "card", original)
    drawn = [hooks._prominent_rows(context.hook_page, ["x"], "group")[0] for _ in range(2)]
    context.first, context.second = drawn


@then("the page carries core's layout rules and fill script once, before the first front")
def step_style_once(context):
    page = context.first + context.second
    assert context.first.startswith('<style data-papyrus="prominence">') and page.count('<script data-papyrus="prominence">') == 2
    finished = hooks._one_front_style(page)
    assert finished.count('<style data-papyrus="prominence">') == 1 and finished.count('<script data-papyrus="prominence">') == 1
    assert finished.startswith('<style data-papyrus="prominence">') and finished.count('class="papyrus-rows papyrus-front"') == 2


@when("the block is drawn")
def step_finish(context):
    context.finished = hooks._rows_markup(context.placed, "group", lambda found, index, count: _card(found.entry))


@then('the main column holds "{names}"')
def step_main(context, names):
    assert _names(_between(context.finished, '<div class="papyrus-front-main">', '<div class="papyrus-front-rail">')) == names.split(", ")


@then('the side column holds "{names}"')
def step_rail(context, names):
    assert _names(_between(context.finished, '<div class="papyrus-front-rail">', "</div></div></div>")) == names.split(", ")


@then("nothing is set below the main column")
def step_nothing_below(context):
    assert "papyrus-front-grid" not in context.finished and 'class="papyrus-rows papyrus-front"' in context.finished


@then("the block has no main column and no side column")
def step_no_columns(context):
    assert "papyrus-front-main" not in context.finished and "papyrus-front-rail" not in context.finished


@then('the grid below holds "{names}"')
def step_grid(context, names):
    assert _names(_between(context.finished, '<div class="papyrus-front-grid">', "</div></div>")) == names.split(", ")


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
    assert f'<span class="rh-brief-blurb papyrus-brief-blurb">{blurb}</span>' in context.card


def _rule(selector):
    found = re.findall(re.escape(selector) + r"\s*\{([^}]*)\}", SITE_CSS)
    assert found, selector
    return " ".join(found)


@then("this site's stylesheet and script draw no front of their own and set no blurb clamp or fill")
def step_no_fitting(context):
    assert "mom-front" not in SITE_CSS and "mom-front" not in SITE_SCRIPT
    assert "fillFrontRail" not in SITE_SCRIPT and "data-whole" not in SITE_SCRIPT and "data-whole" not in SITE_CSS
    assert "line-clamp" not in _rule(".rh-brief-blurb.papyrus-brief-blurb")
    assert "_newspaper_fronts" not in (REPOSITORY_ROOT / "web" / "hooks.py").read_text(encoding="utf-8")


@then("this site states the side column's switches at its own breakpoints, because core's are in rem and this site scales its root font")
def step_breakpoints(context):
    blocks = SITE_CSS.split("Core switches its layout at breakpoints written in rem", 1)[1].split("\n}\n", 1)[0]
    assert "contain: size" in blocks and "flex-wrap: wrap" in blocks and "minmax(0, 2fr) minmax(0, 1fr)" in blocks
    assert "repeat(3, minmax(0, 1fr))" in _rule(".papyrus-front-grid") or "papyrus-front-grid { grid-template-columns: repeat(3" in SITE_CSS


@then("a brief's blurb carries the class core clamps and fills")
def step_blurb_class(context):
    assert "papyrus-brief-blurb" in hooks._brief_markup("T", "/a/", None, None, "2026-12-01", blurb="B")


@then("a brief's blurb sets no color of its own")
def step_color(context):
    assert "color" not in _rule(".rh-brief-blurb.papyrus-brief-blurb")


@then("the home page's section include asks for {count:d} Stories per section in prominence rows of {rows:d} stream rows")
def step_home_include(context, count, rows):
    include = re.search(r'::include\{kind="listing" type="article\|post" sections="\d+"[^}]*\}', HOME_PAGE).group(0)
    assert f'per="{count}"' in include and 'prominence="group"' in include and f'streamRows="{rows}"' in include, include
