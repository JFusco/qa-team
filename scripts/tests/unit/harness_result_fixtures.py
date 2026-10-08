#!/usr/bin/env python3
"""Shared execution, evidence, and ticket fixtures for QA harness tests."""

from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

import qa_harness as qh
from scripts.tests.unit.deployment_fixtures import deployment_identity
from scripts.tests.unit.harness_browser_fixtures import (
    bootstrap_decision,
    bootstrap_observation,
)
from scripts.tests.unit.harness_execution_fixtures import finish_assignment
from scripts.tests.unit.harness_ticket_fixtures import (
    IDENTITY,
    action_selection_fixture,
    provider_field_validation_fixture,
    scan_fixture,
)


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


def checkpoint_result_fixture(
    *,
    case_id: str,
    checkpoint_id: str,
    sequence: int,
    status: str,
    observed: dict,
    evidence_ids: list[str],
) -> dict:
    """Build one typed no-orchestration checkpoint projection for unit fixtures."""

    identity = {
        "case_id": case_id,
        "checkpoint_id": checkpoint_id,
        "sequence": sequence,
    }
    action_id = qh.digest("qaxa", {**identity, "fixture": "action"})
    result_id = qh.digest("qabr", {**identity, "fixture": "result"})
    sorted_evidence = sorted(evidence_ids)
    action_result = {
        "sequence": sequence,
        "case_id": case_id,
        "checkpoint_id": checkpoint_id,
        "action_id": action_id,
        "action_digest": qh.document_digest(
            {**identity, "action_id": action_id}
        ),
        "result_id": result_id,
        "result_digest": qh.document_digest(
            {**identity, "result_id": result_id, "observed": observed}
        ),
        "status": "error" if status == "blocked" else "completed",
        "expectation_outcome": "mismatched" if status == "fail" else "matched",
        "observed": observed,
        "evidence_ids": sorted_evidence,
    }
    return {
        "checkpoint_id": checkpoint_id,
        "status": status,
        "action_results": [] if status == "not-run" else [action_result],
        "evidence_ids": [] if status == "not-run" else sorted_evidence,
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
        "deployment_identity": deployment_identity(),
        "captures": [
            {
                "checkpoint_id": "observed-bug",
                "status": "succeeded",
                "locator": {"strategy": "css", "value": "main"},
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
        "deployment_identity": capture_index["deployment_identity"],
        "locator": capture["locator"],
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
            "model": "gpt-6-luna",
            "reasoning_effort": "high",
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
                    checkpoint_result_fixture(
                        case_id="checkout.rapid-submit.desktop",
                        checkpoint_id="open",
                        sequence=2,
                        status="pass",
                        observed={"predicate": "url-equals", "value": "/checkout"},
                        evidence_ids=[evidence_ids[0]],
                    ),
                    checkpoint_result_fixture(
                        case_id="checkout.rapid-submit.desktop",
                        checkpoint_id="payment-ready",
                        sequence=3,
                        status="pass",
                        observed={"predicate": "visible", "value": True},
                        evidence_ids=[evidence_ids[0], evidence_ids[2]],
                    ),
                    checkpoint_result_fixture(
                        case_id="checkout.rapid-submit.desktop",
                        checkpoint_id="order-submitted",
                        sequence=4,
                        status="fail",
                        observed={"predicate": "mutation-applied", "value": False},
                        evidence_ids=evidence_ids,
                    ),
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
            "model": "gpt-6-luna",
            "reasoning_effort": "high",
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
                    checkpoint_result_fixture(
                        case_id=case_id,
                        checkpoint_id="open",
                        sequence=2,
                        status="pass",
                        observed={"predicate": "url-equals", "value": "/checkout"},
                        evidence_ids=[f"ev-{suffix}-ui"],
                    ),
                    checkpoint_result_fixture(
                        case_id=case_id,
                        checkpoint_id="payment-ready",
                        sequence=3,
                        status="pass",
                        observed={"predicate": "visible", "value": True},
                        evidence_ids=[f"ev-{suffix}-ui"],
                    ),
                    checkpoint_result_fixture(
                        case_id=case_id,
                        checkpoint_id="order-submitted",
                        sequence=4,
                        status="pass",
                        observed={"predicate": "mutation-applied", "value": True},
                        evidence_ids=[f"ev-{suffix}-ui"],
                    ),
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
    plan: dict,
    handoffs: list[tuple[str, dict]],
    packet_set: dict | None = None,
) -> tuple[dict, list[tuple[str, dict]]]:
    packet_set = packet_set or qh.build_agent_packets(qh.validate_plan(plan))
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


def _synthetic_learning_session(
    plan: dict,
    handoffs: list[tuple[str, dict]],
    *,
    as_of: str | None = None,
) -> dict:
    """Provide deterministic unconfigured same-run peer authority."""

    resolved_as_of = as_of or min(
        execution["observed_at"]
        for _, handoff in handoffs
        for execution in handoff["executions"]
    )
    return qh.seal_artifact({
        "schema_version": qh.MEMORY_SCHEMA_VERSION,
        "kind": "learning-session",
        "run_id": plan["run_id"],
        "as_of": resolved_as_of,
        "configured_mode": "off",
        "effective_mode": "off",
        "reason": "memory-not-configured",
    })


def _orchestration_authority_fixture(
    plan: dict,
    handoffs: list[tuple[str, dict]],
    packet_set: dict,
    learning_session: dict,
) -> tuple[dict, dict[str, dict], dict, dict, dict]:
    packets = {item["assignment_id"]: item for item in packet_set["packets"]}
    setup = {
        "lead_agent_id": "lead",
        "lead": qh.build_agent_identity("lead", "lead"),
        "browser_resources": [{
            "resource_id": f"browser-{assignment_id}",
            "browser_id": "chrome",
            "tab_id": f"tab-{assignment_id}",
            "tab_id_source": "provider-tab-id",
            "browser_identity": {
                "browser_family": "chrome",
                "profile_name": "QA",
                "extension_instance_id": f"extension-{assignment_id}",
            },
            "session_aliases": [{
                "agent_id": assignment_id,
                "session_browser_id": assignment_id,
            }],
            "authentication_state_id": f"auth-{assignment_id}",
            "allowed_origins": ["https://staging.example.test"],
            "capture_capability": "available",
        } for assignment_id in sorted(packets)],
        "assignments": [{
            "assignment_id": assignment_id,
            "title": packets[assignment_id]["title"],
            "roster_slot": packets[assignment_id]["roster_slot"],
            "task_label": packets[assignment_id]["task_label"],
            "role": packets[assignment_id]["roles"][0],
            "browser_resource_id": f"browser-{assignment_id}",
            "authentication_state_id": f"auth-{assignment_id}",
            "mutation_keys": [],
            "namespace_keys": [],
            "depends_on_assignment_ids": [],
            "execution_wave": 0,
        } for assignment_id in sorted(packets)],
    }
    observation = bootstrap_observation(plan, setup)
    bootstrap = bootstrap_decision(plan, setup)
    state = qh.build_initial_orchestration_state(plan, setup, packets, bootstrap)
    by_assignment = {
        handoff["source"]["agent_id"]: (filename, handoff)
        for filename, handoff in handoffs
    }
    if set(by_assignment) != set(packets):
        raise AssertionError("fixture handoffs must exactly match generated packets")
    waves = qh.knowledge_assignment_waves(plan)
    assignments = {item["agent_id"]: item for item in plan["agent_assignments"]}
    receipts: dict[str, dict] = {}
    peers: dict[str, dict] = {}
    for assignment_id in sorted(packets, key=lambda item: (waves[item], item)):
        dependencies = assignments[assignment_id]["knowledge_depends_on_assignment_ids"]
        peer = None
        if dependencies:
            predecessor_handoffs = [by_assignment[item] for item in dependencies]
            predecessor_receipts = {
                by_assignment[item][1]["attempt_lineage_id"]: receipts[
                    by_assignment[item][1]["attempt_lineage_id"]
                ]
                for item in dependencies
            }
            evaluated_at = max(
                execution["observed_at"]
                for _, handoff in predecessor_handoffs
                for execution in handoff["executions"]
            )
            peer = qh.build_peer_insights(
                plan, learning_session, assignment_id, predecessor_handoffs,
                predecessor_receipts, evaluated_at=evaluated_at,
                orchestration_state=state,
            )
            peers[assignment_id] = peer
            by_assignment[assignment_id][1]["peer_insights_digest"] = peer[
                "content_digest"
            ]
        handoff = by_assignment[assignment_id][1]
        state = finish_assignment(
            state, plan, packets[assignment_id], assignment_id, peer, handoff
        )
        cleanup_id = f"{handoff['attempt_lineage_id']}-cleanup"
        if not any(
            artifact["artifact_id"] == cleanup_id
            for artifact in handoff["cleanup"]["artifacts"]
        ):
            handoff["cleanup"]["artifacts"].append({
                "artifact_id": cleanup_id,
                "kind": "application-draft",
                "ownership": "current-run",
                "disposition": "discarded",
                "evidence_ids": [handoff["cleanup"]["evidence"][0]["evidence_id"]],
            })
        receipts[handoff["attempt_lineage_id"]] = qh.build_handoff_validation_receipt(
            plan, handoff, orchestration_state=state
        )
    return state, peers, setup, observation, bootstrap


def orchestration_state_fixture(plan: dict, handoffs: list[tuple[str, dict]]) -> dict:
    """Reduce bound fixture handoffs through canonical risk-derived waves."""

    state, _, _ = orchestration_authority_fixture(plan, handoffs)
    return state


def orchestration_authority_fixture(
    plan: dict, handoffs: list[tuple[str, dict]]
) -> tuple[dict, dict, dict]:
    """Build matching completed state, setup, and bootstrap observation."""

    packet_set = qh.build_agent_packets(qh.validate_plan(plan))
    session = _synthetic_learning_session(plan, handoffs)
    state, _, setup, observation, _ = _orchestration_authority_fixture(
        plan, handoffs, packet_set, session
    )
    return state, setup, observation


def materialize_handoff_authority_fixture(
    run_dir: Path,
    plan: dict,
    handoffs: list[tuple[str, dict]],
    *,
    packet_set: dict | None = None,
) -> list[tuple[str, dict]]:
    packet_set, bound = bind_handoffs_to_packets_fixture(
        plan, handoffs, packet_set
    )
    packets_dir = run_dir / "packets"
    for packet in packet_set["packets"]:
        qh.atomic_write_json(
            packets_dir / packet["assignment_id"] / "packet.json", packet
        )
    qh.atomic_write_json(
        packets_dir / "index.json", qh.build_agent_packet_index(plan, packet_set)
    )
    session_path = run_dir / "learning" / "session.json"
    persisted_session = (
        json.loads(session_path.read_text(encoding="utf-8"))
        if session_path.is_file()
        else None
    )
    session_as_of = (
        persisted_session["as_of"]
        if persisted_session is not None
        else None
    )
    learning_session = persisted_session or _synthetic_learning_session(
        plan, bound, as_of=session_as_of
    )
    for _, handoff in bound:
        for execution in handoff["executions"]:
            if execution["observed_at"] < learning_session["as_of"]:
                execution["observed_at"] = learning_session["as_of"]
    qh.atomic_write_json(session_path, learning_session)
    handoffs_dir = run_dir / "handoffs"
    (
        orchestration_state,
        peer_insights,
        orchestration_setup,
        bootstrap_observation_value,
        bootstrap_decision_value,
    ) = _orchestration_authority_fixture(
        plan, bound, packet_set, learning_session
    )
    qh.atomic_write_json(
        run_dir / "orchestration" / "setup.json", orchestration_setup
    )
    qh.atomic_write_json(
        run_dir / "orchestration" / "bootstrap-observation.json",
        bootstrap_observation_value,
    )
    qh.atomic_write_json(
        run_dir / "orchestration" / "browser-bootstrap.json",
        bootstrap_decision_value,
    )
    qh.atomic_write_json(
        run_dir / "orchestration" / "state.json", orchestration_state
    )
    for assignment_id, peer in peer_insights.items():
        qh.atomic_write_json(
            run_dir / "learning" / "peer-insights" / f"{assignment_id}.json",
            peer,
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


def rebind_capture_identity(handoff: dict, identity: dict) -> dict:
    """Author a fresh synthetic handoff against a changed fixture target."""
    result = copy.deepcopy(handoff)
    replacements = {}
    for capture in result.get("capture_indexes", []):
        previous = capture["content_digest"]
        capture["deployment_identity"] = copy.deepcopy(identity)
        capture["git_sha"] = identity.get("value") if identity.get("identifier_type") == "git-sha" else None
        capture["content_digest"] = qh.document_digest({key: value for key, value in capture.items() if key != "content_digest"})
        replacements[previous] = capture["content_digest"]
    encoded = json.dumps(result)
    for previous, current in replacements.items():
        encoded = encoded.replace(previous, current)
    return json.loads(encoded)
