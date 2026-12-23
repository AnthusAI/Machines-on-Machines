Feature: The Articles page shows the articles, grouped by section
  Articles is where the articles are. Posts are a different kind of story with their own page, so no post is ever listed here, and
  neither are findings, videos, conversations or wiki pages. Articles are grouped by section, and the stories are in the order the home page
  ranks them: the highest-rated first (editors' stars inside the rolling week), newest first when nothing is rated. A section is placed by its
  best-ranked story, so a section with a five-star story comes first. The editors' stars set the sizes inside a section (see prominence.feature). No section is left off, and every row is full at any width. The Posts page
  works the same way (see posts-page.feature).

  Background:
    Given the Machines on Machines site is projected from the fixtures
    When I open the page "/articles/"

  Scenario: Articles are on the page and posts are not
    Then the page contains "Synthetic Security article 1"
    And the page contains "Synthetic Law Policy article 3"
    And the page does not contain "Synthetic Security post 2"
    And the page does not contain "Synthetic Law Policy post 2"
    And the page does not contain "Synthetic Gaming post 1"
    And the page does not contain "/posts/synthetic"

  Scenario: Findings, videos, conversations and concepts never appear
    Then the page does not contain "mom-reference-card"
    And the page does not contain "Fixture video number 1: talks on machines"
    And the page does not contain "mom-thread-card"
    And the page does not contain "mom-wiki-card"

  Scenario: With no ratings the section updated most recently comes first
    Then the page lists its sections in this order
      | section            |
      | Privacy & Security |
      | Law & Policy       |
      | Math & Science            |
      | Field Notes        |
      | Robotics           |

  Scenario: A section with only posts has no place on the Articles page
    Then the page has no section named "Gaming"

  Scenario: With no ratings articles within a section are newest first
    Then in the section "Privacy & Security" "Synthetic Security article 1" comes before "Synthetic Security article 3"
    And in the section "Privacy & Security" "Synthetic Security article 3" comes before "Synthetic Security article 5"

  Scenario: With no ratings every section is minimum cards in whole rows
    Ranking only sorts. A Story is drawn larger only when the editors rated it five stars (a lead) or four (a feature) and it is still inside its display window.
    Three stars, two, one and no rating are always a minimum card, and the first section is no larger than the last.
    Then the section "Privacy & Security" shows only minimum cards, with no lead and no feature
    And the section "Law & Policy" shows only minimum cards, with no lead and no feature
    And the section "Field Notes" shows only minimum cards, with no lead and no feature
    And the page has no featured card in any section

  Scenario: No section is hidden, and a section with more articles than shown says how many it has
    Then the page has 5 sections
    And the section "Field Notes" says it has "14 stories"
    And the section "Math & Science" does not say how many stories it has

  Scenario: A section's name links to its page, and a section with more than one article ends with a More link
    Then the section "Privacy & Security" links its name to "/security/", its story count and "More Privacy & Security…" to "/security/articles/"

  Scenario: The page does not claim to list every article, and a section that shows only its best ones leads on to its complete list
    The Articles page shows the best few of each section. Its lead says so, and the "30 stories" count and the More link of a section with more articles than shown
    go to the section's complete, paged list of articles (/<section>/articles/), not to the section's page.
    Then the page does not contain "Every article"
    And the section "Field Notes" links its name to "/field-notes/", its story count and "More Field Notes…" to "/field-notes/articles/"

  Scenario: A section with one article links its name but has no More link
    Then the section "Math & Science" links to "/science/" and has no More link

  Scenario: A section that has no page gets no link of any kind
    Then the section "Robotics" has no link to a section page

  Scenario: Every row of a section is full
    Then every row on the page is a whole row of one, two or three cards

  Scenario: The page header says it is the articles
    Then the page contains "The top articles in each section, with a link to the rest of each section."
    And the page contains "Articles</h1>"

  Scenario: The navigation has the sections by name, and no Articles, Posts or Stories
    Then the navigation has no link to "/articles/"
    And the navigation lists "Privacy & Security, Safety & Alignment, Agents, Math & Science, History, Gaming, Art, Law & Policy, Full Self Driving, Music, Findings, Videos, Conversations, Concepts" in that order
    And the page does not contain ">Stories</a>"

  Scenario: The Articles page has one address for the whole list, in the sitemap, the feeds and as Markdown
    Then the page "/articles/page/2/" was not projected
    And the file "sitemap.xml" contains "/articles/"
    And the file "articles/index.md" contains "Synthetic Security article 1"

  Scenario: The old Stories address sends readers to Articles and stays out of the sitemap
    When I open the page "/stories/"
    Then the page redirects to "/articles/"
    And the page names "/articles/" as its canonical address
    And the page contains "Go to Articles"
    And the file "sitemap.xml" does not contain "/stories/"

  Scenario: On a very wide window a section's rows stay in one column and the side column clears the site card
    Articles and Posts share this layout. At every width, a very wide display included, the sections stack one under another and are never set side by side (Ryan, 2026-12-14). The site card grows with the window, so the side column of the first section starts lower the wider the window is, and never sits under the card.
    Then the stylesheet "css/site-theme.css" keeps a section's rows in one column at every width and clears the site card on a very wide window

  Scenario: A five-star article is first in its section and its section is first
    Papyrus ranks the articles as the home page does (`page.ranked`); here its real ranking is applied to a small set of articles dated the same week.
    Given two articles of "Math & Science" and two of "History" published this week, the older one of "History" rated five stars
    When the articles are grouped for the Articles page
    Then the first section is "History" and its first article is the rated one
    And the sections are "History, Math & Science"

  Scenario: With nothing rated the Articles page keeps the old order
    Given two articles of "Math & Science" and two of "History" published this week, none rated
    When the articles are grouped for the Articles page
    Then the first section is "Math & Science" and its first article is the newest
