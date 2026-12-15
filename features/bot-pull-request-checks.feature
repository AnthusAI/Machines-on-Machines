Feature: Pull requests the automation opens get their required checks and merge themselves
  The Papyrus bump pull request and the release pull request are opened by github-actions[bot] with GITHUB_TOKEN. GitHub holds their own
  pull_request runs ("CI and deploy", "Backend synth") at action_required until someone approves them, and only those runs can satisfy the
  required ci and synth checks: a pull request's required checks come from the check suites tied to it, and a workflow_dispatch run on the head
  branch is not tied to it. Bump pull request #473 sat BLOCKED with auto-merge on and a green dispatched ci until a person merged it; a probe
  pull request went from BLOCKED to CLEAN once its held runs were approved and passed. So the workflows that open these pull requests approve
  the held runs of exactly those pull requests, and the required checks stay as they are.

  Scenario: The held runs of a bump pull request are approved
    Given an open pull request opened by "github-actions[bot]" from a branch of this repository
    And its head commit has held "CI and deploy" and "Backend synth" pull_request runs
    When the held runs are approved
    Then both held runs are approved

  Scenario: Only held pull_request runs of the current head are approved
    Given an open pull request opened by "github-actions[bot]" from a branch of this repository
    And its head commit has a held pull_request run, a running pull_request run and a held run of an older head
    When the held runs are approved
    Then only the held run of the current head is approved

  Scenario: A person's pull request is never approved for
    Given an open pull request opened by "endymion" from a branch of this repository
    And its head commit has held "CI and deploy" and "Backend synth" pull_request runs
    When the held runs are approved
    Then nothing is approved

  Scenario: A fork's pull request is never approved for
    Given an open pull request opened by "github-actions[bot]" from a fork
    And its head commit has held "CI and deploy" and "Backend synth" pull_request runs
    When the held runs are approved
    Then nothing is approved

  Scenario: The runs appear a few seconds after the pull request opens
    Given an open pull request opened by "github-actions[bot]" from a branch of this repository
    And its head commit has no runs yet, then held "CI and deploy" and "Backend synth" pull_request runs
    When the held runs are approved
    Then both held runs are approved

  Scenario: Approval waits until every expected run has appeared
    Given an open pull request opened by "github-actions[bot]" from a branch of this repository
    And its head commit has only a held "CI and deploy" run at first, then also a held "Backend synth" run
    When the held runs are approved
    Then both held runs are approved

  Scenario: Runs that never appear fail loudly
    Given an open pull request opened by "github-actions[bot]" from a branch of this repository
    And its head commit never gets a "Backend synth" pull_request run
    When the held runs are approved
    Then approval fails for the missing run and approves nothing

  Scenario: The bump workflow approves the held runs of the open bump pull request
    Given the Bump Papyrus workflow
    Then a job after the bump approves the held runs of open bump pull requests into develop opened by github-actions
    And it may write actions and only read pull requests and contents
    And it asks the bump to dispatch no CI run

  Scenario: The required checks stay required
    Given the Bump Papyrus workflow
    Then no workflow in this repository dispatches the CI or Backend synth workflow
    And the CI and Backend synth workflows still run on pull requests into develop and main
