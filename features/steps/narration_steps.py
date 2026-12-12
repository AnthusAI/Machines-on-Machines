import json
import shutil
import tempfile
from pathlib import Path
from types import SimpleNamespace

from behave import given, then

import hooks


def _page(kind="item", entry_type="article"):
    entry = SimpleNamespace(type=entry_type, title="A story", authors=["Ada Lovelace"], data={})
    return SimpleNamespace(kind=kind, entry=entry, path="/x/", language="en", strings={}, alternates=())


@given('narration is configured with the site key "{site_key}" and the API "{api}"')
def step_configured(context, site_key, api):
    directory = Path(tempfile.mkdtemp(prefix="mom-narration-steps-"))
    original = hooks.NARRATION_PATH
    hooks.NARRATION_PATH = directory / "narration.json"
    hooks.NARRATION_PATH.write_text(json.dumps({"siteKey": site_key, "api": api}), encoding="utf-8")
    context.add_cleanup(setattr, hooks, "NARRATION_PATH", original)
    context.add_cleanup(shutil.rmtree, directory, True)


@then('a story\'s head loads "{script}" with the site key "{site_key}" and the API "{api}"')
def step_head(context, script, site_key, api):
    head = hooks.head_extra(_page())
    for expected in (f'src="{script}"', f'data-babulus-site-key="{site_key}"', f'data-babulus-api="{api}"', 'data-babulus-root=".mom-article-body"'):
        assert expected in head, head


@then("a story's header has the player mount")
def step_mount(context):
    assert 'id="mom-narration-player"' in hooks._narration_mount(_page())


@then("no other page type loads the player")
def step_other_pages(context):
    for page in (_page("home"), _page("listing"), _page("item", hooks.WIKI_TYPE)):
        assert "babul" not in hooks.head_extra(page) and hooks._narration_mount(page) == ""


@then('the narration policy allows "{script}" for scripts and "{origin}" for connections and media')
def step_policy(context, script, origin):
    policy = hooks._narration_content_security_policy()
    assert script in policy["script-src"] and origin in policy["connect-src"] and origin in policy["media-src"], policy
