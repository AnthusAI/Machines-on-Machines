import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import blurb_tier_sizes as tiers  # noqa: E402


class BlurbSizeByTierTest(unittest.TestCase):
    def test_a_lower_tier_blurb_is_never_larger_than_a_higher_tier_blurb(self):
        sizes = [tiers.token_pixels(f"blurb-{tier}-size") for tier in tiers.TIERS]
        self.assertEqual(sizes, sorted(sizes, reverse=True), sizes)

    def test_line_heights_are_whole_rhythm_units_and_follow_the_same_order(self):
        lines = [tiers.token_pixels(f"blurb-{tier}-line") for tier in tiers.TIERS]
        self.assertEqual(lines, sorted(lines, reverse=True), lines)
        self.assertTrue(all(line % 4 == 0 for line in lines), lines)

    def test_every_tiered_blurb_rule_takes_its_own_tiers_token_and_no_other_number(self):
        declarations = tiers.blurb_size_declarations()
        self.assertGreaterEqual({tier for tier, _, _ in declarations}, set(tiers.TIERS))
        for tier, selector, size in declarations:
            self.assertEqual(size, f"var(--blurb-{tier}-size)", f"{selector} sizes a {tier} blurb with {size}")


if __name__ == "__main__":
    unittest.main()
