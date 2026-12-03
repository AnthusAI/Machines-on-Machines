"""Public machine files (feeds, llms.txt, Markdown copies) are readable cross-origin, checked without calling AWS.

The scenarios are written in features/public-machine-files-cors.feature. The template is rendered by the loader in
test_consent_edge.py. The Papyrus reference is infra/edge/s3-projection-cms.yaml in the Papyrus repository.
"""

import unittest

from test_consent_edge import TEMPLATE_PATH, load_template, render

MACHINE_FILE_PATTERNS = ["/feed.xml", "/atom.xml", "/llms.txt", "/llms-full.txt", "*.md"]
POLICY = "PublicMachineFilesCorsPolicy"
CMS_PATTERNS = ["/newsroom*", "/_next/*", "/api/*"]
CLOUDFRONT_COMMENT_LIMIT = 128


def distribution(resources):
    return resources["SiteDistribution"]["Properties"]["DistributionConfig"]


def cors_config(resources):
    return resources[POLICY]["Properties"]["ResponseHeadersPolicyConfig"]["CorsConfig"]


def machine_behaviors(resources):
    return [b for b in distribution(resources)["CacheBehaviors"] if b["PathPattern"] in MACHINE_FILE_PATTERNS]


def other_behaviors(resources):
    return [b for b in distribution(resources)["CacheBehaviors"] if b["PathPattern"] not in MACHINE_FILE_PATTERNS]


class PolicyTest(unittest.TestCase):
    def setUp(self):
        self.resources = render(TEMPLATE_PATH)

    def test_any_origin_may_read_with_get_and_head_and_no_credentials(self):
        cors = cors_config(self.resources)
        self.assertEqual(cors["AccessControlAllowOrigins"]["Items"], ["*"])
        self.assertEqual(cors["AccessControlAllowMethods"]["Items"], ["GET", "HEAD"])
        self.assertIs(cors["AccessControlAllowCredentials"], False)

    def test_a_header_the_origin_sent_is_never_overridden_and_preflight_is_cached_for_a_day(self):
        cors = cors_config(self.resources)
        self.assertIs(cors["OriginOverride"], False)
        self.assertEqual(cors["AccessControlMaxAgeSec"], 86400)

    def test_the_policy_is_named_after_the_stack_and_its_comment_fits_cloudfront(self):
        config = self.resources[POLICY]["Properties"]["ResponseHeadersPolicyConfig"]
        self.assertEqual(config["Name"], {"Fn::Sub": "${AWS::StackName}-public-machine-files-cors"})
        self.assertLessEqual(len(config["Comment"]), CLOUDFRONT_COMMENT_LIMIT)

    def test_the_policy_is_not_conditional(self):
        self.assertNotIn("Condition", load_template(TEMPLATE_PATH)["Resources"][POLICY])


class MachineFileBehaviorsTest(unittest.TestCase):
    def setUp(self):
        self.resources = render(TEMPLATE_PATH)

    def test_every_public_machine_file_has_a_behavior_with_the_policy(self):
        behaviors = machine_behaviors(self.resources)
        self.assertEqual([b["PathPattern"] for b in behaviors], MACHINE_FILE_PATTERNS)
        for behavior in behaviors:
            self.assertEqual(behavior["ResponseHeadersPolicyId"], {"Ref": POLICY}, behavior["PathPattern"])

    def test_they_allow_only_get_and_head(self):
        for behavior in machine_behaviors(self.resources):
            self.assertEqual(behavior["AllowedMethods"], ["GET", "HEAD"], behavior["PathPattern"])

    def test_they_use_the_same_origin_cache_and_edge_functions_as_every_other_page(self):
        default = distribution(self.resources)["DefaultCacheBehavior"]
        for behavior in machine_behaviors(self.resources):
            name = behavior["PathPattern"]
            self.assertEqual(behavior["TargetOriginId"], default["TargetOriginId"], name)
            self.assertEqual(behavior["CachePolicyId"], default["CachePolicyId"], name)
            self.assertEqual(behavior["ViewerProtocolPolicy"], default["ViewerProtocolPolicy"], name)
            self.assertEqual(behavior["Compress"], default["Compress"], name)
            self.assertEqual(behavior["FunctionAssociations"], default["FunctionAssociations"], name)
            self.assertEqual(behavior["LambdaFunctionAssociations"], default["LambdaFunctionAssociations"], name)

    def test_the_default_behavior_for_html_has_no_policy(self):
        self.assertNotIn("ResponseHeadersPolicyId", distribution(self.resources)["DefaultCacheBehavior"])

    def test_the_cms_behaviors_keep_their_headers_and_win_the_match(self):
        others = other_behaviors(self.resources)
        self.assertEqual([b["PathPattern"] for b in others if b["PathPattern"] in CMS_PATTERNS], CMS_PATTERNS)
        for behavior in others:
            self.assertNotIn("ResponseHeadersPolicyId", behavior, behavior["PathPattern"])
        patterns = [b["PathPattern"] for b in distribution(self.resources)["CacheBehaviors"]]
        self.assertLess(max(patterns.index(p) for p in CMS_PATTERNS), min(patterns.index(p) for p in MACHINE_FILE_PATTERNS))

    def test_they_do_not_depend_on_the_consent_switch(self):
        for switch in ("true", "false"):
            resources = render(TEMPLATE_PATH, ConsentRegionLookup=switch)
            self.assertEqual([b["PathPattern"] for b in machine_behaviors(resources)], MACHINE_FILE_PATTERNS)


if __name__ == "__main__":
    unittest.main()
