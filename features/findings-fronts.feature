Feature: Findings are newspaper fronts sized by the editors' stars
  Ryan, 2026-12-10: Findings move to the layout that uses the quality rating signal (Papyrus epic PPY-fb6150, the Stories' fronts of PPY-3c4b68). Ranking
  only sorts; the stars set the sizes. An accepted five-star finding inside its display window (21 days from the day it was accepted) leads, an accepted
  four-star one inside its window (7 days) is a feature, and every other finding is a brief in a side column beside them, in the page's ranked order. Papyrus
  decides the plan (`page.prominent_references`); the site never reads a rating. Briefs only ever go beside the main column, never under it, and a block with
  nothing inside a window is a grid of briefs, never large cards.

  /findings/ is a front of the findings in no section, then a front for each section, then the rest of the list, which loads as the reader scrolls.
  /<section>/findings/ is a front of the section's findings, then the rest of its list. A brief links to somebody else's page: it opens in a new tab and says
  so with the external-link icon, it prints no star rating and no word on who accepted it (reference-cards-unlabelled.feature), and its headline and blurb are the source's words. The top front takes its candidates
  from the first page of the list, so it never repeats a finding the list or its data files hold.

  Scenario: The top front features the two newest four-star findings and sets the next as briefs beside them
    Given the "some" Reference case is projected
    When I open the case page "/findings/"
    Then the top front's main column holds findings 5 and 15 of the case as features, in that order
    And the top front's side column holds the next unfiled findings of the first page, best first, as briefs
    And no address appears twice across the lead, the blocks, the list and its data files
    And the lead and the list reach every unfiled finding exactly once

  Scenario: A section with no rated finding is a grid of briefs, and its name links to its own list
    Given the "some" Reference case is projected
    When I open the case page "/findings/"
    Then the "Privacy & Security" front is a grid of 6 briefs
    And the references section "Privacy & Security" links to "/security/findings/" and ends with "More Privacy & Security findings…"
    And the references section "Agents" links to "/agents/findings/" and has no More link
    And every findings in a block is filed under that block's section

  Scenario: Nothing filed under a section: a front, then one list, and no block
    Given the "none" Reference case is projected
    When I open the case page "/findings/"
    Then the top front's main column holds findings 5 and 15 of the case as features, in that order
    And the page has no block for any section
    And the lead and the list reach all 200 findings exactly once

  Scenario: Everything filed under a section: only section fronts
    Given the "all" Reference case is projected
    When I open the case page "/findings/"
    Then the page has no lead, no list, no Load more link and no empty sentence
    And the first block is "Privacy & Security"
    And the "Privacy & Security" front is a grid of 6 briefs

  Scenario: Only a few findings: the top front is a grid of the unfiled ones
    Given the "few" Reference case is projected
    When I open the case page "/findings/"
    Then the top front is a grid of both unfiled findings
    And the page has no list and no Load more link

  Scenario: A section's own Findings page is a front, then the rest of its list
    Given the "all" Reference case is projected
    When I open the case page "/security/findings/"
    Then the page has no heading other than its title
    And the top front is a grid of 6 briefs
    And the lead and the list reach all 70 findings filed under "Privacy & Security" exactly once

  Scenario: A brief opens the source in a new tab, says so, says who accepted it and marks the source's words
    Given the "some" Reference case is projected
    When I open the case page "/findings/"
    Then every brief opens its source in a new tab with the external-link icon
    And no brief or featured card prints a star rating or says who accepted it
    And every brief's blurb carries the class core clamps and fills

  Scenario: A featured finding is the site's Reference card with its summary, sized by its tier
    Given the "some" Reference case is projected
    When I open the case page "/findings/"
    Then every featured finding is a Reference card with its summary and the class of its tier
    And the front adds layout names only: no star value and no window in its attributes

  Scenario: The fronts carry core's layout rules and fill script once
    Given the "some" Reference case is projected
    When I open the case page "/findings/"
    Then the page carries core's front rules once
