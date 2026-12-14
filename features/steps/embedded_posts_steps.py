import re
from pathlib import Path

from behave import given, then

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent.parent
SOURCE = REPOSITORY_ROOT / "web" / "css-src" / "site-theme.src.css"
PUBLISHED = REPOSITORY_ROOT / "web" / "css" / "site-theme.css"
RULE = re.compile(r"^[^\n{}]*\.papyrus-tweet[^\n{}]*\{[^}]*\}", re.M)
COLOR_PROPERTY = re.compile(r"(?:^|[;{\s])(?:background|color)\s*:\s*([^;}]+)")


def tweet_rules(text):
    return RULE.findall(text)


@given("the site stylesheet source")
def step_source(context):
    context.source_text = SOURCE.read_text(encoding="utf-8")
    context.rules = tweet_rules(context.source_text)
    assert context.rules, "the stylesheet has no rule for the embedded post card"


@then("every rule for the embedded post card uses design tokens for its colors")
def step_tokens(context):
    for rule in context.rules:
        for value in COLOR_PROPERTY.findall(rule):
            assert "var(--" in value, f"a color that is not a design token in: {rule}"


@then("no rule for the embedded post card draws a border or an outline")
def step_no_lines(context):
    for rule in context.rules:
        for declaration in re.findall(r"(border(?:-(?:top|right|bottom|left|width|style|color))?|outline[\w-]*)\s*:\s*([^;}]+)", rule):
            assert declaration[1].strip() in ("0", "none"), f"a line is drawn by: {rule}"


@then("the published site stylesheet carries every rule for the embedded post card")
def step_published(context):
    published = PUBLISHED.read_text(encoding="utf-8")
    assert len(tweet_rules(published)) >= len(context.rules), "run python3 tools/sync_design_assets.py"
