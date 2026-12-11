"""Where this repository keeps its figure design system, and how its tools read it.

The design system is one folder in Papyrus's native layout, the way a Claude design system keeps its files (Papyrus docs/figures.md, "Two layouts"):
`design/figures/design-system/` holds `design-system.json`, `tokens.json`, `figures.json` (the figure roles, type roles, canvas and fonts), the brand book
`README.md`, the component guidelines `components/NAME/README.md` with their previews, and `fonts/`. The worked examples are `design/figures/gallery/`.
`tools/build_design_system.py` copies both into the folder Papyrus publishes.
"""
from __future__ import annotations

import json
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
FIGURES_ROOT = REPOSITORY_ROOT / "design" / "figures"
DESIGN_SYSTEM_ROOT = FIGURES_ROOT / "design-system"
GALLERY_ROOT = FIGURES_ROOT / "gallery"
FIGURES_FILE = "figures.json"
TOKENS_FILE = "tokens.json"


def load_mapping() -> dict:
    """``figures.json``, with ``tokens_file`` and each font ``file`` given as paths in this repository (Papyrus reads them relative to the design system folder)."""
    mapping = json.loads((DESIGN_SYSTEM_ROOT / FIGURES_FILE).read_text(encoding="utf-8"))
    mapping["tokens_file"] = (DESIGN_SYSTEM_ROOT / TOKENS_FILE).relative_to(REPOSITORY_ROOT).as_posix()
    return mapping


def load_tokens(mapping: dict | None = None) -> dict:
    return json.loads((DESIGN_SYSTEM_ROOT / TOKENS_FILE).read_text(encoding="utf-8"))


def font_path(font: dict) -> Path:
    return DESIGN_SYSTEM_ROOT / font["file"]
