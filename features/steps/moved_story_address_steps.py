"""Steps for redirects of moved Story addresses: the site's projection.json pattern rules, applied the way the edge function applies them."""
import json
from pathlib import Path

from behave import then, when

PROJECTION_PATH = Path(__file__).resolve().parents[2] / "web" / "projection.json"


def _first_matching_redirect(path: str):
    from papyrus_content.projection.standard.redirects import first_match, rule_from_mapping

    patterns = json.loads(PROJECTION_PATH.read_text(encoding="utf-8")).get("redirects", {}).get("patterns", [])
    found = first_match([rule_from_mapping(entry) for entry in patterns], path)
    return (found[1], found[0]) if found else None


@when('the edge is asked for "{path}"')
def step_edge_asked_for(context, path):
    context.redirect_answer = _first_matching_redirect(path)


@then('it answers 301 with "{target}"')
def step_answers_301(context, target):
    assert context.redirect_answer == (301, target), context.redirect_answer


@then("it does not redirect")
def step_does_not_redirect(context):
    assert context.redirect_answer is None, context.redirect_answer
