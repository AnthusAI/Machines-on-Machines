"""Project the fixture site with the editors' star ratings of some Stories, for the scenarios about prominence.

    MOM_FIXTURE_STARS='{"security/an-article.md": 5}' python3 tests/project_with_stars.py project-fixture --from-dir ... --out ...

The directory source reads Markdown files, which carry no rating (the editors' ratings are private and live in the lock table), so this runs the same
`papyrus.site_build` command with the source given the ratings it would read there: `{file path under the content directory: 1 to 5}`. A file's Story is its
`file:<path>` item, which is its own lineage. Nothing is written but the output directory.
"""

import json
import os
import runpy
import sys

from papyrus_content.projection.directory_source import DirectoryContentSource

RATINGS = {f"file:{path}": int(stars) for path, stars in json.loads(os.environ.get("MOM_FIXTURE_STARS", "{}")).items()}
_load = DirectoryContentSource._load


def _load_with_lineage(self):
    rows = _load(self)
    for identifier, row in rows.items():
        row.setdefault("lineageId", identifier)
    return rows


DirectoryContentSource._load = _load_with_lineage
DirectoryContentSource.story_stars = lambda self, summaries: dict(RATINGS)

sys.argv = ["papyrus.site_build", *sys.argv[1:]]
runpy.run_module("papyrus.site_build", run_name="__main__")
