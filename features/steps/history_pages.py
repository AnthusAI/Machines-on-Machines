"""A story's history loads on demand: the page carries data-spime-url pointers and the comparisons live in JSON files under _story-history/.

expand_history() follows those pointers the way the reader's browser does, so a scenario can assert what the reader sees once the history is open.
"""
import json
from urllib.parse import unquote

from lxml import html


def site_reader(site):
    def read(url):
        return (site / unquote(url).lstrip("/")).read_bytes()
    return read


def files_reader(files):
    def read(url):
        return files[unquote(url).lstrip("/")]
    return read


def expand_history(root, read):
    """Fill every data-spime-url element of root with the HTML its file holds, depth first. Returns the URLs followed."""
    followed = []

    def fill(node):
        url = node.get("data-spime-url")
        if not url:
            return
        followed.append(url)
        fragment = json.loads(read(url))["html"]
        slots = node.xpath("./*[@data-spime-content]")
        anchor = slots[0] if slots else None
        parsed = html.fragments_fromstring(fragment)
        position = node.index(anchor) if anchor is not None else len(node)
        if anchor is not None:
            node.remove(anchor)
        for item in parsed:
            if isinstance(item, str):
                continue
            node.insert(position, item)
            position += 1
            for pending in item.xpath("descendant-or-self::*[@data-spime-url]"):
                fill(pending)

    for pointer in root.xpath("descendant-or-self::*[@data-spime-url]"):
        if not pointer.xpath("ancestor::*[@data-spime-url]") or pointer is root:
            fill(pointer)
    return followed
