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

def attachment_results(entry: dict) -> list[dict]:
    return [
        {
            "evidence_id": attachment["evidence_id"],
            "status": "attached",
            "verified": True,
            "url": f"https://evidence.example.test/{attachment['evidence_id']}",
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
