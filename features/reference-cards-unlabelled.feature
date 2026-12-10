Feature: Public Reference cards show no star rating and no badge for who accepted them
  Ryan, 2026-12-10: the pages now give the better References more room by their layout, so a card no longer prints its star rating; and nothing accepted
  automatically is ever made prominent, so an accepted Reference is not tagged by who or what accepted it. This holds on every public page and data file that
  draws a Reference card: Findings, each section's Findings, Videos, the home page's Findings and videos, the section fronts, the paged lists' pages and data
  files, and every language edition. A Reference not yet accepted is never on a public page.

  Scenario: No public page or data file prints a Reference's stars or who accepted it
    When I read every public HTML page and paged-list data file of the site
    Then none of them prints a star rating on a Reference card
    And none of them carries a badge saying a Reference was accepted automatically, by Cyclotron, by AI or by a rule

  Scenario Outline: Every Reference case keeps cards unlabelled
    Given the "<case>" Reference case is projected
    When I read every public HTML page and paged-list data file of the case
    Then none of them prints a star rating on a Reference card
    And none of them carries a badge saying a Reference was accepted automatically, by Cyclotron, by AI or by a rule

    Examples:
      | case  |
      | none  |
      | some  |
      | rated |
