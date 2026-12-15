Feature: A blurb is never larger on a lower prominence tier
  Quality sets prominence (Ryan, 2026-12-09): a five-star Story is drawn largest, a four-star one in between and a three-star one at the minimum. The blurb under a card follows
  the same order in every layout and at every width: the lead's blurb is at least the feature's, and the feature's at least the minimum's. The three sizes are design tokens.

  Scenario: The tier blurb sizes are tokens in descending order
    Then the lead, feature and minimum blurb sizes are design tokens that never grow as the tier falls

  Scenario: Every tiered blurb rule in the site stylesheet takes its own tier's token
    Then no tiered blurb rule in the site stylesheet uses a size other than its own tier's token
