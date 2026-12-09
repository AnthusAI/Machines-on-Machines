Feature: A story on Machines on Machines explains its published corrections
  Scenario: The reader follows a corrected claim on an article and a post
    Given a local Machines on Machines edition with a corrected article and a corrected post
    When a reader opens each story in that edition
    Then the header shows original publication followed by the public editorial update
    And the open history lets the reader inspect the old and corrected amounts and pictures

  Scenario: A corrected post protects withdrawn material
    Given a local Machines on Machines edition with a corrected article and a corrected post
    When a reader opens the post whose source material was suppressed
    Then the dated correction remains visible and the former amount and picture are withheld

  Scenario Outline: A localized Full story spime starts collapsed
    Given a retained development revision with a gap before it
    When the site renders Full story history in "<language>"
    Then the collapsed history shows "<revision>" and "<gap>"

    Examples:
      | language | revision              | gap                                                |
      | en       | Development revision  | Some development versions are unavailable.         |
      | es-419   | Revisión de borrador  | Algunas versiones de borrador no están disponibles. |
      | zh-Hans  | 草稿修订               | 部分草稿版本暂不可用。                              |
