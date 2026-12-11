Feature: Figures follow one written system
  Agents draw the figures, so the system has to catch mistakes without a designer in the room.
  Readers see an inline figure at about 630px in an article, or at 343px on a phone where they pinch to zoom, in both themes, and some can't tell colors apart.

  Scenario: Every gallery figure has a matching Day and Night picture
    Then every gallery figure has a Day picture and a Night picture with the same proportions
    And every gallery figure passes the source checks

  Scenario Outline: The checks refuse a figure that breaks a rule
    When the "<figure>" source has <change>
    Then the source checks report "<problem>"

    Examples:
      | figure             | change                | problem    |
      | wiped-board        | a raw color           | raw color  |
      | wiped-board        | navy in it            | brand navy |
      | wiped-board        | a second focal mark   | focal      |
      | wall-and-climb     | its stamp removed     | stamp      |
      | search-nobody-sees | a box outlined in ink | outlined   |

  Scenario: A forecast never looks like data
    Then the "wall-and-climb" figure carries the stamp "FORECAST, NOT DATA"
    And the "wall-and-climb" figure shows no numbers

  Scenario: A scenario that could pass for fact says so
    Then the "search-nobody-sees" figure carries the stamp "INVENTED EXAMPLE"

  Scenario: A scene-setting illustration carries no stamp
    Then the "parked-car" figure carries no stamp

  Scenario: A figure credits its sources, not who drew or approved it
    Then the credit of the "wiped-board" figure reads "Source: METR; OpenAI."
    And the "parked-car" figure has no credit line

  Scenario: A data chart has a plain title, an axis line, ticks, units and direct labels
    Then the figure rules give a data chart a plain title, an axis line, ticks, units and direct labels

  Scenario: Our own drawn images carry no visible credit and approval lives in metadata only
    Then the figure rules prescribe no visible credit for who drew or approved a figure

  Scenario: A caption says something about the article or is left out
    Then the figure rules make the caption optional and forbid a caption that only names the kind of picture
    And the "parked-car" figure has no imagined-scene caption

  Scenario: The diagram-design guide is built from the rules
    Then the figure style guide is current

  Scenario: Detail reads at article width
    Then every figure type role is at least 12px at article width

  Scenario: A figure fills the article column on a phone
    Then the site theme removes the browser's figure margin and fits the picture to the column

  Scenario: The focal mark is a highlight, never an inverted tile
    Then every gallery figure's focal tile is filled with the focal highlight
    And by day the focal text is darker than the focal fill, and by night lighter

  Scenario: A figure stands out from the page, and its inner panel matches the page
    Then in both themes the figure's ground differs from the page colour by at least 1.08:1
    And in both themes the figure's inner panel is the page colour

  Scenario: The published design system carries its brand book as a guide
    Then the built design system is in Papyrus's native layout
    And its guide starts with the brand book and includes each component's guidelines
