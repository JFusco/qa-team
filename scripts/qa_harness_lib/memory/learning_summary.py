"""Deterministic cross-role projections for the final learning summary."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ..core import (
    HarnessError,
    build_agent_identity,
    expect_enum,
    expect_keys,
    expect_object,
    fail,
)
from .constants import (
    MEMORY_IMPACT_OUTCOMES,
    MEMORY_USE_OUTCOMES,
    MEMORY_VALIDATION_OUTCOMES,
)
from .candidates import has_browser_observed_workflow_candidate
from .delivery import (
    memory_delivery_bindings,
    memory_delivery_receipts_digest,
    packet_rows,
)
from .learning_identity import project_target_agents
from .records import memory_record_source_run_ids
from .promotion_policy import (
    promotion_basis_requires_review,
    workflow_promotion_basis,
)

__all__ = [
    "blocked_memory_learning_summary",
    "disabled_memory_learning_summary",
    "finalize_memory_learning_summary",
    "summarize_memory_learning",
    "validate_mapper_learning_authority",
]


def _mapper_required(plan: Mapping[str, Any]) -> bool:
    assessments = (
        plan.get("contract", {}).get("intake", {}).get("role_assessments", [])
    )
    return any(
        row.get("role") == "mapper" and row.get("status") == "required"
        for row in assessments
    )


def validate_mapper_learning_authority(
    value: Mapping[str, Any] | None,
    *,
    plan: Mapping[str, Any],
) -> dict[str, Any] | None:
    """Revalidate the complete persisted Mapper chain before projecting it."""

    required = _mapper_required(plan)
    if value is None:
        if required:
            fail(
                "memory-enabled finalization requires persisted Mapper delivery authority",
                "learning.mapper",
            )
        return None
    if not required:
        fail(
            "Mapper learning authority is invalid when the Mapper was not assigned",
            "learning.mapper",
        )
    authority = expect_object(value, "learning.mapper")
    expect_keys(
        authority,
        "learning.mapper",
        required={"run_dir", "packet", "source_intake", "result", "receipt"},
    )
    # Lazy loading avoids pulling orchestration startup into memory imports.
    from ..orchestration.mapper_execution import (
        validate_mapper_plan_result,
        validate_mapper_validation_receipt,
    )

    receipt = validate_mapper_validation_receipt(
        authority["receipt"],
        authority["result"],
        authority["packet"],
        authority["source_intake"],
        run_dir=authority["run_dir"],
    )
    validate_mapper_plan_result(plan, authority["result"])
    if receipt["memory"]["status"] == "disabled":
        fail(
            "memory-enabled finalization cannot use a disabled Mapper packet",
            "learning.mapper.receipt.memory.status",
        )
    return receipt


def _fixed_target(agent_id: str, role: str) -> dict[str, str]:
    return {"assignment_id": agent_id, **build_agent_identity(agent_id, role)}


def _counts(values: frozenset[str] | set[str]) -> dict[str, int]:
    return {value: 0 for value in sorted(values)}


def _specialist_source_runs(
    rows: list[dict[str, Any]], delivered_ids: set[str]
) -> set[str]:
    return {
        source_run_id
        for packet in rows
        for record_row in packet.get("memory", {}).get("records", [])
        if record_row["memory_id"] in delivered_ids
        for source_run_id in memory_record_source_run_ids(record_row["record"])
    }


def summarize_memory_learning(
    *,
    memory_selection: dict[str, Any],
    packet_index: dict[str, Any],
    packets: Any,
    validation_receipts: Mapping[str, dict[str, Any]],
    feedback: dict[str, Any],
    mapper_validation: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Reduce exact specialist, Mapper, and Lead delivery authority."""

    specialist_packets = packet_rows(packets)
    specialist_bindings = memory_delivery_bindings(
        packet_index, specialist_packets
    )
    specialist_delivered_ids = {
        row["memory_id"] for row in specialist_bindings
    }
    specialist_selected_ids = {
        match["record"]["memory_id"]
        for row in memory_selection["selections"]
        for match in row["memories"]
    }
    lead_matches = memory_selection.get("lead_only_matches", [])
    lead_ids = {match["record"]["memory_id"] for match in lead_matches}
    mapper_memory = None if mapper_validation is None else mapper_validation["memory"]
    mapper_records = [] if mapper_memory is None else mapper_memory["records"]
    mapper_ids = {row["memory_id"] for row in mapper_records}

    source_run_ids = _specialist_source_runs(
        specialist_packets, specialist_delivered_ids
    )
    source_run_ids.update(
        source_run_id
        for row in mapper_records
        for source_run_id in row["source_run_ids"]
    )
    source_run_ids.update(
        source_run_id
        for match in lead_matches
        for source_run_id in memory_record_source_run_ids(match["record"])
    )
    target_case_ids = sorted(
        {row["case_id"] for row in specialist_bindings}
    )
    target_agents = project_target_agents(
        packet_index,
        (row["assignment_id"] for row in specialist_bindings),
    )
    if mapper_records:
        target_agents.append(_fixed_target("workflow-mapper", "mapper"))
    if lead_matches:
        target_agents.append(_fixed_target("qa-lead", "lead"))
    target_agents.sort(key=lambda row: row["assignment_id"])

    use_counts = _counts(MEMORY_USE_OUTCOMES)
    validation_counts = _counts(MEMORY_VALIDATION_OUTCOMES)
    impact_counts = _counts(MEMORY_IMPACT_OUTCOMES)
    product_counts = _counts({"pass", "fail", "not-evaluated"})
    outcomes = [
        *feedback["entries"],
        *mapper_records,
        *(
            {
                "memory_id": match["record"]["memory_id"],
                "use": "not-exercised",
                "validation": "not-evaluated",
                "impact": "none",
            }
            for match in lead_matches
        ),
    ]
    for row in outcomes:
        use_counts[row["use"]] += 1
        validation_counts[row["validation"]] += 1
        impact_counts[row["impact"]] += 1
        product_counts[row.get("product_conformance", row.get("comparison", {}).get(
            "product_conformance", "not-evaluated"
        ))] += 1
    contradicted_ids = sorted(
        {
            row["memory_id"]
            for row in outcomes
            if row["validation"] == "contradicted"
        }
    )

    specialist_delivery = {
        "packet_count": len(specialist_packets),
        "unique_record_count": len(specialist_delivered_ids),
        "physical_record_count": sum(
            len(packet.get("memory", {}).get("records", []))
            for packet in specialist_packets
        ),
        "binding_count": len(specialist_bindings),
        "omitted_record_count": sum(
            packet.get("memory", {}).get("omissions", {}).get(
                "record_count", 0
            )
            for packet in specialist_packets
        ),
        "omitted_binding_count": sum(
            packet.get("memory", {}).get("omissions", {}).get(
                "binding_count", 0
            )
            for packet in specialist_packets
        ),
        "validation_receipt_count": len(validation_receipts),
    }
    mapper_delivery = {
        "packet_count": 0 if mapper_validation is None else 1,
        "unique_record_count": len(mapper_ids),
        "physical_record_count": len(mapper_records),
        "binding_count": len(mapper_records),
        "omitted_record_count": (
            0 if mapper_memory is None else mapper_memory["omissions"]["record_count"]
        ),
        "validation_receipt_count": 0 if mapper_validation is None else 1,
    }
    lead_delivery = {
        "unique_record_count": len(lead_ids),
        "binding_count": len(lead_matches),
        "validation_receipt_count": 0,
    }
    delivered_ids = specialist_delivered_ids | mapper_ids | lead_ids
    selected_ids = specialist_selected_ids | mapper_ids | lead_ids
    return {
        "status": "complete",
        "reason_code": "delivery-feedback-validated",
        "next_action": "memory-review" if contradicted_ids else "none",
        "selection_status": memory_selection["status"],
        "selection_digest": memory_selection["content_digest"],
        "packet_index_digest": packet_index["content_digest"],
        "validation_receipts_digest": memory_delivery_receipts_digest(
            validation_receipts
        ),
        "feedback_digest": feedback["content_digest"],
        "mapper_validation_digest": (
            None if mapper_validation is None else mapper_validation["content_digest"]
        ),
        "namespace": memory_selection["namespace"],
        "authority": "advisory-only",
        "satisfies_current_run_evidence": False,
        "source_run_ids": sorted(source_run_ids),
        "target_case_ids": target_case_ids,
        "target_agent_ids": sorted(
            {row["agent_id"] for row in target_agents}
        ),
        "target_agents": target_agents,
        "contradiction_count": len(contradicted_ids),
        "contradicted_memory_ids": contradicted_ids,
        "selection": {
            "unique_record_count": len(selected_ids),
            "specialist_record_count": len(specialist_selected_ids),
            "mapper_record_count": len(mapper_ids),
            "lead_only_record_count": len(lead_ids),
            "binding_count": (
                sum(len(row["memories"]) for row in memory_selection["selections"])
                + len(mapper_records)
                + len(lead_matches)
            ),
        },
        "delivery": {
            "packet_count": (
                specialist_delivery["packet_count"]
                + mapper_delivery["packet_count"]
            ),
            "unique_record_count": len(delivered_ids),
            "physical_record_count": (
                specialist_delivery["physical_record_count"]
                + mapper_delivery["physical_record_count"]
            ),
            "binding_count": (
                specialist_delivery["binding_count"]
                + mapper_delivery["binding_count"]
                + lead_delivery["binding_count"]
            ),
            "omitted_record_count": (
                specialist_delivery["omitted_record_count"]
                + mapper_delivery["omitted_record_count"]
            ),
            "omitted_binding_count": specialist_delivery[
                "omitted_binding_count"
            ],
            "validation_receipt_count": (
                specialist_delivery["validation_receipt_count"]
                + mapper_delivery["validation_receipt_count"]
            ),
            "specialist": specialist_delivery,
            "mapper": mapper_delivery,
            "lead": lead_delivery,
        },
        "feedback": {
            "entry_count": len(outcomes),
            "specialist_entry_count": len(feedback["entries"]),
            "mapper_entry_count": len(mapper_records),
            "lead_entry_count": len(lead_matches),
            "use": use_counts,
            "validation": validation_counts,
            "impact": impact_counts,
            "product_conformance": product_counts,
        },
        "lead_only_record_count": len(lead_matches),
    }


def _guarded_review_reason_codes(
    plan: Mapping[str, Any],
    ledger: Mapping[str, Any],
    console_observations: list[Mapping[str, Any]],
) -> list[str]:
    """Project review gates from typed provenance, never execution volume."""

    reasons: set[str] = set()
    for workflow in plan.get("workflows", []):
        basis = workflow_promotion_basis(
            plan, workflow, browser_observed=False
        )
        if promotion_basis_requires_review(basis):
            reasons.add("observational-workflow")
    if has_browser_observed_workflow_candidate(plan, ledger):
        reasons.add("observational-workflow")
    if any(
        item["classification"] == "expected-noise"
        and item["correlation"] == "none"
        for artifact in console_observations
        for item in artifact.get("observations", [])
    ):
        reasons.add("known-console-rule")
    return sorted(reasons)


def finalize_memory_learning_summary(
    summary: Mapping[str, Any],
    *,
    plan: Mapping[str, Any],
    ledger: Mapping[str, Any],
    completion_status: str,
    effective_mode: str = "read-write",
    console_observations: list[Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """Close learning from executable run state, never narrative claims."""

    value = dict(summary)
    status = expect_enum(
        value.get("status"),
        "learning.status",
        {"disabled", "complete", "partial", "blocked"},
    )
    mode = expect_enum(
        effective_mode,
        "learning.effective_mode",
        {"off", "read-only", "read-write"},
    )
    expect_enum(completion_status, "completion_status", {"complete", "incomplete"})
    if status in {"disabled", "blocked"}:
        value.setdefault("review_reason_codes", [])
        return value
    if mode == "off":
        fail("enabled learning summary cannot use off authority", "learning.status")
    reasons = _guarded_review_reason_codes(
        plan, ledger, console_observations or []
    )
    if value["contradiction_count"]:
        reasons = sorted({*reasons, "contradicted-delivery"})
    value["review_reason_codes"] = reasons
    if mode == "read-only":
        value.update(
            {
                "status": "partial" if value["contradiction_count"] else "complete",
                "reason_code": (
                    "read-only-contradiction"
                    if value["contradiction_count"]
                    else "delivery-feedback-validated"
                ),
                "next_action": (
                    "memory-doctor" if value["contradiction_count"] else "none"
                ),
            }
        )
    elif completion_status != "complete":
        value.update(
            {
                "status": "partial",
                "reason_code": "retention-awaits-complete-run",
                "next_action": "complete-run",
            }
        )
    elif reasons:
        value.update(
            {
                "status": "partial",
                "reason_code": "guarded-review-pending",
                "next_action": "memory-review",
            }
        )
    else:
        value.update(
            {
                "status": "complete",
                "reason_code": "delivery-feedback-validated",
                "next_action": "none",
            }
        )
    return value


def disabled_memory_learning_summary() -> dict[str, Any]:
    specialist = {
        "packet_count": 0,
        "unique_record_count": 0,
        "physical_record_count": 0,
        "binding_count": 0,
        "omitted_record_count": 0,
        "omitted_binding_count": 0,
        "validation_receipt_count": 0,
    }
    mapper = {
        "packet_count": 0,
        "unique_record_count": 0,
        "physical_record_count": 0,
        "binding_count": 0,
        "omitted_record_count": 0,
        "validation_receipt_count": 0,
    }
    lead = {
        "unique_record_count": 0,
        "binding_count": 0,
        "validation_receipt_count": 0,
    }
    return {
        "status": "disabled",
        "reason_code": "memory-selection-not-bound",
        "next_action": "memory-enable",
        "authority": "advisory-only",
        "satisfies_current_run_evidence": False,
        "source_run_ids": [],
        "target_case_ids": [],
        "target_agent_ids": [],
        "target_agents": [],
        "contradiction_count": 0,
        "contradicted_memory_ids": [],
        "review_reason_codes": [],
        "mapper_validation_digest": None,
        "selection": {
            "unique_record_count": 0,
            "specialist_record_count": 0,
            "mapper_record_count": 0,
            "lead_only_record_count": 0,
            "binding_count": 0,
        },
        "delivery": {
            **specialist,
            "specialist": specialist,
            "mapper": mapper,
            "lead": lead,
        },
        "feedback": {
            "entry_count": 0,
            "specialist_entry_count": 0,
            "mapper_entry_count": 0,
            "lead_entry_count": 0,
            "use": _counts(MEMORY_USE_OUTCOMES),
            "validation": _counts(MEMORY_VALIDATION_OUTCOMES),
            "impact": _counts(MEMORY_IMPACT_OUTCOMES),
            "product_conformance": _counts({"pass", "fail", "not-evaluated"}),
        },
        "lead_only_record_count": 0,
    }


def blocked_memory_learning_summary(error: HarnessError) -> dict[str, Any]:
    value = disabled_memory_learning_summary()
    value.update(
        {
            "status": "blocked",
            "reason_code": error.error_code,
            "next_action": "memory-doctor",
            "failure": {"code": error.error_code, "path": error.path},
        }
    )
    return value
