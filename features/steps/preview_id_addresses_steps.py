"""Steps for features/preview-id-addresses.feature: the routing tools/preview_production.py does before it serves a request."""

import importlib.util

from behave import given, then


def _preview(context):
    spec = importlib.util.spec_from_file_location("preview_production", context.repository_root / "tools" / "preview_production.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@given("the preview serves a site addressed by {style}")
def step_site(context, style):
    context.preview_by_id = style == "id"


@then('a request for "{requested}" is served from "{served}"')
def step_served(context, requested, served):
    assert _preview(context).routed(requested, context.preview_by_id) == served
