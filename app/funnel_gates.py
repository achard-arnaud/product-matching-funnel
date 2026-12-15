"""Pure shadow evaluator. No persistence, connector, authorization or UI."""
from dataclasses import dataclass

STAGES = ("intake", "account", "demand", "fit", "target", "engagement")
CHECKS = (
    ("scope_verified", "actionable"),
    ("resolved", "authorized"),
    ("blind", "supported", "current"),
    ("published", "hard_gates", "positive"),
    ("role_verified", "ready_authority"),
    ("permission", "human_review"),
)


@dataclass(frozen=True)
class Receipt:
    event: str
    stage: str
    revision: int
    digest: str


@dataclass(frozen=True)
class State:
    scope: str
    receipts: tuple[Receipt, ...] = ()
    active: int = 0
    stopped: bool = False


def advance(state, scope, revision, event, stage, digest, checks):
    """Use only trusted upstream verdicts. digest binds the immutable input."""
    if not scope or scope != state.scope:
        return state, "scope_conflict"
    if not event or not digest or stage not in STAGES or not isinstance(checks, dict):
        return state, "invalid"
    entry = Receipt(event, stage, revision, digest)
    for old in state.receipts:
        if old.event == event:
            return state, "duplicate" if entry == old else "event_conflict"
    if state.stopped:
        return state, "closed"
    if revision != len(state.receipts):
        return state, "stale"
    if checks.get("refusal") is True:
        return State(scope, state.receipts + (entry,), state.active, True), "stop"
    if state.active == len(STAGES) or stage != STAGES[state.active]:
        return state, "wrong_stage"
    required = CHECKS[state.active]
    if set(checks) != set(required):
        return state, "invalid_projection"
    for key in required:
        if checks[key] is not True:
            return state, "blocked_" + key
    nxt = State(scope, state.receipts + (entry,), state.active + 1)
    return nxt, "reviewed" if nxt.active == len(STAGES) else "pass"


def invalidate(state, revision, changed):
    """One account / offer pair. Preserve receipts and terminal refusal."""
    frontier = {"identity": 1, "evidence": 2, "offer": 3, "role": 4, "permission": 5}
    if revision != len(state.receipts) or changed not in frontier:
        raise ValueError("invalid revision or dependency")
    i = frontier[changed]
    if i >= state.active or state.stopped:
        return state
    marker = Receipt("", STAGES[i], revision, changed)
    return State(state.scope, state.receipts + (marker,), i)
