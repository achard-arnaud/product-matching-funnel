"""One authoritative check for stored fit inputs, shared by service and HTTP."""
from app.claim_store import list_claims
from app.demand_evidence import has_complete_provenance
from app.demand_lifecycle import run_qualification_checklist
from app.demand_policy import DemandContaminationError, assert_no_product_fields
from app.demand_store import DemandNotFound, get_demand
from app.event_journal import EventJournal
from app.fit_gates import can_compute_score, evaluate_hard_gates
from app.fit_policy import compute_input_lock_hash
from app.product_policy import compute_content_hash
from app.product_snapshot_store import ProductSnapshotNotFound, get_snapshot, list_snapshots_for_product
from app.product_visibility import filter_visible_snapshots


def verify_fit_inputs(root, assessment, gates=None):
    """No client-supplied publication flag or version is authoritative."""
    scope = assessment["workspace_id"]
    lock = assessment.get("input_lock")
    if not isinstance(lock, dict):
        raise ValueError("missing input lock")
    try:
        sid = lock["product_snapshot_id"]
        did = lock["demand_id"]
        demand, version = get_demand(root, scope, did)
        snap = get_snapshot(root, sid)
        if (type(lock["demand_version"]) is not int or version != lock["demand_version"]
                or compute_input_lock_hash(did, version, sid) != lock["input_hash"]):
            raise ValueError("stale input lock")
        if not demand.get("company_entity_id") or demand.get("workspace_id", scope) != scope:
            raise ValueError("invalid account")
        assert_no_product_fields(demand)
        claims = list_claims(root, scope, company_entity_id=demand["company_entity_id"])
        if (demand.get("status") != "qualified" or not run_qualification_checklist(demand).passed
                or not has_complete_provenance(demand, {c["claim_id"]: c for c in claims})):
            raise ValueError("unqualified or unsupported demand")
        versions = filter_visible_snapshots(list_snapshots_for_product(root, snap["product_id"]), workspace_id=scope)
        if not versions or versions[-1]["snapshot_id"] != sid:
            raise ValueError("obsolete or inaccessible product")
        publication = EventJournal(root).find_by_idempotency_key("product-published:" + sid)
        if (not publication or publication["event_type"] != "ProductPublished"
                or publication["workspace_id"] != (snap["owner_scope"].get("workspace_id") or "shared")
                or publication["data"]["product_version_id"] != snap["product_version_id"]
                or publication["data"]["product_id"] != snap["product_id"]
                or publication["data"].get("content_hash") != snap["content_hash"]
                or compute_content_hash(snap["content"]) != snap["content_hash"]):
            raise ValueError("missing or inconsistent publication receipt")
        if gates is not None:
            checked = evaluate_hard_gates(snap, [{"gate_id": g.gate_id, "passed": g.passed} for g in gates])
            if not can_compute_score(checked, open_blocker_count=0):
                raise ValueError("incomplete or failed hard gates")
        return snap
    except (DemandNotFound, ProductSnapshotNotFound, KeyError, TypeError, DemandContaminationError) as exc:
        raise ValueError("missing or invalid locked inputs") from exc
