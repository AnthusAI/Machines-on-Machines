"""Steps for features/backend-synth-ci.feature: the Backend synth workflow is wired to Papyrus's check, runs only when it can matter, and keeps its cache."""

import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

import yaml
from behave import given, then, when

from projection_support import REPOSITORY_ROOT

WORKFLOWS = REPOSITORY_ROOT / ".github" / "workflows"


def load(name):
    text = (WORKFLOWS / name).read_text()
    return text, yaml.safe_load(text)


def triggers(workflow):
    # YAML 1.1 reads the key `on` as the boolean True.
    return workflow.get(True) or workflow.get("on")


def filter_pattern(text):
    """The extended regular expression the changes job greps the changed files with."""
    match = re.search(r"grep -Eq '([^']+)'", text)
    assert match, "the changes job has no file filter"
    return re.compile(match.group(1))


@given("the Backend synth workflow")
def step_workflow(context):
    context.source, context.workflow = load("backend-synth.yml")


@then('its synth job runs "{command}"')
def step_runs(context, command):
    steps = context.workflow["jobs"]["synth"]["steps"]
    assert any(step.get("run") == command for step in steps), steps


@then("it gets no AWS credentials and no environment approval")
def step_no_secrets(context):
    assert "secrets." not in context.source and "aws-actions" not in context.source and "id-token" not in context.source
    for job in context.workflow["jobs"].values():
        assert "environment" not in job
    assert "environment" not in str(context.workflow.get("permissions"))


@then("it runs on pull requests into develop and into main")
def step_branches(context):
    assert set(triggers(context.workflow)["pull_request"]["branches"]) == {"develop", "main"}


def changed(context, files):
    return any(filter_pattern(context.source).search(name) for name in files)


@then('a pull request changing only "{first}" and "{second}" does not synthesize')
def step_two_skip(context, first, second):
    assert not changed(context, [first, second])


@then('a pull request changing "{name}" does not synthesize')
def step_skip(context, name):
    assert not changed(context, [name])


@then('a pull request changing "{name}" synthesizes')
def step_synth(context, name):
    assert changed(context, [name])


@then("a pull request into main synthesizes whatever it changes")
def step_main(context):
    assert '[ "$BASE" = "main" ]' in context.source
    assert context.workflow["jobs"]["changes"]["steps"][0]["env"]["BASE"] == "${{ github.base_ref }}"


@then("the synth job keeps the bundle cache directory with a key that names the Papyrus pin")
def step_cache(context):
    job = context.workflow["jobs"]["synth"]
    assert job["env"]["PAPYRUS_BUNDLE_CACHE_DIR"].endswith("/.papyrus-bundle-cache")
    cache = next(step for step in job["steps"] if str(step.get("uses", "")).startswith("actions/cache"))
    assert cache["with"]["path"] == ".papyrus-bundle-cache"
    assert "steps.pin.outputs.version" in cache["with"]["key"]
    pin = next(step for step in job["steps"] if step.get("id") == "pin")
    assert "papyrusVersion" in pin["run"]


@then("the npm downloads are cached")
def step_npm(context):
    node = next(step for step in context.workflow["jobs"]["synth"]["steps"] if str(step.get("uses", "")).startswith("actions/setup-node"))
    assert node["with"]["cache"] == "npm"


@then("it can be dispatched by hand and always synthesizes when it is")
def step_dispatch(context):
    assert "workflow_dispatch" in triggers(context.workflow)
    assert '"$EVENT" != "pull_request"' in context.source


@given("the Release PR workflow")
def step_release(context):
    context.source, context.workflow = load("release-pr.yml")


@then("a push to develop can start release planning when infra/site.json changes, regardless of its commit message")
def step_push(context):
    push = triggers(context.workflow)["push"]
    assert push["branches"] == ["develop"]
    assert push["paths"] == ["infra/site.json"]
    assert "if" not in context.workflow["jobs"]["release-pr"]
    assert "head_commit.message" not in context.source


@then("the schedule and a manual run look at what develop has over main")
def step_schedule(context):
    assert "schedule" in triggers(context.workflow) and "workflow_dispatch" in triggers(context.workflow)
    assert "compare/main...develop" in context.source


@when('the workflow plans with {ahead:d} commits ahead and Papyrus pins "{main}" on main and "{develop}" on develop')
def step_plan(context, ahead, main, develop):
    plan = next(step["run"] for step in context.workflow["jobs"]["release-pr"]["steps"] if step.get("id") == "plan")
    with TemporaryDirectory() as directory:
        fake_gh = Path(directory) / "gh"
        fake_gh.write_text(
            "#!/usr/bin/env python3\n"
            "import base64, json, os, sys\n"
            "fixture = json.loads(os.environ['PLAN_FIXTURE'])\n"
            "match sys.argv[1:]:\n"
            "    case ['api', 'repos/example/site/compare/main...develop', '--jq', '.ahead_by']:\n"
            "        print(fixture['ahead'])\n"
            "    case ['api', path, '--jq', '.content'] if path.startswith('repos/example/site/contents/infra/site.json?ref='):\n"
            "        data = json.dumps({'papyrusVersion': fixture[path.split('=')[1]]})\n"
            "        print(base64.b64encode(data.encode()).decode())\n"
            "    case _:\n"
            "        sys.exit(f'Unexpected gh command: {sys.argv[1:]}')\n"
        )
        fake_gh.chmod(0o755)
        output = Path(directory) / "result"
        result = subprocess.run(
            ["bash", "-c", plan],
            env={
                "PATH": directory + os.pathsep + os.environ["PATH"],
                "REPO": "example/site",
                "PLAN_FIXTURE": json.dumps({"ahead": ahead, "main": main, "develop": develop}),
                "GITHUB_OUTPUT": str(output),
            },
            capture_output=True,
            text=True,
            timeout=10,
        )
        assert result.returncode == 0, (result.stdout, result.stderr)
        context.plan_output = output.read_text().splitlines()
    context.release_pin = develop
    context.release_ahead = ahead


@then("the workflow plans to {decision} the release")
def step_plan_decision(context, decision):
    expected = ["open=true", f"ahead={context.release_ahead}", f"pin={context.release_pin}"] if decision == "open" else ["open=false"]
    assert context.plan_output == expected, (context.plan_output, expected)


@then("it opens one pull request from develop to main and reuses an open one")
def step_opens(context):
    assert "gh pr list" in context.source and "--base main --head develop --state open" in context.source
    assert "gh pr create" in context.source and context.source.count("gh pr create") == 1


@then('it enables auto-merge with "{flags}"')
def step_auto(context, flags):
    assert f"{flags}" in context.source and re.search(r"gh pr merge .* --auto --merge", context.source)
    assert "--squash" not in context.source


@then("its token may write contents, which GitHub requires to enable auto-merge")
def step_contents_write(context):
    permissions = context.workflow["permissions"]
    assert permissions["contents"] == "write", permissions
    assert permissions["pull-requests"] == "write", permissions


@then("it checks main for required status checks before it enables auto-merge")
def step_guard(context):
    assert context.source.index("required_status_checks") < context.source.index("gh pr merge")


@then("it approves the held runs of the release pull request before it enables auto-merge")
def step_approves(context):
    steps = context.workflow["jobs"]["release-pr"]["steps"]
    approve = next(step for step in steps if "tools/approve_held_bot_runs.py" in str(step.get("run", "")))
    assert "steps.pr.outputs.number" in approve["run"], approve
    assert any(str(step.get("uses", "")).startswith("actions/checkout") for step in steps[: steps.index(approve)])
    assert steps.index(approve) < next(index for index, step in enumerate(steps) if "gh pr merge" in str(step.get("run", "")))
    assert context.workflow["permissions"]["actions"] == "write"


@then("it dispatches no workflow, because a dispatched run never satisfies a pull request's required check")
def step_no_dispatch(context):
    dispatches = [line for line in context.source.splitlines() if "gh workflow run" in line]
    assert all("--ref main" in line for line in dispatches), dispatches


@then("after the release pull request merges it dispatches the CI and deploy workflow on main")
def step_deploy_after_merge(context):
    job = context.workflow["jobs"]["deploy-main"]
    assert job["needs"] == "release-pr" and "!cancelled()" in job["if"]
    steps = "\n".join(step["run"] for step in job["steps"])
    assert steps.index('gh pr view "$RELEASE_PR"') < steps.index("gh workflow run deploy.yml --repo \"$REPO\" --ref main")


@then("every run deploys main's head when it has no successful deploy and none is running")
def step_deploy_backstop(context):
    step = context.workflow["jobs"]["deploy-main"]["steps"][-1]
    assert "if" not in step
    assert "deploy%20%2F%20deploy" in step["run"] and 'select(.conclusion == "success")' in step["run"]
    assert 'select(.status != "completed")' in step["run"]


@then("a dispatch on main deploys like a push to main")
def step_dispatch_deploys(context):
    _, workflow = load("deploy.yml")
    for name in ("current-main", "deploy"):
        condition = workflow["jobs"][name]["if"]
        assert "github.event_name == 'workflow_dispatch'" in condition and "github.ref == 'refs/heads/main'" in condition, name


@given("every workflow in this repository")
def step_all(context):
    context.workflows = {path.name: yaml.safe_load(path.read_text()) for path in WORKFLOWS.glob("*.yml")}


@then("none of them declares an environment")
def step_no_env(context):
    for name, workflow in context.workflows.items():
        for job in workflow["jobs"].values():
            assert "environment" not in job, name
