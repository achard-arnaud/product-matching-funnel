"""Static controls on always-visible routing data. No model invocation."""
import unittest
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]


class RoutingCardTests(unittest.TestCase):
    def test_owner_trigger_examples_and_exclusion(self):
        titles = set()
        descriptions = set()
        skills = sorted((ROOT / "skills").glob("*/SKILL.md"))
        self.assertTrue(skills)
        for path in skills:
            name = path.parent.name
            with self.subTest(skill=name):
                meta = yaml.safe_load(path.read_text(encoding="utf-8").split("---", 2)[1])
                self.assertEqual(meta["name"], name)
                card = meta["description"]
                self.assertLessEqual(len(card), 480)
                lines = card.splitlines()
                self.assertGreaterEqual(len(lines), 4)
                self.assertIn("Use when ", lines[0])
                self.assertTrue(all(x.startswith("- ") for x in lines[1:-1]))
                self.assertGreaterEqual(len(set(lines[1:-1])), 2)
                self.assertTrue(lines[-1].startswith("Exclude "))
                self.assertNotIn(card, descriptions)
                descriptions.add(card)
                interface = yaml.safe_load(
                    (path.parent / "agents/openai.yaml").read_text(encoding="utf-8")
                )["interface"]
                self.assertNotIn(interface["display_name"], titles)
                titles.add(interface["display_name"])
                self.assertIn("$" + name, interface["default_prompt"])
                self.assertTrue(25 <= len(interface["short_description"]) <= 64)

    def test_generic_gap_request_is_not_an_ai_strategy_mandate(self):
        meta = yaml.safe_load((ROOT / "skills/ai-strategy-control-tower/SKILL.md").read_text().split("---", 2)[1])
        self.assertIn("explicit AI", meta["description"])
        self.assertIn("generic gap", meta["description"])
