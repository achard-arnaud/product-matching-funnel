"""Private run service for trusted adapters, independent of the UI.

Callers must authorize and resolve the immutable (workspace, profile, case,
assessment) tuple before opening the stream. Never accept role or consent
assertions directly from a browser. The service has no transport capability.
"""
from pathlib import Path

from app.demand_store import get_demand
from app.event_journal import EventJournal
from app.fit_guard import verify_fit_inputs
from app.fit_store import get_fit
from app.fit_targeting_gate import can_create_target_plan
from app.funnel_evidence import EvidenceGraph
from app.funnel_gates import REWIND_TO
from app.funnel_journal import FunnelJournal
from app.product_policy import compute_content_hash


def bind(root, workspace, profile, case, fit):
    if not all(isinstance(v, str) and v.strip() for v in (workspace, profile, case, fit)):
        raise ValueError("unbound run")
    scope = compute_content_hash(dict(workspace=workspace, profile=profile, case=case))
    return FunnelJournal(Path(root) / "data/private/funnel/receipts.db", scope, fit)


def _review(root, scope, now):
    workspace, _, _, fit = scope
    record, revision = get_fit(root, workspace, fit)
    if record.get("workspace_id") != workspace or not can_create_target_plan(record, now=now)[0]:
        raise ValueError("no current approval")
    snap = verify_fit_inputs(root, record)
    basis = record["input_lock"]["input_hash"]
    event = EventJournal(root).find_by_idempotency_key(f"fit-decided:{workspace}:{fit}:{basis}:PURSUE")
    if (not event or event["event_type"] != "FitDecided" or event["workspace_id"] != workspace
            or event["data"].get("decision_hash") != compute_content_hash(record["verdict"])):
        raise ValueError("no matching approval receipt")
    return record, compute_content_hash(dict(version=revision, basis=basis, product=snap["content_hash"]))


def accept_fit(root, scope, *, revision, event, now):
    log = bind(root, *scope)
    _, digest = _review(root, scope, now)
    return log.advance(revision=revision, stage="fit", event=event, digest=digest,
                       checks={"published": True, "hard_gates": True, "positive": True})


def draft(root, scope, *, now, refused, permission=False):
    """Prepare a question after G6. Unknown authority stays unknown even for a relay."""
    log = bind(root, *scope)
    state = log.load()
    if refused is not False or permission is not True or state.stopped or state.active != 6:
        return None
    try:
        record, digest = _review(root, scope, now)
    except ValueError:
        return None
    if not log.matches_last_approval(digest):
        return None
    need, version = get_demand(root, scope[0], record["input_lock"]["demand_id"])
    if version != record["input_lock"]["demand_version"]:
        return None

    def confirmed(field):
        datum = need.get(field, {})
        return datum.get("value") if datum.get("known") is True and datum.get("value") else "unknown"

    bant = dict(budget=confirmed("budget"), authority="unknown", need=confirmed("problem"), timing=confirmed("timing"))
    return {"bant": bant, "send": False, "status": "draft",
            "message": "Sur le dernier dossier concerné, quelle vérification a demandé le plus de travail ? "
                       "Si cela vous aide, je peux vous proposer un exemple à examiner ensemble."}


def rewind(root, context, projection, source, *, event):
    """Return a new projection only after durable invalidation of every affected pair."""
    graph = EvidenceGraph.restore(context[0], projection)
    result = {}
    for pair, reason in graph.withdraw(source).items():
        log = bind(root, *context, pair)
        state = log.load()
        if state.active <= REWIND_TO[reason]:
            result[pair] = "unchanged"
            continue
        _, status = log.invalidate(revision=len(state.receipts), changed=reason, event=event)
        if status not in ("invalidated", "unchanged", "duplicate"):
            raise ValueError("reload projection and retry invalidation with a fresh event")
        result[pair] = status
    return graph, result


def review_dispatch(root, authorized_scope, requested_scope, *, now, refused, permission, enabled=False):
    """Adapter boundary. Only server configuration opts in to assisted drafting.

    Authorize the tuple independently of the submitted identifiers. Never use
    a request flag as configuration. Read-only preflight stays available.
    """
    if enabled is not True:
        return None
    if tuple(requested_scope) != tuple(authorized_scope):
        raise PermissionError("review scope mismatch")
    return draft(root, authorized_scope, now=now, refused=refused, permission=permission)
