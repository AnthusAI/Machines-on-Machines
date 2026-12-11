Feature: An editorial spotlight makes selected archive posts visible on the Posts index
  A selected post has a separate display window. The post keeps its original date, and a normal lead or feature keeps its place.

  Scenario: Spotlighted posts use remaining larger cards without duplicating or changing stories
    Given the archive posts were selected for a spotlight 0 days ago
    When I open the page "/posts/"
    Then the spotlight places "Current spotlight fixture lead" at lead
    And the spotlight places "Archive spotlight fixture five" at feature
    And the spotlight places "Archive spotlight fixture four" at feature
    And the spotlight places "Archive spotlight fixture three" at minimum
    And the spotlight places "Archive outside selection" at minimum
    And "Archive spotlight fixture four" keeps its original date on the card
    And the post "Archive spotlight fixture five" has illustrated markup on its card
    When I open the page "/articles/"
    Then the section "Privacy & Security" shows only minimum cards, with no lead and no feature

  Scenario: The seven-day and twenty-one-day windows run from spotlight selection
    Given the archive posts were selected for a spotlight 8 days ago
    When I open the page "/posts/"
    Then the spotlight places "Archive spotlight fixture five" at feature
    And the spotlight places "Archive spotlight fixture four" at minimum

  Scenario: After three weeks the archive posts return to their normal cards
    Given the archive posts were selected for a spotlight 22 days ago
    When I open the page "/posts/"
    Then the spotlight places "Current spotlight fixture lead" at lead
    And the spotlight places "Archive spotlight fixture five" at minimum
    And the spotlight places "Archive spotlight fixture four" at minimum


  Scenario: History's selected posts stand out on their section while compact briefs can show real art
    Given the archive posts were selected for a spotlight 0 days ago
    When I open the page "/posts/"
    Then the spotlight places "History feature with real art" at feature
    And the post "History compact with real art" has real artwork as a compact brief
    And the post "History compact with no art" has no artwork as a compact brief
    When I open the page "/history/"
    Then the History article "History article feature with real art" is featured on the section page
    And the spotlight places "History feature with real art" at feature
    And "History feature with real art" keeps its original date on the card
    And the post "History compact with real art" has real artwork as a compact brief
