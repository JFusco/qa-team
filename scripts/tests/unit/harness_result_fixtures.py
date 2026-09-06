#!/usr/bin/env python3
"""Shared execution, evidence, and ticket fixtures for QA harness tests."""

from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

import qa_harness as qh

IDENTITY = {
    "scope_id": "checkout",
    "module_id": "payment",
    "workflow_id": "place-order",
    "route_pattern": "/checkout",
    "state_id": "submitting-payment",
    "action_id": "submit-order",
    "failure_code": "duplicate-order-created",
    "expected_invariant_id": "one-order-per-submit",
}


class AuthorityHandoffs(list[tuple[str, dict]]):
    def __init__(self, values: list[tuple[str, dict]], orchestration_state: dict):
        super().__init__(values); self.orchestration_state = orchestration_state


def _handoff_binding(agent_id: str, suffix: str) -> dict[str, str]:
    return {
        "packet_digest": qh.document_digest(
            {"fixture": "agent-packet", "agent_id": agent_id, "suffix": suffix}
        ),
        "attempt_lineage_id": f"{agent_id}-{suffix}-lineage",
    }

def capture_index_fixture(case_id: str, suffix: str, *, phase: str = "initial") -> dict:
    index = {
        "schema_version": qh.CAPTURE_SCHEMA_VERSION,
        "kind": "capture-index",
        "run_id": "checkout-run-001",
        "phase": phase,
        "case_id": case_id,
        "browser_profile_id": "chrome-desktop",
        "repro_spec_id": "checkout-repro",
        "status": "completed",
        "adapter": "playwright",
        "playwright_version": qh.PLAYWRIGHT_VERSION,
        "browser_engine": "chromium",
        "browser_version": qh.CHROMIUM_VERSION,
        "os": {"platform": "darwin", "arch": "arm64", "release": "test-release"},
        "viewport": {"width": 1440, "height": 900},
        "device_scale_factor": 2,
        "locale": "en-US",
        "timezone_id": "America/New_York",
        "color_scheme": "light",
        "persona_id": "buyer",
        "git_sha": "a" * 40,
        "captures": [
            {
                "checkpoint_id": "observed-bug",
                "status": "succeeded",
                "filename": "02-observed-bug.png",
                "image_path": "02-observed-bug.png",
                "sidecar_path": "02-observed-bug.png.json",
                "sha256": qh.document_digest({"image": suffix, "phase": phase}),
                "sidecar_digest": qh.document_digest({"sidecar": suffix, "phase": phase}),
                "url": "https://staging.example.test/checkout",
                "local_integrity_verified": True,
            }
        ],
        "failure": None,
    }
    index["content_digest"] = qh.document_digest(index)
    return index

def materialize_capture_index_files(
    capture_index: dict,
    plan: dict,
    artifacts_root: Path,
    output_directory: str,
) -> None:
    """Create the PNG/sidecar pair and reseal a synthetic capture index."""

    output_root = artifacts_root / output_directory
    output_root.mkdir(parents=True, exist_ok=True)
    capture = capture_index["captures"][0]
    image_bytes = b"\x89PNG\r\n\x1a\nqa-harness-retest-image"
    (output_root / capture["image_path"]).write_bytes(image_bytes)
    image_digest = f"sha256:{hashlib.sha256(image_bytes).hexdigest()}"
    capture["sha256"] = image_digest
    repro_spec = next(
        item
        for item in plan["contract"]["capture"]["repro_specs"]
        if item["spec_id"] == capture_index["repro_spec_id"]
    )
    checkpoint = next(
        item
        for item in repro_spec["steps"]
        if item["kind"] == "checkpoint"
        and item["checkpoint_id"] == capture["checkpoint_id"]
    )
    sidecar = {
        "schema_version": qh.CAPTURE_SCHEMA_VERSION,
        "kind": "capture-metadata",
        "run_id": capture_index["run_id"],
        "phase": capture_index["phase"],
        "case_id": capture_index["case_id"],
        "browser_profile_id": capture_index["browser_profile_id"],
        "repro_spec_id": capture_index["repro_spec_id"],
        "checkpoint_id": capture["checkpoint_id"],
        "filename": capture["filename"],
        "url": capture["url"],
        "adapter": capture_index["adapter"],
        "playwright_version": capture_index["playwright_version"],
        "browser_engine": capture_index["browser_engine"],
        "browser_version": capture_index["browser_version"],
        "os": capture_index["os"],
        "viewport": capture_index["viewport"],
        "device_scale_factor": capture_index["device_scale_factor"],
        "locale": capture_index["locale"],
        "timezone_id": capture_index["timezone_id"],
        "color_scheme": capture_index["color_scheme"],
        "persona_id": capture_index["persona_id"],
        "captured_at": "2026-09-04T16:00:00Z",
        "git_sha": capture_index["git_sha"],
        "assertion": checkpoint["assertion"],
        "animations_disabled": True,
        "mask_count": len(checkpoint["masks"]),
        "sha256": image_digest,
        "local_integrity_verified": True,
    }
    sidecar_bytes = (json.dumps(sidecar, sort_keys=True) + "\n").encode("utf-8")
    (output_root / capture["sidecar_path"]).write_bytes(sidecar_bytes)
    capture["sidecar_digest"] = f"sha256:{hashlib.sha256(sidecar_bytes).hexdigest()}"
    capture_index["content_digest"] = qh.document_digest(
        {key: value for key, value in capture_index.items() if key != "content_digest"}
    )

def handoff_fixture(agent: str = "functional-a", role: str = "functional", suffix: str = "a") -> dict:
    attempt_id = f"{agent}:rapid-submit:{suffix}"
    evidence_ids = [f"ev-{suffix}-ui", f"ev-{suffix}-console", f"ev-{suffix}-network"]
    capture_index = capture_index_fixture("checkout.rapid-submit.desktop", suffix)
    return {
        "schema_version": qh.SCHEMA_VERSION,
        "kind": "handoff",
        "run_id": "checkout-run-001",
        **_handoff_binding(agent, suffix),
        "capture_indexes": [capture_index],
        "source": {
            "agent_id": agent,
            "model": "gpt-5.4-mini",
            "reasoning_effort": "low",
            "roles": [role],
        },
        "executions": [
            {
                "attempt_id": attempt_id,
                "case_id": "checkout.rapid-submit.desktop",
                "status": "fail",
                "observed_at": "2026-09-02T15:10:00Z",
                "browser_profile": "chrome-desktop",
                "persona": "buyer",
                "capture_index_digests": [capture_index["content_digest"]],
                "evidence": [
                    {
                        "evidence_id": evidence_ids[0],
                        "kind": "screenshot",
                        "path": f"artifacts/{suffix}/02-observed-bug.png",
                        "redaction_status": "reviewed-safe",
                        "capture": {
                            "capture_index_digest": capture_index["content_digest"],
                            "checkpoint_id": "observed-bug",
                            "sha256": capture_index["captures"][0]["sha256"],
                            "sidecar_path": f"artifacts/{suffix}/02-observed-bug.png.json",
                        },
                    },
                    {
                        "evidence_id": evidence_ids[1],
                        "kind": "console",
                        "summary": "No correlated console exception.",
                        "redaction_status": "reviewed-safe",
                    },
                    {
                        "evidence_id": evidence_ids[2],
                        "kind": "network",
                        "summary": "POST /orders returned 201 twice.",
                        "redaction_status": "reviewed-safe",
                    },
                ],
                "checkpoint_results": [
                    {
                        "checkpoint_id": "open",
                        "status": "pass",
                        "observed": "Checkout displayed the synthetic cart.",
                        "evidence_ids": [evidence_ids[0]],
                    },
                    {
                        "checkpoint_id": "payment-ready",
                        "status": "pass",
                        "observed": "Synthetic payment details were accepted.",
                        "evidence_ids": [evidence_ids[0], evidence_ids[2]],
                    },
                    {
                        "checkpoint_id": "order-submitted",
                        "status": "fail",
                        "observed": "Two orders were created.",
                        "evidence_ids": evidence_ids,
                    },
                ],
            }
        ],
        "findings": [
            {
                "candidate_id": f"finding-{suffix}",
                "case_ids": ["checkout.rapid-submit.desktop"],
                "identity": copy.deepcopy(IDENTITY),
                "title": "Repeated submission creates duplicate orders",
                "description": (
                    "Rapidly activating Place order sends two successful order submissions and "
                    "creates two orders for one intended purchase."
                ),
                "preconditions": ["The buyer has one item in the cart."],
                "steps": [
                    {"step": 1, "action": "Open checkout."},
                    {"step": 2, "action": "Activate Place order twice rapidly."},
                ],
                "actual": "Two orders are created.",
                "expected": "At most one order is created.",
                "attempt_ids": [attempt_id],
                "observed_attempt_ids": [attempt_id],
                "reproduction_mode": "deterministic",
                "impact": "The buyer may be charged twice.",
                "severity_proposed": "critical",
                "confidence": "confirmed",
                "anchor": {"kind": "requirement", "reference": "one-order-per-submit"},
                "affected_variants": [{"browser_profile": "chrome-desktop", "persona": "buyer"}],
                "evidence_ids": evidence_ids,
                "sensitivity": {
                    "classification": "none",
                    "redaction_review": "passed",
                    "public_safe": True,
                },
                "acceptance_criteria": [
                    {"criterion_id": "one-order", "outcome": "Rapid activation creates at most one order."}
                ],
                "cleanup": "completed",
            }
        ],
                "cleanup": {
                    "status": "completed",
                    "evidence": [
                {
                    "evidence_id": f"ev-{suffix}-cleanup",
                    "kind": "ui",
                    "summary": "Synthetic checkout data was removed.",
                    "redaction_status": "reviewed-safe",
                }
            ],
            "artifacts": [
                {
                    "artifact_id": f"generated-order-draft-{suffix}",
                    "kind": "application-draft",
                    "ownership": "current-run",
                    "disposition": "discarded",
                    "evidence_ids": [f"ev-{suffix}-cleanup"],
                },
                {
                    "artifact_id": f"generated-criteria-draft-{suffix}",
                    "kind": "application-draft",
                    "ownership": "current-run",
                    "disposition": "discarded",
                    "evidence_ids": [f"ev-{suffix}-cleanup"],
                }
            ],
            "notes": "Synthetic checkout data removed.",
        },
    }

def passing_handoff(role: str, case_id: str, suffix: str) -> dict:
    capture_index = capture_index_fixture(case_id, suffix)
    evidence = [
        {
            "evidence_id": f"ev-{suffix}-ui",
            "kind": "screenshot",
            "path": f"artifacts/{suffix}/02-observed-bug.png",
            "redaction_status": "reviewed-safe",
            "capture": {
                "capture_index_digest": capture_index["content_digest"],
                "checkpoint_id": "observed-bug",
                "sha256": capture_index["captures"][0]["sha256"],
                "sidecar_path": f"artifacts/{suffix}/02-observed-bug.png.json",
            },
        }
    ]
    if role == "ux-accessibility":
        evidence.append(
            {
                "evidence_id": f"ev-{suffix}-a11y",
                "kind": "accessibility",
                "summary": "Keyboard and semantic checks passed.",
                "redaction_status": "reviewed-safe",
            }
        )
    return {
        "schema_version": qh.SCHEMA_VERSION,
        "kind": "handoff",
        "run_id": "checkout-run-001",
        **_handoff_binding(f"{role}-a", suffix),
        "capture_indexes": [capture_index],
        "source": {
            "agent_id": f"{role}-a",
            "model": "gpt-5.4-mini",
            "reasoning_effort": "low",
            "roles": [role],
        },
        "executions": [
            {
                "attempt_id": f"{role}-a:{suffix}:01",
                "case_id": case_id,
                "status": "pass",
                "observed_at": "2026-09-02T15:12:00Z",
                "browser_profile": "chrome-desktop",
                "persona": "buyer",
                "capture_index_digests": [capture_index["content_digest"]],
                "evidence": evidence,
                "checkpoint_results": [
                    {
                        "checkpoint_id": "open",
                        "status": "pass",
                        "observed": "Checkout displayed the synthetic cart.",
                        "evidence_ids": [f"ev-{suffix}-ui"],
                    },
                    {
                        "checkpoint_id": "payment-ready",
                        "status": "pass",
                        "observed": "Synthetic payment details were accepted.",
                        "evidence_ids": [f"ev-{suffix}-ui"],
                    },
                    {
                        "checkpoint_id": "order-submitted",
                        "status": "pass",
                        "observed": "Exactly one synthetic order was created.",
                        "evidence_ids": [f"ev-{suffix}-ui"],
                    },
                ],
            }
        ],
        "findings": [],
        "cleanup": {
            "status": "completed",
            "evidence": [
                {
                    "evidence_id": f"ev-{suffix}-cleanup",
                    "kind": "ui",
                    "summary": "No residual synthetic state remains.",
                    "redaction_status": "reviewed-safe",
                }
            ],
            "artifacts": [],
            "notes": "Synthetic state cleared.",
        },
    }

def supporting_handoffs() -> list[tuple[str, dict]]:
    return [
        ("regression.json", passing_handoff("regression", "checkout.regression.desktop", "regression")),
        ("ux-accessibility.json", passing_handoff("ux-accessibility", "checkout.ux.desktop", "ux")),
    ]


def validation_receipts_fixture(
    plan: dict, handoffs: list[tuple[str, dict]]
) -> dict[str, dict]:
    return {
        handoff["attempt_lineage_id"]: qh.build_handoff_validation_receipt(
            plan, handoff
        )
        for _, handoff in handoffs
    }


def bind_handoffs_to_packets_fixture(
    plan: dict, handoffs: list[tuple[str, dict]]
) -> tuple[dict, list[tuple[str, dict]]]:
    packet_set = qh.build_agent_packets(qh.validate_plan(plan))
    packets_by_assignment = {
        packet["assignment_id"]: packet for packet in packet_set["packets"]
    }
    bound: list[tuple[str, dict]] = []
    for filename, raw_handoff in handoffs:
        handoff = copy.deepcopy(raw_handoff)
        packet = packets_by_assignment[handoff["source"]["agent_id"]]
        handoff["packet_digest"] = packet["content_digest"]
        handoff["attempt_lineage_id"] = packet["attempt_lineage_id"]
        bound.append((filename, handoff))
    return packet_set, bound


def orchestration_state_fixture(plan: dict, handoffs: list[tuple[str, dict]]) -> dict:
    """Build canonical completed specialist authority for bound test handoffs."""

    resources: list[dict] = []
    locks: list[dict] = []
    claims: list[dict] = []
    lineages: list[dict] = []
    browser_calls: list[dict] = []
    predecessor: str | None = None
    event_sequence = 0

    def claim_event(event_type: str, *, assignment_id: str, lineage_id: str,
                    resource_id: str, tab_id: str, claim_id: str,
                    accessibility: dict | None = None, readiness_call_id: str | None = None,
                    readiness_after_digest: str | None = None) -> dict:
        nonlocal event_sequence, predecessor
        event_sequence += 1
        event = {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "browser-claim-event",
            "run_id": plan["run_id"],
            "event_id": f"claim-event-{event_sequence:03d}",
            "sequence": event_sequence,
            "event_type": event_type,
            "actor_agent_id": "lead" if event_type == "claim-granted" else assignment_id,
            "owner_agent_id": assignment_id,
            "assignment_id": assignment_id,
            "attempt_lineage_id": lineage_id,
            "resource_id": resource_id,
            "browser_id": "chrome",
            "tab_id": tab_id,
            "claim_id": claim_id,
            "lease_generation": 1,
        }
        if predecessor is not None:
            event["predecessor_digest"] = predecessor
        if accessibility is not None:
            event["accessibility"] = accessibility
            event["readiness_call_id"] = readiness_call_id
            event["readiness_after_digest"] = readiness_after_digest
        sealed = qh.seal_artifact(event)
        predecessor = sealed["content_digest"]
        claims.append(sealed)
        return sealed

    for _, handoff in handoffs:
        assignment_id = handoff["source"]["agent_id"]
        lineage_id = handoff["attempt_lineage_id"]
        resource_id = f"browser-{assignment_id}"
        tab_id = f"tab-{assignment_id}"
        claim_id = f"claim-{assignment_id}"
        cleanup_id = f"cleanup-context-{assignment_id}"
        cleanup_evidence = handoff["cleanup"]["evidence"][0]["evidence_id"]
        if not any(artifact["artifact_id"] == cleanup_id
                   for artifact in handoff["cleanup"]["artifacts"]):
            handoff["cleanup"]["artifacts"].append({
                "artifact_id": cleanup_id,
                "kind": "application-draft",
                "ownership": "current-run",
                "disposition": "discarded",
                "evidence_ids": [cleanup_evidence],
            })
        resource = {
            "resource_id": resource_id,
            "browser_id": "chrome",
            "tab_id": tab_id,
            "authentication_state_id": f"auth-{assignment_id}",
            "allowed_origins": ["https://staging.example.test"],
            "capture_capability": "available",
        }
        accessibility = {
            "browser_id": "chrome",
            "tab_id": tab_id,
            "origin": "https://staging.example.test",
            "surface_kind": "document",
            "readable": True,
            "attributable": True,
            "control_plane_only": True,
            "summary": "The claimed test tab exposed a readable document.",
        }
        resources.append(resource)
        locks.append({
            "assignment_id": assignment_id,
            "attempt_lineage_id": lineage_id,
            "browser_resource_id": resource_id,
            "authentication_state_id": resource["authentication_state_id"],
            "mutation_keys": [],
            "namespace_keys": [],
            "depends_on_assignment_ids": [],
            "execution_wave": 0,
        })
        claim_args = {
            "assignment_id": assignment_id, "lineage_id": lineage_id,
            "resource_id": resource_id, "tab_id": tab_id, "claim_id": claim_id,
        }
        claim_event("claim-requested", **claim_args)
        claim_event("claim-granted", **claim_args)
        accepted = claim_event("claim-accepted", **claim_args)
        readiness = qh.seal_artifact({
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "browser-call-before",
            "run_id": plan["run_id"],
            "call_id": f"readiness-{assignment_id}",
            "sequence": 1,
            "resource_id": resource_id,
            "browser_id": "chrome",
            "tab_id": tab_id,
            "claim_id": claim_id,
            "claim_event_id": accepted["event_id"],
            "lease_generation": 1,
            "owner_agent_id": assignment_id,
            "assignment_id": assignment_id,
            "attempt_lineage_id": lineage_id,
            "operation": "Read the exact claimed tab accessibility tree",
            "operation_kind": "accessibility-readiness",
            "mutation_intent": False,
            "timeout_ms": 30000,
            "repeatability": "repeat-safe",
            "intended_effect": "Establish read-only browser ownership readiness.",
            "expected_state": "An attributable readable application document.",
        })
        readiness_after = qh.seal_artifact({
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "browser-call-after",
            "run_id": plan["run_id"],
            **{
                field: readiness[field]
                for field in (
                    "call_id", "sequence", "resource_id", "browser_id", "tab_id",
                    "claim_id", "claim_event_id", "lease_generation",
                    "owner_agent_id", "assignment_id", "attempt_lineage_id",
                )
            },
            "before_digest": readiness["content_digest"],
            "status": "completed",
            "mutation_outcome": "not-applicable",
            "state_class": "ordinary",
            "resulting_state": "The exact claimed tab is ready.",
            "evidence_ids": [],
            "accessibility": accessibility,
        })
        verified = claim_event(
            "accessibility-verified",
            assignment_id=assignment_id,
            lineage_id=lineage_id,
            resource_id=resource_id,
            tab_id=tab_id,
            claim_id=claim_id,
            accessibility=accessibility,
            readiness_call_id=readiness["call_id"],
            readiness_after_digest=readiness_after["content_digest"],
        )
        operation = qh.seal_artifact({
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "browser-call-before",
            "run_id": plan["run_id"],
            "call_id": f"product-check-{assignment_id}",
            "sequence": 2,
            "resource_id": resource_id,
            "browser_id": "chrome",
            "tab_id": tab_id,
            "claim_id": claim_id,
            "claim_event_id": verified["event_id"],
            "lease_generation": 1,
            "owner_agent_id": assignment_id,
            "assignment_id": assignment_id,
            "attempt_lineage_id": lineage_id,
            "operation": "Complete the assigned product checkpoint",
            "operation_kind": "read-only",
            "mutation_intent": False,
            "timeout_ms": 30000,
            "repeatability": "repeat-safe",
            "intended_effect": "Observe the assigned product checkpoint.",
            "expected_state": "The assigned product checkpoint is terminal.",
            "predecessor_digest": readiness_after["content_digest"],
        })
        operation_after = qh.seal_artifact({
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "browser-call-after",
            "run_id": plan["run_id"],
            **{
                field: operation[field]
                for field in (
                    "call_id", "sequence", "resource_id", "browser_id", "tab_id",
                    "claim_id", "claim_event_id", "lease_generation",
                    "owner_agent_id", "assignment_id", "attempt_lineage_id",
                )
            },
            "before_digest": operation["content_digest"],
            "status": "completed",
            "mutation_outcome": "not-applicable",
            "state_class": "terminal",
            "resulting_state": "The assigned checkpoint reached a terminal result.",
            "evidence_ids": [],
        })
        browser_calls.extend([
            {"before": readiness, "after": readiness_after},
            {"before": operation, "after": operation_after},
        ])
        lineages.append({
            "attempt_lineage_id": lineage_id,
            "assignment_id": assignment_id,
            "specialist_agent_id": assignment_id,
            "lead_agent_id": "lead",
            "browser_resource_id": resource_id,
            "segments": [{
                "segment_id": f"segment-{assignment_id}",
                "executor_agent_id": assignment_id,
                "role": "specialist",
                "browser_resource_id": resource_id,
                "claim_id": claim_id,
                "lease_generation": 1,
                "status": "completed",
            }],
            "handoff_tip_id": f"handoff-tip-{assignment_id}",
            "cleanup_artifact_id": cleanup_id,
        })

    return qh.seal_artifact({
        "schema_version": qh.SCHEMA_VERSION,
        "kind": "orchestration-state",
        "run_id": plan["run_id"],
        "plan_digest": qh.document_digest(plan),
        "lead_agent_id": "lead",
        "browser_resources": resources,
        "assignment_locks": locks,
        "authorizations": [],
        "claim_history": claims,
        "attempt_lineages": lineages,
        "browser_calls": browser_calls,
        "blockers": [],
    })


def materialize_handoff_authority_fixture(
    run_dir: Path, plan: dict, handoffs: list[tuple[str, dict]]
) -> list[tuple[str, dict]]:
    packet_set, bound = bind_handoffs_to_packets_fixture(plan, handoffs)
    packets_dir = run_dir / "packets"
    for packet in packet_set["packets"]:
        qh.atomic_write_json(
            packets_dir / packet["assignment_id"] / "packet.json", packet
        )
    qh.atomic_write_json(
        packets_dir / "index.json", qh.build_agent_packet_index(plan, packet_set)
    )
    handoffs_dir = run_dir / "handoffs"
    orchestration_state = orchestration_state_fixture(plan, bound)
    qh.atomic_write_json(
        run_dir / "orchestration" / "state.json", orchestration_state
    )
    for filename, handoff in bound:
        qh.atomic_write_json(handoffs_dir / filename, handoff)
        receipt = qh.build_handoff_validation_receipt(
            plan, handoff, orchestration_state=orchestration_state
        )
        qh.atomic_write_json(
            run_dir
            / "orchestration"
            / "handoff-validations"
            / f"{handoff['attempt_lineage_id']}.specialist.json",
            receipt,
        )
    return AuthorityHandoffs(bound, orchestration_state)


def merge_run_fixture(
    plan: dict,
    handoffs: list[tuple[str, dict]],
    triage: dict | None,
) -> dict:
    orchestration_state = getattr(handoffs, "orchestration_state", None)
    receipts = (
        {
            handoff["attempt_lineage_id"]: qh.build_handoff_validation_receipt(
                plan, handoff, orchestration_state=orchestration_state
            )
            for _, handoff in handoffs
        }
        if orchestration_state is not None
        else validation_receipts_fixture(plan, handoffs)
    )
    return qh.merge_run(
        plan,
        handoffs,
        triage,
        receipts,
        orchestration_state=orchestration_state,
    )

def triage_fixture() -> dict:
    key = qh.finding_key(IDENTITY)
    return {
        "schema_version": qh.SCHEMA_VERSION,
        "kind": "triage",
        "run_id": "checkout-run-001",
        "decisions": [
            {
                "finding_key": key,
                "disposition": "validated",
                "severity": "critical",
                "canonical_title": "Rapid checkout submission creates duplicate orders",
                "expected_behavior_confirmed": True,
                "duplicate_resolution": "not-applicable",
                "ticket_target_id": "github-main",
                "lead_reviewed": True,
            }
        ],
    }

def provider_field_validation_fixture(
    plan: dict,
    *,
    status: str | None = None,
) -> dict:
    required = qh.required_provider_fields(plan["contract"]["ticketing"].get("target"))
    resolved_status = status or ("passed" if required else "not-required")
    observed = (
        [
            {"reference_name": field, "data_type": "html", "read_only": False}
            for field in required
        ]
        if resolved_status == "passed"
        else []
    )
    return {
        "status": resolved_status,
        "required_fields": required,
        "observed_fields": observed,
        "evidence": "Target process fields were inspected through the provider API.",
    }

def scan_fixture(
    plan: dict,
    *,
    matches: list[dict] | None = None,
    provider_fields_status: str | None = None,
) -> dict:
    finding = qh.finding_key(IDENTITY)
    key = qh.tracking_key(plan["contract"]["ticketing"]["target"], finding)
    return {
        "schema_version": qh.SCHEMA_VERSION,
        "kind": "tracker-scan",
        "run_id": plan["run_id"],
        "provider_field_validation": provider_field_validation_fixture(
            plan,
            status=provider_fields_status,
        ),
        "searches": [
            {
                "tracking_key": key,
                "legacy_tracking_key": None,
                "performed": True,
                "exact_title": "[Bug] Rapid checkout submission creates duplicate orders",
                "metadata_validation": "not-required",
                "matches": [
                    {"legacy_key_match": False, **match}
                    for match in (matches or [])
                ],
            }
        ],
    }

def existing_screenshot_evidence() -> list[dict]:
    digest = "sha256:" + "9" * 64
    return [
        {
            "filename": "02-observed-bug.png",
            "url": "https://evidence.example.test/02-observed-bug.png",
            "sha256": digest,
            "remote_sha256": digest,
            "verification_evidence": "The provider attachment was downloaded and SHA-256 verified.",
        }
    ]

def attachment_results(entry: dict, external_id: str) -> list[dict]:
    return [
        {
            "evidence_id": attachment["evidence_id"],
            "status": "attached",
            "verified": True,
            "url": f"https://evidence.example.test/{attachment['evidence_id']}",
            "relation": {
                "ticket_external_id": external_id,
                "verification_evidence": (
                    "Provider read-back listed this attachment on the created ticket."
                ),
            },
            **(
                {
                    "sha256": attachment["sha256"],
                    "remote_sha256": attachment["sha256"],
                }
                if attachment["kind"] == "screenshot"
                else {}
            ),
        }
        for attachment in entry["attachments"]
    ]
