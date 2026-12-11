"""Build the folder Papyrus stores as this site's design system (`papyrus figures publish-design-system`) from the sources in this repository.

Papyrus reads a design system as one folder (Papyrus docs/figures.md, "Two layouts"). This site keeps it in the native layout, the way a Claude
design system keeps its files: `design/figures/design-system/` holds `design-system.json`, `tokens.json`, `figures.json`, the brand book `README.md`,
the component guidelines and previews under `components/`, the stylesheets and `fonts/`. The worked figures (`gallery/`) and the site settings
(`settings.json`) live beside it in `design/figures/`. This copies the folder whole, each gallery figure's source as `examples/NAME/figure.svg` +
`figure.json`, and `settings.json`, byte for byte; nothing is rewritten. Papyrus publishes the brand book and guidelines as the design system's guide.

    python3 tools/build_design_system.py --out DIR     write the folder (DIR must be new or empty)

The deploy builds and pushes it after every release (`.github/workflows/deploy.yml`, job `design-system`); see design/figures/README.md.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from figure_design_system import DESIGN_SYSTEM_ROOT, FIGURES_ROOT, GALLERY_ROOT, REPOSITORY_ROOT  # noqa: E402,F401

SETTINGS_FILE = "settings.json"
EXAMPLE_FILES = ("figure.svg", "figure.json")


def design_system_files() -> dict[str, Path]:
    """Each file of the design system folder, by its path in the folder, and the repository file it is copied from."""
    files = {
        path.relative_to(DESIGN_SYSTEM_ROOT).as_posix(): path
        for path in sorted(DESIGN_SYSTEM_ROOT.rglob("*"))
        if path.is_file() and not any(part.startswith(".") for part in path.relative_to(DESIGN_SYSTEM_ROOT).parts)
    }
    files[SETTINGS_FILE] = FIGURES_ROOT / SETTINGS_FILE
    for svg in sorted(GALLERY_ROOT.glob("*/figure.svg")):
        for leaf in EXAMPLE_FILES:
            files[f"examples/{svg.parent.name}/{leaf}"] = svg.parent / leaf
    return files


def build(out: Path) -> list[str]:
    """Write the design system folder into ``out`` (new or empty). Returns the paths written."""
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f"{out} is not empty; build into a new folder.")
    written = []
    for name, source in design_system_files().items():
        target = out / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        written.append(name)
    return written


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", required=True, type=Path, help="the folder to write (new or empty)")
    arguments = parser.parse_args(argv)
    for name in build(arguments.out):
        print(f"design-system\tbuild\twrote\t{name}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
