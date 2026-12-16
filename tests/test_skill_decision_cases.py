"""Contract checks and synthetic harness tests, not model accuracy tests."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "skill_captests.py"


class DecisionCaseTests(unittest.TestCase):
    def test_decision_pack(self):
        for card in sorted((ROOT / "skills").glob("*/SKILL.md")):
            name = card.parent.name
            with self.subTest(skill=name):
                body = card.read_text(encoding="utf-8").split("---", 2)[2]
                self.assertIn("](references/decision-case.md)", body)
                decision = (card.parent / "references/decision-case.md").read_text(encoding="utf-8")
                for field in ("Inputs", "Competing explanations", "Check", "Example", "Counterexample", "Return"):
                    self.assertIn("**" + field + "**", decision)
                cases = json.loads((ROOT / "evals" / f"trigger_eval_{name}.json").read_text(encoding="utf-8"))
                self.assertEqual(len(cases), 20)
                self.assertEqual(len({case["query"].strip() for case in cases}), 20)
                for answer in (True, False):
                    self.assertEqual(sum(case["should_trigger"] is answer for case in cases), 10)

    def test_blind_roundtrip_and_reject_incomplete(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            subprocess.run([sys.executable, str(SCRIPT), "prepare", temp, "--seed", "42"], check=True)
            tasks = json.loads((path / "tasks.json").read_text(encoding="utf-8"))
            key = json.loads((path / "key.json").read_text(encoding="utf-8"))
            self.assertEqual(len(tasks), 20 * len(list((ROOT / "skills").glob("*/SKILL.md"))))
            self.assertEqual({row["id"] for row in tasks}, set(key))
            self.assertTrue(all(set(t) == {"id", "query", "candidate"} for t in tasks))
            predictions = {i: row["should_trigger"] for i, row in key.items()}
            first = tasks[0]["id"]
            predictions[first] = not predictions[first]
            scores = [sys.executable, str(SCRIPT), "score", temp]
            answers = path / "answers.json"
            answers.write_text(json.dumps(predictions), encoding="utf-8")
            output = json.loads(subprocess.check_output(scores))
            self.assertEqual(output["errors"], 1)
            for broken in (dict(predictions, extra=True), predictions | {first: "no"}, {}):
                answers.write_text(json.dumps(broken), encoding="utf-8")
                self.assertNotEqual(subprocess.run(scores, capture_output=True).returncode, 0)
