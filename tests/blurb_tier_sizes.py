"""The blurb's size follows the card's prominence tier (lead, feature, minimum) and nothing else: read from the tokens and the site stylesheet source."""

import json
import re
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
TIERS = ("lead", "feature", "minimum")
BLURB_SELECTOR = re.compile(r"\.mom-blurb|\.rh-brief-blurb|\.mom-reference-card-summary")
RULE = re.compile(r"([^{}]+)\{([^{}]*)\}")


def token_pixels(name):
    tokens = json.loads((REPOSITORY_ROOT / "design/system/tokens.json").read_text())["size"]["tokens"]
    value = next(token["value"] for token in tokens if token["name"] == name)
    assert value.endswith("px"), f"{name} is {value}"
    return float(value[:-2])


def tier_of(selector):
    """The tier a selector draws, or None when it names none: `lead`, `feature` or `minimum` as a tier class, a tier slot, the lead card class or a brief's blurb."""
    if re.search(r"mom-tier-lead|data-tier=\"lead\"|mom-story-card-lead", selector):
        return "lead"
    if re.search(r"mom-tier-feature|data-tier=\"feature\"", selector):
        return "feature"
    if re.search(r"mom-tier-minimum|data-tier=\"minimum\"|rh-brief-blurb", selector):
        return "minimum"
    return None


def blurb_size_declarations():
    """`(tier, selector, font-size value)` for every rule of the site stylesheet source that sizes a tiered blurb."""
    source = re.sub(r"/\*.*?\*/", "", (REPOSITORY_ROOT / "web/css-src/site-theme.src.css").read_text(), flags=re.S)
    found = []
    for selectors, declarations in RULE.findall(source):
        size = re.search(r"(?:^|;)\s*font-size:\s*([^;]+)", declarations)
        if not size:
            continue
        for selector in selectors.split(","):
            selector = selector.strip()
            if BLURB_SELECTOR.search(selector) and tier_of(selector):
                found.append((tier_of(selector), selector, size.group(1).strip()))
    return found
