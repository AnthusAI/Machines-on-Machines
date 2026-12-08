"""Project a controlled, entirely local correction using this site's real article and post templates.

Run with the feature engine installed (or PYTHONPATH=/path/to/Papyrus/src):
    python3 tools/preview_spimes.py /tmp/mom-spimes
    python3 -m http.server --directory /tmp/mom-spimes 5493

Read /articles/the-town-project/ and /posts/the-budget-notice/.
"""
from __future__ import annotations

import io
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

import yaml
from PIL import Image, ImageDraw, ImageFont

from papyrus_content.projection.directory_source import DirectoryContentSource
from papyrus_content.projection.engine import ProjectionContext, project_all
from papyrus_content.projection.runtime import SITE_STATIC_DIRECTORY_ENV, load_projector
from papyrus_content.projection.spimes import SpimeMedia, build_public_spime, published_spime_version
from papyrus_content.projection.writers import LocalDirectoryWriter
from papyrus_content.renditions import DirectoryRenditionStore

ROOT = Path(__file__).resolve().parents[1]
PUBLISHED = "2026-12-01T11:00:00.000Z"
ROLLOUT = "2026-12-06T11:00:00.000Z"
CORRECTION = "2026-12-08T14:30:00.000Z"
STORIES = (("article", "the-town-project", "The town’s project budget"), ("post", "the-budget-notice", "A correction to the town’s budget notice"))


def budget_picture(amount: str, label: str) -> SpimeMedia:
    drawing = Image.new("RGB", (640, 360), "#ecf0f4")
    pen = ImageDraw.Draw(drawing)
    for text, y, size in (("MUNICIPAL PROJECT", 48, 22), (amount, 118, 60), (label, 252, 22)):
        pen.text((48, y), text, font=ImageFont.load_default(size=size), fill="#162337")
    file = io.BytesIO()
    drawing.save(file, "WEBP")
    return SpimeMedia.from_webp(label, file.getvalue())


def story_body(amount: str, image: str) -> str:
    return (f"## The approved amount\n\nThe council approved **{amount}** for the project.\n\n"
            f'::image{{src="assets/{image}.webp" alt="{image.capitalize()} budget notice" caption="{image.capitalize()} budget notice"}}')


class PublishedFixtureSource(DirectoryContentSource):
    def _load(self):
        records = super()._load()
        for row in records.values():
            row["lineageId"] = row["slug"]
            row["publishedAt"] = PUBLISHED
            row["versionNumber"] = 7
        return records

    def load_spime(self, summary):
        protected = summary.type == "post"
        events = [
            {"kind": "correction", "occurredAt": CORRECTION, "operationId": "budget-correction", "visibility": "public",
             "publishedVersionId": "draft-13", "previousPublishedVersionId": "draft-12", "affectedVersionIds": ["draft-12"],
             "affectedPublishedVersionNumbers": [6], "previousSnapshotId": "approved-budget-before", "publishedSnapshotId": "approved-budget-after",
             "provenance": {"actorKind": "agent", "executionMode": "autonomous", "agentVendor": "Example newsroom",
                            "agentProduct": "Copy editor", "modelName": "Correction reviewer", "modelVersionStatus": "unavailable"},
             "publicReason": "The earlier story misplaced a decimal point in the amount approved by the council.",
             "publicEvidence": [{"label": "Council budget record (fixture)", "url": "/fixture/council-budget.txt"}]},
            {"kind": "rating", "occurredAt": "2026-12-09T10:00:00.000Z", "visibility": "private", "operationId": "private-rating"},
        ]
        if protected:
            events.append({"kind": "suppression", "occurredAt": "2026-12-08T15:00:00.000Z", "operationId": "hold",
                           "visibility": "private", "suppressedVersionIds": ["draft-12"], "suppressedAssetIds": ["Earlier"]})

        snapshots = {
            ("draft-12", "approved-budget-before"): (6, "$1.5 million", "earlier"),
            ("draft-13", "approved-budget-after"): (7, "$150,000", "corrected"),
        }

        def load_snapshot(version_id, snapshot_id):
            version, amount, image = snapshots[version_id, snapshot_id]
            row = {"versionNumber": version, "title": summary.title, "bodyMarkus": story_body(amount, image)}
            media = {f"assets/{image}.webp": budget_picture(amount, image.capitalize())}
            return published_spime_version(row, media=media)
        return build_public_spime(summary, events, rollout_at=ROLLOUT, load_snapshot=load_snapshot)

    def site_index(self):
        from dataclasses import replace
        return replace(super().site_index(), load_spime=self.load_spime)


def project_controlled_stories(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as work:
        content = Path(work) / "content"
        content.mkdir()
        for kind, slug, title in STORIES:
            metadata = {"type": kind, "title": title, "dek": "A fictional story for reviewing a published correction.", "date": "2026-12-01"}
            (content / f"{slug}.md").write_text("---\n" + yaml.safe_dump(metadata, allow_unicode=True) + "---\n"
                                                "The approved appropriation is **$150,000**. This is a controlled preview story.\n")
        source = PublishedFixtureSource(content)
        source.extra_types = ("post",)
        projector = load_projector({**os.environ, SITE_STATIC_DIRECTORY_ENV: str(ROOT / "web")}, renditions=DirectoryRenditionStore(out))
        projector.use_knowledge_directory(ROOT / "tests/fixtures/knowledge")
        shutil.copytree(ROOT / "tests/fixtures/_data", out / "_data", dirs_exist_ok=True)
        context = ProjectionContext(source=source, projector=projector, writer=LocalDirectoryWriter(out, ""), keep_state=False)
        report = project_all(context)
        if not report.ok:
            raise RuntimeError(json.dumps(report.errors))
        (out / "fixture").mkdir(exist_ok=True)
        (out / "fixture/council-budget.txt").write_text("Controlled preview record. Approved appropriation: $150,000.\n")


if __name__ == "__main__":
    project_controlled_stories(Path(sys.argv[1]))
