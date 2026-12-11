Feature: A Papyrus release reaches this site without anyone waiting on each step
  A Papyrus release becomes a bump pull request on develop, which merges itself once its checks pass. When that bump lands, the Release PR
  workflow opens the develop to main release pull request and turns on auto-merge with a merge commit, so the release deploys as soon as the
  checks main requires pass. Nothing waits on an environment approval. Auto-merge waits only for required checks, so where main requires none the
  workflow leaves the pull request for a person instead of merging it before CI.

  Scenario: Only a Papyrus bump opens a release
    Given the Release PR workflow
    Then a push to develop is handled only when its message starts with "chore: bump Papyrus"
    And the schedule and a manual run look at what develop has over main

  Scenario: The release pull request merges itself with a merge commit
    Given the Release PR workflow
    Then it opens one pull request from develop to main and reuses an open one
    And it enables auto-merge with "--auto --merge"
    And its token may write contents, which GitHub requires to enable auto-merge

  Scenario: Auto-merge is never switched on where it would not wait for CI
    Given the Release PR workflow
    Then it checks main for required status checks before it enables auto-merge

  Scenario: The release pull request gets its checks from its own pull request runs
    Given the Release PR workflow
    Then it approves the held runs of the release pull request before it enables auto-merge
    And it dispatches no workflow, because a dispatched run never satisfies a pull request's required check

  Scenario: A release merged by auto-merge still deploys
    Auto-merge merges with GITHUB_TOKEN, and a push made by that token starts no workflow, so the push to main alone would never deploy.
    Given the Release PR workflow
    Then after the release pull request merges it dispatches the CI and deploy workflow on main
    And every run deploys main's head when it has no successful deploy and none is running
    And a dispatch on main deploys like a push to main

  Scenario: No workflow waits on an environment approval
    Given every workflow in this repository
    Then none of them declares an environment
