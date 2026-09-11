"""Aggregate validation boundary for one orchestration-state artifact."""
from __future__ import annotations

from typing import Any, Mapping

from ..core import (
    expect_digest,
    expect_enum,
    expect_int,
    fail,
    validate_agent_identity,
    validate_top,
    verify_artifact_seal,
)
from .attachment_lease import (
    validate_attachment_leases,
    validate_call_attachment_leases,
)
from .blockers import validate_blockers
from .bootstrap import (
    validate_browser_bootstrap_bindings,
    validate_browser_bootstrap_decision,
)
from .browser import validate_authorizations, validate_browser_call_sidecars
from .claims import validate_claim_history
from .contract_cross_validation import (
    _deferred_recovery_assignment_ids,
    _validate_binding_lane_authority,
    _validate_call_executor_bindings,
    _validate_call_run_authority,
    _validate_claim_assignment_authority,
    _validate_claim_event_authority,
    _validate_execution_queue_authority,
    _validate_lane_lineage_authority,
    _validate_lineage_assignment_authority,
    _validate_open_call_lane_authority,
    _validate_takeover_revocation,
)
from .knowledge import (
    validate_plan_knowledge_bindings,
    validate_state_knowledge_bindings,
)
from .lanes import validate_assignment_lanes
from .lineage import validate_attempt_lineages, validate_recovery_policy
from .resources import validate_browser_resources, validate_serialization_locks

__all__ = ["validate_orchestration_state"]


def validate_orchestration_state(
    value: Any,
    path: str = "orchestration_state",
    *,
    allow_open_final: bool = False,
    expected_plan_digest: str | None = None,
    expected_plan: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Validate the complete ownership/call/lineage state consumed by the reducer."""

    document = validate_top(
        value,
        "orchestration-state",
        path,
        required={
            "lead_agent_id",
            "lead",
            "generation",
            "parallel_browser_execution",
            "plan_digest",
            "browser_resources",
            "browser_bootstrap",
            "attachment_leases",
            "assignment_locks",
            "assignment_lanes",
            "authorizations",
            "claim_history",
            "attempt_lineages",
            "browser_calls",
            "browser_bindings",
            "blockers",
            "content_digest",
        },
    )
    plan_digest = expect_digest(document["plan_digest"], f"{path}.plan_digest")
    expect_int(document["generation"], f"{path}.generation", minimum=0)
    expect_enum(
        document["parallel_browser_execution"],
        f"{path}.parallel_browser_execution",
        {"auto", "off"},
    )
    validate_agent_identity(
        document["lead"],
        f"{path}.lead",
        expected_agent_id=document["lead_agent_id"],
        expected_role="lead",
    )
    if expected_plan_digest is not None and plan_digest != expected_plan_digest:
        fail("orchestration state is bound to a different plan", f"{path}.plan_digest")

    resources = validate_browser_resources(
        document["browser_resources"], f"{path}.browser_resources"
    )
    assignments = validate_serialization_locks(
        document["assignment_locks"], resources, f"{path}.assignment_locks"
    )
    lanes = validate_assignment_lanes(
        document["assignment_lanes"], assignments, f"{path}.assignment_lanes"
    )
    _validate_binding_lane_authority(document, assignments, resources, lanes, path)

    bootstrap = validate_browser_bootstrap_decision(
        document["browser_bootstrap"],
        f"{path}.browser_bootstrap",
        expected_run_id=document["run_id"],
        expected_plan_digest=plan_digest,
    )
    validate_browser_bootstrap_bindings(
        bootstrap, resources, assignments, f"{path}.browser_bootstrap"
    )
    if expected_plan is not None:
        validate_plan_knowledge_bindings(document, assignments, expected_plan, path)

    authorizations = validate_authorizations(
        document["authorizations"],
        f"{path}.authorizations",
        expected_run_id=document["run_id"],
        expected_plan_digest=plan_digest,
    )
    claims = validate_claim_history(
        document["claim_history"],
        resources,
        document["lead_agent_id"],
        f"{path}.claim_history",
    )
    lineages = validate_attempt_lineages(
        document["attempt_lineages"], f"{path}.attempt_lineages"
    )
    _validate_lane_lineage_authority(lanes, lineages, path)
    leases = validate_attachment_leases(
        document["attachment_leases"],
        assignments,
        resources,
        claims,
        lineages,
        document["lead"],
        bootstrap,
        document["run_id"],
        f"{path}.attachment_leases",
    )
    _validate_takeover_revocation(lineages, claims, path)

    calls = validate_browser_call_sidecars(
        document["browser_calls"],
        claims,
        resources,
        f"{path}.browser_calls",
        authorizations=authorizations,
        allow_open_final=allow_open_final,
    )
    _validate_open_call_lane_authority(calls, lanes, path)
    validate_call_attachment_leases(calls, leases, path)
    _validate_call_executor_bindings(
        calls, lineages, assignments, document["lead"], path
    )
    if expected_plan is not None:
        _validate_execution_queue_authority(
            document,
            expected_plan,
            assignments,
            lineages,
            claims,
            calls,
            path,
        )
    validate_recovery_policy(
        calls,
        lineages,
        f"{path}.browser_calls",
        deferred_terminal_assignment_ids=_deferred_recovery_assignment_ids(lanes),
    )
    validate_blockers(document["blockers"], f"{path}.blockers")

    _validate_lineage_assignment_authority(assignments, lineages, path)
    validate_state_knowledge_bindings(document, assignments, lineages, path)
    _validate_claim_assignment_authority(assignments, lineages, claims, path)
    _validate_claim_event_authority(document, claims, calls, path)
    _validate_call_run_authority(document, calls, path)
    verify_artifact_seal(document, path)
    return document
