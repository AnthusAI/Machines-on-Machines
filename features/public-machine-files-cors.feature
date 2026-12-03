Feature: Public machine files are readable from any website, and nothing else changes
  Machines on Machines publishes feeds, llms.txt and a Markdown copy of every page for people's tools and agents to read.
  A page on another site (p.apyr.us showing the feed.xml) fetches those files in the visitor's browser, and the browser
  refuses unless the response says any origin may read it. The site's CloudFront distribution therefore answers /feed.xml,
  /atom.xml, /llms.txt, /llms-full.txt and every *.md with Access-Control-Allow-Origin: *, for GET and HEAD only and
  without credentials, through a CloudFront response headers policy that never overrides a header the origin sent.
  HTML pages, /api, /newsroom, /_next and every authenticated path keep the headers they have today.
  These scenarios render infra/edge/machines-on-machines.yaml without calling AWS (tests/test_public_machine_files_cors.py).

  Scenario: Every public machine file is answered with the cross-origin policy
    Given the edge template
    Then the distribution has a cache behavior for "/feed.xml", "/atom.xml", "/llms.txt", "/llms-full.txt" and "*.md"
    And each of those behaviors attaches the cross-origin policy

  Scenario: The policy lets any origin read, with GET and HEAD, and no credentials
    Given the edge template
    Then the cross-origin policy allows the origin "*"
    And the cross-origin policy allows only the methods "GET" and "HEAD"
    And the cross-origin policy does not allow credentials
    And the cross-origin policy does not override a header the origin sent
    And the cross-origin policy lets a browser cache the preflight answer for one day

  Scenario: A machine file still goes through the same edge functions as every other page
    Given the edge template
    Then every public machine file behavior has the default behavior's origin, cache policy and functions
    And every public machine file behavior allows only GET and HEAD

  Scenario: HTML pages and the CMS paths keep their headers
    Given the edge template
    Then the default behavior has no cross-origin policy
    And no behavior for "/newsroom*", "/_next/*" or "/api/*" has the cross-origin policy
    And the public machine file behaviors come after the CMS behaviors, so /api, /newsroom and /_next win
