Feature: The edge records which addresses people ask for, and never who they are
  The edge writes one line per request to a log group kept for 30 days, so the 404 report can say which old addresses real people hit.
  The delivery lists the fields one by one. The viewer's address, the port, the proxy chain, cookies and the query string are never in it.

  Scenario: The logged fields hold no address, cookie or query
    Given the edge template
    When it is rendered with its defaults
    Then the access log delivery lists its fields explicitly
    And the logged fields include "date", "time", "cs-uri-stem", "sc-status", "cs(Referer)" and "cs(User-Agent)"
    And the logged fields do not include "c-ip", "x-forwarded-for", "c-port", "cs(Cookie)" or "cs-uri-query"

  Scenario: Logging adds resources and changes nothing that exists
    Given the edge template
    When it is rendered with its defaults
    Then every resource the edge had before access logging is exactly as it was
    And the distribution has no legacy logging setting

  Scenario: The log is kept for 30 days and is read through a saved query and an alarm
    Given the edge template
    When it is rendered with its defaults
    Then the access log group keeps its logs for 30 days
    And the saved query counts 404s by path, referrer and user agent and leaves out bots
    And the alarm watches the metric the 404 filter makes
