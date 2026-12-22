"""The access log pieces of infra/edge/machines-on-machines.yaml (PPY-9994bf), checked without calling AWS."""

import unittest

from test_consent_edge import (
    ACCESS_LOG_RESOURCES,
    TEMPLATE_BEFORE_CONSENT_PATH,
    TEMPLATE_PATH,
    load_template,
    render,
    without_access_logging,
)

LOGGED_FIELDS = [
    "date",
    "time",
    "cs-method",
    "cs(Host)",
    "cs-uri-stem",
    "sc-status",
    "cs(Referer)",
    "cs(User-Agent)",
    "x-edge-result-type",
]
# The viewer's address, the port it came from, the proxy chain, cookies, and the query string (which may hold personal data).
NEVER_LOGGED = ["c-ip", "x-forwarded-for", "c-port", "cs(Cookie)", "cs-uri-query"]


class AccessLoggingTest(unittest.TestCase):
    def setUp(self):
        self.resources = render(TEMPLATE_PATH)

    def test_every_access_log_resource_is_there_and_unconditional(self):
        template = load_template(TEMPLATE_PATH)
        for name in ACCESS_LOG_RESOURCES:
            self.assertIn(name, self.resources)
            self.assertNotIn("Condition", template["Resources"][name], name)

    def test_the_delivery_lists_exactly_the_fields_the_404_report_needs(self):
        delivery = self.resources["AccessLogDelivery"]
        self.assertEqual(delivery["Type"], "AWS::Logs::Delivery")
        self.assertEqual(delivery["Properties"]["RecordFields"], LOGGED_FIELDS)

    def test_no_address_cookie_or_query_is_logged(self):
        fields = self.resources["AccessLogDelivery"]["Properties"]["RecordFields"]
        self.assertTrue(fields, "an empty list would deliver CloudFront's defaults, which include the address")
        for field in NEVER_LOGGED:
            self.assertNotIn(field, fields)

    def test_the_log_is_json_in_a_group_kept_30_days(self):
        self.assertEqual(self.resources["AccessLogDeliveryDestination"]["Properties"]["OutputFormat"], "json")
        self.assertEqual(self.resources["AccessLogGroup"]["Properties"]["RetentionInDays"], 30)

    def test_the_source_is_the_distribution_and_the_destination_is_the_group(self):
        source = self.resources["AccessLogDeliverySource"]["Properties"]
        self.assertEqual(source["LogType"], "ACCESS_LOGS")
        self.assertIn("distribution/${SiteDistribution}", source["ResourceArn"]["Fn::Sub"])
        destination = self.resources["AccessLogDeliveryDestination"]["Properties"]
        self.assertIn("log-group:${AccessLogGroup}", destination["DestinationResourceArn"]["Fn::Sub"])
        delivery = self.resources["AccessLogDelivery"]["Properties"]
        self.assertEqual(delivery["DeliverySourceName"], {"Ref": "AccessLogDeliverySource"})
        self.assertEqual(delivery["DeliveryDestinationArn"], {"Fn::GetAtt": ["AccessLogDeliveryDestination", "Arn"]})

    def test_nothing_that_existed_changes(self):
        before = render(TEMPLATE_BEFORE_CONSENT_PATH)
        after = without_access_logging(self.resources)
        self.assertEqual(after, before)
        config = self.resources["SiteDistribution"]["Properties"]["DistributionConfig"]
        self.assertNotIn("Logging", config, "legacy logging would need a bucket and would log addresses")
        template, old = load_template(TEMPLATE_PATH), load_template(TEMPLATE_BEFORE_CONSENT_PATH)
        self.assertEqual(template["Outputs"], old["Outputs"])

    def test_the_saved_query_counts_404s_by_path_referrer_and_agent_and_skips_bots(self):
        query = self.resources["NotFoundReportQuery"]["Properties"]
        text = query["QueryString"]
        self.assertIn('`sc-status` = "404"', text)
        for field in ("`cs-uri-stem`", "`cs(Referer)`", "`cs(User-Agent)`"):
            self.assertIn(field, text)
        self.assertIn("count(*)", text)
        self.assertIn("not like", text)
        self.assertIn("bot", text)
        self.assertEqual(query["LogGroupNames"], [{"Ref": "AccessLogGroup"}])
        self.assertNotIn("limit", text, "no arbitrary row cap")

    def test_the_metric_filter_counts_404s_and_the_alarm_watches_that_metric(self):
        metric_filter = self.resources["NotFoundMetricFilter"]["Properties"]
        self.assertEqual(metric_filter["FilterPattern"], '{ $.sc-status = "404" }')
        transformation = metric_filter["MetricTransformations"][0]
        alarm = self.resources["NotFoundJumpAlarm"]["Properties"]
        self.assertEqual(alarm["Namespace"], transformation["MetricNamespace"])
        self.assertEqual(alarm["MetricName"], transformation["MetricName"])
        self.assertEqual(alarm["Statistic"], "Sum")
        self.assertEqual(alarm["TreatMissingData"], "notBreaching")
        self.assertEqual(alarm["Threshold"], 500)

    def test_the_alarm_has_no_action_because_no_topic_can_be_imported(self):
        self.assertNotIn("AlarmActions", self.resources["NotFoundJumpAlarm"]["Properties"])
        self.assertNotIn("papyrus-operator-", str(self.resources["NotFoundJumpAlarm"]["Properties"]["AlarmName"]))


if __name__ == "__main__":
    unittest.main()
