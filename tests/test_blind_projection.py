"""A named allowlist rather than passing all fields to the analyst."""
import unittest

from app.demand_policy import DemandContaminationError, blind_projection


class BlindProjectionTests(unittest.TestCase):
    def test_same_observations_same_projection(self):
        facts = {"problem": {"value": "source_conflicts", "claim_id": "c1"},
                 "population": {"value": "analysts", "claim_id": "c2"}}
        left = blind_projection(dict(facts, catalog=["F14"], price=12, title="Lead", likes=30))
        right = blind_projection(dict(facts, catalog=["F01"], brand="B", source_channel="event"))
        self.assertEqual(left, right)
        self.assertEqual(left, facts)
        left["problem"]["value"] = "changed"
        self.assertEqual(facts["problem"]["value"], "source_conflicts")

    def test_reject_nested_product_in_context(self):
        with self.assertRaises(DemandContaminationError):
            blind_projection({"problem": {"value": "source_conflicts", "claim_id": "c", "offer": "F14"}})
