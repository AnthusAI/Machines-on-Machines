Feature: Body text is one size on index pages and article pages
  A reader moves between the home page, the section and list pages, and an article. The running text is the same size and line height on all of them (Ryan, 2027-01-02):
  the blurb under a Story or a source on an index page is set like an article's own paragraphs, whatever the card's prominence. Quality sets prominence through the
  headline and the picture. One pair of custom properties, which Papyrus's own cards read too, holds the size.

  Scenario: Article text and index page blurbs take the shared body text size
    Then the article body, the post text and every index page blurb take their size and line height from the shared body text properties
    And no rule in the site stylesheet gives a prominence tier's blurb a size of its own

  @browser
  Scenario Outline: The blurbs on an index page are drawn at the article's text size
    Given the Machines on Machines site is projected from the fixtures
    When I compare the blurbs of "<route>" with the text of an article in a browser <width> pixels wide
    Then every blurb has the article text's font size and line height

    Examples:
      | route       | width |
      | /           | 375   |
      | /           | 1280  |
      | /articles/  | 375   |
      | /articles/  | 1280  |
      | /security/  | 1280  |
      | /findings/  | 375   |
      | /findings/  | 1280  |
