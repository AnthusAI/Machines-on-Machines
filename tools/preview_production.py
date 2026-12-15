"""Preview this checkout of the site on the real production content, on your network.

    python3 tools/preview_production.py                      # render and serve on 0.0.0.0:5492
    python3 tools/preview_production.py --papyrus-src ~/Projects/Papyrus/src   # also try a Papyrus branch
    python3 tools/preview_production.py --public-language es-419               # also render the Spanish pages (/es/...) as if es-419 were public

What it does, in order:
  1. Reads the published stories from the production backend through your signed-in session (read only).
  2. Reads the editors' private star ratings (one read-only DynamoDB get) and keeps them in memory, so the order on the pages is the order production has.
  3. Renders every page from this checkout's `web/` (hooks, components, stylesheet, ads) into a local folder. Nothing is uploaded, saved or purged.
  4. Serves that folder, and fetches anything the render does not write (pictures, renditions, fonts) from the public site. When `web/projection.json` sets
     `urls.storyAddress` to "id", each request first goes through the id route the site's viewer function runs (Papyrus `edge_routes.id_route`), so
     /<type>/<id>/<any slug>/ serves the Story's page as production will. Check it with `papyrus system pages verify-addresses --site-url http://localhost:5492`.

For the Concept pages (the index of Stories and Findings on each `/wiki/<concept>/`), three more preview-only switches: `--new-concept-template` (draw each editor Concept
with the body the wiki sync will write after the release, in memory), `--demo-concept-references FILE` and `--demo-concept-stories FILE` (tag References and Stories with
Concepts in memory, because production holds no such tags yet), and `--concept-report` (which Concept lists how many Stories). The `_data/knowledge/` files the trend and the
neighbours read are copied read only into the render folder, as the home-page data is.

It never writes to production: the page writer is a local directory, the star store is memory, and the only calls to AWS are reads.
"""

from __future__ import annotations

import argparse
import dataclasses
import http.server
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
SITE = "newsroom.machines-on-machines.anth.us"
PUBLIC_ORIGIN = "https://machines-on-machines.anth.us"
AWS_PROFILE = "papyrus-production"
SITE_BUCKET = "amplify-d260vp72hqglnc-main-bra-sitebucket397a1860-ohsbrwmezxev"
LOCK_TABLE = "papyrus-projection-locks"
STARS_KEY = "story-stars#fc970377"


def read_star_ratings() -> dict[str, int]:
    import boto3

    table = boto3.Session(profile_name=AWS_PROFILE, region_name="us-east-1").client("dynamodb")
    item = table.get_item(TableName=LOCK_TABLE, Key={"publication": {"S": STARS_KEY}}).get("Item", {})
    return {lineage: int(value["N"]) for lineage, value in item.get("stars", {}).get("M", {}).items()}


def copy_site_data(output_directory: Path, prefix: str, what: str) -> None:
    """Read-only: copy the site's published files under `prefix` into the local render folder, so the preview reads the same data production does. Nothing is written to the bucket.
    The files are fetched eight at a time with generous retries, because a few hundred small files over a flaky connection must not stop a preview."""
    from concurrent.futures import ThreadPoolExecutor

    import boto3
    from botocore.config import Config

    client = boto3.Session(profile_name=AWS_PROFILE, region_name="us-east-1").client("s3", config=Config(retries={"max_attempts": 10, "mode": "standard"}))
    keys = [entry["Key"] for page in client.get_paginator("list_objects_v2").paginate(Bucket=SITE_BUCKET, Prefix=prefix) for entry in page.get("Contents", [])]

    def fetch(key: str) -> None:
        target = output_directory / key
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(client.get_object(Bucket=SITE_BUCKET, Key=key)["Body"].read())

    with ThreadPoolExecutor(max_workers=8) as pool:
        list(pool.map(fetch, keys))
    print(f"copied {len(keys)} {what} files from the bucket (read only)")


def copy_home_page_snapshot(output_directory: Path) -> None:
    """The site's `_data/home-page/` files (the References, the conversations), so the preview draws Findings, Worth Watching and the conversation rail from the same data production does."""
    copy_site_data(output_directory, "_data/home-page/", "home-page data")


def copy_knowledge_snapshot(output_directory: Path) -> None:
    """The site's `_data/knowledge/` files (the trend and neighbours of each Concept page), read only, as the home-page data is."""
    copy_site_data(output_directory, "_data/knowledge/", "knowledge snapshot")


def add_demo_links() -> None:
    """Preview only: link the newest published Story to the next few as `see_also` (in memory, on top of what the backend holds) so the rail, See also and Posts can be seen
    before anyone has written such links. Nothing is saved anywhere."""
    from papyrus_content.projection import source

    original = source.read_site_relations

    def with_demo(client, stories, page_slugs):
        stories = list(stories)
        found = original(client, stories, page_slugs)
        ids = [item_id for item_id, lineage, _ in stories if lineage]
        if len(ids) < 8:
            return found
        related = {key: list(value) for key, value in found.related.items()}
        for other in ids[1:8]:
            related.setdefault(ids[0], []).append(other)
            related.setdefault(other, []).append(ids[0])
        return dataclasses.replace(found, related={key: tuple(dict.fromkeys(value)) for key, value in related.items()})

    source.read_site_relations = with_demo
    print("demo links on: the newest Story is see_also-linked to the next seven (preview only, in memory)")


def add_demo_references(path: str) -> None:
    """Preview only: give the stories named in this JSON file (keyed by their address, each a list of Reference mappings) a `related_references` list, in memory, until Papyrus supplies the real one."""
    import json as _json
    from papyrus_content.projection.standard import projector as standard_projector

    demo = _json.loads(Path(path).read_text())
    original = standard_projector.StandardMarkusProjector._page

    def with_demo(self, kind, *args, **kwargs):
        page = original(self, kind, *args, **kwargs)
        entry = kwargs.get("entry")
        found = demo.get(getattr(entry, "url", None) or "") if entry is not None else None
        if found:
            object.__setattr__(page, "related_references", tuple(found))
        return page

    standard_projector.StandardMarkusProjector._page = with_demo
    print(f"demo related references on for {len(demo)} stories (preview only, in memory)")


def use_new_concept_template() -> None:
    """Preview only: production still holds the old body of every Concept page (a "Related coverage" list), which the wiki sync replaces at the release. Draw each published wiki page of
    an editor Concept with the body the sync will write (`papyrus_content.knowledge_wiki.pages.entity_body`), in memory, keeping its front matter. Nothing is saved anywhere."""
    from papyrus_content.knowledge_snapshot.keys import kind_key
    from papyrus_content.knowledge_wiki.pages import CONCEPT_KIND, entity_body
    from papyrus_content.projection.source import PublishedContentSource
    from papyrus_content.projection.standard.markdown import FRONT_MATTER

    original = PublishedContentSource._projected
    redrawn = [0]

    def projected(self, row):
        item = original(self, row)
        front = item.summary.front_matter
        if item.summary.type != "wiki_page" or not front.get("entityKey") or kind_key(str(front.get("kind") or "")) != CONCEPT_KIND:
            return item
        match = FRONT_MATTER.match(item.source_text)
        body = entity_body(str(front.get("title") or front["entityKey"]), str(front["kind"]), front.get("entityAliases") or [], front.get("description"), str(front["entityKey"]), front.get("annotations"))
        redrawn[0] += 1
        return dataclasses.replace(item, source_text=(item.source_text[:match.end()] if match else "") + body)

    PublishedContentSource._projected = projected
    print("preview: editor Concept pages drawn with the new body (the index first), in memory; the stored pages are not changed")


def render_only_concept_pages() -> None:
    """Preview only: draw the item pages of the wiki (Concept) pages only, in every language, and skip every Story page. A Story page reads its pictures from the media bucket one at a
    time, which is most of a full render; the Concept pages are what this review needs. Listing and home pages still render. Nothing is written anywhere but the local folder."""
    from papyrus_content.projection.standard.projector import StandardMarkusProjector

    original = StandardMarkusProjector.item_pages

    def only_wiki(self, item, site):
        return original(self, item, site) if item.summary.type in self.standard.wiki.types else {}

    StandardMarkusProjector.item_pages = only_wiki
    print("preview: only the Concept (wiki) item pages are drawn; Story pages are skipped (they are not what is under review)")


RELATIONS_SEEN: dict = {}


def watch_relations() -> None:
    """Preview only: remember the Story relations of the render (for `--concept-report`) and nothing else."""
    from papyrus_content.projection import source

    original = source.read_site_relations

    def watching(client, stories, page_slugs):
        stories = list(stories)
        found = original(client, stories, page_slugs)
        RELATIONS_SEEN.update(relations=found, stories=stories)
        return found

    source.read_site_relations = watching


def add_demo_concept_relations(references_file: str | None, stories_file: str | None) -> None:
    """Preview only: tag References (a JSON file {concept slug: [public Reference key, ...]}) and Stories ({concept slug: [Story item id, ...]}) with Concepts, in memory, on top of
    what the backend holds, because no Reference has been tagged with a Concept in production yet. Nothing is saved anywhere."""
    from papyrus_content.projection import source

    demo_references = json.loads(Path(references_file).read_text(encoding="utf-8")) if references_file else {}
    demo_stories = json.loads(Path(stories_file).read_text(encoding="utf-8")) if stories_file else {}
    original = source.read_site_relations

    def with_demo(client, stories, page_slugs):
        stories = list(stories)
        found = original(client, stories, page_slugs)
        published = {item_id for item_id, *_rest in stories}
        concept_references = {slug: tuple(keys) for slug, keys in found.concept_references.items()}
        for slug, keys in demo_references.items():
            concept_references[slug] = tuple(dict.fromkeys([*concept_references.get(slug, ()), *keys]))
        concept_stories = {slug: tuple(ids) for slug, ids in found.concept_stories.items()}
        concepts = {item: tuple(slugs) for item, slugs in found.concepts.items()}
        for slug, ids in ((name, ids) for name, ids in demo_stories.items() if not name.startswith("-")):
            concept_stories[slug] = tuple(dict.fromkeys([*concept_stories.get(slug, ()), *(item for item in ids if item in published)]))
            for item in ids:
                if item in published:
                    concepts[item] = tuple(dict.fromkeys([*concepts.get(item, ()), slug]))
        for slug in [name[1:] for name in demo_stories if name.startswith("-")]:   # "-slug": []  shows the Concept as if nothing were filed under it (the empty state)
            concept_references.pop(slug, None)
            concept_stories.pop(slug, None)
            concepts = {item: tuple(other for other in slugs if other != slug) for item, slugs in concepts.items()}
        return dataclasses.replace(found, concept_references=concept_references, concept_stories=concept_stories, concepts=concepts)

    source.read_site_relations = with_demo
    print(f"preview: demo Concept tags on, in memory: References for {len(demo_references)} Concepts, Stories for {len(demo_stories)} (nothing is saved)")


def report_concepts(stars: dict[str, int]) -> None:
    """Which Concept lists how many Stories, and how many of them are rated 5 stars (a Story the render read: the private ratings are printed here and nowhere else)."""
    found, stories = RELATIONS_SEEN.get("relations"), RELATIONS_SEEN.get("stories") or []
    if found is None:
        return
    lineage = {item_id: lineage_id for item_id, lineage_id, *_rest in stories}
    print("concepts (stories listed, of them rated 5 / 4 stars, references tagged):")
    for slug, ids in sorted(found.concept_stories.items(), key=lambda row: -len(row[1])):
        rated = [stars.get(lineage.get(item_id, ""), 0) for item_id in ids]
        print(f"  {slug}\t{len(ids)}\t{sum(1 for value in rated if value == 5)}\t{sum(1 for value in rated if value == 4)}\t{len(found.concept_references.get(slug, ()))}")
    rated = [(item_id, stars.get(lineage.get(item_id, ""), 0)) for item_id in lineage]
    print("story ids rated 3 stars (for --demo-concept-stories):", [item_id for item_id, value in rated if value == 3][:4])
    for slug in sorted(set(found.concept_references) - set(found.concept_stories)):
        print(f"  {slug}\t0\t0\t0\t{len(found.concept_references[slug])}")


DEMO_SECTION_COUNT = 5
DEMO_UNSECTIONED_EVERY = 3   # every third video stays in no section, so the unsectioned stream can be seen under the section rows


def add_demo_video_sections() -> None:
    """Preview only: until the Papyrus export fills in each Reference's section and editors have tagged videos, give the videos that carry none a section (in memory, by a
    fixed rule: the first five of `web/sections.json` in turn, leaving every third video in no section) so the Videos page's section rows can be seen. The home-page snapshot is
    read through `HomePageSource.references`, so this only changes what the render reads; nothing is written to the bucket, the snapshot files or anywhere else."""
    from papyrus_content.projection.standard.home_page import HomePageSource

    labels = [section["label"] for section in json.loads((REPOSITORY_ROOT / "web" / "sections.json").read_text(encoding="utf-8"))["sections"]][:DEMO_SECTION_COUNT]
    original = HomePageSource.references
    memo: dict[int, tuple[dict, dict]] = {}   # the document read, kept so its id stays its own, and the one drawn from it

    def with_demo(self):
        document = original(self)
        if document is None:
            return None
        if id(document) not in memo:
            position = 0
            records = []
            for record in document["references"]:
                if record.get("medium") == "video" and not record.get("section"):
                    if position % DEMO_UNSECTIONED_EVERY != DEMO_UNSECTIONED_EVERY - 1:
                        record = {**record, "section": labels[position % len(labels)]}
                    position += 1
                records.append(record)
            memo[id(document)] = (document, {**document, "references": records})
        return memo[id(document)][1]

    HomePageSource.references = with_demo
    print(f"demo video sections on: videos with no section are filed under {', '.join(labels)} in turn, every third left unfiled (preview only, in memory)")


def skip_unavailable_story_history() -> None:
    """Preview only: an article page prints its Story's version history, which reads the Story's old pictures from the retired Amplify media bucket (gone since the move off Amplify) and compares
    old versions, one of which holds a Vimeo address Papyrus cannot read (`vimeo.com/ID/hash`). Either stops the whole render, and neither has anything to do with index pages. This leaves the
    history out of any page where it cannot be built (in memory, with a printed count); nothing is saved anywhere."""
    from functools import cached_property

    from papyrus_content.markus_renderer.content_markup import VideoMarkupError
    from papyrus_content.projection.standard.spimes import SpimePresentation

    original = SpimePresentation.history.func
    comparison = SpimePresentation.comparison
    skipped = [0]

    def history(self):
        try:
            return original(self)
        except Exception as error:  # noqa: BLE001 - preview only: any failure to read the history leaves it out
            skipped[0] += 1
            print(f"preview: left out a story history that cannot be read ({type(error).__name__}; {skipped[0]} so far)")
            return None

    def safe_comparison(self, event):
        try:
            return comparison(self, event)
        except VideoMarkupError:
            return ""

    replacement = cached_property(history)
    replacement.__set_name__(SpimePresentation, "history")
    SpimePresentation.history = replacement
    SpimePresentation.comparison = safe_comparison


def add_public_languages(tags: list[str]) -> None:
    """Preview only: serve these enabled languages as public in this render, in memory, so their translated pages (under `/es/` for es-419) can be read before the owner makes
    the language public. The stored `languages.public` setting is read as always and never written; a language the site has not enabled is refused by Papyrus's own check."""
    from papyrus_content.editorial_languages import canonical
    from papyrus_content.language_serving import checked_serving
    from papyrus_content.projection.source import PublishedContentSource

    original = PublishedContentSource.serving_languages
    wanted = [canonical(tag) for tag in tags]

    def with_public(self):
        serving = original(self)
        public = tuple(dict.fromkeys([*serving.public, *wanted]))
        languages = {"primary": serving.primary, "enabled": list(serving.enabled), "public": list(public),
                     "prefixes": {tag: prefix for tag, prefix in serving.prefixes.items() if tag != serving.primary}, "slugs": dict(serving.slugs),
                     "segments": {tag: dict(table) for tag, table in serving.segments.items()}}
        return checked_serving(languages)

    PublishedContentSource.serving_languages = with_public
    print(f"preview: {', '.join(wanted)} served as public in this render only (in memory; the stored languages.public setting is not changed)")


def render(output_directory: Path, report_concepts_too: bool = False) -> None:
    from papyrus_content import project_commands as commands
    from papyrus_content.projection.engine import project_all
    from papyrus_content.projection.story_stars import MemoryStarStore

    from papyrus_content import site_selection

    site_selection.install()
    os.environ["PAPYRUS_SITE"] = SITE
    os.environ.setdefault("AWS_PROFILE", AWS_PROFILE)
    stars = read_star_ratings()
    client, _claims = commands.create_authoring_client()
    context = commands._build_context(client, {"static-dir": str(REPOSITORY_ROOT / "web"), "bucket": SITE_BUCKET, "out": str(output_directory)})
    context.source.star_store = MemoryStarStore(stars)
    report = project_all(context)
    written = report.to_dict()["written"]
    print(f"rendered {written} pages from production content, with {len(stars)} star ratings; errors: {len(report.errors)}")
    for error in report.errors[:5]:
        print("error:", error)
    if report_concepts_too:
        report_concepts(stars)


def addresses_by_id() -> bool:
    """Whether this checkout addresses its Stories by id (`urls.storyAddress: "id"` in web/projection.json)."""
    settings = json.loads((REPOSITORY_ROOT / "web" / "projection.json").read_text(encoding="utf-8"))
    return (settings.get("urls") or {}).get("storyAddress") == "id"


def routed(request_path: str, by_id: bool) -> str:
    """The path the preview serves for a request: on a site addressed by id, the viewer function's id route (a rewrite, never a redirect) runs first."""
    if not by_id:
        return request_path
    from papyrus_content.edge_routes import id_route

    path, mark, query = request_path.partition("?")
    return id_route(path) + mark + query


def serve(directory: Path, port: int) -> None:
    by_id = addresses_by_id()

    class Handler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(directory), **kwargs)

        def do_GET(self):
            self.path = routed(self.path, by_id)
            path = self.translate_path(self.path)
            if os.path.isdir(path):
                path = os.path.join(path, "index.html")
            if os.path.exists(path):
                return super().do_GET()
            try:
                request = urllib.request.Request(PUBLIC_ORIGIN + self.path, headers={"User-Agent": "mom-local-preview"})
                with urllib.request.urlopen(request, timeout=20) as response:
                    body = response.read()
                    self.send_response(response.status)
                    self.send_header("Content-Type", response.headers.get("Content-Type") or mimetypes.guess_type(self.path)[0] or "application/octet-stream")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
            except urllib.error.HTTPError as error:
                self.send_error(error.code)
            except Exception:
                self.send_error(502)

        def log_message(self, *args):
            pass

    print(f"Stories addressed by id: /<type>/<id>/<any slug>/ serves the id's page" if by_id else "Stories addressed by slug")
    print(f"serving {directory} at http://0.0.0.0:{port}/  (open it from another machine at this computer's network address)")
    http.server.ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--port", type=int, default=5492)
    parser.add_argument("--out", default="/tmp/mom-preview-out")
    parser.add_argument("--papyrus-src", help="a Papyrus checkout's src/ folder, to preview a Papyrus branch with this site")
    parser.add_argument("--demo-links", action="store_true", help="preview only: add in-memory see_also links around the newest Story so the article rail can be seen")
    parser.add_argument("--demo-references", help="preview only: a JSON file {story address: [reference mappings]} to show as related References")
    parser.add_argument("--demo-video-sections", action="store_true", help="preview only: file videos that carry no section under the first five sections in memory, so the Videos page's section rows can be seen")
    parser.add_argument("--public-language", action="append", default=[], metavar="TAG", help="preview only: serve this enabled language (es-419) as public in the render, in memory; repeat for several. The stored setting is never changed")
    parser.add_argument("--skip-unavailable-story-history", action="store_true", help="preview only: leave out a story history that cannot be built (retired media bucket, an unreadable video address), instead of stopping the render")
    parser.add_argument("--new-concept-template", action="store_true", help="preview only: draw each editor Concept's wiki page with the new body (the index of its Stories and Findings first), in memory")
    parser.add_argument("--demo-concept-references", help="preview only: a JSON file {concept slug: [public Reference key, ...]} to tag References with Concepts in memory")
    parser.add_argument("--demo-concept-stories", help="preview only: a JSON file {concept slug: [Story item id, ...]} to tag Stories with Concepts in memory")
    parser.add_argument("--concept-report", action="store_true", help="print which Concept lists how many Stories after the render (the private star counts are printed, never written)")
    parser.add_argument("--only-concept-pages", action="store_true", help="preview only: draw only the wiki (Concept) item pages, not the Story pages (a full render reads every Story's pictures from the media bucket)")
    parser.add_argument("--no-render", action="store_true", help="serve the last render without rendering again")
    arguments = parser.parse_args()
    if arguments.papyrus_src:
        sys.path.insert(0, str(Path(arguments.papyrus_src).expanduser()))
    output_directory = Path(arguments.out)
    if arguments.public_language:
        add_public_languages(arguments.public_language)
    if arguments.skip_unavailable_story_history:
        skip_unavailable_story_history()
    if arguments.demo_links:
        add_demo_links()
    if arguments.demo_references:
        add_demo_references(arguments.demo_references)
    if arguments.demo_video_sections:
        add_demo_video_sections()
    if arguments.only_concept_pages:
        render_only_concept_pages()
    if arguments.new_concept_template:
        use_new_concept_template()
    if arguments.demo_concept_references or arguments.demo_concept_stories:
        add_demo_concept_relations(arguments.demo_concept_references, arguments.demo_concept_stories)
    if arguments.concept_report:
        watch_relations()   # after the demo tags, so the report counts what the pages draw
    if not arguments.no_render:
        output_directory.mkdir(parents=True, exist_ok=True)
        copy_home_page_snapshot(output_directory)
        copy_knowledge_snapshot(output_directory)
        render(output_directory, arguments.concept_report)
    serve(output_directory, arguments.port)


if __name__ == "__main__":
    main()
