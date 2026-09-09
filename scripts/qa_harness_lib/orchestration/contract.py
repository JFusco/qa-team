"""Aggregate validation boundary for one orchestration-state artifact."""
from __future__ import annotations

from typing import Any

from ..core import canonical_json, expect_digest, fail, validate_top, verify_artifact_seal
from .blockers import validate_blockers
from .browser import validate_authorizations, validate_browser_call_sidecars
from .bootstrap import validate_browser_bootstrap_decision
from .claims import validate_claim_history
from .lineage import validate_attempt_lineages, validate_recovery_policy
from .resources import validate_browser_resources, validate_serialization_locks

__all__ = ["validate_orchestration_state"]


def validate_orchestration_state(
    value: Any,
    path: str = "orchestration_state",
    *,
    allow_open_final: bool = False,
    expected_plan_digest: str | None = None,
) -> dict[str, Any]:
    """Validate the complete ownership/call/lineage state consumed by the reducer."""

    document = validate_top(
        value,
        "orchestration-state",
        path,
        required={
            "lead_agent_id",
            "plan_digest",
            "browser_resources",
            "assignment_locks",
            "authorizations",
            "claim_history",
            "attempt_lineages",
            "browser_calls",
            "blockers",
            "content_digest",
        },
        optional={"browser_bootstrap"},
    )
    plan_digest = expect_digest(document["plan_digest"], f"{path}.plan_digest")
    if expected_plan_digest is not None and plan_digest != expected_plan_digest:
        fail("orchestration state is bound to a different plan", f"{path}.plan_digest")
    if "browser_bootstrap" in document:
        validate_browser_bootstrap_decision(
            document["browser_bootstrap"],
            f"{path}.browser_bootstrap",
            expected_run_id=document["run_id"],
            expected_plan_digest=plan_digest,
        )
    resources = validate_browser_resources(
        document["browser_resources"], f"{path}.browser_resources"
    )
    assignments = validate_serialization_locks(
        document["assignment_locks"], resources, f"{path}.assignment_locks"
    )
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
