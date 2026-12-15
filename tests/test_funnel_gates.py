import json
import unittest
from dataclasses import asdict

from app.funnel_gates import CHECKS, STAGES, Receipt, State, advance, invalidate


def attempt(state, **overrides):
    i = state.active
    args = dict(scope="A", revision=len(state.receipts), event=str(i),
                stage=STAGES[i], digest="hash", checks=dict.fromkeys(CHECKS[i], True))
    return advance(state, **(args | overrides))


def run_to(n):
    s = State("A")
    for _ in range(n):
        s, _ = attempt(s)
    return s


class GateTests(unittest.TestCase):
    def test_roundtrip(self):
        for i in range(6):
            s = run_to(i)
            data = json.loads(json.dumps(asdict(s)))
            restored = State(data["scope"], tuple(Receipt(**r) for r in data["receipts"]),
                             data["active"], data["stopped"])
            self.assertEqual(attempt(restored), attempt(s))
            self.assertEqual(attempt(restored)[0].active, i + 1)

    def test_each_gate_fails_closed(self):
        for i, keys in enumerate(CHECKS):
            for key in keys:
                s = run_to(i)
                checks = dict.fromkeys(keys, True)
                checks[key] = False
                self.assertEqual(attempt(s, checks=checks), (s, "blocked_" + key))

    def test_projection(self):
        s = run_to(2)
        self.assertEqual(attempt(s, checks={"offer": True})[1], "invalid_projection")
        self.assertEqual(attempt(s, stage="fit")[1], "wrong_stage")
        self.assertEqual(attempt(s, scope="B")[1], "scope_conflict")

    def test_replay(self):
        s = run_to(1)
        self.assertEqual(attempt(s, revision=0, event="0", stage="intake")[1], "duplicate")
        self.assertEqual(attempt(s, event="0")[1], "event_conflict")
        self.assertEqual(attempt(s, revision=0)[1], "stale")

    def test_rewind(self):
        s = run_to(6)
        for k, i in [("offer", 3), ("evidence", 2), ("identity", 1), ("role", 4)]:
            nxt = invalidate(s, 6, k)
            self.assertEqual(nxt.active, i)
            self.assertEqual(nxt.receipts[:6], s.receipts)
            self.assertEqual(attempt(nxt, event="fresh")[1], "pass")

    def test_refusal(self):
        s, reason = attempt(run_to(4), checks={"refusal": True})
        self.assertEqual(reason, "stop")
        self.assertTrue(invalidate(s, 5, "offer").stopped)
        self.assertEqual(attempt(s, event="new")[1], "closed")
