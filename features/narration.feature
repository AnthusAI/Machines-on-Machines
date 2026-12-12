Feature: Story narration is off until the site is configured
  Stories and posts can load the Babulus narration player. It is off until web/narration.json carries a site key and an API address.
  While it is off the pages carry no script, no mount and no policy origins, so the live site behaves exactly as it did before.

  Background:
    Given the Machines on Machines site is projected from the fixtures

  Scenario: The committed site has no narration
    When I open the page "/field-notes/a-team-byline-and-no-picture/"
    Then the page does not contain "babul"
    And the page does not contain "mom-narration"

  Scenario: Configured, a story loads the player aimed at its body, mounted in its header
    Given narration is configured with the site key "site-key-123" and the API "https://narration.example.test/prod"
    Then a story's head loads "https://babul.us/embed/v1/babulus.js" with the site key "site-key-123" and the API "https://narration.example.test/prod"
    And a story's header has the player mount
    And no other page type loads the player

  Scenario: Configured, the policy gains the player's origins
    Given narration is configured with the site key "site-key-123" and the API "https://narration.example.test/prod"
    Then the narration policy allows "https://babul.us" for scripts and "https://narration.example.test" for connections and media
