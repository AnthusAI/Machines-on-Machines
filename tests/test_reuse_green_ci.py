"""The decision, the trust filter and the tree lookup of tools/reuse_green_ci.py. Nothing here calls GitHub."""

import importlib.util
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("reuse_green_ci", REPOSITORY_ROOT / "tools" / "reuse_green_ci.py")
reuse = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reuse)

TREE = "a" * 40
OTHER = "b" * 40


def run(run_id, tree, conclusion="success"):
    return {"id": run_id, "tree": tree, "conclusion": conclusion, "url": f"https://x/{run_id}"}


class ReuseDecision(unittest.TestCase):
    def test_the_newest_green_run_on_the_same_tree_is_reused(self):
        match, _ = reuse.decide(TREE, [run(3, OTHER), run(2, TREE), run(1, TREE)], current_run_id=9)
        self.assertEqual(match["id"], 2)

    def test_a_failed_or_cancelled_run_is_never_reused(self):
        self.assertIsNone(reuse.decide(TREE, [run(1, TREE, "failure"), run(2, TREE, "cancelled")], 9)[0])

    def test_the_current_run_is_never_its_own_match(self):
        self.assertIsNone(reuse.decide(TREE, [run(9, TREE)], current_run_id="9")[0])

    def test_a_bad_tree_or_no_candidates_runs_ci(self):
        self.assertIsNone(reuse.decide("", [run(1, TREE)])[0])
        self.assertIsNone(reuse.decide("not-a-hash", [run(1, "not-a-hash")])[0])
        self.assertIsNone(reuse.decide(TREE, [])[0])

    def test_only_this_repositorys_pushes_to_main_and_pull_requests_are_trusted(self):
        repo = "o/r"
        self.assertTrue(reuse.is_trusted({"event": "push", "head_branch": "main"}, repo))
        self.assertFalse(reuse.is_trusted({"event": "push", "head_branch": "develop"}, repo))
        self.assertTrue(reuse.is_trusted({"event": "pull_request", "head_repository": {"full_name": repo}}, repo))
        self.assertFalse(reuse.is_trusted({"event": "pull_request", "head_repository": {"full_name": "fork/r"}}, repo))
        self.assertFalse(reuse.is_trusted({"event": "workflow_dispatch"}, repo))

    def test_the_tree_comes_only_from_a_successful_ci_tree_job(self):
        self.assertEqual(reuse.tree_from_jobs([{"name": "ci", "conclusion": "success"}, {"name": f"ci-tree {TREE}", "conclusion": "success"}]), TREE)
        self.assertIsNone(reuse.tree_from_jobs([{"name": f"ci-tree {TREE}", "conclusion": "skipped"}]))
        self.assertIsNone(reuse.tree_from_jobs([{"name": f"ci-tree {TREE}", "conclusion": "failure"}]))
        self.assertIsNone(reuse.tree_from_jobs([{"name": "ci-tree zzz", "conclusion": "success"}]))


if __name__ == "__main__":
    unittest.main()
