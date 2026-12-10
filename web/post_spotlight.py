"""Give selected archive Posts another turn on the Posts index, without changing their dates."""

from dataclasses import replace
from datetime import date
import json
from pathlib import Path

from papyrus_content.projection.standard.prominence_blocks import build_rows, placements


def read_selection(path: Path, selection_key: str = "slugs") -> dict[str, str]:
    try:
        config = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    selected = date.fromisoformat(config["selectedOn"])
    return dict.fromkeys(config.get(selection_key, ()), selected.isoformat())


def place_posts(page, entries, block, stream_rows, selection):
    """Natural leads/features keep their slots. Papyrus applies the same rules to the spotlight's own clock."""
    selected = [entry for entry in entries if entry.slug in selection]
    usual = page.prominent(entries, block=block, stream_rows=stream_rows)
    if not selected:
        return usual
    leads = [card.entry for card in usual if card.tier == "lead"]
    features = [card.entry for card in usual if card.tier == "feature"]
    occupied = {entry.item_id for entry in (*leads, *features)}
    originals = {entry.item_id: entry for entry in selected if entry.item_id not in occupied}
    reopened = [replace(entry, date=selection[entry.slug]) for entry in originals.values()]
    spotlight = page.prominent(reopened, block=block, lead=max(0, 1 - len(leads)), feature=max(0, 2 - len(features)))
    if not any(card.featured for card in spotlight):
        return usual
    leads.extend(originals[card.entry.item_id] for card in spotlight if card.tier == "lead")
    features.extend(originals[card.entry.item_id] for card in spotlight if card.tier == "feature")
    displayed = {entry.item_id for entry in (*leads, *features)}
    stream = [entry for entry in entries if entry.item_id not in displayed]
    return placements(build_rows(leads, features, stream, stream_rows=stream_rows,
                                 max_columns=page.settings.listings.prominence.max_columns))
