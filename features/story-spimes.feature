Feature: A story on Machines on Machines explains its published corrections
  Scenario: The reader follows a corrected claim on an article and a post
    Given a local Machines on Machines edition with a corrected article and a corrected post
    When a reader opens each story in that edition
    Then the header shows original publication followed by the public editorial update
    And the open history lets the reader inspect the old and corrected amounts and pictures

  Scenario: A corrected post protects withdrawn material
    Given a local Machines on Machines edition with a corrected article and a corrected post
    When a reader opens the post whose source material was suppressed
    Then the correction still has its dated link and the former amount and picture are withheld
