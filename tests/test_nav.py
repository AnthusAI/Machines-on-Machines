import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPOSITORY_ROOT / "web"))
sys.path.insert(0, str(REPOSITORY_ROOT / "tools"))

import hooks  # noqa: E402
import mom_components as mom  # noqa: E402
import sync_section_pages  # noqa: E402

SETTINGS = SimpleNamespace(
    sections=[SimpleNamespace(base="wiki", description="Concept lead")],
    pages=[SimpleNamespace(path="security", description="Security lead"), SimpleNamespace(path="findings", description="Findings lead"), SimpleNamespace(path="empty", description="")],
)


class NavSubtitleTests(unittest.TestCase):
    def test_home_is_the_tagline(self):
        self.assertEqual(hooks._nav_subtitle(SETTINGS, "/"), hooks.TAGLINE)

    def test_sections_and_pages_use_their_configured_descriptions(self):
        self.assertEqual(hooks._nav_subtitle(SETTINGS, "/wiki/"), "Concept lead")
        self.assertEqual(hooks._nav_subtitle(SETTINGS, "/findings/"), "Findings lead")
        self.assertEqual(hooks._nav_subtitle(SETTINGS, "/security/"), "Security lead")

    def test_an_edition_uses_the_name_and_line_of_the_section_in_its_language(self):
        strings = {"section.security.label": "Privacidad", "section.security.description": "Cómo se defienden", "nav./findings/.label": "Hallazgos"}
        self.assertEqual(hooks._nav_label(strings, "/security/", "Privacy"), "Privacidad")
        self.assertEqual(hooks._nav_label(strings, "/findings/", "Findings"), "Hallazgos")
        self.assertEqual(hooks._nav_subtitle(SETTINGS, "/security/", strings), "Cómo se defienden")

    def test_a_section_with_no_name_in_the_language_keeps_its_primary_name(self):
        self.assertEqual(hooks._nav_label({}, "/security/", "Privacy"), "Privacy")
        self.assertEqual(hooks._nav_subtitle(SETTINGS, "/security/", {}), "")

    def test_unknown_destination_has_no_subtitle(self):
        self.assertEqual(hooks._nav_subtitle(SETTINGS, "/nowhere/"), "")
        self.assertEqual(hooks._nav_subtitle(SETTINGS, "/empty/"), "")


class CurrentDestinationTests(unittest.TestCase):
    def current(self, href, path, topic=None):
        entry = SimpleNamespace(type="article", topic=topic) if topic else None
        return hooks._is_current(SimpleNamespace(entry=entry), {"href": href, "primary": href}, path)

    def test_a_destination_is_current_on_its_own_pages(self):
        self.assertTrue(self.current("/art/", "/art/"))
        self.assertTrue(self.current("/art/", "/art/videos/"))

    def test_an_address_that_only_starts_with_the_same_letters_is_another_page(self):
        self.assertFalse(self.current("/art/", "/articles/"))

    def test_a_story_marks_its_section_and_no_other(self):
        self.assertTrue(self.current("/art/", "/posts/1a2b3c4d/a-picture/", topic="art"))
        self.assertFalse(self.current("/music/", "/posts/1a2b3c4d/a-picture/", topic="art"))


class GeneratedNavigationTests(unittest.TestCase):
    def test_the_sections_come_first_in_the_registry_s_order_and_the_other_destinations_keep_theirs(self):
        registry = {**sync_section_pages.registry(), "sections": list(reversed(sync_section_pages.registry()["sections"]))}
        links = sync_section_pages.generated_projection(registry)["nav"]["links"]
        self.assertEqual([link["href"] for link in links[:len(registry["sections"])]], [f"/{section['id']}/" for section in registry["sections"]])
        self.assertEqual([link["href"] for link in links[len(registry["sections"]):]], ["/findings/", "/videos/", "/conversations/", "/wiki/"])


class ArticleInTheFirstRowTests(unittest.TestCase):
    def ordered(self, types):
        stories = [SimpleNamespace(type=type_name, rank=rank) for rank, type_name in enumerate(types)]
        return [story.rank for story in hooks._with_an_article_in_the_first_row(stories)]

    def test_the_best_article_takes_the_last_place_of_a_row_of_posts(self):
        self.assertEqual(self.ordered(["post"] * 4 + ["article", "article"]), [0, 1, 4, 2, 3, 5])

    def test_the_ranking_stays_when_an_article_is_already_in_the_row_or_there_is_none(self):
        self.assertEqual(self.ordered(["post", "article", "post", "post"]), [0, 1, 2, 3])
        self.assertEqual(self.ordered(["post"] * 5), [0, 1, 2, 3, 4])


class MenuMarkupTests(unittest.TestCase):
    def test_button_is_a_named_collapsed_button_controlling_the_panel(self):
        html = mom.menu_button()
        self.assertIn('<button type="button" class="mom-menu-button" aria-label="Menu" aria-expanded="false" aria-controls="mom-menu">', html)
        self.assertIn('data-icon="menu"', html)
        self.assertIn('data-icon="x"', html)

    def test_panel_marks_only_the_current_destination_and_escapes_text(self):
        html = mom.menu_panel([("Home", "/", "Tag & line", False), ("Posts", "/posts/", "", True)])
        self.assertIn("hidden>", html)
        self.assertIn("Tag &amp; line", html)
        self.assertEqual(html.count('aria-current="page"'), 1)
        self.assertEqual(html.count("You are here"), 1)
        self.assertEqual(html.count("mom-menu-sub"), 1)


if __name__ == "__main__":
    unittest.main()
