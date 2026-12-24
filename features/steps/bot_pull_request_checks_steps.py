"""Steps for features/bot-pull-request-checks.feature: approving the held pull_request runs of pull requests the automation opened."""

import importlib.util
import json
import re
import subprocess

import yaml
from behave import given, then, when

from projection_support import REPOSITORY_ROOT

WORKFLOWS = REPOSITORY_ROOT / ".github" / "workflows"
REPO = "o/r"
HEAD = "c" * 40
OLDER_HEAD = "d" * 40


def load_approver():
    spec = importlib.util.spec_from_file_location("approve_held_bot_runs", REPOSITORY_ROOT / "tools" / "approve_held_bot_runs.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(run_id, name, status="action_required", head_sha=HEAD):
    """A run as GitHub lists it: a held run is status "completed" with conclusion "action_required"."""
    if status == "action_required":
        return {"id": run_id, "name": name, "event": "pull_request", "status": "completed", "conclusion": "action_required", "head_sha": head_sha}
    return {"id": run_id, "name": name, "event": "pull_request", "status": status, "conclusion": None, "head_sha": head_sha}


def triggers(workflow):
    # YAML 1.1 reads the key `on` as the boolean True.
    return workflow.get(True) or workflow.get("on")


@given('an open pull request opened by "{author}" from a branch of this repository')
def step_pull_request(context, author):
    context.pull_request = {"state": "open", "user": {"login": author}, "head": {"sha": HEAD, "repo": {"full_name": REPO}}}


@given('an open pull request opened by "{author}" from a fork')
def step_fork_pull_request(context, author):
    context.pull_request = {"state": "open", "user": {"login": author}, "head": {"sha": HEAD, "repo": {"full_name": "fork/r"}}}


@given('its head commit has held "{first}" and "{second}" pull_request runs')
def step_held_runs(context, first, second):
    context.listings = [[run(1, first), run(2, second)]]


@given("its head commit has a held pull_request run, a running pull_request run and a held run of an older head")
def step_mixed_runs(context):
    context.listings = [[run(1, "CI and deploy"), run(2, "Backend synth", status="in_progress"), run(3, "CI and deploy", head_sha=OLDER_HEAD)]]


@given('its head commit has no runs yet, then held "{first}" and "{second}" pull_request runs')
def step_late_runs(context, first, second):
    context.listings = [[], [], [run(1, first), run(2, second)]]


@given('its head commit has only a held "{first}" run at first, then also a held "{second}" run')
def step_partial_runs(context, first, second):
    context.listings = [[run(1, first)], [run(1, first)], [run(1, first), run(2, second)]]


@given('its head commit never gets a "{name}" pull_request run')
def step_never_runs(context, name):
    context.listings = [[run(1, "CI and deploy")]]


@when("the held runs are approved")
def step_approve(context):
    approver = load_approver()
    context.failure = None
    listings = list(context.listings)
    context.calls = []

    def github(path, method="GET"):
        context.calls.append((method, path))
        if path == f"repos/{REPO}/pulls/7":
            return context.pull_request
        if "/actions/runs?" in path:
            return {"workflow_runs": listings.pop(0) if len(listings) > 1 else listings[0]}
        if path.endswith("/approve") and method == "POST":
            return None
        raise AssertionError(f"unexpected call {method} {path}")

    approver.gh_json = github
    try:
        context.approved = approver.approve(REPO, 7, sleep=lambda seconds: None)
    except approver.MissingRuns as error:
        context.approved = []
        context.failure = str(error)


@then("both held runs are approved")
def step_both(context):
    assert context.approved == [1, 2], context.approved
    assert ("POST", f"repos/{REPO}/actions/runs/1/approve") in context.calls


@then("only the held run of the current head is approved")
def step_only_current(context):
    assert context.approved == [1], context.approved


@then("approval fails for the missing run and approves nothing")
def step_fails(context):
    assert context.failure and "Backend synth" in context.failure, context.failure
    assert not any(method != "GET" for method, _ in context.calls), context.calls


@then("nothing is approved")
def step_nothing(context):
    assert context.approved == [], context.approved
    assert not any(method != "GET" for method, _ in context.calls), context.calls


@given("the Bump Papyrus workflow")
def step_bump(context):
    context.source = (WORKFLOWS / "bump-papyrus.yml").read_text()
    context.workflow = yaml.safe_load(context.source)


@then("a job after the bump approves the held runs of open bump pull requests into develop opened by github-actions")
def step_bump_job(context):
    job = context.workflow["jobs"]["approve-checks"]
    assert job["needs"] == "bump"
    script = next(step["run"] for step in job["steps"] if "run" in step)
    assert "--base develop" in script and "--state open" in script and "--author app/github-actions" in script
    selector = re.search(r"--jq '([^']+)'", script)
    assert selector, script
    candidates = [
        {"number": 41, "headRefName": "chore/bump-papyrus-6.54.2", "isCrossRepository": False},
        {"number": 42, "headRefName": "chore/bump-papyrus-6.54.2", "isCrossRepository": True},
        {"number": 43, "headRefName": "chore/bump-papyrus-6.54.2-rc.1", "isCrossRepository": False},
        {"number": 44, "headRefName": "chore/bump-another-tool-6.36.3", "isCrossRepository": False},
    ]
    selection = subprocess.run(
        ["jq", "-r", selector[1]], input=json.dumps(candidates), capture_output=True,
        text=True, check=True, timeout=5,
    )
    assert selection.stdout.strip() == "41", selection.stdout
    assert "python3 tools/approve_held_bot_runs.py" in script
    assert any(str(step.get("uses", "")).startswith("actions/checkout") for step in job["steps"])


@then("it may write actions and only read pull requests and contents")
def step_bump_permissions(context):
    assert context.workflow["jobs"]["approve-checks"]["permissions"] == {"contents": "read", "pull-requests": "read", "actions": "write"}


@then("it asks the bump to dispatch no CI run")
def step_bump_no_dispatch(context):
    assert "ci-workflow" not in context.workflow["jobs"]["bump"].get("with", {})


@then("no workflow in this repository dispatches the CI or Backend synth workflow")
def step_no_dispatch_anywhere(context):
    for path in WORKFLOWS.glob("*.yml"):
        dispatches = [line for line in path.read_text().splitlines() if "gh workflow run" in line]
        assert all("--ref main" in line for line in dispatches), path.name


@then("the CI and Backend synth workflows still run on pull requests into develop and main")
def step_still_required(context):
    for name in ("deploy.yml", "backend-synth.yml"):
        workflow = yaml.safe_load((WORKFLOWS / name).read_text())
        assert set(triggers(workflow)["pull_request"]["branches"]) == {"develop", "main"}, name
    deploy = yaml.safe_load((WORKFLOWS / "deploy.yml").read_text())
    synth = yaml.safe_load((WORKFLOWS / "backend-synth.yml").read_text())
    assert "ci" in deploy["jobs"] and "synth" in synth["jobs"]
