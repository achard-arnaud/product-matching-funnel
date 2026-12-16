"""Private, local synthetic RUNs. No platform events or customer messages."""
import json
import sqlite3
import tempfile
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from app.funnel_gates import CHECKS, STAGES, State
from app.funnel_journal import FunnelJournal


def step(n=0, **overrides):
    return {"revision": n, "event": f"event-{n}", "stage": STAGES[n],
            "digest": "private-input-record", "checks": dict.fromkeys(CHECKS[n], True),
            "cost_micros": 27} | overrides


class JournalTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "local.sqlite"
        self.log = self.open()

    def open(self, scope="workspace-A", run="case-01"):
        return FunnelJournal(self.path, scope, run)

    def test_restart_at_every_gate_and_terminal_refusal(self):
        for i in range(6):
            state, reason = self.open().advance(**step(i))
            self.assertEqual(reason, "reviewed" if i == 5 else "pass")
            self.assertEqual(state.active, i + 1)
            self.assertEqual(self.open().load(), state)
        state, reason = self.log.advance(**step(revision=6, event="stop", checks={"refusal": True}))
        self.assertEqual(reason, "stop")
        self.assertTrue(self.open().load().stopped)
        self.assertEqual(self.open().advance(**step(revision=7, event="again")), (state, "closed"))
        self.assertEqual(self.log.invalidate(revision=7, event="new", changed="offer")[0], state)

    def test_binding_and_costs_survive_replay(self):
        state, _ = self.log.advance(**step())
        self.assertEqual(self.open().advance(**step()), (state, "duplicate"))
        changed = step(checks={"scope_verified": True, "actionable": False})
        self.assertEqual(self.log.advance(**changed), (state, "event_conflict"))
        rows = self.log.export()["rows"]
        self.assertEqual(sum(r["cost_micros"] for r in rows), 27)
        self.assertEqual(rows[-1]["reason"], "event_conflict")
        self.assertEqual(len(self.log.load().receipts), 1)

    def test_two_writers_one_revision(self):
        barrier = threading.Barrier(2)

        def attempt(i):
            journal = self.open()
            barrier.wait(timeout=5)
            return journal.advance(**step(event=f"candidate-{i}"))[1]

        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertCountEqual(pool.map(attempt, range(2)), ["pass", "stale"])
        self.assertEqual(len(self.log.load().receipts), 1)
        self.assertEqual(len(self.log.export()["rows"]), 2)

    def test_offer_rewind_requires_new_fit(self):
        for i in range(5):
            self.log.advance(**step(i))
        cmd = {"revision": 5, "event": "revision-2", "changed": "offer"}
        state, reason = self.log.invalidate(**cmd)
        self.assertEqual((state.active, reason), (3, "invalidated"))
        self.assertEqual(self.open().invalidate(**cmd), (state, "duplicate"))
        self.assertEqual(self.open().advance(**step(5, revision=6)), (state, "wrong_stage"))
        revised, _ = self.open().advance(**step(3, revision=6, event="new-fit"))
        self.assertEqual(revised.active, 4)

    def test_export_and_restore_only_to_empty_matching_stream(self):
        self.log.advance(**step())
        second = self.open(run="case-02")
        second.advance(**step())
        data = json.loads(json.dumps(self.log.export()))
        for wrong in [second, self.open("workspace-B"), self.log]:
            with self.assertRaises(ValueError):
                wrong.restore(data)
        self.assertFalse(self.open("workspace-B").load().receipts)
        self.log.purge()
        self.assertEqual(self.log.load(), State("workspace-A"))
        self.assertEqual(len(second.load().receipts), 1)
        self.log.restore(data)
        self.assertEqual(self.open().export(), data)
        self.assertEqual(self.open().advance(**step())[1], "duplicate")
        self.log.purge()
        data["rows"][0]["reason"] = "stop"
        with self.assertRaises(ValueError):
            self.log.restore(data)
        self.assertEqual(len(self.log.load().receipts), 0)

    def test_only_sanitized_loopback_on_incident_or_request(self):
        self.log.advance(**step())
        self.assertIsNone(self.log.loopback())
        self.assertTrue(self.log.loopback(requested=True)["review_required"])
        self.log.advance(**step(1, checks={"resolved": True, "authorized": False}))
        self.log.advance(**step(1, event="bad", checks={"note": "customer message"}))
        report = self.log.loopback()
        self.assertEqual(report["status"], "candidate")
        self.assertTrue(report["review_required"])
        self.assertEqual(len(report["incidents"]), 2)
        self.assertEqual(self.path.stat().st_mode & 0o077, 0)
        data = self.path.read_bytes() + json.dumps([self.log.export(), report]).encode()
        for raw in [b"private-input-record", b"event-0", b"customer message", b"workspace-A", b"case-01"]:
            self.assertNotIn(raw, data)

    def test_invalid_inputs_and_corrupt_history_fail_closed(self):
        for kwargs in [{"stage": "comment"}, {"event": ""}, {"cost_micros": -1}, {"revision": True}]:
            with self.assertRaises(ValueError):
                self.log.advance(**step(**kwargs))
        self.log.advance(**step())
        with sqlite3.connect(self.path) as db:
            db.execute("UPDATE funnel_receipts SET payload = '{}' WHERE seq = 0")
        with self.assertRaises(ValueError):
            self.log.load()
