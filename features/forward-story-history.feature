Feature: Follow a newly published story as its reporting changes
  Scenario: A reader inspects the calibration chart and what the editors changed
    Given a local Machines on Machines edition with a corrected article and a corrected post
    When the reader follows the town project article's link to the calibration chart story
    Then its published history runs from the latest change back to first publication
    And the reader can see the published byline change
    And the historical comparisons show the original upload and its replacement
    And the current article displays the final published image from the site
    And the local site's public files omit the private editorial record
