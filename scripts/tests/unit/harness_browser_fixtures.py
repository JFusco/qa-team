"""Shared exact browser-bootstrap observations for v10 CLI tests."""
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
                "name": item["name"],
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
                    "name": assignment["name"],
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
            "name": assignment["name"],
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
