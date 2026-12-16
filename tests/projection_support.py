import re
import shutil
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPOSITORY_ROOT / "tools"))
sys.path.insert(0, str(REPOSITORY_ROOT / "tests"))

from preview_local import CONTENT_DIRECTORY, project_fixture_site  # noqa: E402
from reference_cases import write_reference_case  # noqa: E402


def project_to_temporary_directory(prefix: str = "mom-site-") -> Path:
    output_directory = Path(tempfile.mkdtemp(prefix=prefix))
    result = project_fixture_site(output_directory)
    if result.returncode != 0:
        raise AssertionError(result.stdout + result.stderr)
    return output_directory


def stored_path(route: str) -> str:
    """Where the page for a public address is stored: the same id route the site's viewer function runs, so `/<type>/<id>/<any slug>/` is the page stored at the id."""
    from papyrus_content.edge_routes import id_route

    return id_route(unquote(route))


def story_address(output_directory: Path, base: str, slug: str) -> str:
    """The public address `/<base>/<id>/<slug>/` of the Story stored under `base` whose canonical link names this slug: found by that link, never by guessing the id."""
    for stored in sorted((Path(output_directory) / base).glob("*/index.html")):
        if f'<link rel="canonical" href="' in (text := stored.read_text(encoding="utf-8")) and f"/{base}/{stored.parent.name}/{slug}/\"" in text:
            return f"/{base}/{stored.parent.name}/{slug}/"
    raise AssertionError(f"{slug} was not projected under {base}")


_TAIL = re.compile(r'<span class="papyrus-external-tail">(.*?)((?:<span class="papyrus-external-note">.*?</span>)?<svg.*?</svg>)</span>', re.S)


def without_tails(html: str) -> str:
    """The page with the unbreakable group that keeps the external-link icon on its link's last character taken apart, so a step reads a link's or a date's words whole."""
    return _TAIL.sub(r"\1\2", html)


def page_text(output_directory: Path, route: str) -> str:
    relative = stored_path(route).strip("/")
    target = output_directory / relative / "index.html" if relative else output_directory / "index.html"
    if not target.exists():
        raise AssertionError(f"{route} was not projected")
    return without_tails(target.read_text(encoding="utf-8"))


LINKING_ARTICLE_PATH = "security/an-article-that-links-a-video-rated-two-stars.md"


def content_linking_excluded_video(content_directory: Path, expected: dict) -> Path:
    """The fixture content plus one article whose text links directly to the first video the case excludes from video indexes."""
    shutil.copytree(CONTENT_DIRECTORY, content_directory)
    address = expected["videos"]["excluded"][0]
    article = (
        "---\ntype: article\ntitle: An article that links a video rated two stars\ndek: A fictional dek for an article with a direct link to a video.\n"
        "date: 2026-11-03\nupdated: 2026-11-03\nauthors: [Sam Rivera]\ntags: [Machines]\n---\n\n"
        f"A fictional article whose editors chose to link [this video]({address}) directly.\n"
    )
    (content_directory / LINKING_ARTICLE_PATH).write_text(article, encoding="utf-8")
    return content_directory


def project_reference_case(case: str, declares_sections: bool = True) -> tuple[Path, dict]:
    """Project the site with the snapshot of one case (see reference_cases.py), dated from today. Returns the output directory and what the pages should hold."""
    scratch = Path(tempfile.mkdtemp(prefix=f"mom-case-{case}-"))
    expected = write_reference_case(scratch / "_data", case, datetime.now(timezone.utc).date())
    output_directory = scratch / "out"
    content_directory = content_linking_excluded_video(scratch / "content", expected) if expected["videos"]["excluded"] else None
    result = project_fixture_site(output_directory, scratch / "_data", declares_sections, content_directory)
    if result.returncode != 0:
        raise AssertionError(result.stdout + result.stderr)
    return output_directory, expected


def project_language_case(**options) -> Path:
    """Project the site with translations of two articles and a Concept (see language_cases.py)."""
    from language_cases import project_language_case as project

    return project(**options)
