Feature: The local preview serves Stories at their id address the way the site's edge does
  When web/projection.json sets urls.storyAddress to "id", a Story's page is stored once at /<type>/<id>/ and the site's viewer function rewrites
  /<type>/<id>/<any slug>/ to it (Papyrus PPY-461dbb; a rewrite, never a redirect). tools/preview_production.py runs the same id route before it
  serves a request, so a preview on a branch that switches the setting shows what production will, and papyrus system pages verify-addresses can
  check it at http://localhost:5492.

  Scenario: A site addressed by id serves any slug after the id from the id's page
    Given the preview serves a site addressed by id
    Then a request for "/articles/0a1b2c3d/any-slug/" is served from "/articles/0a1b2c3d/"
    And a request for "/articles/0a1b2c3d/any-slug/index.md" is served from "/articles/0a1b2c3d/index.md"
    And a request for "/es/articulos/0a1b2c3d/un-titulo/?ref=x" is served from "/es/articulos/0a1b2c3d/?ref=x"
    And a request for "/about/" is served from "/about/"

  Scenario: A site addressed by slug serves every request as it is
    Given the preview serves a site addressed by slug
    Then a request for "/articles/0a1b2c3d/any-slug/" is served from "/articles/0a1b2c3d/any-slug/"
