"""Convergence of published offer, evidence and fit (#95, #107)."""
import tempfile
import unittest
from dataclasses import asdict
from pathlib import Path

import yaml

from app.claim_store import put_claim
from app.demand_store import create_demand
from app.fit_gates import GateResult, can_compute_score, evaluate_hard_gates
from app.fit_lifecycle import FitLifecycleError, decide_fit
from app.fit_policy import create_input_lock
from app.product_snapshot_store import put_snapshot
from app.product_workflow import publish_version


def seed(root, names, scope="ws-a", sid="snap1", when="2026-03-01", demand=True):
    if demand:
        put_claim(root, scope, {"claim_id": "proof", "company_entity_id": "c1", "status": "active"})
        create_demand(root, scope, {"workspace_id": scope, "demand_id": "d1",
                      "status": "qualified", "claim_ids": ["proof"], "company_entity_id": "c1",
                      "problem": {"known": True, "value": "verify facts"},
                      "timing": {"known": True, "value": "March"}})
    _, snap, _ = publish_version(
        root, {"product_id": "p1", "product_version_id": "v-" + sid, "status": "in_review"},
        {"hard_gates": names}, owner_scope={"kind": "workspace", "workspace_id": scope},
        snapshot_id=sid, evidence_ids=["e1"], published_by="owner", actor_role="product_owner",
        published_at=when,
    )
    put_snapshot(root, snap)
    return {"fit_assessment_id": "fa1", "workspace_id": scope, "status": "in_review",
            "input_lock": asdict(create_input_lock("d1", 1, sid))}


class Challenge(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_ld_gates(self):
        path = Path(__file__).resolve().parents[1] / "product_catalog/OFFER-LD-01_learning-adoption.yaml"
        offer = yaml.safe_load(path.read_text())["offer"]
        controls = offer["hard_gates"]
        self.assertEqual(len(controls), 4)
        checks = [{"gate_id": g["id"], "passed": True} for g in controls]
        for n in (0, 3, 4):
            outcomes = evaluate_hard_gates({"content": offer}, checks[:n])
            self.assertEqual(len(outcomes), 4)
            self.assertEqual(outcomes[0].severity, controls[0]["severity"])
            self.assertEqual(outcomes[0].name, controls[0]["test"])
            self.assertEqual(can_compute_score(outcomes, open_blocker_count=0), n == 4)

    def test_invalid_checks(self):
        ok = {"gate_id": "a", "passed": True}
        for gates, checks in [(["a", "a"], [ok]), (["a"], [ok, ok]),
                              (["a"], [dict(ok, passed="false")]), (["a"], [dict(ok, passed=1)]),
                              (["a"], [dict(ok, gate_id="x")])]:
            with self.subTest(gates=gates, checks=checks), self.assertRaises(ValueError):
                evaluate_hard_gates({"content": {"hard_gates": gates}}, checks)

    def decide(self, case, names=("a",)):
        return decide_fit(self.root, case, verdict="PURSUE", gates=[GateResult(n, n, True) for n in names],
                          open_blocker_count=0, score_value=0.8, decided_by="operator",
                          actor_role="fit_reviewer", decided_at="2026-03-03")

    def test_no_injected_decision(self):
        case = seed(self.root, ["a", "b"])
        with self.assertRaises(FitLifecycleError):
            self.decide(case)
        with self.assertRaises(FitLifecycleError):
            self.decide(dict(case, workspace_id="other"), ("a", "b"))
        with self.assertRaises(FitLifecycleError):
            self.decide(dict(case, input_lock=None))
        self.assertEqual(self.decide(case, ("a", "b"))["status"], "decided")

    def test_replaced_offer(self):
        case = seed(self.root, ["a"])
        seed(self.root, ["a"], sid="snap2", when="2026-03-02", demand=False)
        with self.assertRaises(FitLifecycleError):
            self.decide(case)

    def test_withdrawn_evidence(self):
        case = seed(self.root, ["a"])
        put_claim(self.root, "ws-a", {"claim_id": "proof", "company_entity_id": "c1", "status": "retracted"})
        with self.assertRaises(FitLifecycleError):
            self.decide(case)
