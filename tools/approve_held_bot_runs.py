#!/usr/bin/env python3
"""Approve the held `pull_request` runs of a pull request this repository's own automation opened, so its required checks run on it.

The Papyrus bump pull request and the release pull request are opened by github-actions[bot] with GITHUB_TOKEN. GitHub creates their
`pull_request` runs ("CI and deploy", "Backend synth") but holds them at `action_required` until someone approves them. Only those runs can
satisfy the required `ci` and `synth` checks: a pull request's required checks are read from the check suites GitHub ties to the pull request,
and a workflow_dispatch run on the head branch is not tied to it, so its green `ci` never counts (seen on #473 and on two probe pull requests
on 2026-12-09: BLOCKED with a green dispatched `ci`, CLEAN once the held runs were approved and passed).

This approves exactly those held runs and nothing else: only on an open pull request authored by github-actions[bot] from a branch of this
repository, only runs of its current head commit, only `pull_request` runs, and only while they are `action_required`. The checks still have
to pass before auto-merge merges.

Held runs appear a few seconds after the pull request opens or its head moves, so this waits (up to WAIT_SECONDS) until the head commit has
`pull_request` runs before it looks. A head whose runs were not held (a person pushed to the branch) has nothing to approve.

Usage:        python3 tools/approve_held_bot_runs.py <pull request number> [...]
Environment:  GH_TOKEN (actions: write, pull-requests: read), GITHUB_REPOSITORY.
"""

import json
import os
import subprocess
import sys
import time

AUTOMATION_AUTHOR = "github-actions[bot]"
HELD = "action_required"
WAIT_SECONDS = 180
POLL_SECONDS = 10


def gh_json(path, method="GET"):
    output = subprocess.run(["gh", "api", "-X", method, path], check=True, capture_output=True, text=True).stdout
    return json.loads(output) if output.strip() else None


def opened_by_automation(pull_request, repo):
    return (
        pull_request.get("state") == "open"
        and (pull_request.get("user") or {}).get("login") == AUTOMATION_AUTHOR
        and ((pull_request.get("head") or {}).get("repo") or {}).get("full_name") == repo
    )


def held_runs_of_head(runs, head_sha):
    return [run for run in runs if run.get("event") == "pull_request" and run.get("head_sha") == head_sha and run.get("status") == HELD]


def pull_request_runs_of(repo, head_sha):
    runs = gh_json(f"repos/{repo}/actions/runs?head_sha={head_sha}&event=pull_request&per_page=100")["workflow_runs"]
    return [run for run in runs if run.get("event") == "pull_request"]


def approve(repo, number, sleep=time.sleep, wait_seconds=WAIT_SECONDS):
    """Approves the held runs of pull request `number`; returns the ids it approved."""
    pull_request = gh_json(f"repos/{repo}/pulls/{number}")
    if not opened_by_automation(pull_request, repo):
        print(f"#{number} is not an open pull request {AUTOMATION_AUTHOR} opened from this repository; nothing approved.")
        return []
    head_sha = pull_request["head"]["sha"]
    waited = 0
    runs = pull_request_runs_of(repo, head_sha)
    while not runs and waited < wait_seconds:
        sleep(POLL_SECONDS)
        waited += POLL_SECONDS
        runs = pull_request_runs_of(repo, head_sha)
    if not runs:
        print(f"::warning::#{number} has no pull_request runs on {head_sha} after {wait_seconds}s, so its required checks have nothing to report them.")
        return []
    approved = []
    for run in held_runs_of_head(runs, head_sha):
        gh_json(f"repos/{repo}/actions/runs/{run['id']}/approve", method="POST")
        print(f"#{number}: approved held run {run['id']} ({run.get('name')}) on {head_sha}.")
        approved.append(run["id"])
    if not approved:
        print(f"#{number}: no held pull_request run on {head_sha}.")
    return approved


def main(numbers):
    repo = os.environ["GITHUB_REPOSITORY"]
    for number in numbers:
        approve(repo, number)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
