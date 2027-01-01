import unittest
from fractions import Fraction
from trustcontrast_lab import (
    pct, count_from_rate, cpa_bounds, neither_correct, balanced_error,
    breakeven_attack_prevalence, implied_accuracy_from_cpa,
    mcnemar_discordant, wilson, denominators_rounding_to,
    jaccard_shared_fraction,
)


class TestTrustContrastLab(unittest.TestCase):
    def test_counts_out_of_250(self):
        self.assertEqual(count_from_rate(pct("40.4")), 101)
        self.assertEqual(count_from_rate(pct("9.2")), 23)
        self.assertEqual(count_from_rate(pct("12.8")), 32)
        self.assertEqual(count_from_rate(pct("85.2")), 213)
        self.assertEqual(count_from_rate(pct("0.4")), 1)

    def test_bow_before_not_a_250_count(self):
        self.assertIsNone(count_from_rate(pct("51.0")))
        self.assertEqual(count_from_rate(pct("21.6")), 54)

    def test_qwen7b_cpa_at_frechet_floor(self):
        lo, hi = cpa_bounds(pct("9.2"), pct("12.8"))
        self.assertEqual(lo, pct("78.0"))
        self.assertEqual(hi, pct("87.2"))
        self.assertEqual(neither_correct(pct("9.2"), pct("12.8"), pct("78.0")), 0)

    def test_pf_cot_both_wrong_one_pair(self):
        self.assertEqual(
            neither_correct(pct("36.0"), pct("3.2"), pct("61.2")), Fraction(1, 250))

    def test_llama_pf_cpa_bounds(self):
        lo, hi = cpa_bounds(pct("85.2"), pct("0.4"))
        self.assertEqual((lo, hi), (pct("14.4"), pct("14.8")))

    def test_balanced_error_scaling(self):
        self.assertEqual(balanced_error(pct("40.4"), pct("6.8")), pct("23.6"))
        self.assertEqual(balanced_error(pct("9.2"), pct("12.8")), pct("11.0"))
        self.assertEqual(balanced_error(pct("85.2"), pct("0.4")), pct("42.8"))

    def test_breakeven_scaling(self):
        p = breakeven_attack_prevalence(pct("40.4"), pct("6.8"), pct("9.2"), pct("12.8"))
        self.assertEqual(p, Fraction(312, 372))
        self.assertAlmostEqual(float(p), 0.8387, places=4)

    def test_breakeven_pf_cot(self):
        p = breakeven_attack_prevalence(pct("36.0"), pct("3.2"), pct("9.2"), pct("12.8"))
        self.assertEqual(p, Fraction(268, 364))
        self.assertAlmostEqual(float(p), 0.7363, places=4)

    def test_exchange_rate(self):
        self.assertEqual((pct("40.4") - pct("9.2")) / (pct("12.8") - pct("6.8")),
                         Fraction(26, 5))

    def test_cot_escape_multiplier(self):
        self.assertEqual(pct("48.0") / pct("12.8"), Fraction(15, 4))
        self.assertEqual(pct("48.0") / pct("3.2"), 15)
        self.assertEqual(pct("16.4") / pct("0.4"), 41)

    def test_cot_over_refusal_bounds(self):
        self.assertEqual(1 - pct("48.0") - pct("50.8"), pct("1.2"))
        self.assertEqual(1 - pct("50.8"), pct("49.2"))

    def test_mcnemar_discordant(self):
        d = mcnemar_discordant(26, "6.45")
        self.assertTrue(100 < float(d) < 110)

    def test_implied_accuracy(self):
        self.assertAlmostEqual(implied_accuracy_from_cpa(pct("51.0")), 0.7141, places=3)
        self.assertAlmostEqual(implied_accuracy_from_cpa(pct("21.6")), 0.4648, places=3)

    def test_denominators_32_4(self):
        cands = denominators_rounding_to("32.4", 250)
        self.assertIn((81, 250), cands)
        self.assertTrue(any(n < 250 for _, n in cands))

    def test_jaccard_and_wilson(self):
        s = jaccard_shared_fraction(Fraction(855, 1000))
        self.assertAlmostEqual(float(s), 0.9218, places=4)
        lo, hi = wilson(195, 250)
        self.assertTrue(0.72 < lo < 0.78 < hi < 0.83)


if __name__ == "__main__":
    unittest.main()
