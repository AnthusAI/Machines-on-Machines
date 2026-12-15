import sys
from pathlib import Path

from behave import then

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "tests"))

import blurb_tier_sizes as tiers  # noqa: E402


@then("the lead, feature and minimum blurb sizes are design tokens that never grow as the tier falls")
def step_tokens_descend(context):
    sizes = [tiers.token_pixels(f"blurb-{tier}-size") for tier in tiers.TIERS]
    assert sizes == sorted(sizes, reverse=True), sizes


@then("no tiered blurb rule in the site stylesheet uses a size other than its own tier's token")
def step_rules_use_tokens(context):
    declarations = tiers.blurb_size_declarations()
    wrong = [(selector, size) for tier, selector, size in declarations if size != f"var(--blurb-{tier}-size)"]
    assert declarations and not wrong, wrong
