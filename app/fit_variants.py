"""G4 review aid for the learning catalogue. No scoring, writes or commercial gates.

Use after blind research. Supply a reviewed projection of the eight demand
dimensions plus max_hours and response, each as {"value": ..., "claim_id": ...}.
The caller resolves current, authorized claims for this workspace and demand.
Product input is the full offer (or snapshot content), never its summary.
Re-run on each revision and retain the prior result separately by basis_hash.
Unknown vocabulary or updated course wording requires policy review.
"""

from __future__ import annotations

from collections.abc import Mapping, Set
from math import isfinite

from app.demand_policy import KNOWABLE_FIELDS
from app.fit_scoring import compute_coverage
from app.product_policy import compute_content_hash

POLICY_ID = "learning-variants/1.0"
# Conservative controlled vocabulary. Match declared objectives in full,
# never a course code, title, keyword score, price or display position.
_OBJECTIVE = {
    "source_conflicts": "Traiter des preuves qui se contredisent",
    "ai_basics": "Vérifier un résultat avant sa diffusion",
    "signature_rule": "Décider une règle de signature",
}
_AUDIENCE = {
    "analysts": "analystes",
    "operations": "équipes opérationnelles",
    "managers": "managers",
}
# A resource can help with checking the document before signature. It
# cannot settle authority to sign, even when the time available is short.
_ORIENTATION = "Repérer les erreurs plausibles d’un document produit avec l’IA avant de le diffuser."
_REQUIRED = ("problem", "population", "max_hours", "response")


def _hours(value):
    return type(value) in (float, int) and isfinite(value) and value > 0


def _current(need, key, active):
    fact = need.get(key)
    if not isinstance(fact, Mapping):
        return None
    claim, value = fact.get("claim_id"), fact.get("value")
    if not isinstance(claim, str) or not claim.strip() or claim not in active:
        return None
    if key == "max_hours":
        return fact if _hours(value) else None
    return fact if isinstance(value, str) and value.strip() else None


def _check_course(code, course, facts):
    objectives = course.get("objectives")
    audience = course.get("audience")
    duration = course.get("hours")
    expected = _OBJECTIVE[facts["problem"]["value"]]
    wanted = _AUDIENCE[facts["population"]["value"]]
    path = f"offer_architecture.catalog.courses.{code}."

    def check(key, field, passed):
        return {"claim_id": facts[key]["claim_id"], "path": path + field, "passed": passed}

    checks = {
        "problem": check("problem", "objectives", isinstance(objectives, list) and expected in objectives),
        "population": check("population", "audience", isinstance(audience, str) and wanted in audience.casefold()),
        "max_hours": check("max_hours", "hours", _hours(duration) and duration <= facts["max_hours"]["value"]),
    }
    return {
        "checks": checks,
        "failed": [key for key, result in checks.items() if not result["passed"]],
        "prerequisites_to_review": path + "prerequisites",
        "expected_objective": expected,
        "expected_audience": wanted,
        "available_hours": facts["max_hours"]["value"],
        "course_hours": duration if _hours(duration) else None,
    }


def compare_variants(need: Mapping, offer: Mapping, *, active_claim_ids: Set[str]) -> dict:
    """Compare every course. Never issue a FitAssessment or authorize contact."""
    facts = {}
    for key in (*KNOWABLE_FIELDS, "max_hours", "response"):
        item = _current(need, key, active_claim_ids)
        if item is not None:
            facts[key] = {"value": item["value"], "claim_id": item["claim_id"]}
    coverage = compute_coverage([{"dimension": key, "covered": key in facts} for key in KNOWABLE_FIELDS])
    product_hash = compute_content_hash(offer)
    architecture = offer["offer_architecture"]
    catalog = architecture["catalog"]
    result = {
        "policy_id": POLICY_ID,
        "parent_offer": offer["offer_id"],
        "offer_version": offer["profile_version"],
        "offer_status": offer.get("status", "unknown"),
        "product_hash": product_hash,
        "basis_hash": compute_content_hash({"policy": POLICY_ID, "facts": facts, "product": product_hash}),
        "evidence_coverage": coverage.coverage_ratio,
        "unknowns": list(coverage.gaps),
        "claim_refs": {k: v["claim_id"] for k, v in facts.items()},
        "status": "clarify",
        "variants": {},
        "review_candidate": None,
        "orientation_only": {},
        "opportunity_authorized": False,
    }
    response = facts.get("response", {}).get("value")
    if response in architecture.get("non_training_referrals", []):
        result.update(status="non_training_referral", referral=response,
                      referral_path="offer_architecture.non_training_referrals")
        return result
    missing = [key for key in _REQUIRED if key not in facts]
    if missing:
        result["unresolved"] = missing
        return result
    problem = facts["problem"]["value"]
    if response != "learning" or problem not in _OBJECTIVE or facts["population"]["value"] not in _AUDIENCE:
        result["unresolved"] = ["unsupported_vocabulary"]
        return result
    for code, course in sorted(catalog["courses"].items()):
        result["variants"][code] = _check_course(code, course, facts)
    candidates = [k for k, v in result["variants"].items() if not v["failed"]]
    if len(candidates) == 1:
        result.update(status="review_only", review_candidate=candidates[0])
    else:
        result["status"] = "review_tie" if candidates else "no_compatible_course"
    # The orientation format in this policy is a free 40 + 20 minute session.
    # A different duration or a change to pricing requires explicit review.
    format_text = catalog.get("masterclass_format", "")
    if (facts["max_hours"]["value"] < 1 or not isinstance(format_text, str)
            or not format_text.startswith("Gratuit · 40 min de pratique et 20 min de questions.")):
        return result
    for code, resource in sorted(catalog.get("masterclasses", {}).items()):
        if resource.get("outcome") == _ORIENTATION:
            result["orientation_only"][code] = {
                "claim_id": facts["problem"]["claim_id"],
                "path": f"offer_architecture.catalog.masterclasses.{code}.outcome",
                "format_path": "offer_architecture.catalog.masterclass_format",
                "scope": "document checks only, no signature authority or paid service",
            }
    return result
