import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "web"))

import hooks  # noqa: E402
from projection_support import REPOSITORY_ROOT, page_text, project_to_temporary_directory  # noqa: E402

CONFIGURED = {"siteKey": "site-key-123", "api": "https://narration.example.test/prod/", "audioOrigin": "https://audio.example.test/clips"}
ARTICLE_ROUTE = "/field-notes/a-team-byline-and-no-picture/"


def story_page(kind="item", entry_type="article", title='Ada & the "Machines"'):
    entry = SimpleNamespace(type=entry_type, title=title, authors=["Ada Lovelace"], data={})
    return SimpleNamespace(kind=kind, entry=entry, path="/field-notes/x/", language="en", strings={}, alternates=())


class NarrationTest(unittest.TestCase):
    def setUp(self):
        self.directory = Path(tempfile.mkdtemp(prefix="mom-narration-"))
        self.original_path = hooks.NARRATION_PATH
        hooks.NARRATION_PATH = self.directory / "narration.json"
        self.addCleanup(shutil.rmtree, self.directory, True)
        self.addCleanup(setattr, hooks, "NARRATION_PATH", self.original_path)

    def configure(self, settings):
        hooks.NARRATION_PATH.write_text(json.dumps(settings), encoding="utf-8")

    def test_the_committed_configuration_is_empty(self):
        committed = json.loads((REPOSITORY_ROOT / "web" / "narration.json").read_text(encoding="utf-8"))
        self.assertEqual(committed, {"siteKey": "", "api": ""})

    def test_unset_means_no_script_no_mount_and_no_policy(self):
        for settings in (None, {"siteKey": "", "api": ""}, {"siteKey": "key", "api": ""}, {"siteKey": "", "api": "https://narration.example.test"}):
            if settings is not None:
                self.configure(settings)
            page = story_page()
            self.assertNotIn("babul", hooks.head_extra(page), settings)
            self.assertEqual(hooks._narration_mount(page), "", settings)
            self.assertEqual(hooks._narration_content_security_policy(), {}, settings)

    def test_set_puts_the_tag_on_a_story_with_the_right_attributes(self):
        self.configure(CONFIGURED)
        head = hooks.head_extra(story_page())
        self.assertIn('<script src="https://babul.us/embed/v1/babulus.js" async ', head)
        self.assertIn('data-babulus-site-key="site-key-123"', head)
        self.assertIn('data-babulus-api="https://narration.example.test/prod"', head)
        self.assertIn('data-babulus-name="Ada &amp; the &quot;Machines&quot;"', head)
        self.assertIn('data-babulus-byline="By Ada Lovelace"', head)
        self.assertIn('data-babulus-root=".mom-article-body"', head)
        self.assertIn('data-babulus-player-host="#mom-narration-player"', head)
        self.assertIn('id="mom-narration-player"', hooks._narration_mount(story_page()))

    def test_a_post_has_no_byline_attribute(self):
        self.configure(CONFIGURED)
        head = hooks.head_extra(story_page(entry_type="post"))
        self.assertIn("data-babulus-site-key", head)
        self.assertNotIn("data-babulus-byline", head)

    def test_set_adds_nothing_on_other_page_types(self):
        self.configure(CONFIGURED)
        for page in (story_page(kind="home"), story_page(kind="listing"), story_page(kind="tag"), story_page(entry_type=hooks.WIKI_TYPE)):
            self.assertNotIn("babul", hooks.head_extra(page), page.kind)
            self.assertEqual(hooks._narration_mount(page), "", page.kind)

    def test_set_adds_the_origins_to_the_policy(self):
        self.configure(CONFIGURED)
        policy = hooks._narration_content_security_policy()
        self.assertEqual(policy["script-src"], ("https://babul.us",))
        self.assertEqual(policy["connect-src"], ("https://narration.example.test", "https://audio.example.test"))
        self.assertEqual(policy["media-src"], ("https://narration.example.test", "https://audio.example.test"))

    def test_the_audio_origin_defaults_to_the_api_origin(self):
        self.configure({"siteKey": "k", "api": "https://narration.example.test/prod"})
        self.assertEqual(hooks._narration_content_security_policy()["media-src"], ("https://narration.example.test",))


class ProjectedNarrationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output = project_to_temporary_directory("mom-narration-site-")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.output, ignore_errors=True)

    def test_the_committed_site_carries_no_narration_anywhere(self):
        for route in ("/", "/articles/", ARTICLE_ROUTE):
            html = page_text(self.output, route)
            self.assertNotIn("babul", html, route)
            self.assertNotIn("mom-narration", html, route)


if __name__ == "__main__":
    unittest.main()
