"""`page.prominent` for a test page: the plan Papyrus core makes for a hook (epic PPY-3c4b68), from private ratings given as `{lineage id: stars}`."""

from datetime import date

from papyrus_content.projection.standard.prominence_blocks import build_rows, place, placements
from papyrus_content.projection.standard.prominence_config import ProminenceSettings

TODAY = date(2026, 12, 9)


def prominent_of(stars=None, today=TODAY):
    settings = ProminenceSettings()

    def prominent(entries, block="listing", lead=None, feature=None, stream_rows=None):
        found = place(entries, block, stars or {}, settings, today, lead=lead, feature=feature, stream_rows=stream_rows, capped=stream_rows is not None)
        return placements(build_rows(found.lead, found.feature, found.stream, stream_rows=stream_rows, max_columns=settings.max_columns))
    return prominent
