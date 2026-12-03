import sys
from pathlib import Path

from behave import then

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests"))

import test_public_machine_files_cors as cors  # noqa: E402
from test_consent_edge import TEMPLATE_PATH, render  # noqa: E402


def _resources(context):
    if not hasattr(context, "cors_resources"):
        context.cors_resources = render(TEMPLATE_PATH)
    return context.cors_resources


@then('the distribution has a cache behavior for "/feed.xml", "/atom.xml", "/llms.txt", "/llms-full.txt" and "*.md"')
def step_patterns(context):
    assert [b["PathPattern"] for b in cors.machine_behaviors(_resources(context))] == cors.MACHINE_FILE_PATTERNS


@then("each of those behaviors attaches the cross-origin policy")
def step_attached(context):
    for behavior in cors.machine_behaviors(_resources(context)):
        assert behavior["ResponseHeadersPolicyId"] == {"Ref": cors.POLICY}, behavior["PathPattern"]


@then('the cross-origin policy allows the origin "*"')
def step_origin(context):
    assert cors.cors_config(_resources(context))["AccessControlAllowOrigins"]["Items"] == ["*"]


@then('the cross-origin policy allows only the methods "GET" and "HEAD"')
def step_methods(context):
    assert cors.cors_config(_resources(context))["AccessControlAllowMethods"]["Items"] == ["GET", "HEAD"]


@then("the cross-origin policy does not allow credentials")
def step_credentials(context):
    assert cors.cors_config(_resources(context))["AccessControlAllowCredentials"] is False


@then("the cross-origin policy does not override a header the origin sent")
def step_no_override(context):
    assert cors.cors_config(_resources(context))["OriginOverride"] is False


@then("the cross-origin policy lets a browser cache the preflight answer for one day")
def step_max_age(context):
    assert cors.cors_config(_resources(context))["AccessControlMaxAgeSec"] == 86400


@then("every public machine file behavior has the default behavior's origin, cache policy and functions")
def step_same_as_default(context):
    resources = _resources(context)
    default = cors.distribution(resources)["DefaultCacheBehavior"]
    for behavior in cors.machine_behaviors(resources):
        for key in ("TargetOriginId", "CachePolicyId", "FunctionAssociations", "LambdaFunctionAssociations"):
            assert behavior[key] == default[key], (behavior["PathPattern"], key)


@then("every public machine file behavior allows only GET and HEAD")
def step_get_head(context):
    for behavior in cors.machine_behaviors(_resources(context)):
        assert behavior["AllowedMethods"] == ["GET", "HEAD"], behavior["PathPattern"]


@then("the default behavior has no cross-origin policy")
def step_default_none(context):
    assert "ResponseHeadersPolicyId" not in cors.distribution(_resources(context))["DefaultCacheBehavior"]


@then('no behavior for "/newsroom*", "/_next/*" or "/api/*" has the cross-origin policy')
def step_cms_none(context):
    for behavior in cors.other_behaviors(_resources(context)):
        assert "ResponseHeadersPolicyId" not in behavior, behavior["PathPattern"]


@then("the public machine file behaviors come after the CMS behaviors, so /api, /newsroom and /_next win")
def step_order(context):
    patterns = [b["PathPattern"] for b in cors.distribution(_resources(context))["CacheBehaviors"]]
    assert max(patterns.index(p) for p in cors.CMS_PATTERNS) < min(patterns.index(p) for p in cors.MACHINE_FILE_PATTERNS)
