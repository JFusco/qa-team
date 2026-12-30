"""Typed, source-execution-bound specialist requests."""
from __future__ import annotations
from typing import Any
from ..archive import HISTORICAL_SCHEMA_VERSION
from ..core import expect_digest, expect_enum, expect_id_list, expect_keys, expect_list, expect_object, expect_stable_id, expect_string, fail

REASON_ROLES = {
    "functional-review": "functional", "regression-review": "regression",
    "accessibility-review": "ux-accessibility", "cms-review": "cms-authoring",
}


def validate_referrals(handoff: dict[str, Any], plan: dict[str, Any], evidence_by_case: dict[str, set[str]]) -> list[dict[str, Any]]:
    """A referral can request a new expert, but cannot add operations or authority."""
    rows = expect_list(handoff.get("referrals", []), "handoff.referrals")
    source_id = handoff.get("execution_authority", {}).get("assignment_id", handoff["source"]["agent_id"])
    source = next(row for row in plan["agent_assignments"] if row["agent_id"] == source_id)
    validated = []
    for row in rows:
        row = expect_object(row, "referral")
        expect_keys(row, "referral", required={"requested_role", "reason_code", "case_ids", "evidence_ids"})
        reason = expect_enum(row["reason_code"], "referral.reason_code", set(REASON_ROLES))
        if row["requested_role"] != REASON_ROLES[reason]:
            fail("referral role must match its reason", "referral.requested_role")
        if row["requested_role"] in source["roles"]:
            fail("a referral must request another specialist role", "referral.requested_role")
        case_ids = expect_id_list(row["case_ids"], "referral.case_ids", nonempty=True)
        if not set(case_ids).issubset(source["case_ids"]):
            fail("referral cases must belong to its source assignment", "referral.case_ids")
        cited = expect_id_list(row["evidence_ids"], "referral.evidence_ids", nonempty=True)
        groups = [evidence_by_case.get(case, set()) for case in case_ids]
        if HISTORICAL_SCHEMA_VERSION is not None:
            groups = list(evidence_by_case.values())
        elif any(group.isdisjoint(cited) for group in groups):
            fail("referral evidence must support every requested case", "referral.evidence_ids")
        if not set(cited).issubset(set().union(*groups)):
            fail("referral evidence must belong to its validated source execution", "referral.evidence_ids")
        validated.append(row)
    return validated




def validate_referral_context(value: Any, path: str = "referral_context") -> dict[str, Any]:
    context = expect_object(value, path)
    expect_keys(context, path, required={
        "source_run_id", "source_assignment_id", "source_attempt_lineage_id", "source_handoff",
        "source_handoff_digest", "source_receipt_digest", "requested_role", "reason_code", "case_ids", "evidence_ids",
    })
    for field in ("source_run_id", "source_assignment_id", "source_attempt_lineage_id"):
        expect_stable_id(context[field], f"{path}.{field}")
    filename = expect_string(context["source_handoff"], f"{path}.source_handoff")
    if "/" in filename or "\\" in filename or filename in {".", ".."}:
        fail("referral source handoff must be a basename", path)
    for field in ("source_handoff_digest", "source_receipt_digest"):
        expect_digest(context[field], f"{path}.{field}")
    for field in ("case_ids", "evidence_ids"):
        expect_id_list(context[field], f"{path}.{field}", nonempty=True)
    reason = expect_enum(context["reason_code"], f"{path}.reason_code", set(REASON_ROLES))
    if context["requested_role"] != REASON_ROLES[reason]:
        fail("referral context role must match reason", path)
    return context
