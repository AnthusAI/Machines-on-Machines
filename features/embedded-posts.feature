Feature: An embedded X post is a quiet card in the site's own colors
  A Story can embed an X post with `::tweet` (Papyrus draws the card from a snapshot saved with the Story, with no script and no request to X). This site only styles it: a
  fill and space, never a hairline border, navy copy in Day and light copy in Night, a round avatar, rounded pictures and a quiet "View on X" link. The card and the plain
  fallback blockquote are styled the same way, and the published stylesheet is generated from its source.

  Scenario: The card is a fill with no hairline and uses the design tokens
    Given the site stylesheet source
    Then every rule for the embedded post card uses design tokens for its colors
    And no rule for the embedded post card draws a border or an outline

  Scenario: The published stylesheet carries the card
    Given the site stylesheet source
    Then the published site stylesheet carries every rule for the embedded post card
