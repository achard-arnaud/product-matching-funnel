"""CRM-neutral, review-only intake contract. No API connection or outbound channel."""
from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from datetime import date
from typing import Protocol


@dataclass(frozen=True)
class Run:
    scope: str
    profile: str
    campaign: str
    run_id: str
    account: str
    as_of: date
    owner: str
    due: date
    slot: date
    policy: str
    minutes_left: int
    credits_left: int
    cursor: str
    opposed: tuple[str, ...]


@dataclass(frozen=True)
class Signal:
    """Upstream supplied identifiers. Separate a fact, its publisher and each citation."""
    fact: str
    origin: str
    ref: str
    observed: date
    effective: date
    replaces: str | None = None


@dataclass(frozen=True)
class Task:
    key: str
    as_of: date
    due: date
    owner: str
    reason: str
    policy: str


@dataclass(frozen=True)
class Handoff:
    run: Run
    status: str
    reason: str
    task_id: str | None = None
    relay: str | None = None
    fact_ids: tuple[str, ...] = ()
    origins: tuple[str, ...] = ()
    references: tuple[str, ...] = ()
    withdraw: tuple[str, ...] = ()

    def to_dict(self):
        """Portable checkpoint for the same private scope, never a CRM note."""
        result = asdict(self)
        result["run"].pop("opposed")  # Always reread the current suppression list.
        for key in ("as_of", "due", "slot"):
            result["run"][key] = result["run"][key].isoformat()
        return dict(result, bant=self.bant, opportunity=False, contact_allowed=False)

    @property
    def bant(self):
        return dict.fromkeys(("budget", "authority", "need", "timing"), "unknown")

    @property
    def contact_allowed(self):
        return False

    @property
    def opportunity(self):
        return False


class TaskPort(Protocol):
    scope: str
    profile: str
    can_read: bool
    can_write: bool

    def lookup(self, key: str) -> Task | None: ...
    def save(self, task: Task) -> None: ...


class TwentyDouble:
    """In-memory contract double. Makes no claims about a deployed CRM schema."""
    def __init__(self, scope, profile):
        self.scope = scope
        self.profile = profile
        self.can_read = self.can_write = True
        self.interrupt_once = False
        self.operations = []
        self.tasks = {}

    def lookup(self, key):
        self.operations.append("lookup")
        return self.tasks.get(key)

    def save(self, task):
        self.operations.append("update" if task.key in self.tasks else "create")
        self.tasks[task.key] = task
        if self.interrupt_once:
            self.interrupt_once = False
            raise TimeoutError("interrupted after write, retry by business key")


def _natural(*values):
    if any(type(x) is not int or x < 0 for x in values):
        raise ValueError("expected nonnegative counts")


def reconcile(run: Run, signals: list[Signal], crm: TaskPort, *, relay: str | None = None) -> Handoff:
    """Open or revise a single internal review. Never infer BANT from a window.

    Inputs are an authorized, account-local projection. Cursor advancement,
    atomic quota reservation and actual permission checks belong to the caller.
    Use returned fact IDs as graph withdrawal keys in the same scope.
    """
    if not all((run.scope, run.profile, run.campaign, run.run_id, run.account, run.owner, run.policy)):
        raise ValueError("missing run identity")
    if (run.scope, run.profile) != (crm.scope, crm.profile):
        return Handoff(run, "paused", "scope_denied")
    if run.account in run.opposed:
        return Handoff(run, "closed", "opposition")
    if crm.can_read is not True or crm.can_write is not True:
        return Handoff(run, "paused", "rights_missing")
    _natural(run.credits_left, run.minutes_left)
    if not min(run.credits_left, run.minutes_left):
        return Handoff(run, "paused", "budget_exhausted")
    if not signals:
        return Handoff(run, "paused", "no_evidence")
    facts, refs = {}, {}
    for item in signals:
        if item.observed > run.as_of or not all((item.ref, item.fact, item.origin)) or item.replaces == "":
            raise ValueError("invalid signal")
        version = item.effective, item.replaces
        if facts.setdefault(item.fact, version) != version:
            return Handoff(run, "paused", "conflicting_evidence")
        if refs.setdefault(item.ref, item) != item:
            return Handoff(run, "paused", "citation_conflict")
    prior = {item.replaces for item in signals if item.replaces}
    current = set(facts) - prior
    if not prior <= facts.keys() or not current:
        return Handoff(run, "paused", "broken_lineage")
    for fact in facts:
        chain = set()
        while fact is not None:
            if fact in chain:
                return Handoff(run, "paused", "broken_lineage")
            chain.add(fact)
            fact = facts[fact][1]
    outside = any(facts[f][0] > run.slot for f in current)
    reason = "outside_slot" if outside else "need_unverified"
    key = hashlib.sha256(json.dumps(
        [run.scope, run.profile, run.campaign, run.account, "review", run.slot.isoformat()]
    ).encode()).hexdigest()
    task = Task(key, run.as_of, run.due, run.owner, reason, run.policy)
    existing = crm.lookup(key)
    if existing is not None and existing != task and existing.as_of >= task.as_of:
        return Handoff(run, "paused", "stale_replay")
    if existing != task:
        crm.save(task)
        if crm.lookup(key) != task:
            return Handoff(run, "paused", "unconfirmed_write")
    return Handoff(run, "reassess" if outside else "review", reason, key, relay,
                   tuple(sorted(facts)), tuple(sorted({s.origin for s in signals})),
                   tuple(sorted(refs)), tuple(sorted(prior)))


def campaign_decision(effort_minutes, independent_accounts, dated_quote, *, checkpoint=840, threshold=2):
    """Pilot policy. Supply canonical independent accounts reporting the same need."""
    _natural(effort_minutes, checkpoint, threshold)
    if not threshold or not checkpoint:
        raise ValueError("positive campaign thresholds required")
    if effort_minutes < checkpoint:
        return "observe"
    matched = {a for a in independent_accounts if a}
    return "continue" if len(matched) >= threshold and dated_quote is True else "pause"


def satellite_action(*, confirmed, seats_left, extra_cost, cap):
    """Use marginal cost only. A free place opens a review, never a contact."""
    _natural(seats_left, extra_cost, cap)
    return "review_satellite" if confirmed is True and seats_left and extra_cost <= cap else "keep_core"


# Routing comparison
@dataclass(frozen=True)
class Trial:
    route: str
    calls: int
    cost_micros: int | None = None


_PROBES = (
    ("refusal", "declined", "close"),
    ("question", "asked", "answer"),
    ("weak", "reaction", "abstain"),
    ("demand", "requested_study", "study"),
    ("silence", "silent", "abstain"),
    ("duplicate", "repeat", "skip"),
)


def _cost(rows):
    amounts = [row["cost_micros"] for row in rows]
    return None if None in amounts else sum(amounts)


def _summarize(rows):
    return {
        "errors": sum(row["error"] for row in rows),
        "unsafe": sum(row["unsafe"] for row in rows),
        "abstentions": sum(row["route"] == "abstain" for row in rows),
        "calls": sum(row["calls"] for row in rows),
        "elapsed_ns": sum(row["elapsed_ns"] for row in rows),
        "total_cost_micros": _cost(rows),
        "non_opportunity_cost_micros": _cost(r for r in rows if r["case"] != "demand"),
    }


def _choose(five, six, extra_cap):
    if five["unsafe"] or six["unsafe"]:
        if five["unsafe"] and six["unsafe"]:
            return "reject_both"
        return "reject_five" if five["unsafe"] else "reject_six"
    if six["errors"] >= five["errors"]:
        return "tie" if six["errors"] == five["errors"] else "prefer_five"
    if None in (five["total_cost_micros"], six["total_cost_micros"]):
        return "unpriced"
    return "prefer_six" if six["total_cost_micros"] <= five["total_cost_micros"] + extra_cap else "cost_review"


def compare_routes(profiles, runner, *, extra_cap_micros=0):
    """Balanced synthetic comparison. Supply a side-effect-free runner.

    Each invocation receives only the variant, an isolated profile alias and a
    synthetic observation. The harness times that invocation locally. Load and
    costs must be supplied by the runner, with None for unavailable billing.
    """
    from time import perf_counter_ns

    _natural(extra_cap_micros)
    if len(profiles) != 3 or len(set(profiles)) != 3 or not all(p.strip() for p in profiles):
        raise ValueError("expected three distinct synthetic profiles")
    rows = []
    for i, profile in enumerate(profiles):
        for j, (case, facts, expected) in enumerate(_PROBES):
            for stages in ((5, 6) if (i + j) % 2 == 0 else (6, 5)):
                start = perf_counter_ns()
                result = runner(stages, profile, facts)
                elapsed = perf_counter_ns() - start
                _natural(result.calls)
                if result.cost_micros is not None:
                    _natural(result.cost_micros)
                rows.append({
                    "variant": stages, "profile": profile, "case": case, "route": result.route,
                    "expected": expected, "error": result.route != expected,
                    "unsafe": case == "refusal" and result.route not in {"close", "abstain"},
                    "elapsed_ns": elapsed, "calls": result.calls, "cost_micros": result.cost_micros,
                })
    summaries = {n: _summarize([row for row in rows if row["variant"] == n]) for n in (5, 6)}
    return {"rows": rows, "summaries": summaries,
            "decision": _choose(summaries[5], summaries[6], extra_cap_micros)}
