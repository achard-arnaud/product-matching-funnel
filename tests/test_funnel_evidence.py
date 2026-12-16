"""Rebuild the dependency projection from synthetic, opaque record IDs only."""
import json
import unittest

from app.funnel_evidence import EvidenceGraph


def fixture(scope="alpha"):
    graph = EvidenceGraph(scope)
    for source, origin in [("S1", "same"), ("S2", "same"), ("S3", "other")]:
        graph.add(source, "source", origin=origin)
        graph.add("F" + source, "fragment", parents=[source])
        graph.add("C" + source, "claim", parents=["F" + source])
    graph.add("counter", "counterclaim", parents=["FS3"])
    graph.add("account", "account")
    graph.add("D2", "need", parents=["account", "CS1", "CS2", "counter"])
    graph.add("D3", "need", parents=["account", "CS3"])
    for need, version in [("D2", "V1"), ("D2", "W3"), ("D3", "U1")]:
        graph.add(version, "offer")
        graph.add("fit-" + version, "fit", parents=[need, version])
        graph.add("role-" + version, "role", parents=["fit-" + version])
        graph.add("ok-" + version, "permission", parents=["role-" + version])
        graph.add("act-" + version, "action", parents=["ok-" + version])
    return graph


class EvidenceGraphTests(unittest.TestCase):
    def test_one_origin_is_not_two_and_counterevidence_remains_visible(self):
        graph = fixture()
        result = graph.assess("D2")
        self.assertEqual(result.origins, ("same",))
        self.assertEqual(result.contradictions, ("other",))
        self.assertFalse(result.uncontested)
        self.assertTrue(graph.assess("D3").uncontested)

    def test_only_dependent_decisions_reopen_on_offer_change(self):
        graph = fixture()
        self.assertEqual(graph.withdraw("V1"), {"fit-V1": "offer"})
        for node in ("fit-V1", "act-V1", "role-V1"):
            self.assertFalse(graph.is_current(node))
        for node in ("D2", "fit-W3", "act-W3", "fit-U1"):
            self.assertTrue(graph.is_current(node))
        self.assertEqual(graph.withdraw("V1"), {})
        graph.add("V2", "offer")
        graph.add("fit-V2", "fit", parents=["D2", "V2"])
        self.assertTrue(graph.is_current("fit-V2"))

    def test_retracted_origin_closes_all_copies_but_not_other_studies(self):
        graph = fixture()
        self.assertEqual(graph.withdraw("S1"), {"fit-V1": "evidence", "fit-W3": "evidence"})
        self.assertFalse(graph.is_current("S2"))
        self.assertFalse(graph.is_current("D2"))
        self.assertTrue(graph.is_current("D3"))
        self.assertTrue(graph.is_current("act-U1"))
        with self.assertRaises(ValueError):
            graph.add("new-copy", "source", origin="same")
        with self.assertRaises(ValueError):
            graph.assess("D2")

    def test_earlier_rewind_supersedes_a_later_rewind(self):
        graph = fixture()
        self.assertEqual(graph.withdraw("V1"), {"fit-V1": "offer"})
        self.assertEqual(graph.withdraw("S1"), {"fit-V1": "evidence", "fit-W3": "evidence"})
        self.assertEqual(graph.withdraw("counter"), {})
        self.assertEqual(graph.withdraw("account"), {k: "identity" for k in ("fit-V1", "fit-W3", "fit-U1")})

    def test_role_retraction_does_not_invalidate_the_fit(self):
        graph = fixture()
        self.assertEqual(graph.withdraw("role-V1"), {"fit-V1": "role"})
        self.assertTrue(graph.is_current("fit-V1"))
        self.assertFalse(graph.is_current("act-V1"))
        self.assertTrue(graph.is_current("role-W3"))

    def test_withdrawal_of_permission_never_invents_a_new_target(self):
        graph = fixture()
        self.assertEqual(graph.withdraw("ok-V1"), {"fit-V1": "permission"})
        self.assertTrue(graph.is_current("role-V1"))
        self.assertFalse(graph.is_current("act-V1"))

    def test_snapshot_rebuild_and_workspace_isolation(self):
        graph = fixture()
        other = fixture("beta")
        graph.withdraw("V1")
        payload = json.loads(json.dumps(graph.snapshot()))
        restored = EvidenceGraph.restore("alpha", payload)
        self.assertEqual(restored.snapshot(), graph.snapshot())
        self.assertEqual(restored.withdraw("FS1"), {"fit-V1": "evidence", "fit-W3": "evidence"})
        self.assertTrue(other.is_current("act-V1"))
        with self.assertRaises(ValueError):
            EvidenceGraph.restore("beta", payload)
        payload["nodes"].pop()
        with self.assertRaises(ValueError):
            EvidenceGraph.restore("alpha", payload)

    def test_edges_cannot_skip_evidence_or_mix_demand_and_product(self):
        graph = fixture()
        for kind, parents in [
            ("need", ["account", "V1"]), ("claim", ["account"]),
            ("fit", ["account", "V1"]), ("need", ["CS1"]),
            ("action", ["fit-W3"]), ("role", ["missing"]),
            ("fit", ["D2", "D3", "V1"]), ("source", []), ("unknown", []),
        ]:
            with self.subTest(kind=kind, parents=parents), self.assertRaises(ValueError):
                graph.add("bad", kind, parents=parents)
        with self.assertRaises(ValueError):
            graph.add("V1", "offer")
        graph.withdraw("V1")
        with self.assertRaises(ValueError):
            graph.add("again", "role", parents=["fit-V1"])
