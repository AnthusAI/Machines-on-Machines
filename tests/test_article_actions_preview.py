import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPOSITORY_ROOT / "web"))

import hooks  # noqa: E402


def page(**fields):
    return SimpleNamespace(settings=SimpleNamespace(identity=SimpleNamespace(production_url="https://machines-on-machines.anth.us")), **fields)


ENTRY = SimpleNamespace(url="/posts/a-story/", title="A story")


class ArticleActionsInPreview(unittest.TestCase):
    def test_a_public_article_has_its_icons(self):
        markup = hooks._article_actions(page(preview=False), ENTRY)
        self.assertIn("mom-article-actions", markup)
        self.assertIn("View as Markdown", markup)

    def test_a_preview_leaves_them_out(self):
        self.assertEqual(hooks._article_actions(page(preview=True), ENTRY), "")

    def test_a_papyrus_release_without_the_field_draws_them(self):
        self.assertIn("mom-article-actions", hooks._article_actions(page(), ENTRY))


if __name__ == "__main__":
    unittest.main()
