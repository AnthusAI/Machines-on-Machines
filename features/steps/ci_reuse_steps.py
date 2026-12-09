"""Steps for features/ci-reuse.feature: reusing a green CI run on an identical tree, and the workflow wiring that keeps the deploy gated."""

import importlib.util
import os
import tempfile
import types

import yaml
from behave import given, then, when

from projection_support import REPOSITORY_ROOT

TREE = "a" * 40
OTHER = "b" * 40


def load_reuse():
    spec = importlib.util.spec_from_file_location("reuse_green_ci", REPOSITORY_ROOT / "tools" / "reuse_green_ci.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fake_git():
    """Answers `git rev-parse HEAD^{tree}` for the module under test only, leaving the real subprocess module alone."""
    return types.SimpleNamespace(run=lambda *args, **kwargs: types.SimpleNamespace(stdout=TREE + "\n"))


def run_main(reuse, runs_listed, jobs_of_run):
    """Runs main() against a stand-in for the GitHub API; returns the contents of the output file."""
    def github(path):
        if "/workflows/" in path:
            return {"workflow_runs": runs_listed}
        run_id = int(path.split("/runs/")[1].split("/")[0])
        return {"jobs": jobs_of_run[run_id]}

    reuse.gh_json = github
    reuse.subprocess = fake_git()
    with tempfile.TemporaryDirectory() as directory:
        output = os.path.join(directory, "out")
        os.environ.update({"GITHUB_OUTPUT": output, "GITHUB_REPOSITORY": "o/r", "GITHUB_RUN_ID": "9"})
        os.environ.pop("GITHUB_STEP_SUMMARY", None)
        assert reuse.main() == 0
        return open(output).read()


def listed(run_id, event="push", branch="main", conclusion="success", head_repo="o/r"):
    return {"id": run_id, "event": event, "head_branch": branch, "conclusion": conclusion, "html_url": f"https://x/{run_id}", "head_repository": {"full_name": head_repo}}


def vouching(tree, conclusion="success"):
    return [{"name": f"ci-tree {tree}", "conclusion": conclusion}]


@given("an earlier successful run whose tree is T")
def step_earlier_success(context):
    context.runs, context.jobs = [listed(5)], {5: vouching(TREE)}


@given("no earlier run passed on this tree")
def step_no_earlier(context):
    context.runs, context.jobs = [listed(5)], {5: vouching(OTHER)}


@given("the only earlier run on this tree failed or was cancelled")
def step_only_failed(context):
    context.runs, context.jobs = [listed(5, conclusion="failure"), listed(6, conclusion="cancelled")], {5: vouching(TREE, "failure"), 6: []}


@given("the GitHub API call fails")
def step_api_fails(context):
    context.runs, context.jobs = None, None


@given("a green run from a fork's pull request on the same tree")
def step_fork_run(context):
    context.runs, context.jobs = [listed(5, event="pull_request", branch="feature", head_repo="fork/r")], {5: vouching(TREE)}


@when("a run starts on tree T")
def step_run_starts(context):
    context.output = run_main(load_reuse(), context.runs, context.jobs)


@then("ci is skipped and the summary links the earlier run")
def step_skipped(context):
    assert "reused=true" in context.output and f"tree={TREE}" in context.output, context.output


@then("ci runs")
def step_ci_runs(context):
    reuse = load_reuse()
    if context.runs is None:
        def boom(path):
            raise RuntimeError("api down")
        reuse.gh_json = boom
        reuse.subprocess = fake_git()
        with tempfile.TemporaryDirectory() as directory:
            output = os.path.join(directory, "out")
            os.environ.update({"GITHUB_OUTPUT": output, "GITHUB_REPOSITORY": "o/r", "GITHUB_RUN_ID": "9"})
            reuse.main()
            context.output = open(output).read()
    else:
        context.output = run_main(reuse, context.runs, context.jobs)
    assert "reused=false" in context.output, context.output


@then("it is ignored, because the fork supplied its own copy of the workflow")
def step_fork_ignored(context):
    step_ci_runs(context)


@given("a push to main")
def step_push_to_main(context):
    context.workflow = yaml.safe_load((REPOSITORY_ROOT / ".github" / "workflows" / "deploy.yml").read_text())["jobs"]


@then("the deploy waits for the record job, which succeeds only when ci passed or a green run on the same tree was reused")
def step_deploy_gated(context):
    jobs = context.workflow
    assert "record" in jobs["deploy"]["needs"] and "record" == jobs["current-main"]["needs"]
    assert set(jobs["record"]["needs"]) == {"reuse", "ci"}
    assert jobs["ci"]["if"] == "needs.reuse.outputs.reused != 'true'"
    condition = jobs["record"]["if"]
    assert "needs.reuse.outputs.reused == 'true'" in condition and "needs.ci.result == 'success'" in condition
    assert jobs["record"]["name"].startswith("ci-tree ")
    assert jobs["reuse"]["permissions"] == {"contents": "read", "actions": "read"}


@then("every job after the record job checks its own needs' results, so a skipped ci does not skip the deploy")
def step_reused_ci_deploys(context):
    jobs = context.workflow
    downstream_of_record = {"current-main": ["record"], "deploy": ["record", "current-main"], "design-system": ["deploy"]}
    for job, needs in downstream_of_record.items():
        condition = jobs[job]["if"]
        assert "!cancelled()" in condition, (job, condition)
        for need in needs:
            assert f"needs.{need}.result == 'success'" in condition, (job, need, condition)
