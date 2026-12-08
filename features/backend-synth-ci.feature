Feature: A backend that cannot be synthesized fails the pull request, not the Amplify build
  The Amplify build deploys this site's backend with papyrus-infra backend-deploy, and a backend that failed to synthesize used to be found there,
  seven minutes in, after four builds in a row had died on "Converting circular structure to JSON". The Backend synth workflow runs Papyrus's
  papyrus-infra backend-synth on the pull request instead: the same synthesis with this site's real configuration, with no AWS credentials and
  no deploy. It runs only when a change can matter, and keeps the pip installs the backend bundles between runs, so it costs a few minutes on
  the pull requests that need it and seconds on the rest.

  Scenario: The workflow runs the Papyrus check with no credentials
    Given the Backend synth workflow
    Then its synth job runs "npx papyrus-infra backend-synth"
    And it gets no AWS credentials and no environment approval
    And it runs on pull requests into develop and into main

  Scenario: A pull request that cannot change the backend skips the synth
    Given the Backend synth workflow
    Then a pull request changing only "docs/notes.md" and "web/index.html" does not synthesize
    And a pull request changing "tests/test_site.py" does not synthesize

  Scenario: A change that can matter synthesizes
    Given the Backend synth workflow
    Then a pull request changing "infra/site.json" synthesizes
    And a pull request changing "package-lock.json" synthesizes
    And a pull request changing "amplify/backend.ts" synthesizes
    And a pull request changing "papyrus.config.ts" synthesizes

  Scenario: Every release pull request synthesizes
    Given the Backend synth workflow
    Then a pull request into main synthesizes whatever it changes

  Scenario: The bundled pip installs are kept between runs
    Given the Backend synth workflow
    Then the synth job keeps the bundle cache directory with a key that names the Papyrus pin
    And the npm downloads are cached

  Scenario: The bump workflow can start the check on a pull request opened with a token
    Given the Backend synth workflow
    Then it can be dispatched by hand and always synthesizes when it is
