Feature: A block of Stories is drawn as a newspaper front
  Ryan, 2026-12-10, reviewed on a local preview: an index block reads like a newspaper front page. Papyrus core draws the front (papyrus-front, -top, -main, -rail, -grid)
  and carries its fitting, its blurb clamp and its fill script; this site keeps its own type, colour and picture rules and the card hook that takes tier. The editors' stars choose the sizes (prominence.feature);
  the lead and the features go in a main column two thirds wide, and the minimum Stories are briefs (a small picture, the headline, the date and the blurb) in
  a side column beside it. Briefs never go below the main column: a row of small items under the large ones reads as part of them. Copy lengths vary, so the
  server does not decide how many briefs fit. It sends every candidate, best first; the side column is exactly as tall as the main column and shows as many
  whole briefs as fit, hiding the rest whole, never cut. Room left under the last brief is filled with words: a shown brief's blurb (three lines at most) is
  shown whole where every shown brief still fits. A block with no lead and no feature is a grid of briefs. Blurbs are the same color in every size.

  Scenario: The lead and the features go in the main column and every minimum Story in the side column, in the ranked order
    Given a hook page block of a lead "L", a feature "F" and the minimum Stories "m1, m2, m3, m4, m5"
    When the block is drawn
    Then the main column holds "L, F"
    And the side column holds "m1, m2, m3, m4, m5"
    And nothing is set below the main column

  Scenario: A block with nothing featured is a grid of briefs
    Given a hook page block of only the minimum Stories "m1, m2, m3"
    When the block is drawn
    Then the block has no main column and no side column
    And the grid below holds "m1, m2, m3"

  Scenario: A page whose hook draws fronts carries core's layout rules and fill script once
    Given a hook page that draws two fronts
    When the fronts are drawn
    Then the page carries core's layout rules and fill script once, before the first front

  Scenario: A minimum Story is a brief with its picture, headline, date and blurb
    Given a minimum Story "Brief story" with the blurb "One sentence about it."
    When its card is drawn
    Then it is a brief with the headline "Brief story", a date and the blurb "One sentence about it."

  Scenario: The side column fits whole briefs to the main column's height, in Papyrus core and not in this site
    Then this site's stylesheet and script draw no front of their own and set no blurb clamp or fill
    And this site states the side column's switches at its own breakpoints, because core's are in rem and this site scales its root font
    And a brief's blurb carries the class core clamps and fills

  Scenario: Blurbs are the same color as the featured cards' blurbs
    Then a brief's blurb sets no color of its own

  Scenario: The home page sends each section's lead, feature and up to fifteen briefs
    Then the home page's section include asks for 17 Stories per section in prominence rows of 4 stream rows
