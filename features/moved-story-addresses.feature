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

  Scenario Outline: The short address of a Story addressed by id redirects to its id address
    When the edge is asked for "<short path>"
    Then it answers 301 with "<id path>"

    Examples:
      | short path                                                            | id path                                                                         |
      | /articles/when-driverless-vehicles-ask-humans-for-help/               | /articles/7869e4fb/when-driverless-vehicles-ask-humans-for-help/                |
      | /articles/when-driverless-vehicles-ask-humans-for-help/index.html     | /articles/7869e4fb/when-driverless-vehicles-ask-humans-for-help/                |
      | /articles/waymo-driverless-cars-are-safer-than-human-drivers/         | /articles/1c8652ec/waymo-driverless-cars-are-safer-than-human-drivers/          |
      | /articles/waymo-driverless-cars-are-safer-than-human-drivers/index.md | /articles/1c8652ec/waymo-driverless-cars-are-safer-than-human-drivers/          |
      | /posts/a-blackout-gave-waymos-remote-staff-a-queue/                   | /posts/b9a4e1ba/a-blackout-gave-waymos-remote-staff-a-queue/                    |
      | /articles/when-the-safest-move-is-to-shut-it-off/                     | /articles/e79f5f71/when-the-safest-move-is-to-shut-it-off/                      |
      | /articles/when-the-safest-move-is-to-shut-it-off/index.md             | /articles/e79f5f71/when-the-safest-move-is-to-shut-it-off/                      |
      | /articles/how-could-a-superintelligent-ai-actually-kill-everyone/ | /articles/6479d2be/how-could-a-superintelligent-ai-actually-kill-everyone/ |
      | /articles/how-could-a-superintelligent-ai-actually-kill-everyone/index.md | /articles/6479d2be/how-could-a-superintelligent-ai-actually-kill-everyone/ |

  Scenario: The id address itself is served, not redirected
    When the edge is asked for "/articles/7869e4fb/when-driverless-vehicles-ask-humans-for-help/"
    Then it does not redirect
