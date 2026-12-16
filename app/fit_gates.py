"""Epic 07 S02: hard gates/blockers/resolvers policy engine.

Stop condition: "aucun score bypass" (no score bypass) -- this module is
the one gate a score must pass through. per
08_EVIDENCE_DECISION_AND_GATES.md's gate order (completeness/provenance,
freshness, hard gates, blockers, THEN scoring) and this Epic's own
invariant ("un score sans gate critique résolue ne produit jamais
PURSUE"): can_compute_score is false the instant any hard gate fails or
any blocker remains open, with no parameter, flag, or code path in this
module able to override that.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Sequence


@dataclass(frozen=True)
class GateResult:
    gate_id: str
    name: str
    passed: bool
    reason: str | None = None
    severity: str | None = None


@dataclass(frozen=True)
class ResolverContract:
    why_blocked: str
    required_state_or_evidence: str
    owner_capability: str
    cta: str
    postcondition: str
    cost_estimate: str
    expiry: str | None


def evaluate_hard_gates(product_snapshot: Mapping, gate_checks: Sequence[Mapping]) -> list[GateResult]:
    """gate_checks is the caller-supplied evaluation of each of the
    product snapshot's hard_gates (each {"gate_id", "passed", "reason"?})
    -- this module doesn't itself decide *how* a gate is checked (that's
    domain-specific, e.g. a compliance questionnaire), only enforces that
    every hard_gate named on the snapshot has a corresponding result."""
    records = product_snapshot["content"]["hard_gates"]
    if not isinstance(records, (list, tuple)):
        raise ValueError("hard_gates must be an ordered list")
    catalog = {}
    for item in records:
        if isinstance(item, str):
            item = {"id": item, "test": item}
        if not isinstance(item, Mapping):
            raise ValueError("malformed gate definition")
        code = item.get("id")
        if not isinstance(code, str) or not code.strip() or code != code.strip() or code in catalog:
            raise ValueError("missing or duplicate gate identifier")
        catalog[code] = item
    checks = {}
    for row in gate_checks:
        if not isinstance(row, Mapping) or type(row.get("passed")) is not bool:
            raise ValueError("gate verdict must be a boolean")
        key = row.get("gate_id")
        if not isinstance(key, str) or key not in catalog or key in checks:
            raise ValueError("duplicate or unknown gate check")
        checks[key] = row
    return [
        GateResult(code, item.get("test") or code, checks.get(code, {}).get("passed", False),
                   checks[code].get("reason") if code in checks else "not yet evaluated", item.get("severity"))
        for code, item in catalog.items()
    ]


def can_compute_score(gates: Sequence[GateResult], *, open_blocker_count: int) -> bool:
    """The single choke point: true only if every gate passed and there
    are zero open blockers. No parameter here can force true when either
    condition is false -- this is deliberately the *only* function in
    this module that decides scorability, so there is exactly one place
    to audit for a bypass."""
    if type(open_blocker_count) is not int or open_blocker_count != 0 or not gates:
        return False
    return len({g.gate_id for g in gates}) == len(gates) and all(g.passed is True for g in gates)


def failed_gate_reasons(gates: Sequence[GateResult]) -> list[str]:
    return [f"{g.name}: {g.reason or 'failed'}" for g in gates if not g.passed]


def resolve_gate_blocker(gate: GateResult) -> ResolverContract | None:
    if gate.passed:
        return None
    return ResolverContract(
        why_blocked=f"hard gate {gate.name!r} failed: {gate.reason or 'no reason recorded'}",
        required_state_or_evidence=f"evidence that {gate.name!r} is satisfied",
        owner_capability="fit_reviewer",
        cta=f"Provide evidence resolving gate {gate.name!r}, or reject the fit.",
        postcondition=f"gate {gate.name!r} re-evaluated as passed",
        cost_estimate="unknown -- depends on the gate",
        expiry=None,
    )
