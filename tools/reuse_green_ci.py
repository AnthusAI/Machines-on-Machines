#!/usr/bin/env python3
"""Reuse a green `CI and deploy` run when the code under test is byte-identical (same git tree).

The same tree is tested up to three times on its way to a release: on the Papyrus bump pull request into develop, on the release pull request
(develop into main) and on the push to main that starts the Amplify deploy. When an earlier run of this workflow passed on a byte-identical tree,
the ci job is skipped and the run says which earlier run it relied on. Any doubt (no match, a failed run, a lookup error) means ci runs.

Each run ends with a job named `ci-tree <sha>` that only succeeds when ci passed or was itself justified by a reuse, so the tree a run vouched for
can be read back from the jobs API. Only pushes to main and pull requests from branches of this repository are believed: a fork's pull request runs
the fork's copy of the workflow, which could claim any tree.

This is the same idea as infra/pipeline/reuse_green_tests.py in AnthusAI/Papyrus, reduced to what this repository needs.

Usage (from the checkout under test):  python3 tools/reuse_green_ci.py
Environment: GH_TOKEN (actions: read), GITHUB_REPOSITORY, GITHUB_RUN_ID, GITHUB_OUTPUT, GITHUB_STEP_SUMMARY.
"""

import concurrent.futures
import json
import os
import re
import subprocess
import sys

WORKFLOW = "deploy.yml"
JOB_PREFIX = "ci-tree "
TREE_JOB = re.compile(r"^" + re.escape(JOB_PREFIX) + r"([0-9a-f]{40})$")
TRUSTED_PUSH_BRANCHES = {"main"}
RECENT_RUNS = 50
SIMULTANEOUS_JOB_LOOKUPS = 16


def is_trusted(run, repo):
    if run.get("event") == "push":
        return run.get("head_branch") in TRUSTED_PUSH_BRANCHES
    if run.get("event") == "pull_request":
        return (run.get("head_repository") or {}).get("full_name") == repo
    return False


def tree_from_jobs(jobs):
    """The tree a run vouched for: its successful `ci-tree <sha>` job, else None."""
    for job in jobs:
        match = TREE_JOB.match(job.get("name") or "")
        if match and job.get("conclusion") == "success":
            return match.group(1)
    return None


def decide(tree, candidates, current_run_id=None):
    """candidates: [{id, conclusion, tree, url}], newest first. Returns (the run to reuse or None, why)."""
    if not re.fullmatch(r"[0-9a-f]{40}", tree or ""):
        return None, "no valid tree hash for the code under test"
    for run in candidates:
        if str(run.get("id")) != str(current_run_id) and run.get("tree") == tree and run.get("conclusion") == "success":
            return run, f"run {run.get('id')} passed on the same tree"
    return None, "no earlier run passed on this tree"


def gh_json(path):
    return json.loads(subprocess.run(["gh", "api", path], check=True, capture_output=True, text=True).stdout)


def candidates_newest_first(runs, repo):
    def candidate_for(run):
        jobs = gh_json(f"repos/{repo}/actions/runs/{run['id']}/jobs?per_page=100")["jobs"]
        return {"id": run["id"], "conclusion": run["conclusion"], "tree": tree_from_jobs(jobs), "url": run["html_url"]}

    with concurrent.futures.ThreadPoolExecutor(max_workers=SIMULTANEOUS_JOB_LOOKUPS) as lookups:
        return list(lookups.map(candidate_for, runs))


def write(path_variable, text):
    path = os.environ.get(path_variable)
    if path:
        with open(path, "a", encoding="utf-8") as handle:
            handle.write(text)


def main():
    tree = subprocess.run(["git", "rev-parse", "HEAD^{tree}"], check=True, capture_output=True, text=True).stdout.strip()
    reused, why, url = False, "", ""
    try:
        repo, run_id = os.environ["GITHUB_REPOSITORY"], os.environ.get("GITHUB_RUN_ID")
        runs = gh_json(f"repos/{repo}/actions/workflows/{WORKFLOW}/runs?status=success&per_page={RECENT_RUNS}")["workflow_runs"]
        earlier = [run for run in runs if str(run["id"]) != str(run_id) and is_trusted(run, repo)]
        match, why = decide(tree, candidates_newest_first(earlier, repo), run_id)
        if match:
            reused, url = True, match["url"]
    except Exception as error:  # any lookup problem means: run ci
        why = f"lookup failed, running ci ({type(error).__name__}: {error})"
    write("GITHUB_OUTPUT", f"tree={tree}\nreused={'true' if reused else 'false'}\n")
    if reused:
        write("GITHUB_STEP_SUMMARY", f"Reused a green CI run: tree `{tree}` already passed in {url}. ci was not run again.\n")
        print(f"Reusing {url} (tree {tree})")
    else:
        write("GITHUB_STEP_SUMMARY", f"ci runs: tree `{tree}`. {why}.\n")
        print(f"Running ci: {why}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
