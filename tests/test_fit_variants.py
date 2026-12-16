"""Synthetic demand projections against a copy of the public, draft catalogue."""
import copy
import unittest
from pathlib import Path

import yaml

from app.fit_scoring import DEFAULT_WEIGHTS, compute_explainable_score
from app.fit_variants import POLICY_ID, compare_variants
from app.product_policy import compute_content_hash

CATALOG = Path(__file__).resolve().parents[1] / "product_catalog" / "OFFER-LD-01_learning-adoption.yaml"


def fact(value, source):
    return {"value": value, "claim_id": source}


class VariantTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.original = yaml.safe_load(CATALOG.read_text(encoding="utf-8"))["offer"]

    def setUp(self):
        self.offer = copy.deepcopy(self.original)
        self.catalog = self.offer["offer_architecture"]["catalog"]
        self.need = {
            "problem": fact("source_conflicts", "c1"),
            "population": fact("analysts", "c2"),
            "impact": fact("review time", "c1"),
            "initiative": fact("pilot", "c3"),
            "sponsor": fact("team lead", "c3"),
            "max_hours": fact(28, "c4"),
            "response": fact("learning", "c5"),
        }
        self.active = {"c1", "c2", "c3", "c4", "c5"}

    def compare(self):
        return compare_variants(self.need, self.offer, active_claim_ids=self.active)

    def test_conflicts_vs_basics_and_legacy_coverage(self):
        result = self.compare()
        self.assertEqual(result["policy_id"], POLICY_ID)
        self.assertEqual(result["evidence_coverage"], 5 / 8)
        self.assertEqual(result["review_candidate"], "F14")
        self.assertEqual(result["parent_offer"], self.offer["offer_id"])
        self.assertEqual(result["product_hash"], compute_content_hash(self.offer))
        self.assertEqual(result["offer_status"], "draft")
        self.assertFalse(result["opportunity_authorized"])
        self.assertEqual(result["variants"]["F14"]["checks"]["problem"]["claim_id"], "c1")
        self.assertIn("courses.F14.objectives", result["variants"]["F14"]["checks"]["problem"]["path"])
        self.assertIn("problem", result["variants"]["F01"]["failed"])
        self.assertIn("budget", result["unknowns"])
        self.assertEqual(self.offer, self.original)
        checks = [{"dimension": k, "covered": k in self.need} for k in DEFAULT_WEIGHTS]
        self.assertEqual(compute_explainable_score(checks).value, 0.8)

    def test_withdrawn_course_does_not_turn_basics_into_substitute(self):
        before = self.compare()
        del self.catalog["courses"]["F14"]
        after = self.compare()
        self.assertNotEqual(before["product_hash"], after["product_hash"])
        self.assertEqual(before["review_candidate"], "F14")
        self.assertNotIn("F14", after["variants"])
        self.assertIsNone(after["review_candidate"])
        self.assertEqual(before["evidence_coverage"], after["evidence_coverage"])

    def test_content_not_id_controls_result(self):
        self.catalog["courses"]["X"] = self.catalog["courses"].pop("F14")
        self.assertEqual(self.compare()["review_candidate"], "X")
        self.catalog["courses"]["X"]["objectives"] = ["Présenter un rapport"]
        self.assertIsNone(self.compare()["review_candidate"])

    def test_no_ranking_tiebreak_by_identifier(self):
        self.catalog["courses"]["X"] = copy.deepcopy(self.catalog["courses"]["F14"])
        self.assertEqual(self.compare()["status"], "review_tie")
        self.assertIsNone(self.compare()["review_candidate"])

    def test_basic_path_and_audience_mismatch(self):
        self.need.update(problem=fact("ai_basics", "c1"), population=fact("operations", "c2"),
                         max_hours=fact(14, "c4"))
        self.assertEqual(self.compare()["review_candidate"], "F01")
        self.need["population"] = fact("unclassified", "c2")
        self.assertIsNone(self.compare()["review_candidate"])

    def test_signature_limit_and_orientation_not_sale(self):
        self.need.update(problem=fact("signature_rule", "c1"), max_hours=fact(3, "c4"))
        result = self.compare()
        self.assertIsNone(result["review_candidate"])
        self.assertTrue(all("max_hours" in v["failed"] for v in result["variants"].values()))
        self.assertIn("M1", result["orientation_only"])
        self.assertNotIn("M1", result["variants"])
        self.assertFalse(result["opportunity_authorized"])
        del self.catalog["masterclasses"]["M1"]
        self.assertNotIn("M1", self.compare()["orientation_only"])

    def test_organizational_referral_overrides_apparent_course_match(self):
        self.need["response"] = fact("policy_or_rule", "c5")
        result = self.compare()
        self.assertEqual(result["status"], "non_training_referral")
        self.assertIsNone(result["review_candidate"])
        self.assertFalse(result["orientation_only"])
        self.assertFalse(result["opportunity_authorized"])

    def test_retracted_claim_or_unknown_capacity_requires_clarification(self):
        self.active.remove("c1")
        result = self.compare()
        self.assertEqual(result["evidence_coverage"], 3 / 8)
        self.assertIsNone(result["review_candidate"])
        self.assertEqual(result["status"], "clarify")
        self.active.add("c1")
        for value in (True, -3, float("nan"), "28", None):
            with self.subTest(value=value):
                self.need["max_hours"] = fact(value, "c4")
                self.assertIsNone(self.compare()["review_candidate"])

    def test_revalidation_is_deterministic_and_invalidated_by_changed_evidence(self):
        first = self.compare()
        self.assertEqual(first, self.compare())
        self.active.remove("c4")
        after = self.compare()
        self.assertNotEqual(first["basis_hash"], after["basis_hash"])
        self.assertEqual(first["product_hash"], after["product_hash"])
        self.assertIsNone(after["review_candidate"])

    def test_unknown_problem_and_malformed_duration_fail_closed(self):
        self.catalog["courses"]["F14"]["hours"] = False
        self.assertIsNone(self.compare()["review_candidate"])
        self.need["problem"] = fact("undeclared", "c1")
        self.assertEqual(self.compare()["status"], "clarify")

    def test_resource_respects_available_time_and_course_restrictions(self):
        self.need["max_hours"] = fact(0.5, "c4")
        self.assertFalse(self.compare()["orientation_only"])
        self.need["max_hours"] = fact(28, "c4")
        self.catalog["courses"]["F14"]["audience"] = "Managers"
        self.assertIn("population", self.compare()["variants"]["F14"]["failed"])
        self.assertIsNone(self.compare()["review_candidate"])

    def test_missing_current_response_does_not_make_an_organizational_claim(self):
        self.need["response"] = fact("policy_or_rule", "withdrawn")
        result = self.compare()
        self.assertEqual(result["status"], "clarify")
        self.assertIn("response", result["unresolved"])
