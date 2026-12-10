import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "web"))

import hooks  # noqa: E402
import mom_components as mom  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
from prominence_support import TODAY, prominent_of  # noqa: E402,F401


NO_SECTION_PAGES = lambda name: None


def story(title, topic, updated, kind="post", url="/x/", section_base=None):
    section = SimpleNamespace(is_type=section_base is None, label=topic or "", base=section_base or "posts")
    return SimpleNamespace(type=kind, title=title, url=url, topic=topic, updated=updated, date=updated, section=section, item_id=title, slug=title, summary=SimpleNamespace(lineage_id=title))


def planning_page(stars=None):
    """A page that makes the plan Papyrus makes for a hook (`page.prominent`) from the given private ratings `{title: stars}`."""
    return SimpleNamespace(prominent=prominent_of(stars), strings={}, language="en", primary_language="")


class SectionNamesTest(unittest.TestCase):
    def test_ai_stays_in_capitals_in_a_section_made_from_a_topic(self):
        self.assertEqual(hooks._topic_label(story("a", "ai-safety", "2026-11-01")), "Safety & Alignment")
        self.assertEqual(hooks._topic_label(story("a", "ai-ethics-and-law", "2026-11-01")), "AI Ethics And Law")

    def test_other_topics_are_still_title_cased_and_known_labels_win(self):
        self.assertEqual(hooks._topic_label(story("a", "history", "2026-11-01")), "History")
        self.assertEqual(hooks._topic_label(story("a", "security", "2026-11-01")), "Privacy & Security")


class StoriesBySectionTest(unittest.TestCase):
    def labels(self, entries, story_type="post"):
        return [label for label, _ in hooks._stories_by_section(entries, story_type)]

    def test_each_page_has_only_its_own_type(self):
        entries = [story("a", "science", "2026-11-01", "article"), story("b", "science", "2026-11-02", "post"), story("c", "history", "2026-11-03", "post")]
        self.assertEqual([[entry.title for entry in stories] for _, stories in hooks._stories_by_section(entries, "article")], [["a"]])
        self.assertEqual([[entry.title for entry in stories] for _, stories in hooks._stories_by_section(entries, "post")], [["c"], ["b"]])

    def test_the_sections_are_ordered_the_same_way_for_both_types(self):
        for kind in ("article", "post"):
            entries = [story("o", "history", "2026-10-01", kind), story("n", "science", "2026-11-01", kind), story("m", "science", "2026-10-15", kind)]
            grouped = hooks._stories_by_section(entries, kind)
            self.assertEqual([label for label, _ in grouped], ["Math & Science", "History"])
            self.assertEqual([entry.title for entry in grouped[0][1]], ["n", "m"])

    def test_stories_with_no_section_are_named_for_their_page(self):
        self.assertEqual(self.labels([story("n", "", "2026-11-05", "post")], "post"), ["More posts"])
        self.assertEqual(self.labels([story("n", "", "2026-11-05", "article")], "article"), ["More stories"])

    def test_nothing_else_is_a_story_and_a_story_needs_an_address(self):
        entries = [story("w", "science", "2026-11-01", "wiki_page"), story("r", "science", "2026-11-01", "reference"), story("n", "science", "2026-11-01", url=None)]
        for kind in ("article", "post"):
            self.assertEqual(hooks._stories_by_section(entries, kind), [])

    def test_the_most_recently_updated_section_is_first_and_updated_beats_date(self):
        old = story("old", "history", "2026-10-01")
        late = story("late", "security", "2026-09-01")
        late.updated = "2026-11-04"
        self.assertEqual(self.labels([old, late, story("mid", "science", "2026-11-01")]), ["Privacy & Security", "Math & Science", "History"])

    def test_a_missing_update_falls_back_to_the_date(self):
        dated = story("d", "science", None)
        dated.date = "2026-11-03"
        self.assertEqual(self.labels([story("x", "history", "2026-11-01"), dated]), ["Math & Science", "History"])

    def test_stories_with_no_section_come_last_however_new(self):
        self.assertEqual(self.labels([story("n", "", "2026-11-05"), story("s", "science", "2026-10-01")]), ["Math & Science", "More posts"])

    def test_no_section_is_dropped(self):
        entries = [story(str(i), f"topic-{i}", f"2026-10-{i + 1:02d}") for i in range(12)]
        self.assertEqual(len(self.labels(entries)), 12)


def rated_first(stars):
    """A stand-in for `page.ranked`: the rated stories ahead of the others, stable, as Papyrus core does inside one bucket."""
    return lambda entries: sorted(entries, key=lambda entry: -stars.get(entry.title, 0))


class RankedStoriesBySectionTest(unittest.TestCase):
    def setUp(self):
        self.entries = [story("n", "science", "2026-11-05"), story("m", "science", "2026-11-04"), story("q", "security", "2026-11-03"), story("o", "history", "2026-11-02")]

    def grouped(self, stars):
        return [(label, [entry.title for entry in found]) for label, found in hooks._stories_by_section(self.entries, "post", rated_first(stars))]

    def test_with_no_ratings_the_order_is_newest_first(self):
        self.assertEqual(self.grouped({}), [("Math & Science", ["n", "m"]), ("Privacy & Security", ["q"]), ("History", ["o"])])
        self.assertEqual(self.grouped({}), [(label, [entry.title for entry in found]) for label, found in hooks._stories_by_section(self.entries, "post")])

    def test_a_five_star_story_is_first_in_its_section_and_its_section_is_first(self):
        self.assertEqual(self.grouped({"o": 5}), [("History", ["o"]), ("Math & Science", ["n", "m"]), ("Privacy & Security", ["q"])])
        self.assertEqual(self.grouped({"m": 5})[0], ("Math & Science", ["m", "n"]))

    def test_the_unsectioned_bucket_stays_last_even_when_it_holds_the_best_story(self):
        entries = self.entries + [story("z", "", "2026-11-01")]
        grouped = hooks._stories_by_section(entries, "post", rated_first({"z": 5}))
        self.assertEqual(grouped[-1][0], "More posts")


class SectionedPageTest(unittest.TestCase):
    def setUp(self):
        self.originals = (hooks._page_top, hooks.card)
        hooks._page_top = lambda brand, title, lead, halftone=False, tagline="": f"<top>{title}|{lead}</top>"
        hooks.card = lambda entry, page, variant=None, index=0, count=None, tier=None: f'<a class="mom-story-card {tier}">{entry.title}</a>'

    def tearDown(self):
        hooks._page_top, hooks.card = self.originals

    def test_an_empty_page_says_nothing_has_been_published(self):
        for kind in ("article", "post"):
            html = hooks._sectioned_page(planning_page(), mom.ENGLISH_BRAND, [], kind, "Title", "Lead", NO_SECTION_PAGES)
            self.assertIn("Nothing has been published here yet.", html)
            self.assertNotIn("mom-stories-section", html)

    def test_both_pages_use_the_same_layout(self):
        entries = [story(f"s{i}", "science", "2026-12-0%d" % (i + 1), kind) for i in range(4) for kind in ("article", "post")]
        for kind in ("article", "post"):
            html = hooks._sectioned_page(planning_page({"s3": 5}), mom.ENGLISH_BRAND, entries, kind, "Title", "Lead", NO_SECTION_PAGES)
            self.assertIn('data-tier="lead"', html)
            self.assertEqual(html.count('class="mom-story-card'), 4)


def page_at(path):
    return SimpleNamespace(path=path, language="en", primary_language="", alternates=(), settings=SimpleNamespace(identity=SimpleNamespace(language="en", production_url="https://example.test")))


class MovedPageTest(unittest.TestCase):
    def test_the_old_stories_address_sends_readers_to_articles(self):
        head = hooks.head_extra(page_at("/stories/"))
        self.assertIn('<meta http-equiv="refresh" content="0; url=/articles/">', head)
        self.assertIn('<link rel="canonical" href="/articles/">', head)

    def test_other_pages_are_not_redirected(self):
        self.assertNotIn("refresh", hooks.head_extra(page_at("/articles/")))

    def test_articles_and_posts_listings_are_both_sectioned(self):
        self.assertEqual({kind for kind, _ in hooks.SECTIONED_LISTINGS.values()}, {"article", "post"})
        self.assertEqual(hooks.SECTIONED_LISTINGS["type:article"][1], hooks.ARTICLES_LEAD)


class StoriesLayoutTest(unittest.TestCase):
    """A section's slot sizes come from its own Stories' ratings, never from its rank (Papyrus epic PPY-3c4b68)."""

    def setUp(self):
        self.original = hooks.card
        hooks.card = lambda entry, page, variant=None, index=0, count=None, tier=None: f'<a class="mom-story-card">{entry.title}</a>'

    def tearDown(self):
        hooks.card = self.original

    def section(self, ratings, count=8, rank=0, kind="article"):
        entries = [story(f"s{number}", "science", f"2026-12-0{9 - number}", kind) for number in range(count)]
        return hooks._stories_section(planning_page(ratings), rank, "Math & Science", entries, NO_SECTION_PAGES, kind)

    def tiers(self, html):
        import re
        return re.findall(r'data-tier="(\w+)"', re.sub(r'<(style|script) data-papyrus="prominence">.*?</\1>', "", html, flags=re.S))   # not core's layout rules

    def test_a_section_with_a_five_star_story_in_its_window_leads_with_it(self):
        html = self.section({"s2": 5})
        self.assertIn('<div class="papyrus-front-main"><div class="papyrus-slot" data-tier="lead">', html)
        self.assertEqual(self.tiers(html).count("lead"), 1)

    def test_a_section_with_only_a_four_star_story_has_a_feature_and_no_lead(self):
        html = self.section({"s3": 4})
        self.assertEqual((self.tiers(html).count("lead"), self.tiers(html).count("feature")), (0, 1))
        self.assertIn('<div class="papyrus-front-main"><div class="papyrus-slot" data-tier="feature">', html)

    def test_a_section_of_threes_and_unrated_stories_has_only_minimum_cards(self):
        for ratings in ({}, {f"s{number}": 3 for number in range(8)}, {"s0": 2, "s1": 1}):
            self.assertEqual(set(self.tiers(self.section(ratings))), {"minimum"})

    def test_the_slots_do_not_depend_on_the_sections_rank(self):
        for rank in (0, 1, 7):
            self.assertEqual(self.tiers(self.section({"s2": 5}, rank=rank)), self.tiers(self.section({"s2": 5}, rank=0)))

    def test_a_story_is_shown_once_and_the_ranking_still_orders_the_rest(self):
        html = self.section({"s2": 5, "s5": 4})
        titles = [f"s{number}" for number in range(8) if f">s{number}<" in html]
        self.assertEqual(len(titles), len(set(titles)))
        self.assertEqual(sum(html.count(f">s{number}<") for number in range(8)), len(titles))

    def test_a_plain_section_shows_two_rows_of_three_and_says_how_many_it_has(self):
        html = self.section({}, count=10)
        self.assertEqual(html.count("mom-story-card"), 6)
        self.assertIn("10 stories", html)

    def test_no_row_is_longer_than_three(self):
        import re
        for ratings in ({}, {"s0": 5}, {"s0": 5, "s1": 4, "s2": 4}):
            for count in range(1, 14):
                for found in re.findall(r'data-columns="(\d)"', self.section(ratings, count)):
                    self.assertLessEqual(int(found), 3)

    def test_a_post_section_draws_its_tiers_with_the_post_cards(self):
        self.assertIn('<div class="papyrus-front-main"><div class="papyrus-slot" data-tier="lead">', self.section({"s2": 5}, kind="post"))

    def test_the_head_says_how_many_stories_there_are_when_some_are_not_shown(self):
        self.assertIn("12 stories", hooks._stories_head("Math & Science", 12, 6, None, None))
        self.assertNotIn("stories", hooks._stories_head("Math & Science", 4, 4, None, None))

    def test_a_more_link_exists_only_for_a_section_with_a_page(self):
        self.assertIn('href="/science/"', hooks._stories_head("Math & Science", 12, 6, "/science/", "/science/articles/"))
        self.assertNotIn("<a", hooks._stories_head("Math & Science", 12, 6, None, None))
        self.assertIsNone(hooks._stories_more_href([story("a", "science", "2026-11-01")], NO_SECTION_PAGES))
        self.assertEqual(hooks._stories_more_href([story("a", "science", "2026-11-01"), story("b", "science", "2026-11-01", "article", section_base="science")], NO_SECTION_PAGES), "/science/")


class ConceptWordingTest(unittest.TestCase):
    def test_associations_are_connected_concepts_plus_stories_and_nothing_when_neither(self):
        self.assertEqual(hooks._concept_associations(2, 1), 3)
        self.assertEqual(hooks._concept_associations(0, 4), 4)
        self.assertIsNone(hooks._concept_associations(0, 0))
        self.assertIsNone(hooks._concept_associations(None, None))

    def test_the_card_says_the_number_first_and_carries_it_as_data(self):
        import mom_components as mom
        card = mom.wiki_card("A", "/a/", associations=12)
        self.assertIn(">12 associations<", card)
        self.assertIn('data-associations="12"', card)
        self.assertIn(">1 association<", mom.wiki_card("A", "/a/", associations=1))

    def test_a_card_without_associations_has_no_metric_and_no_type_label(self):
        import mom_components as mom
        card = mom.wiki_card("A", "/a/", associations=None)
        self.assertNotIn("associations", card)
        self.assertNotIn("data-associations", card)
        for word in ("Topic", "Concept"):
            self.assertNotIn(word, card)

    def test_a_connected_term_of_a_concept_kind_loses_its_kind_label_and_others_keep_theirs(self):
        chip = '<a class="papyrus-knowledge-chip" data-kind="%s" href="/x/"><span class="papyrus-knowledge-chip-kind">%s</span><span class="papyrus-knowledge-chip-name">N</span></a>'
        self.assertNotIn("chip-kind", hooks._unlabel_concept_chips(chip % ("topic", "Topic")))
        self.assertIn(">Maker<", hooks._unlabel_concept_chips(chip % ("maker", "Maker")))


class MostConnectedConceptsFirstTest(unittest.TestCase):
    def card(self, name, count=None):
        counted = f' data-associations="{count}"' if count is not None else ""
        return f'<a class="mom-wiki-card" href="/wiki/{name}/"{counted}><span class="mom-wiki-card-term">{name}</span></a>'

    def order(self, html):
        import re
        return re.findall(r'<span class="mom-wiki-card-term">([^<]+)', hooks._most_connected_first(html))

    def test_the_most_associated_concept_comes_first_and_equal_counts_keep_their_order(self):
        html = '<div class="mom-wiki-grid">' + self.card("a", 3) + self.card("b", 4) + self.card("c", 3) + self.card("d", 9) + "</div>"
        self.assertEqual(self.order(html), ["d", "b", "a", "c"])

    def test_a_concept_with_no_count_comes_last(self):
        html = '<div class="mom-wiki-grid">' + self.card("none") + self.card("some", 1) + self.card("more", 5) + "</div>"
        self.assertEqual(self.order(html), ["more", "some", "none"])

    def test_a_page_without_a_concept_grid_is_untouched(self):
        html = "<main><p>nothing here</p></main>"
        self.assertEqual(hooks._most_connected_first(html), html)


if __name__ == "__main__":
    unittest.main()


class ReferencesBySectionTest(unittest.TestCase):
    def reference(self, section, accepted, name="r"):
        return hooks._RankedReference(section, accepted, name)

    def labels(self, references, unsectioned="More findings"):
        return [(label, [found.markup for found in group]) for label, group in hooks._references_by_section(references, unsectioned)]

    def test_the_section_holding_the_best_ranked_reference_is_first_however_recently_it_was_accepted(self):
        # The references arrive already ranked. Cyclotron holds the best one (accepted earliest); Evaluation was accepted into most recently.
        grouped = self.labels([self.reference("Cyclotron", "2026-11-01", "five stars"), self.reference("Evaluation", "2026-11-05", "four stars"),
                               self.reference("Papyrus", "2026-11-04", "three stars"), self.reference("Evaluation", "2026-11-06", "another four")])
        self.assertEqual([label for label, _ in grouped], ["Cyclotron", "Evaluation", "Papyrus"])

    def test_references_keep_the_order_they_came_in_inside_a_section(self):
        grouped = self.labels([self.reference("A", "2026-11-01", "five stars"), self.reference("B", "2026-11-04", "x"), self.reference("A", "2026-11-03", "four stars")])
        self.assertEqual(dict(grouped)["A"], ["five stars", "four stars"])

    def test_references_with_no_section_come_last_under_the_pages_name_and_are_never_given_one(self):
        grouped = self.labels([self.reference("", "2026-11-05", "n"), self.reference("A", "2026-10-01", "a")], "More videos")
        self.assertEqual([label for label, _ in grouped], ["A", "More videos"])

    def test_nothing_in_means_no_sections(self):
        self.assertEqual(hooks._references_by_section([], "More findings"), [])

    def test_every_reference_appears_once(self):
        references = [self.reference(label, "2026-11-0%d" % number, str(number)) for number, label in enumerate(["A", "B", "", "A", "B"], 1)]
        placed = [name for _, group in self.labels(references) for name in group]
        self.assertEqual(sorted(placed), ["1", "2", "3", "4", "5"])

    def test_row_sizes_fill_whole_rows_by_tier(self):
        self.assertEqual(hooks._reference_row_sizes("feature", 20), [1, 3, 3])
        self.assertEqual(hooks._reference_row_sizes("feature", 5), [1, 2, 2])
        self.assertEqual(hooks._reference_row_sizes("feature", 3), [3])
        self.assertEqual(hooks._reference_row_sizes("wide", 20), [3, 3])
        self.assertEqual(hooks._reference_row_sizes("plain", 20), [3])
        self.assertEqual(hooks._reference_row_sizes("plain", 1), [1])
        self.assertEqual(hooks._reference_row_sizes("wide", 4), [2, 2])


class TierCardTest(unittest.TestCase):
    """The card hook is told a tier by a prominence row and maps it to the site's cards."""

    def setUp(self):
        self.original = (hooks._story_card, hooks._is_wiki)
        hooks._story_card = lambda entry, size="large", extra_class=None, strings=None, eager=False: f"story|{extra_class}|{eager}"
        hooks._is_wiki = lambda entry: False
        self.page = planning_page()

    def tearDown(self):
        hooks._story_card, hooks._is_wiki = self.original

    def test_a_story_is_a_lead_card_a_feature_card_or_a_brief(self):
        entry = story("a", "science", "2026-12-01", "article")
        entry.image = entry.image_dark = entry.link = None
        entry.summary_text = "One sentence about it."
        self.assertIn("mom-story-card-lead", hooks.card(entry, self.page, None, 0, 5, "lead"))
        self.assertIn("mom-tier-feature", hooks.card(entry, self.page, None, 1, 5, "feature"))
        brief = hooks.card(entry, self.page, "large", 2, 5, "minimum")
        self.assertTrue(brief.startswith('<a class="rh-brief"'), brief)
        self.assertIn('<span class="rh-brief-title">', brief)
        self.assertIn('<span class="rh-brief-blurb papyrus-brief-blurb">One sentence about it.</span>', brief)

    def test_a_post_is_a_cover_a_brief_or_a_line(self):
        entry = story("a", "science", "2026-12-01", "post")
        entry.image = entry.image_dark = entry.link = None
        self.assertIn("rh-brief-cover", hooks.card(entry, self.page, "post", 0, 5, "lead"))
        brief = hooks.card(entry, self.page, "post", 1, 5, "feature")
        self.assertIn("rh-brief", brief)
        self.assertNotIn("rh-brief-cover", brief)
        self.assertIn("mom-post-line", hooks.card(entry, self.page, "post", 2, 5, "minimum"))

    def test_a_card_without_a_tier_is_drawn_as_it_always_was(self):
        entry = story("a", "science", "2026-12-01", "article")
        self.assertEqual(hooks.card(entry, self.page, "lead"), "story|mom-story-card-lead|True")
