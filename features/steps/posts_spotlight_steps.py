import re
import shutil
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

from behave import given, then

from preview_local import project_fixture_site


@given("the archive posts were selected for a spotlight {days:d} days ago")
def step_spotlight_site(context, days):
    scratch = Path(tempfile.mkdtemp(prefix="mom-posts-spotlight-test-"))
    context.add_cleanup(shutil.rmtree, scratch, True)
    content = scratch / "content"
    (content / "security").mkdir(parents=True)
    (content / "history").mkdir()
    today = datetime.now(timezone.utc).date()
    context.archived_day = today - timedelta(days=90)
    ratings, selected = {}, []
    for title, kind, rating, recent, spotlight in (
        ("Current spotlight fixture lead", "post", 5, True, False),
        ("Archive spotlight fixture five", "post", 5, False, True),
        ("Archive spotlight fixture four", "post", 4, False, True),
        ("Archive spotlight fixture three", "post", 3, False, True),
        ("Archive outside selection", "post", 5, False, False),
        ("Archive article outside scope", "article", 5, False, True),
        ("History article feature with real art", "article", 4, False, False),
        ("History feature with real art", "post", 4, False, True),
        ("History compact with real art", "post", 3, False, False),
        ("History compact with no art", "post", 3, False, False),
    ):
        slug = title.lower().replace(" ", "-")
        section = "history" if title.startswith("History") else "security"
        relative = f"{section}/{slug}.md"
        image = "image: https://image.example.test/cover.png\n" if title.endswith("with real art") else ""
        stamp = today if recent else context.archived_day
        (content / relative).write_text(
            f"---\ntype: {kind}\nslug: {slug}\ntitle: {title}\ndate: {stamp}\nupdated: {stamp}\n"
            f"{image}authors: [Sam Rivera]\n---\n\nAn archive spotlight fixture.\n", encoding="utf-8",
        )
        ratings[relative] = rating
        if spotlight:
            selected.append(slug)
    context.output_directory = scratch / "out"
    result = project_fixture_site(context.output_directory, content_directory=content, ratings=ratings,
                                  post_spotlight={"selectedOn": (today - timedelta(days=days)).isoformat(),
                                                  "slugs": selected,
                                                  "sectionArticleSlugs": ["history-article-feature-with-real-art"]})
    assert result.returncode == 0, result.stdout + result.stderr


def _spotlight_card(context, title):
    cards = re.findall(r'<div class="papyrus-slot" data-tier="(\w+)"><a\b[^>]*>(.*?)</a>', context.page, re.S)
    matches = [(tier, markup) for tier, markup in cards if f">{title}</span>" in markup]
    assert len(matches) == 1, (title, matches, len(cards))
    return matches[0]


@then('the spotlight places "{title}" at {tier}')
def step_spotlight_tier(context, title, tier):
    assert _spotlight_card(context, title)[0] == tier, title


@then('"{title}" keeps its original date on the card')
def step_spotlight_date(context, title):
    _, markup = _spotlight_card(context, title)
    day = context.archived_day
    assert f"{day.day} {day:%B %Y}" in markup, markup


@then('the post "{title}" has illustrated markup on its card')
def step_spotlight_art(context, title):
    _, markup = _spotlight_card(context, title)
    assert "mom-media" in markup and ("<img " in markup or "mom-art" in markup), markup


@then('the post "{title}" has {presentation} as a compact brief')
def step_compact_illustration(context, title, presentation):
    tier, markup = _spotlight_card(context, title)
    assert tier == "minimum"
    assert ("<img " in markup) == (presentation == "real artwork"), markup
    assert "mom-art" not in markup


@then('the History article "{title}" is featured on the section page')
def step_history_article_feature(context, title):
    articles = re.findall(r'<div class="papyrus-slot" data-tier="feature"><a\b[^>]*>(.*?)</a>', context.page, re.S)
    assert any(title in card for card in articles), (title, articles)
