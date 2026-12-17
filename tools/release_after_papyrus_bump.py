"""Dispatch release planning only after an observed bot bump reaches develop."""

import argparse
import base64
import json
import os
import re
import subprocess
import time

from approve_held_bot_runs import AUTOMATION_AUTHOR, gh_json

POLL_SECONDS = 20
WAIT_SECONDS = 900
VERSION = r"[0-9]+\.[0-9]+\.[0-9]+"


def read_pin(repo, ref):
    document = gh_json(f"repos/{repo}/contents/infra/site.json?ref={ref}")
    pin = json.loads(base64.b64decode(document["content"]))["papyrusVersion"]
    if not isinstance(pin, str) or not re.fullmatch(VERSION, pin):
        raise ValueError(f"Expected a stable Papyrus version on {ref}; got {pin!r}")
    return tuple(map(int, pin.split(".")))


def just_landed_bump_numbers(repo, before_sha):
    observed_pin = read_pin(repo, "develop")
    if observed_pin <= read_pin(repo, before_sha) or observed_pin <= read_pin(repo, "main"):
        return []
    version = ".".join(map(str, observed_pin))
    # GitHub's head and base filters narrow the lookup to this exact stable pin.
    candidates = gh_json(
        f"repos/{repo}/pulls?state=closed&base=develop&head={repo.split('/')[0]}:chore/bump-papyrus-{version}"
    )
    return [pull["number"] for pull in candidates if pull["merged_at"]]


def bump_state(repo, number, before_sha):
    pull = gh_json(f"repos/{repo}/pulls/{number}")
    head = pull["head"]
    match = re.fullmatch(f"chore/bump-papyrus-({VERSION})", head["ref"])
    if (
        not match
        or pull["user"]["login"] != AUTOMATION_AUTHOR
        or (head.get("repo") or {}).get("full_name") != repo
        or pull["base"]["ref"] != "develop"
    ):
        return "skip"
    if pull["state"] == "open":
        return "wait"
    if not pull["merged"]:
        return "skip"
    merge_sha = pull["merge_commit_sha"]
    # Compare the exact merge commit, not the feature branch SHA (a bump is squash-merged).
    if gh_json(f"repos/{repo}/compare/{before_sha}...{merge_sha}")["status"] != "ahead":
        return "skip"
    ancestry = gh_json(f"repos/{repo}/compare/{merge_sha}...develop")["status"]
    if ancestry not in ("identical", "ahead"):
        return "wait"
    develop_pin = read_pin(repo, "develop")
    if develop_pin < tuple(map(int, match[1].split("."))):
        return "skip"
    return "release" if develop_pin > read_pin(repo, "main") else "skip"


def handoff(repo, numbers, before_sha, wait_seconds=WAIT_SECONDS, sleep=time.sleep):
    pending = list(dict.fromkeys([*numbers, *just_landed_bump_numbers(repo, before_sha)]))
    for attempt in range(wait_seconds // POLL_SECONDS + 1):
        for number in pending[:]:
            state = bump_state(repo, number, before_sha)
            if state == "release":
                subprocess.run(
                    ["gh", "workflow", "run", "release-pr.yml", "--repo", repo, "--ref", "main"],
                    check=True,
                )
                print(f"Papyrus bump #{number} reached develop; dispatched release planning.")
                return
            if state == "skip":
                pending.remove(number)
        if not pending:
            break
        if attempt < wait_seconds // POLL_SECONDS:
            sleep(POLL_SECONDS)
    print("No qualifying merged Papyrus bump; the release schedule remains the backstop.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", required=True)
    parser.add_argument("numbers", nargs="*", type=int)
    parser.add_argument("--wait-seconds", type=int, default=WAIT_SECONDS)
    args = parser.parse_args()
    handoff(os.environ["GITHUB_REPOSITORY"], args.numbers, args.before, args.wait_seconds)


if __name__ == "__main__":
    main()
