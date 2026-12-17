"""Exercise the bump handoff entry point with captured GitHub command traffic."""

import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from textwrap import dedent

from behave import given, then, when
import yaml


ROOT = Path(__file__).resolve().parents[2]

FAKE_GH = dedent("""\
    #!/usr/bin/env python3
    import base64, json, os, sys
    from pathlib import Path

    case = os.environ["BUMP_CASE"]
    repo = "example/site"
    with Path(os.environ["GH_CALLS"]).open("a+") as log:
        log.seek(0)
        history = log.read()
        log.write(" ".join(sys.argv[1:]) + "\\n")
    if sys.argv[1:] == ["workflow", "run", "release-pr.yml", "--repo", repo, "--ref", "main"]:
        sys.exit(0)
    method, flag, verb, path = sys.argv[1:]
    assert (method, flag, verb) == ("api", "-X", "GET")
    if path == f"repos/{repo}/pulls/42":
        waiting = case == "still-pending" or (case == "pending-then-landed" and path not in history)
        print(json.dumps({
            "state": "open" if waiting else "closed",
            "merged": not waiting and case != "closed-failed",
            "merge_commit_sha": "merged-sha",
            "base": {"ref": "develop"},
            "head": {
                "ref": "chore/bump-papyrus-6.10.0" + ("-rc.1" if case == "prerelease" else ""),
                "repo": {"full_name": "other/fork" if case == "fork" else repo},
            },
            "user": {"login": "someone" if case == "wrong-author" else "github-actions[bot]"},
        }))
    elif path == f"repos/{repo}/compare/before-sha...merged-sha":
        print(json.dumps({"status": "behind" if case == "historical-unreleased" else "ahead"}))
    elif path == f"repos/{repo}/pulls?state=closed&base=develop&head=example:chore/bump-papyrus-6.10.0":
        print(json.dumps([{"number": 42, "merged_at": "2026-12-17T11:00:00Z"}] if case in {
            "already-landed", "duplicate-candidate", "historical-unreleased"
        } else []))
    elif path == f"repos/{repo}/compare/merged-sha...develop":
        print(json.dumps({"status": "diverged" if case == "merge-not-on-develop" else "ahead"}))
    elif path.startswith(f"repos/{repo}/contents/infra/site.json?ref="):
        if path.endswith("before-sha"):
            pin = "6.10.0" if case == "unchanged-before-run" else "6.9.9"
        elif path.endswith("main"):
            pin = "6.10.0" if case == "already-released" else "6.9.9"
        else:
            pin = "6.9.8" if case == "version-rolled-back" else "6.10.0"
        print(json.dumps({"content": base64.b64encode(json.dumps({"papyrusVersion": pin}).encode()).decode()}))
    else:
        sys.exit(f"Unexpected command: {sys.argv[1:]}")
    """)


@given("the Bump Papyrus handoff runs after held-check approval")
def step_workflow(context):
    workflow = yaml.safe_load((ROOT / ".github/workflows/bump-papyrus.yml").read_text())
    handoff = workflow["jobs"]["release-after-bump"]
    assert handoff["needs"] == ["capture-develop", "approve-checks"]
    assert "if" not in handoff
    assert workflow["jobs"]["bump"]["needs"] == "capture-develop"
    assert workflow["concurrency"] == {"group": "bump-papyrus", "cancel-in-progress": False}
    assert handoff["permissions"] == {"contents": "read", "pull-requests": "read", "actions": "write"}
    assert handoff["env"]["GH_TOKEN"] == "${{ github.token }}"
    assert handoff["steps"][-1]["run"] == 'python3 tools/release_after_papyrus_bump.py --before "$BEFORE_SHA" $BUMP_PRS'


@when('the handoff observes a "{case}" Papyrus bump')
def step_handoff(context, case):
    with TemporaryDirectory() as directory:
        fake_gh = Path(directory) / "gh"
        fake_gh.write_text(FAKE_GH)
        fake_gh.chmod(0o755)
        logfile = Path(directory) / "calls"
        env = {
            **os.environ,
            "PATH": directory + os.pathsep + os.environ["PATH"],
            "GITHUB_REPOSITORY": "example/site",
            "GH_CALLS": str(logfile),
            "BUMP_CASE": case,
        }
        # Eliminate the polling sleep without replacing the script or its command-line main.
        (Path(directory) / "sitecustomize.py").write_text("import time\ntime.sleep = lambda _: None\n")
        env["PYTHONPATH"] = directory
        observed_open = [] if case in {"already-landed", "historical-unreleased", "unchanged-before-run", "no-bump"} else ["42"]
        result = subprocess.run(
            [sys.executable, "tools/release_after_papyrus_bump.py", "--before", "before-sha",
             "--wait-seconds", "20", *observed_open],
            cwd=ROOT, env=env, capture_output=True, text=True, timeout=10,
        )
        assert result.returncode == 0, (result.stdout, result.stderr)
        context.gh_calls = logfile.read_text().splitlines()


@then("the handoff makes {dispatches:d} release dispatches on main")
def step_dispatches(context, dispatches):
    writes = [call for call in context.gh_calls if not call.startswith("api -X GET ")]
    assert writes == ["workflow run release-pr.yml --repo example/site --ref main"] * dispatches
