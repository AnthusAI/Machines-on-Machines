import re
import sys
from pathlib import Path

from behave import given, then, when

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests"))

import test_consent_edge as edge  # noqa: E402


def _quoted(text):
    return re.findall(r'"([^"]+)"', text)


@when("it is rendered with its defaults")
def step_render_defaults(context):
    context.resources = edge.render(edge.TEMPLATE_PATH)


@then("the access log delivery lists its fields explicitly")
def step_explicit(context):
    fields = context.resources["AccessLogDelivery"]["Properties"]["RecordFields"]
    assert isinstance(fields, list) and fields


@then("the logged fields include {names}")
def step_includes(context, names):
    fields = context.resources["AccessLogDelivery"]["Properties"]["RecordFields"]
    for name in _quoted(names):
        assert name in fields, name


@then("the logged fields do not include {names}")
def step_excludes(context, names):
    fields = context.resources["AccessLogDelivery"]["Properties"]["RecordFields"]
    for name in _quoted(names):
        assert name not in fields, name


@then("every resource the edge had before access logging is exactly as it was")
def step_unchanged(context):
    assert edge.without_access_logging(context.resources) == edge.render(edge.TEMPLATE_BEFORE_CONSENT_PATH)


@then("the distribution has no legacy logging setting")
def step_no_legacy(context):
    assert "Logging" not in context.resources["SiteDistribution"]["Properties"]["DistributionConfig"]


@then("the access log group keeps its logs for 30 days")
def step_retention(context):
    assert context.resources["AccessLogGroup"]["Properties"]["RetentionInDays"] == 30


@then("the saved query counts 404s by path, referrer and user agent and leaves out bots")
def step_query(context):
    text = context.resources["NotFoundReportQuery"]["Properties"]["QueryString"]
    assert '`sc-status` = "404"' in text and "count(*)" in text and "not like" in text
    for field in ("`cs-uri-stem`", "`cs(Referer)`", "`cs(User-Agent)`"):
        assert field in text, field


@then("the alarm watches the metric the 404 filter makes")
def step_alarm(context):
    transformation = context.resources["NotFoundMetricFilter"]["Properties"]["MetricTransformations"][0]
    alarm = context.resources["NotFoundJumpAlarm"]["Properties"]
    assert alarm["Namespace"] == transformation["MetricNamespace"]
    assert alarm["MetricName"] == transformation["MetricName"]
