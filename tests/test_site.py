import importlib.util
import json
import re
import shutil
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from projection_support import REPOSITORY_ROOT, page_text, project_to_temporary_directory  # noqa: E402

ARTICLE = "/field-notes/e67d8fe8/the-agents-are-writing-the-benchmarks-now/"
NO_IMAGE_ARTICLE = "/field-notes/d13abb31/a-team-byline-and-no-picture/"
HUMAN_ARTICLE = "/field-notes/22751557/who-owns-an-agents-mistakes/"
PAPYRUS_VERSION = "6.48.0"


def npm_version(pin):
    """PyPI spells the npm prerelease 5.69.0 as 5.69.0.dev2; compare in npm's spelling."""
    return re.sub(r"\.dev(\d+)$", r"-next.\1", pin)


class CardImageTest(unittest.TestCase):
    def test_stored_media_paths_become_root_absolute(self):
        sys.path.insert(0, str(REPOSITORY_ROOT / "web"))
        try:
            import hooks
        finally:
            sys.path.pop(0)
        self.assertEqual(hooks._card_image("media/assets/a-story/cover.png"), "/assets/a-story/cover.png")
        self.assertEqual(hooks._card_image("assets/a-story/cover.png"), "/assets/a-story/cover.png")
        self.assertEqual(hooks._card_image("/assets/a-story/cover.png"), "/assets/a-story/cover.png")
        self.assertEqual(hooks._card_image("https://example.com/cover.jpg"), "https://example.com/cover.jpg")
        self.assertIsNone(hooks._card_image(None))


class BylineRuleTest(unittest.TestCase):
    """The byline is "By various bots", plus " and <name>" for each person named as an author (or an editor who approved it). A review stamp (`reviewedBy`) never
    changes it: naming the reviewer once turned Ryan's own stories into "By various bots, reviewed by Ryan Porter"."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(REPOSITORY_ROOT / "web"))
        try:
            import hooks
        finally:
            sys.path.pop(0)
        cls.hooks = hooks

    def byline(self, type="article", authors=(), drafted_by="agent", approved_by=None, reviewed_by=None):
        from types import SimpleNamespace

        data = {"drafting": {"by": drafted_by}}
        if approved_by:
            data["approval"] = {"status": "approved", "by": approved_by}
        if reviewed_by is not None:
            data["reviewedBy"] = {"name": reviewed_by, "at": "2026-11-22T10:00:00Z"}
        return self.hooks._byline(SimpleNamespace(type=type, authors=list(authors), data=data))

    def test_a_story_with_no_named_person_is_by_various_bots(self):
        self.assertEqual(self.byline(), "By various bots")
        self.assertEqual(self.byline(authors=["AI"]), "By various bots")

    def test_a_named_author_joins_the_bots(self):
        self.assertEqual(self.byline(authors=["Ryan Porter"]), "By various bots and Ryan Porter")
        self.assertEqual(self.byline(approved_by="Ada Reader"), "By various bots and Ada Reader")

    def test_the_author_who_also_reviewed_the_story_stays_in_the_byline(self):
        self.assertEqual(self.byline(authors=["Ryan Porter"], reviewed_by="Ryan Porter"), "By various bots and Ryan Porter")

    def test_a_reviewer_never_appears_in_the_byline(self):
        self.assertEqual(self.byline(reviewed_by="Ana Reviewer"), "By various bots")
        self.assertEqual(self.byline(authors=["Ryan Porter"], reviewed_by="Ana Reviewer"), "By various bots and Ryan Porter")
        self.assertEqual(self.byline(approved_by="Ada Reader", reviewed_by="Ada Reader"), "By various bots and Ada Reader")
        self.assertEqual(self.byline(authors=["Sam Rivera"], drafted_by="person", reviewed_by="Ana Reviewer"), "By Sam Rivera")

    def test_a_post_never_has_a_byline(self):
        self.assertEqual(self.byline(type="post"), "")
        self.assertEqual(self.byline(type="post", authors=["Sam Rivera"]), "")
        self.assertEqual(self.byline(type="post", reviewed_by="Ana Reviewer"), "")

    def test_the_markdown_twin_and_core_byline_use_the_same_rule(self):
        from types import SimpleNamespace

        entry = SimpleNamespace(type="article", authors=["Ryan Porter"], data={"drafting": {"by": "AI"}, "reviewedBy": {"name": "Ryan Porter", "at": "2026-11-29T10:00:00Z"}})
        self.assertEqual(self.hooks.byline(entry), self.hooks._byline(entry))
        self.assertEqual(self.hooks.byline(entry), "By various bots and Ryan Porter")


class RepositoryContractTest(unittest.TestCase):
    def test_papyrus_is_pinned_in_all_four_places(self):
        pinned = {
            "package.json": json.loads((REPOSITORY_ROOT / "package.json").read_text())["dependencies"]["@anthusai/papyrus"],
            "infra/package.json": json.loads((REPOSITORY_ROOT / "infra" / "package.json").read_text())["dependencies"]["@anthusai/papyrus"],
            "infra/site.json": json.loads((REPOSITORY_ROOT / "infra" / "site.json").read_text())["papyrusVersion"],
            "requirements-publication.txt": npm_version((REPOSITORY_ROOT / "requirements-publication.txt").read_text().strip().split("==")[-1]),
        }
        self.assertEqual(set(pinned.values()), {PAPYRUS_VERSION}, pinned)

    def test_posts_and_articles_each_have_an_address(self):
        projection = json.loads((REPOSITORY_ROOT / "web" / "projection.json").read_text())
        self.assertEqual(projection["storyTypes"], {"default": "post", "types": ["post", "article"]})
        self.assertEqual(projection["urls"]["types"]["post"]["base"], "posts")
        self.assertEqual(projection["urls"]["types"]["article"]["base"], "articles")

    def test_the_site_identity_is_consistent(self):
        site = json.loads((REPOSITORY_ROOT / "infra" / "site.json").read_text())
        projection = json.loads((REPOSITORY_ROOT / "web" / "projection.json").read_text())
        self.assertEqual(site["siteId"], "machines-on-machines")
        self.assertEqual(projection["homePage"]["references"]["corpus"], "knowledge-corpus-ai-ml-research")  # the copied canonical corpus from read.p.apyr.us
        self.assertEqual(site["cms"]["siteOrigin"], projection["site"]["productionUrl"])
        self.assertEqual(site["cms"]["consoleOrigin"], "https://newsroom.machines-on-machines.anth.us")
        self.assertTrue(site["cms"]["cliRemoteLogin"] and site["cms"]["cliOnFederationClient"])
        self.assertEqual((site["github"]["ownerId"], site["github"]["repoId"]), (152415604, 1442003636))

    def test_the_home_page_plugin_is_on(self):
        self.assertIn('"home-page",', (REPOSITORY_ROOT / "papyrus.config.ts").read_text())

    def test_the_notifications_plugin_is_on_and_keeps_the_address_out_of_the_repository(self):
        config = (REPOSITORY_ROOT / "papyrus.config.ts").read_text()
        self.assertIn('name: "notifications"', config)
        self.assertNotIn("endymion", config)

    def test_the_weekly_and_daily_lists_are_offered_to_readers_and_carry_no_schedule_here(self):
        config = (REPOSITORY_ROOT / "papyrus.config.ts").read_text()
        for list_id in ("weekly", "daily"):
            self.assertIn(f'id: "{list_id}"', config)
        self.assertEqual(config.count('kind: "roundup"'), 2)
        # When a list goes out is the site's lists document, never this file: one place for the time.
        self.assertNotIn("sendAt", config)
        self.assertNotIn("cadence:", config)

    def test_the_concept_grid_reserves_the_site_card_by_height_not_by_a_row_count(self):
        css = (REPOSITORY_ROOT / "web" / "css-src" / "site-theme.src.css").read_text()
        rule = [line for line in css.splitlines() if ".mom-page-top + .mom-wiki-grid::before" in line]
        self.assertEqual(len(rule), 1, rule)
        self.assertIn("padding-bottom: 80%", rule[0])
        self.assertNotIn("span", rule[0], "a fixed count of rows reserved three blank rows once the cards grew")

    def test_an_article_headline_fills_its_width_instead_of_balancing_its_lines(self):
        css = (REPOSITORY_ROOT / "web" / "css-src" / "site-theme.src.css").read_text()
        rule = [line for line in css.splitlines() if line.startswith(".mom-headline {")]
        self.assertEqual(len(rule), 1, rule)
        self.assertIn("text-wrap: pretty", rule[0])
        self.assertNotIn("balance", rule[0])

    def test_the_site_is_left_to_expire_instead_of_being_purged(self):
        config = (REPOSITORY_ROOT / "papyrus.config.ts").read_text()
        self.assertIn('cache: { invalidation: "off", htmlSMaxAgeSeconds: 300, livePrefixes: liveForumPrefixes }', config)

    def test_the_site_stylesheets_are_generated_from_their_sources(self):
        sys.path.insert(0, str(REPOSITORY_ROOT / "tools"))
        import sync_design_assets
        self.assertEqual(sync_design_assets.stale_copies(), [])

    def test_every_published_stylesheet_is_a_phone_block_and_a_scaled_block(self):
        for name in ("css/site-theme.css", "assets/mom-tokens.css", "assets/mom-components.css"):
            text = (REPOSITORY_ROOT / "web" / name).read_text()
            self.assertEqual(len(re.findall(r"(?m)^@media \(max-width: 599px\) \{$", text)), 1, name)
            self.assertEqual(len(re.findall(r"(?m)^@media \(min-width: 600px\) \{$", text)), 1, name)
            phone, scaled = text.split("@media (min-width: 600px) {")
            if name.startswith("css/"):
                self.assertIn("font-size: 17px", phone)
                self.assertIn("font-size: 14px", scaled)

    def test_no_stylesheet_draws_a_border_or_a_shadow(self):
        offenders = []
        for path in (REPOSITORY_ROOT / "web").rglob("*.css"):
            for number, line in enumerate(path.read_text().splitlines(), 1):
                if re.search(r"(?<![\w-])(border(-(top|right|bottom|left))?|box-shadow|text-shadow)\s*:\s*(?!0|none|\s)", line) and "border-radius" not in line:
                    offenders.append(f"{path.name}:{number}")
        self.assertEqual(offenders, [])

    def test_on_is_the_biggest_word_in_the_wordmark_and_sits_behind_it(self):
        tokens = (REPOSITORY_ROOT / "web" / "assets" / "mom-tokens.css").read_text()
        components = (REPOSITORY_ROOT / "web" / "assets" / "mom-components.css").read_text()
        on_scale = float(re.search(r"--wordmark-on-scale:\s*([\d.]+)em;", tokens).group(1))
        self.assertGreater(on_scale, 1.0)
        self.assertIn("--wordmark-seal-tilt:", tokens)
        seal_rule = re.search(r"\.mom-wordmark-on \{([^}]*)\}", components).group(1)
        for declaration in ("font-size: var(--wordmark-on-scale)", "border-radius: 50%", "transform: rotate(var(--wordmark-seal-tilt))", "z-index: 0", "background: var(--seal)", "color: var(--on-seal)"):
            self.assertIn(declaration, seal_rule)
        self.assertRegex(components, r"\.mom-wordmark > span:not\(\.mom-wordmark-on\) \{[^}]*z-index: 1")
        self.assertNotRegex(components, r"\.mom-wordmark-on \{[^}]*font-size: 0\.")

    def test_the_palette_stays_neutral_like_a_newspaper(self):
        tokens = (REPOSITORY_ROOT / "web" / "assets" / "mom-tokens.css").read_text()
        colors = re.findall(r"--([\w-]+):\s*#([0-9a-fA-F]{6});", tokens)
        self.assertTrue(colors)
        for name, value in colors:
            if name in ("focus", "seal"):
                continue
            channels = [int(value[index:index + 2], 16) for index in (0, 2, 4)]
            self.assertLessEqual((max(channels) - min(channels)) / 255, 0.35, f"--{name}: #{value} is too colorful")

    def test_links_inherit_their_color_without_outranking_components(self):
        theme = (REPOSITORY_ROOT / "web" / "css" / "site-theme.css").read_text()
        self.assertIn(":where(body.mom a) { color: inherit; }", theme)
        self.assertNotRegex(theme, r"(?m)^body\.mom a \{")

    def test_the_notification_emails_use_the_one_email_theme_and_it_matches_the_site_tokens(self):
        config = (REPOSITORY_ROOT / "papyrus.config.ts").read_text()
        self.assertIn('import emailTheme from "./design/newsletter/email-theme.json";', config)
        self.assertIn("theme: emailTheme,", config)
        self.assertNotIn("e2725f", config)  # the old hand-typed coral theme
        theme_config = json.loads((REPOSITORY_ROOT / "design" / "newsletter" / "email-theme.json").read_text())
        tokens = (REPOSITORY_ROOT / "design" / "system" / "tokens.css").read_text()

        def token(name):
            return re.search(rf"--{name}: (#[0-9a-fA-F]{{6}});", tokens).group(1).lower()

        self.assertEqual(theme_config["headerBand"].lower(), token("brand"))
        self.assertEqual(theme_config["buttonFill"].lower(), token("brand"))
        self.assertEqual(theme_config["buttonText"].lower(), token("on-brand"))
        self.assertEqual(theme_config["headerText"].lower(), token("on-brand-accent"))
        self.assertEqual(theme_config["text"].lower(), token("ink"))  # copy is navy, never black
        self.assertEqual(theme_config["background"].lower(), token("panel"))
        self.assertEqual(theme_config["muted"].lower(), token("ink-muted"))

        def luminance(color):
            channels = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
            return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

        def contrast(a, b):
            high, low = sorted((luminance(a), luminance(b)), reverse=True)
            return (high + 0.05) / (low + 0.05)

        self.assertGreaterEqual(contrast(theme_config["buttonText"], theme_config["buttonFill"]), 4.5)
        self.assertGreaterEqual(contrast(theme_config["headerText"], theme_config["headerBand"]), 4.5)

    def test_the_newsletter_theme_is_valid_and_its_wordmark_image_exists(self):
        theme_config = json.loads((REPOSITORY_ROOT / "design" / "newsletter" / "email-theme.json").read_text())
        wordmark_path = REPOSITORY_ROOT / "web" / "assets" / "email" / theme_config["wordmarkImageUrl"].rsplit("/", 1)[-1]
        self.assertTrue(wordmark_path.is_file(), wordmark_path)
        png_header = wordmark_path.read_bytes()[:24]
        pixel_width, pixel_height = int.from_bytes(png_header[16:20], "big"), int.from_bytes(png_header[20:24], "big")
        self.assertEqual((pixel_width, pixel_height), (theme_config["wordmarkWidth"] * 2, theme_config["wordmarkHeight"] * 2))
        self.assertTrue(theme_config["wordmarkImageUrl"].startswith("https://machines-on-machines.anth.us/assets/email/"))
        try:
            from papyrus_content.email_render import EmailFooter, render_issue, theme_from_config
        except ImportError:
            self.skipTest("Papyrus is not installed")
        theme = theme_from_config(theme_config, "Machines on Machines")
        footer = EmailFooter(site_name="Machines on Machines", site_url="https://machines-on-machines.anth.us/", reason="You get this because you subscribed.", manage_url="#preview", unsubscribe_url="#preview", postal_address="1 Example Way")
        sample = (REPOSITORY_ROOT / "design" / "newsletter" / "sample-weekly.md").read_text()
        mail = render_issue(subject="The Weekly", markus=sample, theme=theme, footer=footer, site_url="https://machines-on-machines.anth.us/", list_name="The Weekly")
        self.assertIn("mom-wordmark-on-navy-2x.png", mail.html)
        self.assertIn("Drafted by AI", mail.text)
        self.assertLess(len(mail.html.encode()), 100_000)

    def test_the_word_desk_appears_nowhere_in_the_site(self):
        offenders = [
            str(path.relative_to(REPOSITORY_ROOT))
            for root in ("web", "tests/fixtures")
            for path in (REPOSITORY_ROOT / root).rglob("*")
            if path.is_file() and re.search(r"\bdesk\b", path.read_text(errors="ignore"), re.I)
        ]
        self.assertEqual(offenders, [])


@unittest.skipUnless(
    importlib.util.find_spec("papyrus") is not None,
    "the papyrus-newsroom package is not installed",
)
class ProjectedSiteTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = project_to_temporary_directory()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.out, ignore_errors=True)

    def test_the_home_page_fills_its_slots_in_order(self):
        home = page_text(self.out, "/")
        main = home[home.index("<main"):]
        markers = ['class="mom-section-title">Top Stories', "mom-story-card-lead", "mom-sticker", 'class="mom-band mom-band-machine"', 'class="mom-band mom-band-machine"', 'id="mom-home-videos"', 'mom-home-all-stories', 'aria-label="Findings"', 'id="mom-home-conversations"', 'id="mom-home-concepts"']
        position = 0
        for marker in markers:
            found = main.find(marker, position)
            self.assertNotEqual(found, -1, marker)
            position = found + 1

    def test_the_footer_links_to_the_newsletters_subscribe_page(self):
        home = page_text(self.out, "/")
        footer = home[home.index('class="mom-footer'):]
        self.assertIn('<a href="/notifications/">Newsletters</a>', footer)

    def test_the_four_bands_are_the_same_colour(self):
        home = page_text(self.out, "/")
        self.assertEqual(home.count("mom-band-machine"), 4)
        self.assertNotIn("mom-band-brand", home)

    def test_robots_txt_names_googlebot_and_google_extended_as_allowed(self):
        robots = (self.out / "robots.txt").read_text()
        history = "Disallow: /_story-history/\n"
        self.assertTrue(robots.startswith("User-agent: *\nAllow: /\n" + history))
        self.assertIn("\nUser-agent: Googlebot\nAllow: /\n" + history, robots)
        self.assertIn("\nUser-agent: Google-Extended\nAllow: /\n" + history, robots)
        self.assertEqual(robots.count("Disallow:"), 3)
        self.assertNotIn("Disallow: /\n", robots)
        self.assertTrue(robots.rstrip().endswith("/sitemap.xml"))

    def test_the_home_page_ends_with_findings_and_lists_each_accepted_reference_once(self):
        home = page_text(self.out, "/")
        findings = home.split('aria-label="Findings"')[1].split("</section>")[0]
        self.assertNotIn("home-page-explainer", home)
        self.assertLessEqual(findings.count('class="mom-reference-card"'), 16)
        self.assertNotIn("youtube.com/watch", findings)
        self.assertNotIn("Just Found", home)
        self.assertIn('<a href="/findings/">More Findings…</a>', findings)
        self.assertNotIn("home-page-tile", home)
        self.assertEqual(len(re.findall(r'href="(https?://[^"]*)"', findings)), len(set(re.findall(r'href="(https?://[^"]*)"', findings))))

    def test_every_card_has_an_image_or_placeholder_art(self):
        home = page_text(self.out, "/")
        for card in re.findall(r'<a class="mom-(?:story|reference|thread)-card[^"]*".*?</a>', home, re.S):
            self.assertTrue("<img" in card or "mom-art " in card, card[:120])

    def test_a_reference_without_an_image_gets_seeded_art_for_its_address(self):
        findings = page_text(self.out, "/findings/")
        paper = re.search(r'<a class="(?:mom-reference-card[^"]*|rh-brief rh-finding)" href="https://arxiv.org/abs/0000.10001".*?</a>', findings, re.S).group(0)
        self.assertIn("mom-art-pages", paper)

    def test_the_home_page_has_one_h1_and_no_hairline_markup(self):
        home = page_text(self.out, "/")
        self.assertEqual(home.count("<h1"), 1)
        self.assertNotIn("<hr", home)

    def test_provenance_chips_say_who_made_what(self):
        article = page_text(self.out, ARTICLE)
        self.assertIn("By various bots and Ada Reader", article)
        self.assertNotIn("Approved by", article)
        human = page_text(self.out, HUMAN_ARTICLE)
        self.assertIn("By Sam Rivera", human)
        self.assertIn("Editor’s pick", human)
        self.assertNotIn("various bots", human)

    def test_the_article_page_has_a_spine_with_the_section_and_no_colour_key(self):
        article = page_text(self.out, ARTICLE)
        self.assertIn('class="mom-spine"', article)
        self.assertNotIn("% read", article)
        self.assertNotIn("What the colors mean", article)

    def test_the_spine_tells_the_stylesheet_how_long_the_section_name_is(self):
        article = page_text(self.out, "/field-notes/0c1c0bfa/steer-a-story/")
        self.assertIn("--mom-spine-characters: 20", article)  # "Machines on Field Notes"
        self.assertIn("Field Notes", article)

    def test_the_spine_type_is_the_smaller_of_the_usual_size_and_what_fits_the_name(self):
        theme = (REPOSITORY_ROOT / "web" / "css" / "site-theme.css").read_text()
        self.assertIn("var(--mom-spine-characters", theme)
        self.assertRegex(theme, r"font-size: min\(clamp\(32px, 5\.6vh, 70px\), calc\(var\(--mom-spine-room\)")
        self.assertIn("min-height: 521px", theme)  # too short for a vertical spine: it goes away

    def test_an_article_without_an_image_gets_a_slim_band_of_art_not_a_full_size_block(self):
        article = page_text(self.out, NO_IMAGE_ARTICLE)
        self.assertIn("mom-article-hero mom-article-hero-band", article)
        self.assertNotIn("mom-ratio-", article)
        theme = (REPOSITORY_ROOT / "web" / "css" / "site-theme.css").read_text()
        self.assertRegex(theme, r"\.mom-article-hero-band \.mom-card-image \{[^}]*height: 96px")

    def test_an_article_with_an_image_keeps_the_wide_picture(self):
        article = page_text(self.out, ARTICLE)
        self.assertIn('<div class="mom-article-hero"><span class="mom-media"><img class="mom-card-image"', article)
        self.assertNotIn("mom-ratio-", article)

    def test_a_legacy_team_byline_is_not_presented_as_a_person_or_an_approval(self):
        article = page_text(self.out, NO_IMAGE_ARTICLE)
        self.assertIn("By the editors", article)
        self.assertNotIn("By Papyrus Editorial Team", article)
        self.assertNotIn("Approved by", article)

    def test_a_blockquote_becomes_a_pull_quote_and_a_hashtag_with_a_wiki_page_becomes_a_link(self):
        article = page_text(self.out, ARTICLE)
        self.assertIn("mom-pull-quote-text", article)
        self.assertIn('<a class="mom-hashtag" href="/wiki/agent-evals/">#AgentEvals</a>', article)

    def test_a_single_markus_pull_quote_is_drawn_as_the_publications_pull_quote(self):
        article = page_text(self.out, ARTICLE)
        self.assertIn('<blockquote class="mom-pull-quote-text">A benchmark is only as honest as the agent that grades it.</blockquote>', article)
        self.assertNotIn("markus-pull-quote--default", article)
        self.assertIn("markus-pull-quote--quiet", article)

    def test_the_section_page_has_the_sticker_and_topic_bands_with_words(self):
        section = page_text(self.out, "/field-notes/")
        self.assertIn("Machines</span><span class=\"mom-wordmark-on\">on</span><span>Machines", section)
        self.assertIn("New this week", section)
        self.assertIn("Editors are watching", section)

    def test_the_seed_sections_are_gone_from_the_navigation_and_their_addresses_are_not_projected(self):
        projection = json.loads((REPOSITORY_ROOT / "web" / "projection.json").read_text())
        self.assertEqual([link["label"] for link in projection["nav"]["links"]], ["Privacy & Security", "Safety & Alignment", "Agents", "Math & Science", "History", "Gaming", "Art", "Law & Policy", "Full Self Driving", "Music", "Findings", "Videos", "Conversations", "Concepts"])
        self.assertEqual(list(projection["urls"]["sections"]), ["wiki", "issues"])
        for route in ("/papyrus/", "/how-to/"):
            self.assertFalse((self.out / route.strip("/") / "index.html").exists(), route)
        self.assertNotIn('href="/papyrus/"', page_text(self.out, "/"))
        self.assertNotIn('href="/how-to/"', page_text(self.out, "/"))

    def test_the_wiki_term_page_says_machines_on_meaning_and_names_a_human_reviewer_without_an_ai_disclaimer(self):
        wiki = page_text(self.out, "/wiki/durable-execution/")
        self.assertIn("Machines on Meaning", wiki)
        self.assertNotIn("Edited by AI", wiki)
        self.assertNotIn("Draft, not yet reviewed", wiki)
        self.assertIn('class="mom-term-hash"', wiki)
        reviewed = page_text(self.out, "/wiki/agent-evals/")
        self.assertIn("Reviewed by Ada Reader on 29 October 2026", reviewed)

    def test_the_wiki_term_page_no_longer_lists_stories_by_scanning_hashtags(self):
        """The Stories of a Concept come from the Concept index block (Papyrus), from the Concept relations, ranked and sized like the news index. The hook's own scan of the
        hashtag tags, with its "Stories that use this term" grid, is gone: a Story that only carries the hashtag is not listed."""
        wiki = page_text(self.out, "/wiki/durable-execution/")
        self.assertNotIn("Stories that use this term", wiki)
        self.assertNotIn("mom-wiki-stories", wiki)
        self.assertNotIn("/field-notes/998b7482/durable-execution-for-agents/", wiki.split('class="mom-article-body mom-wiki-body"', 1)[1].split("</article>", 1)[0])

    def test_the_concept_index_has_its_headings_in_every_public_language(self):
        words = {tag: json.loads((REPOSITORY_ROOT / "web" / "strings" / f"{tag}.json").read_text(encoding="utf-8")) for tag in ("en", "es-419", "zh-Hans")}
        self.assertEqual((words["en"]["concept.stories"], words["en"]["concept.references"]), ("Stories", "Findings"))
        for tag, strings in words.items():
            self.assertTrue(strings["concept.stories"].strip() and strings["concept.references"].strip(), tag)
            self.assertNotIn("\u2014", strings["concept.stories"] + strings["concept.references"])

    def test_the_concept_index_headings_and_width_are_styled_by_selector(self):
        css = (REPOSITORY_ROOT / "web" / "css" / "site-theme.css").read_text(encoding="utf-8")
        self.assertIn(".papyrus-concept-index h2", css)
        self.assertIn(".papyrus-concept-index", css)
        self.assertNotIn("mom-wiki-stories", css)

    def test_findings_opens_with_a_front_of_the_unfiled_sources_and_has_no_pending_panel(self):
        findings = page_text(self.out, "/findings/")
        top = findings[findings.index('class="mom-section mom-refs-lead"'):]
        self.assertIn('<div class="papyrus-rows papyrus-front"', top.split("</section>")[0])
        self.assertNotIn("Found by machines", findings)
        self.assertNotIn("Accepted</h2>", findings)

    def test_conversations_lists_threads_and_each_thread_has_a_page(self):
        conversations = page_text(self.out, "/conversations/")
        self.assertEqual(conversations.count('class="mom-forum-row"'), 19)
        self.assertNotIn("mom-thread-card", conversations)
        thread = page_text(self.out, "/conversations/b1c2d3e4f501/")
        self.assertIn("Is a judge that shares training data still a judge?", thread)

    def test_proposals_are_not_on_the_public_site(self):
        self.assertNotIn("Proposal", page_text(self.out, "/"))
        self.assertFalse((self.out / "proposals").exists())

    def test_the_component_gallery_renders_every_component_and_is_not_indexed(self):
        gallery = page_text(self.out, "/design/")
        for marker in ("mom-wordmark", "mom-sticker", "mom-spine", "mom-band", "mom-story-card", "mom-reference-card", "mom-thread-card", "mom-proposal-row", "mom-chip", "mom-button", "mom-nav-pill", "mom-wire-card", "mom-wiki-card", "mom-pull-quote", "mom-art"):
            self.assertIn(marker, gallery)
        self.assertIn("noindex", gallery)
        self.assertNotIn("/design/", (self.out / "sitemap.xml").read_text())

    def test_both_themes_ship_their_tokens(self):
        tokens = (self.out / "assets" / "mom-tokens.css").read_text()
        self.assertIn("prefers-color-scheme: dark", tokens)
        self.assertIn(':root[data-theme="dark"]', tokens)
        self.assertIn(":root {", tokens)
        self.assertIn("/assets/mom-tokens.css", page_text(self.out, "/"))

    def test_no_projected_page_says_desk_or_hides_that_a_machine_wrote_it(self):
        for path in self.out.rglob("*.html"):
            self.assertIsNone(re.search(r"\bdesk\b", path.read_text(), re.I), path)


if __name__ == "__main__":
    unittest.main()
