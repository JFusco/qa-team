"""Aggregate validation boundary for one orchestration-state artifact."""
from __future__ import annotations

from typing import Any, Mapping

from ..core import (
    build_agent_identity,
    canonical_json,
    expect_digest,
    fail,
    validate_agent_identity,
    validate_top,
    verify_artifact_seal,
)
from ..planning.execution import build_assignment_execution_queue
from .blockers import validate_blockers
from .attachment_lease import (
    validate_attachment_leases,
    validate_call_attachment_leases,
)
from .browser import validate_authorizations, validate_browser_call_sidecars
from .bootstrap import (
    validate_browser_bootstrap_bindings,
    validate_browser_bootstrap_decision,
)
from .claims import validate_claim_history
from .lineage import validate_attempt_lineages, validate_recovery_policy
from .knowledge import (
    validate_plan_knowledge_bindings,
    validate_state_knowledge_bindings,
)
from .resources import validate_browser_resources, validate_serialization_locks

__all__ = ["validate_orchestration_state"]


def _validate_call_executor_bindings(
    calls: list[dict[str, Any]],
    lineages: Mapping[str, dict[str, Any]],
    assignments: list[dict[str, Any]],
    lead: dict[str, Any],
    path: str,
) -> None:
    assignments_by_id = {item["assignment_id"]: item for item in assignments}
    for pair in calls:
        before = pair["before"]
        lineage = lineages.get(before["attempt_lineage_id"])
        matching_segments = [] if lineage is None else [
            segment
            for segment in lineage["segments"]
            if segment["executor_agent_id"] == before["executor_agent_id"]
            and segment["role"] == before["executor_role"]
            and segment["claim_id"] == before["claim_id"]
            and segment["lease_generation"] == before["lease_generation"]
        ]
        if len(matching_segments) != 1:
            fail(
                "browser call executor identity does not match one fenced lineage segment",
                f"{path}.browser_calls",
                details={"call_id": before["call_id"]},
            )
        assignment = assignments_by_id.get(before["assignment_id"])
        if assignment is None:
            fail(
                "browser call executor references an unknown assignment",
                f"{path}.browser_calls",
            )
        expected_executor = (
            lead
            if before["executor_role"] == "lead"
            else build_agent_identity(before["executor_agent_id"], assignment["role"])
        )
        if before["executor"] != expected_executor:
            fail(
                "browser call executor identity differs from its assignment authority",
                f"{path}.browser_calls",
                details={"call_id": before["call_id"]},
            )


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
            "plan_digest",
            "browser_resources",
            "browser_bootstrap",
            "attachment_leases",
            "assignment_locks",
            "authorizations",
            "claim_history",
            "attempt_lineages",
            "browser_calls",
            "blockers",
            "content_digest",
        },
    )
    plan_digest = expect_digest(document["plan_digest"], f"{path}.plan_digest")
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
    bootstrap = validate_browser_bootstrap_decision(
        document["browser_bootstrap"],
        f"{path}.browser_bootstrap",
        expected_run_id=document["run_id"],
        expected_plan_digest=plan_digest,
    )
    validate_browser_bootstrap_bindings(
        bootstrap,
        resources,
        assignments,
        f"{path}.browser_bootstrap",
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
    for lineage in lineages.values():
        if len(lineage["segments"]) == 2:
            specialist_claim = claims["claims"].get(
                lineage["segments"][0]["claim_id"]
            )
            if specialist_claim is None or specialist_claim["state"] != "revoked":
                fail(
                    "Lead takeover requires an explicitly revoked specialist claim",
                    f"{path}.claim_history",
                )
    calls = validate_browser_call_sidecars(
        document["browser_calls"],
        claims,
        resources,
        f"{path}.browser_calls",
        authorizations=authorizations,
        allow_open_final=allow_open_final,
    )
    validate_call_attachment_leases(calls, leases, path)
    _validate_call_executor_bindings(
        calls, lineages, assignments, document["lead"], path
    )
    if expected_plan is not None:
        queues = {
            assignment["agent_id"]: build_assignment_execution_queue(
                expected_plan,
                assignment["agent_id"],
                next(
                    item["case_ids"]
                    for item in assignments
                    if item["assignment_id"] == assignment["agent_id"]
                ),
            )
            for assignment in expected_plan["agent_assignments"]
        }
        for assignment_id, queue in queues.items():
            compiled_pairs = [
                pair
                for pair in calls
                if pair["before"]["assignment_id"] == assignment_id
                and "execution_action" in pair["before"]
                and "lead_fallback_of_call_id" not in pair["before"]
            ]
            compiled_calls = [pair["before"] for pair in compiled_pairs]
            if [item["execution_action"] for item in compiled_calls] != queue["actions"][:len(compiled_calls)]:
                fail(
                    "browser calls do not match the canonical execution queue prefix",
                    f"{path}.browser_calls",
                )
            if any(
                item["execution_queue_digest"] != queue["content_digest"]
                for item in compiled_calls
            ):
                fail(
                    "browser call execution queue digest is stale",
                    f"{path}.browser_calls",
                )
            lock = next(
                item for item in assignments if item["assignment_id"] == assignment_id
            )
            if (
                lock["execution_queue_digest"] != queue["content_digest"]
                or lock["packet_digest"] == queue["content_digest"]
            ):
                fail(
                    "assignment lock is not bound to its packet execution queue",
                    f"{path}.assignment_locks",
                )
            released = any(
                claim["assignment_id"] == assignment_id
                and claim["state"] in {"release-requested", "release-confirmed"}
                for claim in claims["claims"].values()
            ) or any(
                lineage["assignment_id"] == assignment_id
                and (
                    lineage["segments"][-1]["status"] == "completed"
                    or "handoff_tip_id" in lineage
                    or "cleanup_artifact_id" in lineage
                )
                for lineage in lineages.values()
            )
            if released and (
                len(compiled_pairs) != len(queue["actions"])
                or any(pair.get("after") is None for pair in compiled_pairs)
                or not compiled_pairs[-1]["before"]["execution_action"]["terminal"]
            ):
                fail(
                    "browser release requires a closed, exhausted canonical execution queue",
                    f"{path}.claim_history",
                    details={
                        "assignment_id": assignment_id,
                        "expected_action_count": len(queue["actions"]),
                        "completed_action_count": sum(
                            pair.get("after") is not None for pair in compiled_pairs
                        ),
                    },
                )
    validate_recovery_policy(calls, lineages, f"{path}.browser_calls")
    validate_blockers(document["blockers"], f"{path}.blockers")
    assignment_by_id = {item["assignment_id"]: item for item in assignments}
    for lineage_id, lineage in lineages.items():
        assignment = assignment_by_id.get(lineage["assignment_id"])
        if assignment is None:
            fail("attempt lineage references an unknown assignment", f"{path}.attempt_lineages")
        if assignment["attempt_lineage_id"] != lineage_id:
            fail("assignment and attempt-lineage IDs do not match", f"{path}.attempt_lineages")
        if assignment["browser_resource_id"] != lineage["browser_resource_id"]:
            fail("assignment and attempt lineage must retain one browser resource", f"{path}.attempt_lineages")
    validate_state_knowledge_bindings(document, assignments, lineages, path)
    for claim in claims["claims"].values():
        assignment = assignment_by_id.get(claim["assignment_id"])
        if assignment is None:
            fail("browser claim references an unknown assignment", f"{path}.claim_history")
        if (
            assignment["attempt_lineage_id"] != claim["attempt_lineage_id"]
            or assignment["browser_resource_id"] != claim["resource_id"]
        ):
            fail("browser claim escaped its assignment lineage or resource", f"{path}.claim_history")
        lineage = lineages.get(claim["attempt_lineage_id"])
        matching_segments = [] if lineage is None else [
            segment
            for segment in lineage["segments"]
            if segment["executor_agent_id"] == claim["owner_agent_id"]
            and segment["claim_id"] == claim["claim_id"]
            and segment["lease_generation"] == claim["lease_generation"]
            and segment["browser_resource_id"] == claim["resource_id"]
        ]
        if len(matching_segments) != 1:
            fail("browser claim does not resolve to one fenced lineage segment", f"{path}.claim_history")
    for event in claims["events"]:
        if event["run_id"] != document["run_id"]:
            fail("claim event run_id does not match orchestration state", f"{path}.claim_history")
        if event["event_type"] == "accessibility-verified":
            matching_readiness = [
                pair
                for pair in calls
                if pair["before"]["call_id"] == event["readiness_call_id"]
                and pair["before"]["operation_kind"] == "accessibility-readiness"
                and pair["before"]["claim_id"] == event["claim_id"]
                and pair["before"]["lease_generation"] == event["lease_generation"]
                and pair["before"]["resource_id"] == event["resource_id"]
                and pair["before"]["browser_id"] == event["browser_id"]
                and pair["before"]["tab_id"] == event["tab_id"]
                and pair["after"] is not None
                and pair["after"]["content_digest"] == event["readiness_after_digest"]
                and pair["after"]["status"] == "completed"
                and canonical_json(pair["after"].get("accessibility"))
                == canonical_json(event["accessibility"])
            ]
            if len(matching_readiness) != 1:
                fail(
                    "accessibility-verified must bind one exact completed readiness call",
                    f"{path}.claim_history",
                    details={"event_id": event["event_id"]},
                )
    for pair in calls:
        if pair["before"]["run_id"] != document["run_id"]:
            fail("browser call run_id does not match orchestration state", f"{path}.browser_calls")
    verify_artifact_seal(document, path)
    return document
