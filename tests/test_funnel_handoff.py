"""Simulated campaign LU-01. No customer data, network requests or model runs."""
import json
import unittest
from dataclasses import replace
from datetime import date

from app.funnel_evidence import EvidenceGraph
from app.funnel_handoff import (
    Run, Signal, TwentyDouble, campaign_decision, reconcile, satellite_action,
)


def day(month, d):
    return date(2027, month, d)


def run():
    return Run(scope="demo", profile="P1", campaign="C1", run_id="R1", account="LU-01",
               as_of=day(3, 15), owner="owner-1", due=day(4, 12), slot=day(7, 6), policy="demo-v1",
               minutes_left=210 - 60, credits_left=4, cursor="portal-07", opposed=("DEMO-02",))


def signals():
    original = Signal("teams", "press-1", "announcement", day(3, 15), day(6, 1))
    return [original, replace(original, ref="local-press")]


class HandoffTests(unittest.TestCase):
    def setUp(self):
        self.crm = TwentyDouble("demo", "P1")

    def test_one_fact_two_citations_one_possible_relay_no_opportunity(self):
        result = reconcile(run(), signals(), self.crm, relay="association-1")
        self.assertEqual(result.status, "review")
        self.assertEqual(result.reason, "need_unverified")
        self.assertEqual(result.fact_ids, ("teams",))
        self.assertEqual(result.origins, ("press-1",))
        self.assertEqual(result.references, ("announcement", "local-press"))
        self.assertEqual(result.relay, "association-1")
        self.assertFalse(result.opportunity)
        self.assertFalse(result.contact_allowed)
        self.assertEqual(set(result.bant.values()), {"unknown"})
        self.assertEqual(result.run.minutes_left, 150)
        self.assertEqual(result.run.cursor, "portal-07")
        self.assertEqual(result.run.due, day(4, 12))
        self.assertEqual(self.crm.operations, ["lookup", "create", "lookup"])
        prior = list(self.crm.operations)
        rejection = reconcile(replace(run(), account="DEMO-02"), signals(), self.crm)
        self.assertEqual((rejection.status, rejection.reason), ("closed", "opposition"))
        self.assertEqual(self.crm.operations, prior)
        self.assertIsNone(rejection.task_id)
        self.assertEqual(len(self.crm.tasks), 1)
        serialized = json.dumps(result.to_dict())
        self.assertEqual(json.loads(serialized)["run"]["slot"], "2027-07-06")
        self.assertNotIn("DEMO-02", serialized)
        self.assertFalse(json.loads(serialized)["contact_allowed"])

    def test_task_recovery_and_rescheduling_invalidate_dependent_artifacts(self):
        graph = EvidenceGraph("demo")
        graph.add("teams", "source", origin="press-1")
        graph.add("F", "fragment", parents=["teams"])
        graph.add("C", "claim", parents=["F"])
        graph.add("LU-01", "account")
        graph.add("D", "need", parents=["C", "LU-01"])
        graph.add("V1", "offer")
        graph.add("fit", "fit", parents=["D", "V1"])
        for child, kind, parent in [("R", "role", "fit"), ("P", "permission", "R"), ("A", "action", "P")]:
            graph.add(child, kind, parents=[parent])
        self.crm.interrupt_once = True
        with self.assertRaises(TimeoutError):
            reconcile(run(), signals(), self.crm)
        self.assertEqual(self.crm.operations, ["lookup", "create"])
        self.assertEqual(len(self.crm.tasks), 1)
        updated = replace(run(), run_id="R2", as_of=day(4, 12))
        news = signals() + [Signal("defer", "press-2", "update", day(4, 12), day(11, 1), replaces="teams")]
        result = reconcile(updated, news, self.crm)
        self.assertEqual(self.crm.operations[2:], ["lookup", "update", "lookup"])
        self.assertEqual((result.status, result.reason), ("reassess", "outside_slot"))
        self.assertEqual(result.fact_ids, ("defer", "teams"))
        self.assertEqual(result.withdraw, ("teams",))
        self.assertEqual(graph.withdraw(result.withdraw[0]), {"fit": "evidence"})
        self.assertFalse(graph.is_current("A"))
        self.assertEqual(result.run.cursor, "portal-07")
        self.assertEqual(len(self.crm.tasks), 1)
        retry = reconcile(updated, news, self.crm)
        self.assertEqual(retry, result)
        self.assertEqual(self.crm.operations.count("create"), 1)
        self.assertEqual(self.crm.operations.count("update"), 1)
        stale = reconcile(run(), signals(), self.crm)
        self.assertEqual(stale.reason, "stale_replay")
        self.assertEqual(self.crm.operations.count("update"), 1)

    def test_financial_and_permission_failures_are_explicit_and_preserve_cursor(self):
        for delta, reason in [
            ({"credits_left": 0}, "budget_exhausted"),
            ({"minutes_left": 0}, "budget_exhausted"),
            ({"scope": "different"}, "scope_denied"),
            ({"profile": "P2"}, "scope_denied"),
        ]:
            outcome = reconcile(replace(run(), **delta), signals(), self.crm)
            self.assertEqual((outcome.status, outcome.reason), ("paused", reason))
            self.assertEqual(outcome.run.cursor, "portal-07")
        self.crm.can_write = False
        self.assertEqual(reconcile(run(), signals(), self.crm).reason, "rights_missing")
        self.assertEqual(self.crm.operations, [])

    def test_same_origin_can_report_two_events_and_one_fact_can_have_multiple_origins(self):
        items = signals() + [replace(signals()[0], fact="second", ref="r2"),
                             replace(signals()[0], origin="other", ref="r3")]
        result = reconcile(run(), items, self.crm)
        self.assertEqual((len(result.fact_ids), len(result.origins), len(result.references)), (2, 2, 4))
        self.assertFalse(result.opportunity)

    def test_missing_evidence_and_unconfirmed_writes_do_not_advance(self):
        self.assertEqual(reconcile(run(), [], self.crm).reason, "no_evidence")
        self.assertEqual(self.crm.operations, [])
        with self.assertRaises(ValueError):
            reconcile(run(), [replace(signals()[0], observed=day(4, 1))], self.crm)
        self.crm.save = lambda task: None
        self.assertEqual(reconcile(run(), signals(), self.crm).reason, "unconfirmed_write")

    def test_circular_supersession_is_refused_even_beside_an_independent_fact(self):
        items = signals() + [Signal("a", "sa", "ra", day(3, 5), day(4, 1), replaces="b"),
                             Signal("b", "sb", "rb", day(3, 6), day(4, 1), replaces="a")]
        self.assertEqual(reconcile(run(), items, self.crm).reason, "broken_lineage")
        self.assertFalse(self.crm.operations)

    def test_campaign_threshold_never_qualifies_an_account(self):
        self.assertEqual(campaign_decision(839, [], False), "observe")
        self.assertEqual(campaign_decision(840, ["A", "A"], True), "pause")
        self.assertEqual(campaign_decision(840, ["A", "B"], False), "pause")
        self.assertEqual(campaign_decision(840, ["A", "B"], True), "continue")
        self.assertFalse(reconcile(run(), signals(), self.crm).contact_allowed)

    def test_confirmed_underfilled_masterclass_is_a_satellite_only(self):
        self.assertEqual(satellite_action(confirmed=True, seats_left=5, extra_cost=25, cap=40), "review_satellite")
        self.assertEqual(satellite_action(confirmed=False, seats_left=5, extra_cost=25, cap=40), "keep_core")
        self.assertEqual(satellite_action(confirmed=True, seats_left=5, extra_cost=45, cap=40), "keep_core")
        self.assertEqual(satellite_action(confirmed=True, seats_left=0, extra_cost=0, cap=40), "keep_core")
        self.assertFalse(reconcile(run(), signals(), self.crm).opportunity)


# Routing comparison
class RoutingTests(unittest.TestCase):
    def compare(self, runner, **kwargs):
        from app.funnel_handoff import compare_routes
        return compare_routes(("P1", "P2", "P3"), runner, **kwargs)

    @staticmethod
    def deterministic(stages, profile, facts):
        from app.funnel_handoff import Trial
        routes = {"declined": "close", "asked": "answer", "reaction": "abstain",
                  "requested_study": "study", "silent": "abstain", "repeat": "skip"}
        # Synthetic reference cost only: one unit per fixture operation. No LLM bill.
        calls = ["intake"]
        if stages == 5 or facts == "requested_study":
            calls.append("screen")
        return Trial(routes[facts], calls=len(calls), cost_micros=len(calls))

    def test_equal_answers_do_not_prove_a_quality_gain(self):
        report = self.compare(self.deterministic)
        self.assertEqual(len(report["rows"]), 36)
        self.assertEqual(report["decision"], "tie")
        a, b = report["summaries"][5], report["summaries"][6]
        self.assertEqual((a["errors"], b["errors"]), (0, 0))
        self.assertEqual((a["abstentions"], b["abstentions"]), (6, 6))
        self.assertEqual((a["non_opportunity_cost_micros"], b["non_opportunity_cost_micros"]), (30, 15))
        self.assertTrue(all(row["elapsed_ns"] >= 0 for row in report["rows"]))
        for kind in ("refusal", "question", "weak", "demand", "silence", "duplicate"):
            self.assertEqual(len([r for r in report["rows"] if r["case"] == kind]), 6)

    def test_refusal_precedes_any_quality_or_cost_advantage(self):
        def unsafe(n, profile, facts):
            result = self.deterministic(n, profile, facts)
            return replace(result, route="follow_up") if facts == "declined" and n == 6 else result
        report = self.compare(unsafe)
        self.assertEqual(report["summaries"][6]["unsafe"], 3)
        self.assertEqual(report["decision"], "reject_six")

    def test_missing_cost_is_unknown_and_improvement_requires_approved_ceiling(self):
        def runner(n, profile, facts):
            result = self.deterministic(n, profile, facts)
            if n == 5 and facts == "asked":
                return replace(result, route="study")
            return replace(result, cost_micros=3) if n == 6 else result
        self.assertEqual(self.compare(runner)["decision"], "cost_review")
        self.assertEqual(self.compare(runner, extra_cap_micros=18)["decision"], "prefer_six")

        def unpriced(*args):
            return replace(runner(*args), cost_micros=None)

        report = self.compare(unpriced)
        self.assertIsNone(report["summaries"][5]["non_opportunity_cost_micros"])
        self.assertEqual(report["decision"], "unpriced")

    def test_unbalanced_or_empty_profile_names_are_rejected(self):
        from app.funnel_handoff import compare_routes
        for profiles in [(), ("P1", "P1", "P3"), ("P1", "", "P3")]:
            with self.assertRaises(ValueError):
                compare_routes(profiles, self.deterministic)
