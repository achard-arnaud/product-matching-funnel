"""Small vertical slice: two entry points, no real data, never sends."""
import tempfile
import unittest
from pathlib import Path

from app.fit_store import create_fit
from app.fit_lifecycle import decide_fit
from app.fit_gates import GateResult
from app.funnel_run import bind, draft, accept_fit, rewind
from app.funnel_evidence import EvidenceGraph
from test_fit_convergence import seed


class RunTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.scope = ("ws-a", "profile-a", "case-a", "fa1")
        self.log = bind(self.root, *self.scope)
        case = seed(self.root, ["g"])
        decision = decide_fit(self.root, case, verdict="PURSUE", gates=[GateResult("g", "g", True)],
                              open_blocker_count=0, score_value=0.8, actor_role="fit_reviewer",
                              decided_by="operator", decided_at="2026-03-05")
        create_fit(self.root, "ws-a", decision)

    def advance(self, stage, **checks):
        return self.log.advance(revision=len(self.log.load().receipts), stage=stage, event=stage, digest="v1", checks=checks)

    def run_fit(self):
        self.advance("intake", scope_verified=True, actionable=True)
        self.advance("account", resolved=True, authorized=True)
        self.advance("demand", blind=True, supported=True, current=True)
        return accept_fit(self.root, self.scope, revision=3, event="f", now="2026-03-10")

    def test_checkpoint_and_identity(self):
        self.assertEqual(self.run_fit()[1], "pass")
        self.assertEqual(bind(self.root, *self.scope).load().active, 4)
        self.assertEqual(bind(self.root, "ws-a", "profile-b", "case-a", "fa1").load().active, 0)
        self.assertEqual(accept_fit(self.root, self.scope, revision=3, event="f", now="2026-03-10")[1], "duplicate")
        self.assertEqual(self.advance("target", role_verified=True, ready_authority=True)[1], "pass")
        self.assertEqual(self.advance("engagement", permission=True, human_review=True)[1], "reviewed")
        self.assertIsNone(draft(self.root, self.scope, now="2026-03-11", refused=True))
        self.assertIsNone(draft(self.root, self.scope, now="2026-03-11", refused=False, permission=False))
        result = draft(self.root, self.scope, now="2026-03-11", refused=False, permission=True)
        self.assertFalse(result["send"])
        self.assertEqual(result["bant"]["budget"], "unknown")
        self.assertEqual(result["bant"]["authority"], "unknown")
        self.assertFalse(draft(self.root, ("ws-a","other","case-a","fa1"), now="2026-03-11", refused=False, permission=True))
        seed(self.root, ["g"], sid="snap2", when="2026-04-04", demand=False)
        self.assertIsNone(draft(self.root, self.scope, now="2026-04-05", refused=False, permission=True))

    def test_withdrawal(self):
        self.run_fit()
        g = EvidenceGraph("ws-a")
        g.add("s", "source", origin="original")
        g.add("f", "fragment", parents=["s"])
        g.add("c", "claim", parents=["f"])
        g.add("a", "account")
        g.add("n", "need", parents=["a", "c"])
        g.add("o", "offer")
        g.add("fa1", "fit", parents=["n", "o"])
        old = g.snapshot()
        for _ in range(2):
            out, results = rewind(self.root, self.scope[:3], old, "s", event="withdraw-1")
            self.assertFalse(out.is_current("fa1"))
            self.assertIn(results["fa1"], {"invalidated", "duplicate", "unchanged"})
        self.assertEqual(self.log.load().active, 2)

    def test_explicit_opt_in_and_reviewed_scope(self):
        from app.funnel_run import review_dispatch

        self.run_fit()
        self.advance("target", role_verified=True, ready_authority=True)
        self.advance("engagement", permission=True, human_review=True)
        kwargs = dict(now="2026-03-11", refused=False, permission=True)
        self.assertIsNone(review_dispatch(self.root, self.scope, self.scope, **kwargs))
        switched = ("ws-a", "profile-b", "case-a", "fa1")
        with self.assertRaises(PermissionError):
            review_dispatch(self.root, switched, self.scope, enabled=True, **kwargs)
        self.assertFalse(review_dispatch(self.root, self.scope, self.scope, enabled=True, **kwargs)["send"])

    def test_permission_then_role_reopens_only_required_steps(self):
        self.run_fit()
        self.advance("target", role_verified=True, ready_authority=True)
        self.advance("engagement", permission=True, human_review=True)
        g = EvidenceGraph("ws-a")
        g.add("s", "source", origin="original")
        for code, kind, parents in [
            ("f", "fragment", ["s"]), ("c", "claim", ["f"]), ("a", "account", []),
            ("n", "need", ["a", "c"]), ("o", "offer", []), ("fa1", "fit", ["n", "o"]),
            ("r", "role", ["fa1"]), ("p", "permission", ["r"]), ("x", "action", ["p"]),
        ]:
            g.add(code, kind, parents=parents)
        for key, frontier in [("p", 5), ("r", 4)]:
            g, result = rewind(self.root, self.scope[:3], g.snapshot(), key, event="withdraw-" + key)
            self.assertEqual(result["fa1"], "invalidated")
            self.assertFalse(g.is_current("x"))
            self.assertTrue(g.is_current("fa1"))
            self.assertEqual(self.log.load().active, frontier)
            self.assertIsNone(draft(self.root, self.scope, now="2026-03-11", refused=False, permission=True))
