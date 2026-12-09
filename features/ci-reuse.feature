Feature: A green CI run is reused when the code is identical
  A release of this site is tested up to three times on the same code: on the Papyrus bump pull request into develop, on the release pull request
  (develop into main) and on the push to main that starts the Amplify deploy. Each run takes about four minutes before the deploy can start. When an
  earlier run of the CI and deploy workflow passed on a byte-identical git tree, ci is skipped and the run says which earlier run it relied on.
  The bump pull request's tests still run in full, and any doubt (no match, a failed run, a lookup error) runs ci.

  Scenario: The same tree already passed
    Given an earlier successful run whose tree is T
    When a run starts on tree T
    Then ci is skipped and the summary links the earlier run

  Scenario: A different tree runs ci
    Given no earlier run passed on this tree
    Then ci runs

  Scenario: A failed run is never reused
    Given the only earlier run on this tree failed or was cancelled
    Then ci runs

  Scenario: A lookup problem runs ci
    Given the GitHub API call fails
    Then ci runs

  Scenario: Runs from forks are not believed
    Given a green run from a fork's pull request on the same tree
    Then it is ignored, because the fork supplied its own copy of the workflow

  Scenario: The deploy still needs a pass
    Given a push to main
    Then the deploy waits for the record job, which succeeds only when ci passed or a green run on the same tree was reused

  Scenario: A reused ci still deploys
    Given a push to main
    Then every job after the record job checks its own needs' results, so a skipped ci does not skip the deploy
