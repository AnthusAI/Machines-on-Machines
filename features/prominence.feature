Feature: Index pages size Stories by quality and keep the best featured
  Ranking only sorts. The editors' stars set how large a Story is drawn on an index page and for how long, like a department-store display window:
  a five-star Story is the lead (the largest card) for 21 days from its publish date, a four-star Story is a feature (the middle size) for 7 days, and
  three stars, two, one and no rating are always the minimum size. A Story is shown once on a page. Papyrus core makes the plan (`page.prominent` and the
  `prominence` attribute of an include); this site only draws the sizes, and a card is never told a rating, only `lead`, `feature` or `minimum`.
  The Articles page, the Posts page, a section's front, the home page's sections and a tag's listing all draw a block as a newspaper front (Ryan,
  2026-12-10): the lead and the features in a main column two thirds wide (a feature with its picture beside its words, on a panel), and the minimum
  Stories as briefs with their blurbs in a side column beside it, never below it. The side column is as tall as the main column and shows as many whole
  briefs as fit, best first (newspaper-fronts.feature). A block with no lead and no feature is a grid of briefs.

  Background:
    Given the site is projected with these ratings
      | story                                  | section      | kind    | age in days | stars |
      | Five star security story               | security     | article | 3           | 5     |
      | Four star law story                    | law-policy   | article | 2           | 4     |
      | Expired five star field note           | field-notes  | article | 40          | 5     |
      | Five star security post                | security     | post    | 3           | 5     |
      | Four star security post                | security     | post    | 2           | 4     |
    And every science article is rated three stars

  Scenario: A section with a five-star article inside its window leads with it
    When I open the page "/security/"
    Then the section page's lead slot holds "Five star security story"
    And "Five star security story" is drawn once on the page

  Scenario: A section with only a four-star article has a feature and no lead
    When I open the page "/law-policy/"
    Then the section page has no lead article, because no article is rated five stars inside its display window
    And the section's articles open with a feature of "Four star law story" in the main column, with minimum cards beside it

  Scenario: A section of three-star and unrated articles has only minimum cards
    When I open the page "/science/"
    Then the section page has no lead article, because no article is rated five stars inside its display window
    And the section's articles are all minimum cards

  Scenario: The first section is the one with the best-ranked story, and a smaller section still has its own feature
    When I open the page "/articles/"
    Then the first section of the page is "Privacy & Security"

  Scenario: A five-star article whose window has ended is a minimum card
    When I open the page "/articles/"
    Then the section "Field Notes" shows only minimum cards, with no lead and no feature

  Scenario: The Articles page sizes each section from its own articles
    When I open the page "/articles/"
    Then the section "Privacy & Security" has a lead in its main column with minimum cards beside it
    And the section "Law & Policy" has a feature and no lead
    And the section "Math & Science" shows only minimum cards, with no lead and no feature
    And the section "Law & Policy" is not the first section

  Scenario: Every story is shown once on the Articles page
    When I open the page "/articles/"
    Then the section "Privacy & Security" shows each story once
    And the section "Law & Policy" shows each story once

  Scenario: The Posts page draws a lead as a cover, a feature as a large picture beside a large headline and the rest as lines
    When I open the page "/posts/"
    Then the section "Privacy & Security" has a lead in its main column with minimum cards beside it
    And the posts section "Privacy & Security" has the cover "Five star security post", the featured post "Four star security post" and lines for the rest

  Scenario: The home page features each section's own stories once
    When I open the page "/"
    Then the home page group of the section "law-policy" has a feature of "Four star law story"
    And no story is shown twice on the page

  @browser
  Scenario Outline: The rows of a section front are at most three across, have no hole and put their pictures on the rhythm
    When I measure the page "<route>" in a browser <width> pixels wide
    Then no row of cards is more than three across, and a phone has one column
    And every row has a card in every column, so no row has a hole
    And a lead spans two columns and the two cards stacked beside it, a feature spans two columns and a card alone in a row spans the row
    And every picture is 16:9 or a rhythm unit shorter and its height is a whole number of rhythm units

    Examples:
      | route        | width |
      | /security/   | 375   |
      | /security/   | 820   |
      | /security/   | 1280  |
      | /security/   | 1440  |
      | /law-policy/ | 375   |
      | /law-policy/ | 820   |
      | /law-policy/ | 1280  |
      | /law-policy/ | 1440  |
      | /science/    | 375   |
      | /science/    | 820   |
      | /science/    | 1280  |
      | /science/    | 1440  |
      | /articles/   | 375   |
      | /articles/   | 820   |
      | /articles/   | 1280  |
      | /articles/   | 1440  |
      | /posts/      | 375   |
      | /posts/      | 820   |
      | /posts/      | 1280  |
      | /posts/      | 1440  |

  @browser
  Scenario Outline: No text in a row of rated stories is drawn below its floor
    When I check the text sizes of "<route>" in a browser <width> pixels wide
    Then no visible text is drawn below its floor

    Examples:
      | route        | width |
      | /security/   | 375   |
      | /security/   | 820   |
      | /security/   | 1280  |
      | /security/   | 1440  |
      | /law-policy/ | 375   |
      | /law-policy/ | 820   |
      | /law-policy/ | 1280  |
      | /law-policy/ | 1440  |
      | /articles/   | 375   |
      | /articles/   | 820   |
      | /articles/   | 1280  |
      | /articles/   | 1440  |
      | /posts/      | 375   |
      | /posts/      | 820   |
      | /posts/      | 1280  |
      | /posts/      | 1440  |
