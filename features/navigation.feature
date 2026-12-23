Feature: The top navigation turns into a menu when it runs out of room
  A phone cannot hold a row of pills, and a row that scrolls sideways hides what is in it. So the bar shows only the destinations that fit after
  the Machines on Machines logo and buries the rest behind a menu button. On a phone that means the logo and the button and nothing else. The button opens
  a menu that covers the whole page under the bar and lists every destination with a line about what it is, taken from the site's own data. The bar lists the newsroom sections by
  name, in the order of `web/sections.json`, then Findings, Videos, Conversations and Concepts. When it runs short of room it buries the last destinations first,
  so the sections come first at every width, and the menu always lists every destination. Articles and Posts keep their pages and leave the navigation: the
  home page links to both. The bar does its sorting in the browser; without JavaScript the same destinations show as a wrapped row, so every page stays reachable.

  Background:
    Given the Machines on Machines site is projected from the fixtures

  Scenario: Every page carries the menu button, the menu and a wrapped row of destinations
    When I open the page "/articles/"
    Then the navigation has a button named "Menu" that controls the menu and starts collapsed
    And the menu is hidden until it is opened
    And the navigation row lists "Home, Privacy & Security, Safety & Alignment, Agents, Math & Science, History, Gaming, Art, Law & Policy, Full Self Driving, Music, Findings, Videos, Conversations, Concepts"
    And the page loads a script that marks it as having JavaScript before it is first drawn

  Scenario: The menu lists every destination with a subtitle from the site's data
    When I open the page "/articles/"
    Then the menu lists "Home, Privacy & Security, Safety & Alignment, Agents, Math & Science, History, Gaming, Art, Law & Policy, Full Self Driving, Music, Findings, Videos, Conversations, Concepts" in that order
    And every destination in the menu has a subtitle
    And the subtitle of every newsroom section is its description in "web/sections.json"
    And the subtitle of "Concepts" is the description of the Concepts section in the projection
    And the subtitle of "Videos" is the description of the Videos page in the projection

  Scenario: The current page is marked in words as well as colour
    When I open the page "/videos/"
    Then the menu marks "Videos" as the current page with "You are here"
    And the menu marks no other destination as the current page

  Scenario: A story marks the section it is filed under
    A story's address names its type, not its section, so the section is marked from the story itself.
    When I open the page "/articles/600114f8/synthetic-security-article-5/"
    Then the menu marks "Privacy & Security" as the current page with "You are here"
    And the menu marks no other destination as the current page

  Scenario: The Articles page is not taken for the Art section
    When I open the page "/articles/"
    Then the menu marks no destination as the current page

  Scenario: The home page marks Home
    When I open the page "/"
    Then the menu marks "Home" as the current page with "You are here"

  Scenario: The menu icons are Lucide icons
    When I open the page "/"
    Then the menu button holds the Lucide "menu" icon and the Lucide "x" icon

  Scenario: The menu type is large enough to read
    Given the site's stylesheet
    Then the menu names are set at 24 pixels and the subtitles at 19 pixels, which are 18 and 14.25 pixels once the 75 percent scale applies
    And the menu destinations are at least 72 pixels tall

  Scenario: The bar no longer scrolls sideways
    Given the site's stylesheet
    Then the rule for ".mom-nav" does not set "overflow-x"

  @browser
  Scenario Outline: A phone shows only the wordmark and a menu button
    When I view the navigation on "/videos/" in a browser <width> pixels wide
    Then the bar shows the wordmark and the menu button and no destinations
    And the page does not scroll sideways

    Examples:
      | width |
      | 375   |
      | 599   |

  @browser
  Scenario Outline: A window without room for every destination buries the last ones first
    When I view the navigation on "/videos/" in a browser <width> pixels wide
    Then the bar shows some destinations in order and the menu button
    And the bar buries Findings, Videos, Conversations and Concepts before any section
    And every destination the bar does not show is in the menu
    And the page does not scroll sideways

    Examples:
      | width |
      | 700   |
      | 1024  |
      | 1440  |
      | 1920  |

  @browser
  Scenario: A laptop shows eight sections and leaves Findings, Videos, Conversations and Concepts to the menu
    When I view the navigation on "/videos/" in a browser 1440 pixels wide
    Then the bar shows only "Privacy & Security, Safety & Alignment, Agents, Math & Science, History, Gaming, Art, Law & Policy"
    And every destination the bar does not show is in the menu

  @browser
  Scenario: The menu covers the page under the bar and locks the page
    When I view the navigation on "/videos/" in a browser 375 pixels wide
    Then the menu opens from the bottom of the bar to the bottom of the screen
    And the page behind it cannot scroll
    And the menu button is expanded and shows the close icon
    And every destination in the open menu is at least 48 pixels tall
    And the open menu's names are at least 18 pixels and its subtitles at least 14 pixels

  @browser
  Scenario: Escape closes the menu and gives focus back to the button
    When I view the navigation on "/videos/" in a browser 375 pixels wide
    Then Escape closes the menu and focus returns to the menu button

  @browser
  Scenario: Choosing a destination closes the menu
    When I view the navigation on "/videos/" in a browser 375 pixels wide
    Then choosing a destination closes the menu and focus returns to the menu button

  @browser
  Scenario: Keyboard focus stays inside the open menu
    When I view the navigation on "/videos/" in a browser 375 pixels wide
    Then Tab and Shift+Tab keep focus on the menu button and the menu's links

  @browser
  Scenario Outline: Without JavaScript every destination is still reachable
    When I view the navigation on "/videos/" in a browser <width> pixels wide without JavaScript
    Then the bar shows every destination and no menu button
    And the page does not scroll sideways

    Examples:
      | width |
      | 375   |
      | 820   |
