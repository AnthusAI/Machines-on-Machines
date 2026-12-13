Feature: A Story whose address changed keeps its old addresses working
  When a published Story gets a new slug, the edge redirects its earlier addresses to the new one,
  so links already shared keep working.

  Scenario Outline: An earlier address of the Christiano Hinton Lectures Post redirects to its current address
    When the edge is asked for "<old path>"
    Then it answers 301 with "/posts/openai-board-member-ai-accident-most-likely-cause-of-death/"

    Examples:
      | old path                                                                     |
      | /posts/paul-christiano-hinton-lectures-ai-takeover/                          |
      | /posts/paul-christiano-hinton-lectures-ai-takeover/index.html                |
      | /posts/paul-christiano-hinton-lectures-ai-takeover/index.md                  |
      | /posts/openai-board-member-ai-accident-most-of-audience-will-die/             |

  Scenario: The current address is served, not redirected
    When the edge is asked for "/posts/openai-board-member-ai-accident-most-likely-cause-of-death/"
    Then it does not redirect
