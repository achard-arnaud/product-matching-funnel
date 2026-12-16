"""Generate shuffled candidate cards and grade blind, binary owner choices.

prepare PRIVATE_DIR writes tasks.json (the only evaluator input) and key.json
(reviewer's file). Return answers.json in that directory as {task_id: bool}.
Use "score PRIVATE_DIR" only after predictions have been frozen. A perfect
harness run with synthetic answers is not a measurement of a language model.
"""
import argparse
import json
import random
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]


def prepare(path, seed):
    rng = random.Random(seed)
    tasks, key = [], {}
    for card in sorted((ROOT / "skills").glob("*/SKILL.md")):
        name = card.parent.name
        candidate = yaml.safe_load(card.read_text(encoding="utf-8").split("---", 2)[1])["description"]
        cases = ROOT / "evals" / f"trigger_eval_{name}.json"
        for row in json.loads(cases.read_text(encoding="utf-8")):
            task = f"{rng.getrandbits(128):032x}"
            tasks.append(dict(id=task, query=row["query"], candidate=candidate))
            key[task] = dict(owner=name, should_trigger=row["should_trigger"])
    rng.shuffle(tasks)
    path.mkdir(parents=True, exist_ok=True)
    if any((path / n).exists() for n in ("tasks.json", "key.json", "answers.json")):
        raise SystemExit("Use a fresh directory per run.")
    for filename, rows in (("tasks.json", tasks), ("key.json", key)):
        with (path / filename).open("x", encoding="utf-8") as stream:
            json.dump(rows, stream, ensure_ascii=False, indent=2)


def score(path):
    key = json.loads((path / "key.json").read_text(encoding="utf-8"))
    answers = json.loads((path / "answers.json").read_text(encoding="utf-8"))
    if not isinstance(answers, dict) or set(answers) != set(key) or not key:
        raise SystemExit("Missing or unexpected task ID.")
    if not all(type(answer) is bool for answer in answers.values()):
        raise SystemExit("Every answer must be a JSON boolean.")
    by_owner, mistakes = {}, []
    for task, row in key.items():
        stats = by_owner.setdefault(row["owner"], {"n": 0, "fp": 0, "fn": 0})
        stats["n"] += 1
        if answers[task] != row["should_trigger"]:
            stats["fp" if answers[task] else "fn"] += 1
            mistakes.append(task)
    print(json.dumps(dict(total=len(key), errors=len(mistakes), by_owner=by_owner, review=mistakes)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=["prepare", "score"])
    cli.add_argument("directory", type=Path)
    cli.add_argument("--seed", type=int)
    args = cli.parse_args()
    if args.action == "prepare":
        prepare(args.directory, args.seed)
    else:
        score(args.directory)
