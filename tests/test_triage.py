import unittest
from triage import Account, checked_judgment, decide, parse_account, process

GOOD = {"confidence": "high", "rationale": "Evidence supports a possible opportunity."}
BASE = {"account_id": "SYN-1", "industry": "manufacturing", "evidence": "Synthetic catalog evidence", "visual_gap": "8", "business_fit": "9", "complexity": "7"}


class TestTriage(unittest.TestCase):
    def test_weighted_score(self):
        result = decide(parse_account(BASE), GOOD)
        self.assertEqual(result.score, 8.2)
        self.assertEqual(result.priority, "HIGH")
        self.assertTrue(result.review_required)

    def test_no_evidence_never_high(self):
        result = decide(parse_account(dict(BASE, evidence="")), GOOD)
        self.assertEqual(result.priority, "REVIEW")
        self.assertIsNone(result.score)

    def test_invalid_numeric_fields(self):
        for value in ("11", "-1", "nan", "inf", "unknown"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    parse_account(dict(BASE, visual_gap=value))

    def test_bad_model_contract(self):
        for value in (None, "HIGH", {}, {"confidence": "certain", "rationale": "x"}, {"confidence": "high", "rationale": "x", "action": "send email"}):
            with self.subTest(value=value):
                self.assertIsNone(checked_judgment(value))
                self.assertEqual(decide(parse_account(BASE), value).priority, "REVIEW")

    def test_low_confidence(self):
        self.assertEqual(decide(parse_account(BASE), {"confidence": "low", "rationale": "uncertain"}).priority, "REVIEW")

    def test_business_fit_gate(self):
        self.assertEqual(decide(parse_account(dict(BASE, visual_gap="10", business_fit="2", complexity="10")), GOOD).priority, "REJECT")

    def test_threshold_for_high(self):
        self.assertEqual(decide(parse_account(dict(BASE, visual_gap="5.9")), GOOD).priority, "MEDIUM")

    def test_duplicate_is_flagged(self):
        results = process([BASE, BASE], {"SYN-1": GOOD})
        self.assertEqual(results[1].priority, "REVIEW")
        self.assertEqual(results[1].reason, "Duplicate identifier.")

    def test_malformed_or_formula_id_is_safe(self):
        results = process([dict(BASE, account_id=None), dict(BASE, account_id="=HYPERLINK(1)")], {})
        self.assertEqual([r.account_id for r in results], ["row-1", "row-2"])
        self.assertTrue(all(r.priority == "REVIEW" for r in results))

    def test_bad_row_does_not_stop_batch(self):
        invalid = dict(BASE, account_id="SYN-2", complexity="bad")
        results = process([invalid, BASE], {"SYN-1": GOOD})
        self.assertEqual([r.priority for r in results], ["REVIEW", "HIGH"])


if __name__ == "__main__":
    unittest.main()
