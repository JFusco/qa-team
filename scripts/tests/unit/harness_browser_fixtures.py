"""Shared exact browser-bootstrap observations for v11 CLI tests."""
from __future__ import annotations

import copy
from datetime import datetime, timedelta

import qa_harness as qh


LEASE_EVALUATED_AT = "2026-09-10T14:10:00Z"


def readable_probe() -> dict:
    return {
        "method": "accessibility-tree",
        "status": "readable",
        "mutation": "none",
    }


def browser_binding_attestation(
    state: dict,
    assignment_id: str,
    *,
    observed_at: str = LEASE_EVALUATED_AT,
) -> dict:
    """Build the exact sealed provider-open receipt for one reserved lane."""

    assignment = next(
        item
        for item in state["assignment_locks"]
        if item["assignment_id"] == assignment_id
    )
    lane = next(
        item
        for item in state["assignment_lanes"]
        if item["assignment_id"] == assignment_id
    )
    resource = next(
        item
        for item in state["browser_resources"]
        if item["resource_id"] == assignment["browser_resource_id"]
    )
    generations = [
        record["attestations"][0]["binding_generation"]
        for record in state["browser_bindings"]
        if record["attestations"][0]["assignment_id"] == assignment_id
    ]
    generation = max(generations, default=0) + 1
    executor_role = (
        "lead"
        if lane["execution_mode"] == "lead-owned-degraded"
        else "specialist"
    )
    expires_at = (
        datetime.fromisoformat(observed_at.replace("Z", "+00:00"))
        + timedelta(seconds=qh.BINDING_LEASE_SECONDS)
    ).isoformat().replace("+00:00", "Z")
    provider_observation = {
        "assignment_id": assignment_id,
        "browser_identity": resource["browser_identity"],
        "provider_tab_id": resource["tab_id"],
        "status": "attached",
    }
    return qh.seal_browser_binding_attestation(
        {
            "run_id": state["run_id"],
            "assignment_id": assignment_id,
            "assignment_role": assignment["role"],
            "assignment_title": assignment["title"],
            "roster_slot": assignment["roster_slot"],
            "executor_role": executor_role,
            "executor_title": (
                state["lead"]["title"]
                if executor_role == "lead"
                else assignment["title"]
            ),
            "worker_ref_digest": qh.document_digest(
                {"assignment_id": assignment_id, "worker": "test-fixture"}
            ),
            "binding_id": f"binding-{assignment_id}-{generation}",
            "binding_generation": generation,
            "attestation_sequence": 1,
            "attestation_method": "open",
            "status": "attached",
            "browser_resource_id": resource["resource_id"],
            "browser_identity": dict(resource["browser_identity"]),
            "provider_tab_id": resource["tab_id"],
            "tab_id_source": resource["tab_id_source"],
            "readable_probe": readable_probe(),
            "provider_attestation_digest": qh.document_digest(
                provider_observation
            ),
            "evidence_ids": [f"binding-open-{assignment_id}-{generation}"],
            "observed_at": observed_at,
            "lease_expires_at": expires_at,
        }
    )


def browser_binding_revocation(
    state: dict,
    assignment_id: str,
    *,
    observed_at: str = LEASE_EVALUATED_AT,
    reason: str = "assignment-complete",
) -> dict:
    """Build the exact sealed provider revocation for an active binding."""

    record = next(
        item
        for item in state["browser_bindings"]
        if "revocation" not in item
        and item["attestations"][0]["assignment_id"] == assignment_id
    )
    attestation = record["attestations"][-1]
    return qh.seal_browser_binding_revocation(
        {
            "run_id": state["run_id"],
            "assignment_id": assignment_id,
            "binding_id": attestation["binding_id"],
            "binding_generation": attestation["binding_generation"],
            "status": "revoked",
            "reason": reason,
            "provider_attestation_digest": qh.document_digest(
                {
                    "assignment_id": assignment_id,
                    "binding_id": attestation["binding_id"],
                    "status": "revoked",
                }
            ),
            "evidence_ids": [
                f"binding-revoked-{reason}-{assignment_id}-"
                f"{attestation['binding_generation']}"
            ],
            "observed_at": observed_at,
        }
    )


def attest_fixture_browser_binding(
    state: dict,
    assignment_id: str,
    *,
    observed_at: str = LEASE_EVALUATED_AT,
) -> dict:
    """Apply the canonical attestation state transition in direct fixtures."""

    attestation = browser_binding_attestation(
        state, assignment_id, observed_at=observed_at
    )
    lane = next(
        item
        for item in state["assignment_lanes"]
        if item["assignment_id"] == assignment_id
    )
    updated_lane = dict(lane)
    updated_lane.pop("content_digest", None)
    updated_lane.update(
        {
            "revision": lane["revision"] + 1,
            "status": "active",
            "worker_ref_digest": attestation["worker_ref_digest"],
            "binding_id": attestation["binding_id"],
            "binding_generation": attestation["binding_generation"],
            "last_transition_id": (
                f"binding-attest-{assignment_id}-"
                f"{attestation['binding_generation']}-1"
            ),
        }
    )
    updated = copy.deepcopy(state)
    updated["assignment_lanes"] = qh.replace_assignment_lane(
        updated["assignment_lanes"],
        qh.validate_assignment_lane(qh.seal_artifact(updated_lane)),
    )
    updated["browser_bindings"] = qh.append_browser_binding_attestation(
        updated["browser_bindings"], attestation
    )
    updated["generation"] += 1
    return qh.validate_orchestration_state(qh.seal_artifact(updated))


def revoke_fixture_browser_binding(
    state: dict,
    assignment_id: str,
    *,
    observed_at: str = LEASE_EVALUATED_AT,
    reason: str = "assignment-complete",
) -> dict:
    """Apply the canonical binding-revocation transition in direct fixtures."""

    revocation = browser_binding_revocation(
        state, assignment_id, observed_at=observed_at, reason=reason
    )
    lane = next(
        item
        for item in state["assignment_lanes"]
        if item["assignment_id"] == assignment_id
    )
    if reason == "fallback":
        updated_lane = qh.transition_assignment_to_lead_fallback(
            lane,
            revocation,
            transition_id=(
                f"binding-revoke-fallback-{assignment_id}-"
                f"{lane['revision'] + 1}"
            ),
        )
    else:
        updated_lane = dict(lane)
        updated_lane.pop("content_digest", None)
        updated_lane.update(
            {
                "revision": lane["revision"] + 1,
                "status": "reserved",
                "worker_ref_digest": None,
                "binding_id": None,
                "binding_generation": None,
                "recovery_attempts": 0,
                "last_transition_id": (
                    f"binding-revoke-complete-{assignment_id}-"
                    f"{lane['revision'] + 1}"
                ),
            }
        )
        updated_lane = qh.validate_assignment_lane(
            qh.seal_artifact(updated_lane)
        )
    updated = copy.deepcopy(state)
    updated["assignment_lanes"] = qh.replace_assignment_lane(
        updated["assignment_lanes"],
        updated_lane,
    )
    updated["browser_bindings"] = qh.append_browser_binding_revocation(
        updated["browser_bindings"], revocation
    )
    updated["generation"] += 1
    return qh.validate_orchestration_state(qh.seal_artifact(updated))


def bootstrap_observation(
    plan: dict,
    setup: dict | None = None,
    *,
    verification_method: str = "get-tab",
) -> dict:
    assignments = (
        setup["assignments"]
        if setup is not None
        else [
            {
                "assignment_id": item["agent_id"],
                "title": item["title"],
                "role": item["roles"][0],
                "browser_resource_id": f"browser-{item['agent_id']}",
            }
            for item in plan["agent_assignments"]
        ]
    )
    resources = (
        {item["resource_id"]: item for item in setup["browser_resources"]}
        if setup is not None
        else {}
    )

    def allocation(index: int, assignment: dict) -> dict:
        assignment_id = assignment["assignment_id"]
        resource_id = assignment["browser_resource_id"]
        resource = resources.get(resource_id)
        browser_id = (
            resource["browser_id"] if resource is not None else "chrome-qa-extension"
        )
        browser_identity = (
            resource["browser_identity"]
            if resource is not None
            else {
                "browser_family": "chrome",
                "profile_name": "QA",
                "extension_instance_id": f"extension-{assignment_id}",
            }
        )
        tab_id = (
            resource["tab_id"]
            if resource is not None
            else f"provider-tab-{assignment_id}"
        )
        tab_id_source = (
            resource["tab_id_source"]
            if resource is not None
            else "provider-tab-id"
        )
        session_browser_id = (
            next(
                item["session_browser_id"]
                for item in resource["session_aliases"]
                if item["agent_id"] == assignment_id
            )
            if resource is not None
            else str(index)
        )
        target_origin = (
            resource["allowed_origins"][0]
            if resource is not None
            else "https://staging.example.test"
        )
        evidence_id = f"allocation-{assignment_id}"
        return {
            "specialist_agent_id": assignment_id,
            "browser_resource_id": resource_id,
            "attempt_count": 1,
            "target_url": f"{target_origin}/checkout",
            "outcome": "ready",
            "binding_status": "live",
            "cleanup_status": "not-required",
            "evidence_ids": [evidence_id],
            "attachment_verification": {
                "verification_method": verification_method,
                "status": "attached",
                "specialist": {
                    "agent_id": assignment_id,
                    "title": assignment["title"],
                    "role": assignment["role"],
                },
                "browser_resource_id": resource_id,
                "browser_id": browser_id,
                "browser_identity": dict(browser_identity),
                "session_browser_id": session_browser_id,
                "provider_tab_id": tab_id,
                "tab_id_source": tab_id_source,
                "observed_at": LEASE_EVALUATED_AT,
                "readable_probe": readable_probe(),
                "evidence": [
                    {
                        "evidence_id": evidence_id,
                        "kind": "ui",
                        "summary": (
                            "The specialist attached to the exact configured "
                            "browser tab with getTab."
                        ),
                        "redaction_status": "reviewed-safe",
                    }
                ],
            },
        }

    return {
        "coordination": {
            "checked_before_allocation": True,
            "mid_turn_coordinate_handoff": True,
            "same_turn_resume": True,
            "collaboration_channel": True,
            "max_concurrent_bindings": len(assignments),
            "evidence_ids": ["delegation-capability-probe"],
        },
        "allocations": [
            allocation(index, assignment)
            for index, assignment in enumerate(assignments, start=1)
        ],
    }


def bootstrap_decision(plan: dict, setup: dict) -> dict:
    """Build exact ready live-tab authority for a canonical test setup."""

    return bootstrap_decision_for_setup(
        plan["run_id"], qh.document_digest(plan), plan, setup
    )


def bootstrap_decision_for_setup(
    run_id: str, plan_digest: str, plan: dict, setup: dict
) -> dict:
    """Build exact ready authority when only run and plan digests are canonical."""

    return qh.build_browser_bootstrap_decision(
        run_id=run_id,
        plan_digest=plan_digest,
        observation=bootstrap_observation(plan, setup),
    )


def attachment_lease_observation(
    state: dict,
    assignment_id: str,
    *,
    issued_at: str = LEASE_EVALUATED_AT,
    verification_method: str = "existing-tab-handle",
) -> dict:
    """Build a fresh exact adapter live-handle observation for an active claim."""

    assignment = next(
        item
        for item in state["assignment_locks"]
        if item["assignment_id"] == assignment_id
    )
    lineage = next(
        item
        for item in state["attempt_lineages"]
        if item["assignment_id"] == assignment_id
    )
    segment = lineage["segments"][-1]
    resource = next(
        item
        for item in state["browser_resources"]
        if item["resource_id"] == assignment["browser_resource_id"]
    )
    executor = (
        state["lead"]
        if segment["role"] == "lead"
        else {
            "agent_id": assignment_id,
            "title": assignment["title"],
            "role": assignment["role"],
        }
    )
    session_browser_id = next(
        item["session_browser_id"]
        for item in resource["session_aliases"]
        if item["agent_id"] == segment["executor_agent_id"]
    )
    expires_at = (
        datetime.fromisoformat(issued_at.replace("Z", "+00:00"))
        + timedelta(seconds=qh.ATTACHMENT_LEASE_SECONDS)
    ).isoformat().replace("+00:00", "Z")
    _, lease_sequence = qh.next_attachment_lease_sequence(state, assignment_id)
    evidence_id = (
        f"lease-attachment-{assignment_id}-{segment['lease_generation']}-{lease_sequence}"
    )
    attachment = {
        "verification_method": verification_method,
        "status": "attached",
        "specialist": dict(executor),
        "browser_resource_id": resource["resource_id"],
        "browser_id": resource["browser_id"],
        "browser_identity": dict(resource["browser_identity"]),
        "session_browser_id": session_browser_id,
        "provider_tab_id": resource["tab_id"],
        "tab_id_source": resource["tab_id_source"],
        "observed_at": issued_at,
        "readable_probe": readable_probe(),
        "evidence": [{
            "evidence_id": evidence_id,
            "kind": "ui",
            "summary": "The executor freshly probed the exact bound readable tab handle.",
            "redaction_status": "reviewed-safe",
        }],
    }
    if verification_method == "create-browser-tab":
        allocation = next(
            item
            for item in state["browser_bootstrap"]["allocations"]
            if item["specialist_agent_id"] == segment["executor_agent_id"]
            and item["browser_resource_id"] == resource["resource_id"]
        )
        attachment = copy.deepcopy(allocation["attachment_verification"])
    return {
        "assignment_id": assignment_id,
        "task_label": assignment["task_label"],
        "packet_digest": assignment["packet_digest"],
        "attestation_scope": qh.ATTACHMENT_ATTESTATION_SCOPE,
        "issued_at": issued_at,
        "expires_at": expires_at,
        "lease_sequence": lease_sequence,
        "attachment_verification": attachment,
    }


def renew_attachment_lease(
    state: dict,
    assignment_id: str,
    *,
    evaluated_at: str = LEASE_EVALUATED_AT,
) -> dict:
    return qh.renew_browser_attachment_lease(
        state,
        attachment_lease_observation(
            state, assignment_id, issued_at=evaluated_at
        ),
        evaluated_at=evaluated_at,
    )


def lead_attachment_lease_observation(
    state: dict,
    assignment_id: str,
    *,
    issued_at: str = LEASE_EVALUATED_AT,
) -> dict:
    """Build the fresh Lead existing-handle probe required by a takeover."""

    assignment = next(
        item for item in state["assignment_locks"]
        if item["assignment_id"] == assignment_id
    )
    resource = next(
        item for item in state["browser_resources"]
        if item["resource_id"] == assignment["browser_resource_id"]
    )
    session_browser_id = next(
        item["session_browser_id"] for item in resource["session_aliases"]
        if item["agent_id"] == state["lead_agent_id"]
    )
    expires_at = (
        datetime.fromisoformat(issued_at.replace("Z", "+00:00"))
        + timedelta(seconds=qh.ATTACHMENT_LEASE_SECONDS)
    ).isoformat().replace("+00:00", "Z")
    return {
        "assignment_id": assignment_id,
        "task_label": assignment["task_label"],
        "packet_digest": assignment["packet_digest"],
        "attestation_scope": qh.ATTACHMENT_ATTESTATION_SCOPE,
        "issued_at": issued_at,
        "expires_at": expires_at,
        "lease_sequence": 1,
        "attachment_verification": {
            "verification_method": "existing-tab-handle",
            "status": "attached",
            "specialist": dict(state["lead"]),
            "browser_resource_id": resource["resource_id"],
            "browser_id": resource["browser_id"],
            "browser_identity": dict(resource["browser_identity"]),
            "session_browser_id": session_browser_id,
            "provider_tab_id": resource["tab_id"],
            "tab_id_source": resource["tab_id_source"],
            "observed_at": issued_at,
            "readable_probe": readable_probe(),
            "evidence": [{
                "evidence_id": f"lead-attachment-{assignment_id}",
                "kind": "ui",
                "summary": "The Lead freshly probed the exact bound readable tab handle.",
                "redaction_status": "reviewed-safe",
            }],
        },
    }
