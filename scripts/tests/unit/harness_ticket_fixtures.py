#!/usr/bin/env python3
"""Shared ticket-selection, provider, scan, and attachment fixtures."""

from __future__ import annotations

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


def action_selection_fixture(
    review: dict,
    *,
    file: tuple[str, ...] | list[str] = (),
    fix: tuple[str, ...] | list[str] = (),
) -> dict:
    """Build a digest-bound selection from the public typed input contract."""

    return qh.build_action_selection_from_input(
        review,
        {
            "schema_version": qh.ACTION_SELECTION_INPUT_SCHEMA_VERSION,
            "kind": "action-selection-input",
            "review_id": review["review_id"],
            "file": list(file),
            "fix": list(fix),
        },
    )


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
            "verification_evidence": (
                "The provider attachment was downloaded and SHA-256 verified."
            ),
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
