Feature: The subscribe form starts the weekly and the daily On
  The weekly and the daily start switched On, so a reader who ticks the consent box gets the roundups. The list of every new article starts Off.

  Scenario: Weekly and daily start On, new articles starts Off
    Given the site's backend configuration
    Then the newsletter list "weekly" starts On
    And the newsletter list "daily" starts On
    And the newsletter list "stories" starts Off
