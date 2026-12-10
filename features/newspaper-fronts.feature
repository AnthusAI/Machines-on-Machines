Feature: A block of Stories is drawn as a newspaper front
  Ryan, 2026-12-10, reviewed on a local preview: an index block reads like a newspaper front page. The editors' stars choose the sizes (prominence.feature);
  the lead and the features go in a main column two thirds wide, and the minimum Stories are briefs (a small picture, the headline, the date and the blurb) in
  a side column beside it. Briefs never go below the main column: a row of small items under the large ones reads as part of them. Copy lengths vary, so the
  server does not decide how many briefs fit. It sends every candidate, best first; the side column is exactly as tall as the main column and shows as many
  whole briefs as fit, hiding the rest whole, never cut. Room left under the last brief is filled with words: a shown brief's blurb (three lines at most) is
  shown whole where every shown brief still fits. A block with no lead and no feature is a grid of briefs. Blurbs are the same color in every size.

  Scenario: The lead and the features go in the main column and every minimum Story in the side column, in the ranked order
    Given prominence rows of a lead "L", a feature "F" and the minimum Stories "m1, m2, m3, m4, m5"
    When the page is finished
    Then the main column holds "L, F"
    And the side column holds "m1, m2, m3, m4, m5"
    And nothing is set below the main column

  Scenario: A block with nothing featured is a grid of briefs
    Given prominence rows of only the minimum Stories "m1, m2, m3"
    When the page is finished
    Then the block has no main column and no side column
    And the grid below holds "m1, m2, m3"

  Scenario: A page with no prominence rows is left as it is
    Given a page with no prominence rows
    When the page is finished
    Then the page is unchanged

  Scenario: A minimum Story is a brief with its picture, headline, date and blurb
    Given a minimum Story "Brief story" with the blurb "One sentence about it."
    When its card is drawn
    Then it is a brief with the headline "Brief story", a date and the blurb "One sentence about it."

  Scenario: The side column fits whole briefs to the main column's height
    Then from a tablet up the side column is as tall as the main column and adds no height of its own
    And the side column wraps the briefs that do not fit into a column that is clipped, so none is cut
    And a brief's blurb shows three lines at most unless the page marks it whole
    And the site script marks a shown brief's blurb whole only while every shown brief still fits

  Scenario: Blurbs are the same color as the featured cards' blurbs
    Then a brief's blurb sets no color of its own

  Scenario: The home page sends each section's lead, feature and up to fifteen briefs
    Then the home page's section include asks for 17 Stories per section in prominence rows of 4 stream rows
