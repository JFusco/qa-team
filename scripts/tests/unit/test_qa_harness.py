#!/usr/bin/env python3
"""Contract tests for qa_harness.py using only the Python standard library."""

from __future__ import annotations

import copy
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh


def plan_fixture(*, mode: str = "auto") -> dict:
    ticketing: dict = {
        "mode": mode,
        "required_evidence": ["ui", "console", "network"],
        "max_new_tickets": 10,
        "max_write_attempts": 2,
        "attachment_policy": "required",
    }
    if mode == "auto":
        ticketing.update(
            {
                "authorization_source": "user-request",
                "target": {
                    "target_id": "github-main",
                    "provider": "github",
                    "owner": "Example",
                    "repo": "Web-App",
                    "visibility": "private",
                    "private_route_authorized": False,
                },
            }
        )
    return {
        "schema_version": qh.SCHEMA_VERSION,
        "kind": "plan",
        "run_id": "checkout-run-001",
        "contract": {
            "objective": "Validate checkout persistence.",
            "completion_tier": "targeted-regression",
            "scope": [
                {
                    "scope_id": "checkout",
                    "kind": "workflow",
                    "critical": True,
                    "includes": ["cart", "payment"],
                    "excludes": [],
                }
            ],
            "target": {
                "base_url": "https://staging.example.test",
                "environment": "staging",
                "environment_class": "staging",
                "build_ref": "git:abc123",
                "git_sha": "a" * 40,
                "allowed_origins": ["https://staging.example.test"],
            },
            "browser_profiles": [
                {
                    "profile_id": "chrome-desktop",
                    "browser": "chromium",
                    "version": qh.CHROMIUM_VERSION,
                    "os": {"platform": "darwin", "arch": "arm64"},
                    "viewport": {"width": 1440, "height": 900},
                    "device_scale_factor": 2,
                    "locale": "en-US",
                    "timezone_id": "America/New_York",
                    "color_scheme": "light",
                }
            ],
            "personas": [
                {
                    "persona_id": "buyer",
                    "test_account_ref": "qa-buyer-a",
                    "storage_state_path": "/tmp/qa-buyer-storage-state.json",
                }
            ],
            "capture": {
                "screenshots": "required",
                "adapter": "playwright",
                "playwright_version": qh.PLAYWRIGHT_VERSION,
                "browser_engine": "chromium",
                "initial_index_path": "capture-index.json",
                "retest_index_path": "retest-capture-index.json",
                "repro_specs": [
                    {
                        "spec_id": "checkout-repro",
                        "assertion_timeout_ms": 10000,
                        "steps": [
                            {"kind": "action", "action": "goto", "url": "/checkout"},
                            {
                                "kind": "checkpoint",
                                "checkpoint_id": "observed-bug",
                                "filename": "02-observed-bug.png",
                                "locator": {"strategy": "css", "value": "main"},
                                "assertion": {"type": "visible"},
                                "masks": [],
                            },
                        ],
                    }
                ],
            },
            "safety": {
                "mutation_policy": "test-data-only",
                "test_data_namespace": "qa-checkout",
                "forbidden_actions": ["real-purchase"],
                "cleanup": "required",
            },
            "discovery": {
                "policy": "risk-triggered",
                "status": "not-required",
                "reasons": ["The checkout workflow is defined by the test requirement."],
                "evidence": [],
                "unknowns": [],
                "cleanup": {
                    "status": "not-required",
                    "evidence": [],
                    "artifacts": [],
                    "notes": "No discovery session was needed.",
                },
            },
            "ticketing": ticketing,
            "remediation": {
                "mode": "off",
                "delivery": "pr-per-root-cause",
                "eligibility": "safe-eligible",
                "max_fix_attempts": 2,
                "ticket_lifecycle": "link-and-leave-open",
                "branch_prefix": "codex/qa-fix-",
            },
        },
        "workflows": [
            {
                "workflow_id": "place-order",
                "title": "Place an order",
                "prerequisites": [
                    {
                        "prerequisite_id": "cart-has-item",
                        "statement": "The buyer has one synthetic item in the cart.",
                        "source": {"kind": "requirement", "reference": "checkout-test-requirement"},
                    }
                ],
                "entry_step_ids": ["open-checkout"],
                "terminal_step_ids": ["submit-order"],
                "steps": [
                    {
                        "step_id": "open-checkout",
                        "action": "Open checkout.",
                        "expected_state": "Checkout displays the synthetic cart.",
                        "source": {"kind": "requirement", "reference": "checkout-test-requirement"},
                    },
                    {
                        "step_id": "review-payment",
                        "action": "Review the payment step.",
                        "expected_state": "A valid synthetic payment can proceed.",
                        "source": {"kind": "requirement", "reference": "checkout-test-requirement"},
                    },
                    {
                        "step_id": "submit-order",
                        "action": "Submit the order.",
                        "expected_state": "Exactly one synthetic order is created.",
                        "source": {"kind": "requirement", "reference": "one-order-per-submit"},
                    },
                ],
                "transitions": [
                    {
                        "transition_id": "checkout-to-payment",
                        "from_step_id": "open-checkout",
                        "to_step_id": "review-payment",
                        "condition": "Required checkout inputs are valid.",
                        "unmet_behavior": "Progression is blocked with field-level validation.",
                        "source": {"kind": "requirement", "reference": "checkout-test-requirement"},
                    },
                    {
                        "transition_id": "payment-to-submit",
                        "from_step_id": "review-payment",
                        "to_step_id": "submit-order",
                        "condition": "Synthetic payment details are accepted.",
                        "unmet_behavior": "Submission remains blocked with a recoverable error.",
                        "source": {"kind": "requirement", "reference": "checkout-test-requirement"},
                    },
                ],
            }
        ],
        "coverage": [
            {
                "case_id": "checkout.rapid-submit.desktop",
                "scope_id": "checkout",
                "module_id": "payment",
                "workflow_id": "place-order",
                "scenario_id": "rapid-submit",
                "title": "Rapid submit creates one order",
                "risk": "critical",
                "critical": True,
                "owner": "functional",
                "variants": {"browser_profile": "chrome-desktop", "persona": "buyer"},
                "expected_invariants": ["one-order-per-submit"],
                "required_evidence": ["ui", "console", "network"],
                "capture_spec_id": "checkout-repro",
                "checkpoints": [
                    {"checkpoint_id": "open", "workflow_step_id": "open-checkout"},
                    {
                        "checkpoint_id": "payment-ready",
                        "workflow_step_id": "review-payment",
                        "via_transition_id": "checkout-to-payment",
                    },
                    {
                        "checkpoint_id": "order-submitted",
                        "workflow_step_id": "submit-order",
                        "via_transition_id": "payment-to-submit",
                    },
                ],
            },
            {
                "case_id": "checkout.regression.desktop",
                "scope_id": "checkout",
                "module_id": "payment",
                "workflow_id": "place-order",
                "scenario_id": "adjacent-regression",
                "title": "Adjacent checkout baseline remains intact",
                "risk": "low",
                "critical": False,
                "owner": "regression",
                "variants": {"browser_profile": "chrome-desktop", "persona": "buyer"},
                "expected_invariants": ["checkout-baseline-intact"],
                "required_evidence": ["ui"],
                "capture_spec_id": "checkout-repro",
                "checkpoints": [
                    {"checkpoint_id": "open", "workflow_step_id": "open-checkout"},
                    {
                        "checkpoint_id": "payment-ready",
                        "workflow_step_id": "review-payment",
                        "via_transition_id": "checkout-to-payment",
                    },
                    {
                        "checkpoint_id": "order-submitted",
                        "workflow_step_id": "submit-order",
                        "via_transition_id": "payment-to-submit",
                    },
                ],
            },
            {
                "case_id": "checkout.ux.desktop",
                "scope_id": "checkout",
                "module_id": "payment",
                "workflow_id": "place-order",
                "scenario_id": "keyboard-usability",
                "title": "Checkout remains keyboard usable",
                "risk": "low",
                "critical": False,
                "owner": "ux-accessibility",
                "variants": {"browser_profile": "chrome-desktop", "persona": "buyer"},
                "expected_invariants": ["checkout-keyboard-usable"],
                "required_evidence": ["ui", "accessibility"],
                "capture_spec_id": "checkout-repro",
                "checkpoints": [
                    {"checkpoint_id": "open", "workflow_step_id": "open-checkout"},
                    {
                        "checkpoint_id": "payment-ready",
                        "workflow_step_id": "review-payment",
                        "via_transition_id": "checkout-to-payment",
                    },
                    {
                        "checkpoint_id": "order-submitted",
                        "workflow_step_id": "submit-order",
                        "via_transition_id": "payment-to-submit",
                    },
                ],
            },
        ],
    }


def remediation_plan_fixture() -> dict:
    plan = plan_fixture()
    plan["contract"]["remediation"] = {
        "mode": "auto",
        "authorization_source": "user-request",
        "delivery": "pr-per-root-cause",
        "eligibility": "safe-eligible",
        "max_fix_attempts": 2,
        "ticket_lifecycle": "link-and-leave-open",
        "branch_prefix": "codex/qa-fix-",
        "source_repository": {
            "provider": "github",
            "path": "/tmp/example-web-app",
            "base_branch": "main",
            "base_sha": "a" * 40,
            "owner": "Example",
            "repo": "Web-App",
        },
        "commit_policy": {
            "source": "conventional-commits",
            "validator_argv": [],
            "subject_max_length": 72,
        },
        "pull_request": {
            "template_version": qh.PR_TEMPLATE_VERSION,
            "template_source": "built-in",
            "required_sections": [
                "Summary",
                "Root Cause",
                "Changes",
                "Linked Findings and Tickets",
                "Repository Checks",
                "Browser Retest",
                "Evidence",
                "Risk and Regression Scope",
                "Rollback",
                "Checklist",
            ],
            "draft_first": True,
        },
        "verification": {
            "preview_policy": "preferred",
            "local_fallback": "trusted-project-command",
        },
    }
    return plan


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


def handoff_fixture(agent: str = "functional-a", role: str = "functional", suffix: str = "a") -> dict:
    attempt_id = f"{agent}:rapid-submit:01"
    evidence_ids = [f"ev-{suffix}-ui", f"ev-{suffix}-console", f"ev-{suffix}-network"]
    capture_index = capture_index_fixture("checkout.rapid-submit.desktop", suffix)
    return {
        "schema_version": qh.SCHEMA_VERSION,
        "kind": "handoff",
        "run_id": "checkout-run-001",
        "capture_indexes": [capture_index],
        "source": {"agent_id": agent, "role": role},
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
        "source": {"agent_id": f"{role}-a", "role": role},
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
                "performed": True,
                "exact_title": "[Bug] Rapid checkout submission creates duplicate orders",
                "metadata_validation": "not-required",
                "matches": matches or [],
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


class HarnessTests(unittest.TestCase):
    def setUp(self) -> None:
        self.plan = plan_fixture()
        qh.validate_plan(self.plan)
        self.handoff = handoff_fixture()
        qh.validate_handoff(self.handoff, self.plan)
        self.triage = triage_fixture()
        qh.validate_triage(self.triage, self.plan)
        self.supporting = supporting_handoffs()
        for _, handoff in self.supporting:
            qh.validate_handoff(handoff, self.plan)

    def merge(self, handoffs: list[tuple[str, dict]] | None = None) -> dict:
        return qh.merge_run(
            self.plan,
            handoffs or [("functional.json", self.handoff), *self.supporting],
            self.triage,
        )

    def test_generated_plan_template_fails_until_target_is_resolved(self) -> None:
        template = qh.build_template("plan", "qa-run-001")
        with self.assertRaises(qh.HarnessError):
            qh.validate_plan(template)
        self.assertEqual(
            {"lead", "functional", "regression", "ux-accessibility"},
            {packet["role"] for packet in qh.build_role_packets(template)["packets"]},
        )

    def test_unknown_plan_field_fails_closed(self) -> None:
        value = copy.deepcopy(self.plan)
        value["contract"]["surprise"] = True
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(value)
        self.assertEqual(qh.EXIT_VALIDATION, caught.exception.exit_code)

    def test_legacy_plans_are_rejected_with_clear_version_error(self) -> None:
        for legacy_version in ("browser-qa/v1", "browser-qa/v2", "browser-qa/v4"):
            with self.subTest(legacy_version=legacy_version):
                value = copy.deepcopy(self.plan)
                value["schema_version"] = legacy_version
                with self.assertRaises(qh.HarnessError) as caught:
                    qh.validate_plan(value)
                self.assertIn(qh.SCHEMA_VERSION, caught.exception.message)
        legacy_scan = scan_fixture(self.plan)
        legacy_scan["schema_version"] = "browser-qa/v2"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_tracker_scan(legacy_scan, self.plan)
        self.assertIn(qh.SCHEMA_VERSION, caught.exception.message)

    def test_capture_contract_is_playwright_only_and_rejects_nondeterministic_steps(self) -> None:
        wrong_adapter = copy.deepcopy(self.plan)
        wrong_adapter["contract"]["capture"]["adapter"] = "interactive-browser"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(wrong_adapter)
        self.assertIn("Playwright", caught.exception.message)

        for invalid_step in (
            {"kind": "action", "action": "wait", "timeout": 1000},
            {"kind": "action", "action": "evaluate", "script": "document.body"},
        ):
            with self.subTest(action=invalid_step["action"]):
                invalid = copy.deepcopy(self.plan)
                invalid["contract"]["capture"]["repro_specs"][0]["steps"].append(invalid_step)
                with self.assertRaises(qh.HarnessError):
                    qh.validate_plan(invalid)

        full_page = copy.deepcopy(self.plan)
        full_page["contract"]["capture"]["repro_specs"][0]["steps"][1]["full_page"] = True
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(full_page)
        self.assertIn("unknown field", caught.exception.message)

        duplicate_name = copy.deepcopy(self.plan)
        checkpoint = copy.deepcopy(duplicate_name["contract"]["capture"]["repro_specs"][0]["steps"][1])
        checkpoint["checkpoint_id"] = "another-checkpoint"
        duplicate_name["contract"]["capture"]["repro_specs"][0]["steps"].append(checkpoint)
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(duplicate_name)
        self.assertIn("duplicate capture checkpoint filename", caught.exception.message)

    def test_auto_ticketing_requires_capture_and_required_attachments(self) -> None:
        screenshot_free = copy.deepcopy(self.plan)
        screenshot_free["contract"]["capture"] = {"screenshots": "not-required"}
        for case in screenshot_free["coverage"]:
            case.pop("capture_spec_id")
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(screenshot_free)
        self.assertIn("automatic ticketing requires", caught.exception.message)

        best_effort = copy.deepcopy(self.plan)
        best_effort["contract"]["ticketing"]["attachment_policy"] = "best-effort"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(best_effort)
        self.assertIn("attachment_policy: required", caught.exception.message)

    def test_screenshot_free_runs_keep_interactive_browser_profiles(self) -> None:
        screenshot_free = plan_fixture(mode="off")
        screenshot_free["contract"]["capture"] = {"screenshots": "not-required"}
        screenshot_free["contract"]["ticketing"]["attachment_policy"] = "off"
        screenshot_free["contract"]["browser_profiles"] = [
            {
                "profile_id": "firefox-desktop",
                "browser": "firefox",
                "os": "macOS",
                "viewport": {"width": 1280, "height": 800},
            }
        ]
        screenshot_free["contract"]["personas"][0].pop("storage_state_path")
        for case in screenshot_free["coverage"]:
            case.pop("capture_spec_id")
            case["variants"]["browser_profile"] = "firefox-desktop"
        qh.validate_plan(screenshot_free)

    def test_screenshot_evidence_requires_a_bound_playwright_capture(self) -> None:
        missing_binding = copy.deepcopy(self.handoff)
        missing_binding["executions"][0]["evidence"][0].pop("capture")
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(missing_binding, self.plan)
        self.assertIn("Playwright capture binding", caught.exception.message)

        wrong_digest = copy.deepcopy(self.handoff)
        wrong_digest["executions"][0]["evidence"][0]["capture"]["sha256"] = "sha256:" + "f" * 64
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(wrong_digest, self.plan)
        self.assertIn("digest does not match", caught.exception.message)

    def test_capture_index_is_content_sealed_and_context_bound(self) -> None:
        index = capture_index_fixture("checkout.rapid-submit.desktop", "seal")
        qh.validate_capture_index(index, "capture:$", plan=self.plan, expected_phase="initial")

        changed = copy.deepcopy(index)
        changed["locale"] = "fr-FR"
        changed["content_digest"] = qh.document_digest({key: value for key, value in changed.items() if key != "content_digest"})
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_capture_index(changed, "capture:$", plan=self.plan)
        self.assertIn("pinned browser profile", caught.exception.message)

        unsealed = copy.deepcopy(index)
        unsealed["persona_id"] = "tampered"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_capture_index(unsealed, "capture:$")
        self.assertIn("content_digest", caught.exception.message)

    def test_missing_screenshot_holds_with_capture_decision_card(self) -> None:
        ledger = self.merge()
        finding = ledger["findings"][0]
        finding["evidence"] = [item for item in finding["evidence"] if item["kind"] != "screenshot"]
        finding["evidence_dimensions"] = sorted(
            {qh.evidence_dimension(item["kind"]) for item in finding["evidence"]}
        )
        ledger = qh.seal_artifact(ledger)
        manifest = qh.build_manifest(self.plan, ledger, scan_fixture(self.plan))
        entry = manifest["entries"][0]
        self.assertEqual("hold", entry["operation"])
        self.assertIn("G023_PLAYWRIGHT_SCREENSHOT_REQUIRED", entry["reason_codes"])
        self.assertEqual("capture-failed", entry["decision_card"]["blocker"])
        self.assertEqual(
            ["retry-capture", "keep-blocked"],
            [item["option_id"] for item in entry["decision_card"]["options"]],
        )

    def test_exact_key_reuse_requires_existing_screenshot_proof_without_mutation(self) -> None:
        ledger = self.merge()
        key = qh.tracking_key(self.plan["contract"]["ticketing"]["target"], qh.finding_key(IDENTITY))
        match = {
            "url": "https://github.com/example/web-app/issues/17",
            "external_id": "17",
            "state": "open",
            "title": "[Bug] Rapid checkout submission creates duplicate orders",
            "key_match": True,
            "title_match": True,
            "observed_tracking_key": key,
            "key_evidence": "Exact tracking-key line observed in the issue body.",
            "screenshot_evidence_validation": "failed",
            "screenshot_evidence": [],
            "screenshot_evidence_notes": "No qualifying screenshot attachment was found.",
        }
        scan = scan_fixture(self.plan, matches=[match])
        qh.validate_tracker_scan(scan, self.plan)
        manifest = qh.build_manifest(self.plan, ledger, scan)
        entry = manifest["entries"][0]
        self.assertEqual("hold", entry["operation"])
        self.assertIn("G024_REUSE_SCREENSHOT_EVIDENCE_NOT_VERIFIED", entry["reason_codes"])
        self.assertEqual("existing-evidence-unverified", entry["decision_card"]["blocker"])

    def test_created_ticket_rejects_remote_screenshot_digest_mismatch(self) -> None:
        ledger = self.merge()
        scan = scan_fixture(self.plan)
        manifest = qh.build_manifest(self.plan, ledger, scan)
        entry = manifest["entries"][0]
        attachments = attachment_results(entry)
        attachments[0]["remote_sha256"] = "sha256:" + "f" * 64
        results = {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "ticket-results",
            "run_id": self.plan["run_id"],
            "manifest_digest": qh.document_digest(manifest),
            "results": [
                {
                    "tracking_key": entry["tracking_key"],
                    "status": "created",
                    "verified": True,
                    "url": "https://github.com/example/web-app/issues/25",
                    "external_id": "25",
                    "attachments": attachments,
                }
            ],
        }
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_ticket_results(results, self.plan["run_id"], manifest=manifest)
        self.assertEqual("TICKET_ATTACHMENT_DIGEST_MISMATCH", caught.exception.error_code)

    def test_browser_observation_source_requires_discovery_evidence(self) -> None:
        value = copy.deepcopy(self.plan)
        value["workflows"][0]["steps"][0]["source"] = {
            "kind": "browser-observation",
            "reference": "missing-discovery-evidence",
        }
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(value)
        self.assertIn("must reference discovery evidence", caught.exception.message)

        value["contract"]["discovery"] = {
            "policy": "risk-triggered",
            "status": "performed",
            "reasons": ["The gated checkout behavior was not documented."],
            "agent_id": "workflow-mapper-a",
            "observed_at": "2026-09-02T15:00:00Z",
            "browser_profile": "chrome-desktop",
            "persona": "buyer",
            "evidence": [
                {
                    "evidence_id": "missing-discovery-evidence",
                    "kind": "ui",
                    "summary": "The checkout entry state was observed in the browser.",
                    "redaction_status": "reviewed-safe",
                }
            ],
            "unknowns": [],
            "cleanup": {
                "status": "completed",
                "evidence": [
                    {
                        "evidence_id": "discovery-cleanup",
                        "kind": "ui",
                        "summary": "Discovery test data was removed.",
                        "redaction_status": "reviewed-safe",
                        }
                    ],
                    "artifacts": [],
                },
        }
        qh.validate_plan(value)

    def test_checkpoint_path_must_follow_workflow_transitions(self) -> None:
        invalid = copy.deepcopy(self.plan)
        invalid["coverage"][0]["checkpoints"][1]["via_transition_id"] = "payment-to-submit"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(invalid)
        self.assertIn("does not connect", caught.exception.message)

        repeated = copy.deepcopy(self.plan)
        repeated["workflows"][0]["transitions"].append(
            {
                "transition_id": "retry-payment",
                "from_step_id": "review-payment",
                "to_step_id": "review-payment",
                "condition": "The buyer corrects rejected synthetic payment input.",
                "unmet_behavior": "The payment step remains visible with validation guidance.",
                "source": {"kind": "requirement", "reference": "checkout-test-requirement"},
            }
        )
        repeated["coverage"][0]["checkpoints"].insert(
            2,
            {
                "checkpoint_id": "payment-retried",
                "workflow_step_id": "review-payment",
                "via_transition_id": "retry-payment",
            },
        )
        qh.validate_plan(repeated)

    def test_checkpoint_results_are_complete_ordered_and_evidence_bound(self) -> None:
        missing = copy.deepcopy(self.handoff)
        missing["executions"][0]["checkpoint_results"].pop()
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(missing, self.plan)
        self.assertIn("exactly one result", caught.exception.message)

        reordered = copy.deepcopy(self.handoff)
        reordered["executions"][0]["checkpoint_results"][0:2] = reversed(
            reordered["executions"][0]["checkpoint_results"][0:2]
        )
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(reordered, self.plan)
        self.assertIn("exact planned checkpoint order", caught.exception.message)

        unknown_evidence = copy.deepcopy(self.handoff)
        unknown_evidence["executions"][0]["checkpoint_results"][0]["evidence_ids"] = ["not-in-execution"]
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(unknown_evidence, self.plan)
        self.assertIn("outside its execution", caught.exception.message)

    def test_execution_status_is_derived_from_checkpoint_results(self) -> None:
        invalid = copy.deepcopy(self.handoff)
        invalid["executions"][0]["status"] = "pass"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(invalid, self.plan)
        self.assertIn("inconsistent with checkpoint results", caught.exception.message)

    def test_unknown_expectation_cannot_be_recorded_as_pass_or_fail(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["workflows"][0]["steps"][2]["source"] = {
            "kind": "unknown",
            "reference": "No authoritative expectation was found.",
        }
        qh.validate_plan(plan)
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(self.handoff, plan)
        self.assertIn("unknown expectation", caught.exception.message)

        decision_handoff = copy.deepcopy(self.handoff)
        decision_handoff["executions"][0]["status"] = "needs-product-decision"
        decision_handoff["executions"][0]["checkpoint_results"][2]["status"] = "needs-product-decision"
        qh.validate_handoff(decision_handoff, plan)
        ledger = qh.merge_run(plan, [("functional.json", decision_handoff)], self.triage)
        manifest = qh.build_manifest(plan, ledger, scan_fixture(plan))
        self.assertEqual("hold", manifest["entries"][0]["operation"])
        self.assertIn("G021_EXPECTATION_SOURCE_UNKNOWN", manifest["entries"][0]["reason_codes"])

    def test_finding_action_must_match_failed_workflow_step(self) -> None:
        invalid = copy.deepcopy(self.handoff)
        invalid["findings"][0]["identity"]["action_id"] = "open-checkout"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(invalid, self.plan)
        self.assertIn("failed or product-decision workflow checkpoint", caught.exception.message)

    def test_role_packets_include_relevant_workflow_graphs(self) -> None:
        packets = qh.build_role_packets(self.plan)["packets"]
        functional = next(packet for packet in packets if packet["role"] == "functional")
        self.assertEqual(["place-order"], [workflow["workflow_id"] for workflow in functional["workflows"]])

    def test_final_report_summarizes_planned_checkpoint_dispositions(self) -> None:
        ledger = self.merge()
        scan = scan_fixture(self.plan)
        manifest = qh.build_manifest(self.plan, ledger, scan)
        report, _ = qh.finalize_run(self.plan, ledger, manifest, None, scan)
        self.assertEqual(9, report["checkpoints"]["total"])
        self.assertEqual(8, report["checkpoints"]["by_disposition"]["pass"])
        self.assertEqual(1, report["checkpoints"]["by_disposition"]["fail"])
        self.assertEqual("auto", report["tickets"]["mode"])
        self.assertEqual("publishing-incomplete", report["tickets"]["status"])
        self.assertEqual("pending", report["tickets"]["findings"][0]["disposition"])
        self.assertEqual(
            "resolve-publishing-blockers",
            report["tickets"]["next_action"]["kind"],
        )

    def test_draft_final_report_requests_target_before_filing_authorization(self) -> None:
        plan = plan_fixture(mode="draft")
        qh.validate_plan(plan)
        triage = triage_fixture()
        qh.validate_triage(triage, plan)
        ledger = qh.merge_run(
            plan,
            [("functional.json", self.handoff), *self.supporting],
            triage,
        )
        manifest = qh.build_manifest(plan, ledger, None)
        report, _ = qh.finalize_run(plan, ledger, manifest, None)
        self.assertEqual("target-required", report["tickets"]["status"])
        self.assertEqual(1, report["tickets"]["by_disposition"]["drafted"])
        self.assertEqual("drafted", report["tickets"]["findings"][0]["disposition"])
        self.assertEqual(
            "select-ticket-target",
            report["tickets"]["next_action"]["kind"],
        )
        self.assertTrue(report["tickets"]["next_action"]["required"])
        self.assertIn("No external tickets were created", report["tickets"]["next_action"]["instruction"])
        self.assertIn("separate filing authorization", report["tickets"]["next_action"]["instruction"])
        preview = report["tickets"]["findings"][0]["ticket_preview"]
        self.assertEqual("markdown", preview["format"])
        self.assertEqual("unresolved", preview["provider"])
        self.assertFalse(preview["exact_for_filing"])
        self.assertIn("## Summary", preview["body"])
        self.assertIn("Environment: staging", preview["body"])
        self.assertIn("Browser/profile:", preview["body"])
        self.assertIn("### Steps to reproduce", preview["body"])
        self.assertIn("### Actual behavior", preview["body"])
        self.assertIn("## Expected Outcome", preview["body"])
        self.assertIn("**Acceptance Criteria**", preview["body"])

    def test_resolved_draft_requests_separate_authorization_for_exact_preview(self) -> None:
        plan = plan_fixture(mode="draft")
        plan["contract"]["ticketing"]["target"] = copy.deepcopy(
            self.plan["contract"]["ticketing"]["target"]
        )
        qh.validate_plan(plan)
        triage = triage_fixture()
        qh.validate_triage(triage, plan)
        ledger = qh.merge_run(
            plan,
            [("functional.json", self.handoff), *self.supporting],
            triage,
        )
        manifest = qh.build_manifest(plan, ledger, None)
        report, _ = qh.finalize_run(plan, ledger, manifest, None)
        self.assertEqual("drafts-ready", report["tickets"]["status"])
        self.assertEqual(
            "authorize-auto-publishing",
            report["tickets"]["next_action"]["kind"],
        )
        self.assertIn(
            'reply: "Create these 1 ticket in GitHub Example/Web-App."',
            report["tickets"]["next_action"]["instruction"],
        )
        preview = report["tickets"]["findings"][0]["ticket_preview"]
        self.assertEqual("github", preview["provider"])
        self.assertTrue(preview["exact_for_filing"])

    def test_incomplete_draft_is_held_without_filing_authorization(self) -> None:
        plan = plan_fixture(mode="draft")
        qh.validate_plan(plan)
        incomplete_handoff = copy.deepcopy(self.handoff)
        incomplete_handoff["findings"][0]["acceptance_criteria"] = []
        qh.validate_handoff(incomplete_handoff, plan)
        triage = triage_fixture()
        qh.validate_triage(triage, plan)
        ledger = qh.merge_run(
            plan,
            [("functional.json", incomplete_handoff), *self.supporting],
            triage,
        )

        manifest = qh.build_manifest(plan, ledger, None)
        self.assertEqual("hold", manifest["entries"][0]["operation"])
        self.assertIn("G013_ACCEPTANCE_CRITERIA_MISSING", manifest["entries"][0]["reason_codes"])

        report, exit_code = qh.finalize_run(plan, ledger, manifest, None)
        self.assertEqual("drafts-incomplete", report["tickets"]["status"])
        self.assertEqual("held", report["tickets"]["findings"][0]["disposition"])
        self.assertNotIn("ticket_preview", report["tickets"]["findings"][0])
        self.assertEqual(
            "resolve-draft-blockers",
            report["tickets"]["next_action"]["kind"],
        )
        self.assertIn(
            "no filing authorization is requested",
            report["tickets"]["next_action"]["instruction"],
        )
        self.assertEqual("incomplete", report["completion_status"])
        self.assertEqual(qh.FINAL_INCOMPLETE, exit_code)

    def test_blocked_discovery_keeps_run_incomplete(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["contract"]["discovery"] = {
            "policy": "risk-triggered",
            "status": "blocked",
            "reasons": ["The discovery account could not enter the gated payment step."],
            "agent_id": "workflow-mapper-a",
            "observed_at": "2026-09-02T15:00:00Z",
            "browser_profile": "chrome-desktop",
            "persona": "buyer",
            "evidence": [
                {
                    "evidence_id": "discovery-blocked",
                    "kind": "ui",
                    "summary": "The payment gate remained inaccessible.",
                    "redaction_status": "reviewed-safe",
                }
            ],
            "unknowns": ["The required account entitlement is unknown."],
                "cleanup": {
                    "status": "not-required",
                    "evidence": [],
                    "artifacts": [],
                    "notes": "Discovery did not mutate application data.",
                },
        }
        qh.validate_plan(plan)
        ledger = qh.merge_run(plan, [("functional.json", self.handoff), *self.supporting], self.triage)
        scan = scan_fixture(plan)
        manifest = qh.build_manifest(plan, ledger, scan)
        report, exit_code = qh.finalize_run(plan, ledger, manifest, None, scan)
        self.assertEqual(qh.FINAL_INCOMPLETE, exit_code)
        self.assertTrue(any(reason.startswith("discovery: blocked") for reason in report["incomplete_reasons"]))

    def test_consequential_mutation_requires_authorization_in_staging(self) -> None:
        value = copy.deepcopy(self.plan)
        value["contract"]["safety"]["mutation_policy"] = "authorized-consequential"
        with self.assertRaises(qh.HarnessError):
            qh.validate_plan(value)
        value["contract"]["safety"]["authorization_source"] = "explicit-user-request"
        qh.validate_plan(value)

    def test_retry_limit_rejects_more_than_one_retry(self) -> None:
        value = copy.deepcopy(self.plan)
        value["contract"]["ticketing"]["max_write_attempts"] = 3
        with self.assertRaises(qh.HarnessError):
            qh.validate_plan(value)

    def test_batch_review_mode_is_rejected(self) -> None:
        value = copy.deepcopy(self.plan)
        value["contract"]["ticketing"]["mode"] = "batch-review"
        with self.assertRaises(qh.HarnessError):
            qh.validate_plan(value)

    def test_ticket_target_is_single_provider_only(self) -> None:
        mixed = copy.deepcopy(self.plan)
        mixed["contract"]["ticketing"]["target"].update(
            {
                "organization": "example-org",
                "project": "Web Project",
                "work_item_type": "Bug",
            }
        )
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(mixed)
        self.assertIn("provider-incompatible", caught.exception.message)

        multiple = copy.deepcopy(self.plan)
        multiple["contract"]["ticketing"]["target"] = [
            copy.deepcopy(self.plan["contract"]["ticketing"]["target"]),
            {
                "target_id": "azure-main",
                "provider": "azure",
                "organization": "example-org",
                "project": "Web Project",
                "work_item_type": "Bug",
            },
        ]
        with self.assertRaises(qh.HarnessError):
            qh.validate_plan(multiple)

    def test_azure_target_rejects_noncanonical_whitespace(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["contract"]["ticketing"]["target"] = {
            "target_id": "azure-main",
            "provider": "azure",
            "organization": "example-org",
            "project": "Web Project",
            "work_item_type": "Bug ",
        }
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(plan)
        self.assertIn("canonical whitespace", caught.exception.message)

    def test_core_roles_require_owned_rows_without_waivers(self) -> None:
        value = copy.deepcopy(self.plan)
        value["coverage"] = [value["coverage"][0]]
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(value)
        self.assertIn("core specialist role", caught.exception.message)

    def test_critical_scopes_and_risk_flags_are_consistent(self) -> None:
        inconsistent = copy.deepcopy(self.plan)
        inconsistent["coverage"][0]["critical"] = False
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(inconsistent)
        self.assertIn("critical flag", caught.exception.message)

        missing = copy.deepcopy(self.plan)
        missing["coverage"][0]["critical"] = False
        missing["coverage"][0]["risk"] = "low"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_plan(missing)
        self.assertIn("critical scope", caught.exception.message)

    def test_coverage_variants_are_required_and_known(self) -> None:
        missing = copy.deepcopy(self.plan)
        missing["coverage"][0]["variants"] = {}
        with self.assertRaises(qh.HarnessError):
            qh.validate_plan(missing)
        typo = copy.deepcopy(self.plan)
        typo["coverage"][0]["variants"]["browser_profiel"] = "chrome-desktop"
        with self.assertRaises(qh.HarnessError):
            qh.validate_plan(typo)

    def test_source_role_cannot_complete_another_roles_case(self) -> None:
        value = copy.deepcopy(self.handoff)
        value["source"]["role"] = "regression"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(value, self.plan)
        self.assertIn("planned case owner", caught.exception.message)

    def test_execution_must_match_the_cases_exact_variants(self) -> None:
        alternate = copy.deepcopy(self.plan)
        alternate["contract"]["browser_profiles"].append(
            {
                "profile_id": "chrome-mobile",
                "browser": "chromium",
                "version": qh.CHROMIUM_VERSION,
                "os": {"platform": "darwin", "arch": "arm64"},
                "viewport": {"width": 390, "height": 844},
                "device_scale_factor": 2,
                "locale": "en-US",
                "timezone_id": "America/New_York",
                "color_scheme": "light",
            }
        )
        qh.validate_plan(alternate)
        invalid = copy.deepcopy(self.handoff)
        invalid["executions"][0]["browser_profile"] = "chrome-mobile"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(invalid, alternate)
        self.assertIn("planned case variant", caught.exception.message)

    def test_full_templates_show_validator_shaped_entries(self) -> None:
        plan = qh.build_template("plan", "qa-run-001")
        plan["contract"]["target"]["base_url"] = "https://staging.example.test"
        plan["contract"]["target"]["allowed_origins"] = ["https://staging.example.test"]
        qh.validate_plan(plan)
        handoff = qh.build_template("handoff", "qa-run-001")
        qh.validate_handoff(handoff, plan)
        qh.validate_triage(qh.build_template("triage", "qa-run-001"), plan)
        tracker = qh.build_template("tracker-scan", "qa-run-001")
        self.assertEqual(1, len(tracker["searches"]))
        self.assertEqual(1, len(tracker["searches"][0]["matches"]))
        tracker["searches"][0]["matches"] = []
        qh.validate_tracker_scan(tracker, plan)

    def test_keys_ignore_tracker_case_but_preserve_semantic_identity(self) -> None:
        finding = qh.finding_key(IDENTITY)
        target = self.plan["contract"]["ticketing"]["target"]
        alternate = copy.deepcopy(target)
        alternate["owner"] = target["owner"].lower()
        alternate["repo"] = target["repo"].lower()
        self.assertEqual(qh.tracking_key(target, finding), qh.tracking_key(alternate, finding))
        changed = copy.deepcopy(IDENTITY)
        changed["failure_code"] = "payment-not-submitted"
        self.assertNotEqual(finding, qh.finding_key(changed))

    def test_merge_is_order_independent_and_aggregates_observations(self) -> None:
        regression = handoff_fixture("functional-b", "functional", "b")
        qh.validate_handoff(regression, self.plan)
        first = qh.merge_run(
            self.plan,
            [("functional.json", self.handoff), ("regression.json", regression)],
            self.triage,
        )
        second = qh.merge_run(
            self.plan,
            [("regression.json", regression), ("functional.json", self.handoff)],
            self.triage,
        )
        self.assertEqual(qh.canonical_json(first), qh.canonical_json(second))
        self.assertEqual(2, first["findings"][0]["occurrence"]["attempts"])
        self.assertEqual("2/2", first["findings"][0]["occurrence"]["rate"])

    def test_merge_uses_conservative_confidence_and_reproduction(self) -> None:
        uncertain = handoff_fixture("functional-b", "functional", "b")
        uncertain["findings"][0]["confidence"] = "low"
        uncertain["findings"][0]["reproduction_mode"] = "unconfirmed"
        qh.validate_handoff(uncertain, self.plan)
        ledger = qh.merge_run(
            self.plan,
            [("functional-a.json", self.handoff), ("functional-b.json", uncertain)],
            self.triage,
        )
        self.assertEqual("low", ledger["findings"][0]["confidence"])
        self.assertEqual("unconfirmed", ledger["findings"][0]["reproduction_mode"])
        manifest = qh.build_manifest(self.plan, ledger, scan_fixture(self.plan))
        self.assertIn("G003_REPRODUCTION_INSUFFICIENT", manifest["entries"][0]["reason_codes"])

    def test_resealed_ledger_must_match_original_handoffs_and_triage(self) -> None:
        sensitive = copy.deepcopy(self.handoff)
        sensitive["findings"][0]["sensitivity"].update(
            {"classification": "security", "public_safe": False}
        )
        qh.validate_handoff(sensitive, self.plan)
        handoffs = [("functional.json", sensitive), *self.supporting]
        ledger = qh.merge_run(self.plan, handoffs, self.triage)
        tampered = copy.deepcopy(ledger)
        tampered["findings"][0]["sensitivity"].update(
            {"classification": "none", "public_safe": True, "redaction_reviewed": True}
        )
        tampered = qh.seal_artifact(tampered)
        qh.validate_ledger(tampered, self.plan)
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_canonical_ledger(tampered, self.plan, handoffs, self.triage)
        self.assertIn("canonical artifact", caught.exception.message)

    def test_ledger_rejects_missing_checkpoint_results(self) -> None:
        ledger = self.merge()
        tampered = copy.deepcopy(ledger)
        del tampered["coverage"][0]["executions"][0]["checkpoint_results"]
        tampered = qh.seal_artifact(tampered)
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_ledger(tampered, self.plan)
        self.assertIn("expected an array", caught.exception.message)

    def test_manifest_cli_rejects_resealed_ledger_not_derived_from_sources(self) -> None:
        sensitive = copy.deepcopy(self.handoff)
        sensitive["findings"][0]["sensitivity"].update(
            {"classification": "security", "public_safe": False}
        )
        handoffs = [("functional.json", sensitive), *self.supporting]
        ledger = qh.merge_run(self.plan, handoffs, self.triage)
        tampered = copy.deepcopy(ledger)
        tampered["findings"][0]["sensitivity"].update(
            {"classification": "none", "public_safe": True, "redaction_reviewed": True}
        )
        tampered = qh.seal_artifact(tampered)
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            handoff_dir = root / "handoffs"
            handoff_dir.mkdir()
            paths = {
                "plan": root / "plan.json",
                "triage": root / "triage.json",
                "ledger": root / "ledger.json",
                "manifest": root / "manifest.json",
            }
            paths["plan"].write_text(json.dumps(self.plan), encoding="utf-8")
            paths["triage"].write_text(json.dumps(self.triage), encoding="utf-8")
            paths["ledger"].write_text(json.dumps(tampered), encoding="utf-8")
            for filename, handoff in handoffs:
                (handoff_dir / filename).write_text(json.dumps(handoff), encoding="utf-8")
            error = io.StringIO()
            with contextlib.redirect_stderr(error):
                exit_code = qh.main(
                    [
                        "manifest",
                        "--plan",
                        str(paths["plan"]),
                        "--handoffs-dir",
                        str(handoff_dir),
                        "--triage",
                        str(paths["triage"]),
                        "--ledger",
                        str(paths["ledger"]),
                        "--out",
                        str(paths["manifest"]),
                    ]
                )
            self.assertEqual(qh.EXIT_VALIDATION, exit_code)
            self.assertIn("canonical artifact", error.getvalue())
            self.assertFalse(paths["manifest"].exists())

    def test_merge_rejects_attempt_id_conflict(self) -> None:
        conflicting = handoff_fixture("functional-b", "functional", "b")
        conflicting["executions"][0]["attempt_id"] = self.handoff["executions"][0]["attempt_id"]
        conflicting["findings"][0]["attempt_ids"] = [self.handoff["executions"][0]["attempt_id"]]
        conflicting["findings"][0]["observed_attempt_ids"] = [self.handoff["executions"][0]["attempt_id"]]
        qh.validate_handoff(conflicting, self.plan)
        with self.assertRaises(qh.HarnessError) as caught:
            qh.merge_run(
                self.plan,
                [("functional.json", self.handoff), ("regression.json", conflicting)],
                self.triage,
            )
        self.assertEqual(qh.EXIT_MERGE_CONFLICT, caught.exception.exit_code)

    def test_observed_finding_cannot_reference_a_passing_execution(self) -> None:
        invalid = copy.deepcopy(self.handoff)
        invalid["executions"][0]["status"] = "pass"
        for result in invalid["executions"][0]["checkpoint_results"]:
            result["status"] = "pass"
            result["observed"] = "The expected checkpoint state was observed."
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(invalid, self.plan)
        self.assertEqual(qh.EXIT_VALIDATION, caught.exception.exit_code)
        self.assertIn("status fail", caught.exception.message)

    def test_failed_execution_cannot_bypass_finding_triage(self) -> None:
        invalid = copy.deepcopy(self.handoff)
        invalid["findings"] = []
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(invalid, self.plan)
        self.assertIn("require a candidate finding", caught.exception.message)

    def test_conflicting_acceptance_criterion_ids_fail_merge(self) -> None:
        regression = handoff_fixture("functional-b", "functional", "b")
        regression["findings"][0]["acceptance_criteria"][0]["outcome"] = "A different outcome."
        qh.validate_handoff(regression, self.plan)
        with self.assertRaises(qh.HarnessError) as caught:
            qh.merge_run(
                self.plan,
                [("functional.json", self.handoff), ("regression.json", regression)],
                self.triage,
            )
        self.assertEqual(qh.EXIT_MERGE_CONFLICT, caught.exception.exit_code)

    def test_manifest_creates_when_gate_and_tracker_search_pass(self) -> None:
        ledger = self.merge()
        scan = scan_fixture(self.plan)
        qh.validate_tracker_scan(scan, self.plan)
        manifest = qh.build_manifest(self.plan, ledger, scan)
        self.assertEqual("create", manifest["entries"][0]["operation"])
        self.assertTrue(manifest["entries"][0]["eligible"])
        self.assertEqual([], manifest["entries"][0]["reason_codes"])
        body = manifest["entries"][0]["body_markdown"]
        self.assertIsNone(manifest["entries"][0]["azure_fields"])
        self.assertEqual(5, body.count("\n## ") + 1)
        for expected in (
            "Rapidly activating Place order sends two successful order submissions",
            "Base origin: https://staging.example.test",
            "Browser/profile:",
            f"version {qh.CHROMIUM_VERSION}",
            "OS darwin/arm64",
            "viewport 1440x900",
            "Persona:",
            "Role: functional",
            "Feature flags: Not recorded",
            "Test data: namespace qa-checkout",
            "Anchors: requirement: one-order-per-submit",
            "Hypothesis (not confirmed): Not recorded",
            "Cleanup: completed",
            "Affected case IDs: checkout.rapid-submit.desktop",
            "Regression scope: checkout.regression.desktop; checkout.ux.desktop",
            "Retest guidance:",
        ):
            self.assertIn(expected, body)

    def test_ticket_context_publishes_only_base_origin(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["contract"]["target"]["base_url"] = (
            "https://staging.example.test/internal/path?access_token=short-secret-123#debug"
        )
        qh.validate_plan(plan)
        ledger = qh.merge_run(
            plan,
            [("functional.json", self.handoff), *self.supporting],
            self.triage,
        )
        scan = scan_fixture(plan)
        manifest = qh.build_manifest(plan, ledger, scan)
        body = manifest["entries"][0]["body_markdown"]
        self.assertIn("Base origin: https://staging.example.test", body)
        for excluded in ("/internal/path", "access_token", "short-secret-123", "#debug"):
            self.assertNotIn(excluded, body)

    def test_scan_plan_emits_exact_provider_title_and_tracking_key(self) -> None:
        ledger = self.merge()
        scan_plan = qh.build_scan_plan(self.plan, ledger)
        expected_key = qh.tracking_key(
            self.plan["contract"]["ticketing"]["target"], qh.finding_key(IDENTITY)
        )
        self.assertEqual(expected_key, scan_plan["searches"][0]["tracking_key"])
        self.assertEqual("[Bug] Rapid checkout submission creates duplicate orders", scan_plan["searches"][0]["exact_title"])
        self.assertEqual([], scan_plan["required_provider_fields"])

    def test_requested_metadata_requires_passed_validation(self) -> None:
        for field, value in (("requested_labels", ["bug"]), ("requested_tags", ["QA"])):
            with self.subTest(field=field):
                plan = copy.deepcopy(self.plan)
                plan["contract"]["ticketing"][field] = value
                qh.validate_plan(plan)
                ledger = qh.merge_run(plan, [("functional.json", self.handoff)], self.triage)
                manifest = qh.build_manifest(plan, ledger, scan_fixture(plan))
                self.assertEqual("hold", manifest["entries"][0]["operation"])
                self.assertIn("G015_METADATA_VALIDATION_FAILED", manifest["entries"][0]["reason_codes"])

    def test_provider_field_validation_requires_exact_writable_html_fields(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["contract"]["ticketing"]["target"] = {
            "target_id": "azure-main",
            "provider": "azure",
            "organization": "example-org",
            "project": "Web Project",
            "work_item_type": "Bug",
        }
        qh.validate_plan(plan)
        scan = scan_fixture(plan)
        scan["searches"][0]["exact_title"] = "Rapid checkout submission creates duplicate orders"
        qh.validate_tracker_scan(scan, plan)

        missing = copy.deepcopy(scan)
        missing["provider_field_validation"]["observed_fields"].pop()
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_tracker_scan(missing, plan)
        self.assertIn("exact observed fields", caught.exception.message)

        read_only = copy.deepcopy(scan)
        read_only["provider_field_validation"]["observed_fields"][0]["read_only"] = True
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_tracker_scan(read_only, plan)
        self.assertIn("writable HTML fields", caught.exception.message)

        wrong_type = copy.deepcopy(scan)
        wrong_type["provider_field_validation"]["observed_fields"][0]["data_type"] = "string"
        with self.assertRaises(qh.HarnessError):
            qh.validate_tracker_scan(wrong_type, plan)

    def test_non_bug_azure_type_also_gates_required_description_field(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["contract"]["ticketing"]["target"] = {
            "target_id": "azure-main",
            "provider": "azure",
            "organization": "example-org",
            "project": "Web Project",
            "work_item_type": "Task",
        }
        qh.validate_plan(plan)
        triage = copy.deepcopy(self.triage)
        triage["decisions"][0]["ticket_target_id"] = "azure-main"
        ledger = qh.merge_run(plan, [("functional.json", self.handoff)], triage)
        scan = scan_fixture(plan, provider_fields_status="failed")
        scan["searches"][0]["exact_title"] = "Rapid checkout submission creates duplicate orders"
        manifest = qh.build_manifest(plan, ledger, scan)
        self.assertEqual(["System.Description"], qh.required_provider_fields(plan["contract"]["ticketing"]["target"]))
        self.assertEqual("hold", manifest["entries"][0]["operation"])
        self.assertIn("G022_PROVIDER_FIELD_VALIDATION_FAILED", manifest["entries"][0]["reason_codes"])

    def test_reuse_with_requested_metadata_requires_match_level_proof(self) -> None:
        for provider in ("github", "azure"):
            with self.subTest(provider=provider):
                plan = copy.deepcopy(self.plan)
                if provider == "github":
                    plan["contract"]["ticketing"]["requested_labels"] = ["bug"]
                else:
                    plan["contract"]["ticketing"]["target"] = {
                        "target_id": "azure-main",
                        "provider": "azure",
                        "organization": "example-org",
                        "project": "Web Project",
                        "work_item_type": "Bug",
                        "visibility": "private",
                        "private_route_authorized": False,
                    }
                    plan["contract"]["ticketing"]["requested_tags"] = ["QA"]
                qh.validate_plan(plan)
                triage = copy.deepcopy(self.triage)
                triage["decisions"][0]["ticket_target_id"] = plan["contract"]["ticketing"]["target"]["target_id"]
                ledger = qh.merge_run(plan, [("functional.json", self.handoff)], triage)
                key = qh.tracking_key(plan["contract"]["ticketing"]["target"], qh.finding_key(IDENTITY))
                title = (
                    "[Bug] Rapid checkout submission creates duplicate orders"
                    if provider == "github"
                    else "Rapid checkout submission creates duplicate orders"
                )
                url = (
                    "https://github.com/example/web-app/issues/17"
                    if provider == "github"
                    else "https://dev.azure.com/example-org/Web%20Project/_workitems/edit/17"
                )
                match = {
                    "url": url,
                    "external_id": "17",
                    "state": "open",
                    "title": title,
                    "key_match": True,
                    "title_match": True,
                    "observed_tracking_key": key,
                    "key_evidence": "Exact tracking-key line observed in the work item body.",
                    "screenshot_evidence_validation": "passed",
                    "screenshot_evidence": existing_screenshot_evidence(),
                }
                scan = {
                    "schema_version": qh.SCHEMA_VERSION,
                    "kind": "tracker-scan",
                    "run_id": plan["run_id"],
                    "provider_field_validation": provider_field_validation_fixture(plan),
                    "searches": [
                        {
                            "tracking_key": key,
                            "performed": True,
                            "exact_title": title,
                            "metadata_validation": "passed",
                            "matches": [match],
                        }
                    ],
                }
                manifest = qh.build_manifest(plan, ledger, scan)
                self.assertEqual("hold", manifest["entries"][0]["operation"])
                self.assertIn("G020_REUSE_METADATA_NOT_VERIFIED", manifest["entries"][0]["reason_codes"])
                match["requested_metadata_satisfied"] = True
                match["observed_metadata"] = {
                    "labels": ["bug"] if provider == "github" else [],
                    "tags": ["QA"] if provider == "azure" else [],
                }
                qh.validate_tracker_scan(scan, plan)
                manifest = qh.build_manifest(plan, ledger, scan)
                self.assertEqual("reuse", manifest["entries"][0]["operation"])

    def test_manifest_reuses_one_exact_open_match(self) -> None:
        ledger = self.merge()
        key = qh.tracking_key(self.plan["contract"]["ticketing"]["target"], qh.finding_key(IDENTITY))
        match = {
            "url": "https://github.com/example/web-app/issues/17",
            "external_id": "17",
            "state": "open",
            "title": "[Bug] Rapid checkout submission creates duplicate orders",
            "key_match": True,
            "title_match": True,
            "observed_tracking_key": key,
            "key_evidence": "Exact tracking-key line observed in the issue body.",
            "screenshot_evidence_validation": "passed",
            "screenshot_evidence": existing_screenshot_evidence(),
        }
        scan = scan_fixture(self.plan, matches=[match])
        qh.validate_tracker_scan(scan, self.plan)
        manifest = qh.build_manifest(self.plan, ledger, scan)
        self.assertEqual(key, manifest["entries"][0]["tracking_key"])
        self.assertEqual("reuse", manifest["entries"][0]["operation"])
        self.assertEqual(match["url"], manifest["entries"][0]["dedupe"]["matched_url"])
        self.assertEqual(key, manifest["entries"][0]["dedupe"]["matched_observed_tracking_key"])

        mismatched = copy.deepcopy(scan)
        mismatched["searches"][0]["matches"][0]["screenshot_evidence"][0]["remote_sha256"] = (
            "sha256:" + "8" * 64
        )
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_tracker_scan(mismatched, self.plan)
        self.assertIn("remote digest", caught.exception.message)

    def test_bare_or_mismatched_tracker_key_claim_cannot_reuse(self) -> None:
        key = qh.tracking_key(self.plan["contract"]["ticketing"]["target"], qh.finding_key(IDENTITY))
        match = {
            "url": "https://github.com/example/web-app/issues/17",
            "external_id": "17",
            "state": "open",
            "title": "[Bug] Rapid checkout submission creates duplicate orders",
            "key_match": True,
            "title_match": True,
            "observed_tracking_key": "qa-v1-000000000000000000000000",
            "key_evidence": "A different tracking-key line was observed.",
            "screenshot_evidence_validation": "passed",
            "screenshot_evidence": existing_screenshot_evidence(),
        }
        scan = scan_fixture(self.plan, matches=[match])
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_tracker_scan(scan, self.plan)
        self.assertIn("observed tracking key", caught.exception.message)
        match.pop("observed_tracking_key")
        with self.assertRaises(qh.HarnessError):
            qh.validate_tracker_scan(scan, self.plan)
        self.assertNotEqual(key, "qa-v1-000000000000000000000000")

    def test_missing_search_holds_auto_ticket(self) -> None:
        manifest = qh.build_manifest(self.plan, self.merge(), None)
        self.assertEqual("hold", manifest["entries"][0]["operation"])
        self.assertIn("G009_TRACKER_SEARCH_MISSING", manifest["entries"][0]["reason_codes"])

    def test_unresolved_draft_keeps_complete_provider_neutral_body(self) -> None:
        plan = plan_fixture(mode="draft")
        qh.validate_plan(plan)
        triage = triage_fixture()
        qh.validate_triage(triage, plan)
        ledger = qh.merge_run(plan, [("functional.json", self.handoff)], triage)
        manifest = qh.build_manifest(plan, ledger, None)
        entry = manifest["entries"][0]
        self.assertEqual("draft", entry["operation"])
        self.assertIsNotNone(entry["body_markdown"])
        self.assertIn("## Expected Outcome", entry["body_markdown"])
        qh.validate_manifest(manifest, plan, ledger, None)

    def test_untriaged_draft_cannot_finalize_complete(self) -> None:
        plan = plan_fixture(mode="draft")
        qh.validate_plan(plan)
        ledger = qh.merge_run(plan, [("functional.json", self.handoff)], None)
        manifest = qh.build_manifest(plan, ledger, None)
        report, exit_code = qh.finalize_run(plan, ledger, manifest, None)
        self.assertEqual("incomplete", report["completion_status"])
        self.assertEqual(qh.FINAL_INCOMPLETE, exit_code)
        self.assertTrue(any("Lead triage" in reason for reason in report["incomplete_reasons"]))

    def test_ticketing_off_does_not_emit_a_ticket_formatted_body(self) -> None:
        plan = plan_fixture(mode="off")
        plan["contract"]["ticketing"]["target"] = copy.deepcopy(
            self.plan["contract"]["ticketing"]["target"]
        )
        qh.validate_plan(plan)
        ledger = qh.merge_run(plan, [("functional.json", self.handoff)], self.triage)
        manifest = qh.build_manifest(plan, ledger, None)
        entry = manifest["entries"][0]
        self.assertEqual("suppress", entry["operation"])
        self.assertIsNone(entry["body_markdown"])
        self.assertIsNone(entry["body_html"])
        qh.validate_manifest(manifest, plan, ledger, None)
        report, _ = qh.finalize_run(plan, ledger, manifest, None)
        self.assertEqual("ticketing-off", report["tickets"]["status"])
        self.assertEqual("suppressed", report["tickets"]["findings"][0]["disposition"])
        self.assertEqual("choose-ticket-policy", report["tickets"]["next_action"]["kind"])

    def test_secret_in_step_is_rejected_before_merge(self) -> None:
        handoff = copy.deepcopy(self.handoff)
        handoff["findings"][0]["steps"][1]["action"] = (
            "Paste ghp_abcdefghijklmnopqrstuvwxyz1234567890 then ## Injected Heading"
        )
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(handoff, self.plan)
        self.assertEqual(qh.EXIT_VALIDATION, caught.exception.exit_code)
        self.assertIn("secret-like", caught.exception.message)

    def test_title_only_match_holds_instead_of_creating(self) -> None:
        match = {
            "url": "https://github.com/example/web-app/issues/16",
            "external_id": "16",
            "state": "open",
            "title": "[Bug] Rapid checkout submission creates duplicate orders",
            "key_match": False,
            "title_match": True,
            "observed_tracking_key": None,
            "key_evidence": None,
            "screenshot_evidence_validation": "passed",
            "screenshot_evidence": existing_screenshot_evidence(),
        }
        manifest = qh.build_manifest(self.plan, self.merge(), scan_fixture(self.plan, matches=[match]))
        self.assertEqual("hold", manifest["entries"][0]["operation"])
        self.assertIn("G017_TITLE_ONLY_MATCH_REVIEW_REQUIRED", manifest["entries"][0]["reason_codes"])

    def test_new_ticket_limit_holds_overflow(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["contract"]["ticketing"]["max_new_tickets"] = 0
        qh.validate_plan(plan)
        ledger = qh.merge_run(plan, [("functional.json", self.handoff)], self.triage)
        manifest = qh.build_manifest(plan, ledger, scan_fixture(plan))
        self.assertEqual("hold", manifest["entries"][0]["operation"])
        self.assertIn("G016_NEW_TICKET_LIMIT_REACHED", manifest["entries"][0]["reason_codes"])
        self.assertEqual(2, manifest["entries"][0]["retry_policy"]["max_write_attempts"])

    def test_record_ticket_is_idempotent_and_conflicting_change_fails(self) -> None:
        ledger = self.merge()
        scan = scan_fixture(self.plan)
        manifest = qh.build_manifest(self.plan, ledger, scan)
        key = manifest["entries"][0]["tracking_key"]
        record = {
            "tracking_key": key,
            "status": "created",
            "verified": True,
            "url": "https://github.com/example/web-app/issues/18",
            "external_id": "18",
            "attachments": attachment_results(manifest["entries"][0]),
        }
        results, operation = qh.record_ticket_result(self.plan, ledger, manifest, scan, None, record)
        self.assertEqual("created", operation)
        unchanged, operation = qh.record_ticket_result(self.plan, ledger, manifest, scan, results, copy.deepcopy(record))
        self.assertEqual("unchanged", operation)
        self.assertEqual(results, unchanged)
        conflict = copy.deepcopy(record)
        conflict["external_id"] = "19"
        conflict["url"] = "https://github.com/example/web-app/issues/19"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.record_ticket_result(self.plan, ledger, manifest, scan, results, conflict)
        self.assertEqual(qh.EXIT_TICKET_CONFLICT, caught.exception.exit_code)

    def test_hold_manifest_entry_cannot_be_recorded_as_created(self) -> None:
        manifest = qh.build_manifest(self.plan, self.merge(), None)
        entry = manifest["entries"][0]
        self.assertEqual("hold", entry["operation"])
        invalid = {
            "tracking_key": entry["tracking_key"],
            "status": "created",
            "verified": True,
            "url": "https://github.com/example/web-app/issues/99",
            "external_id": "99",
        }
        with self.assertRaises(qh.HarnessError) as caught:
            qh.record_ticket_result(self.plan, self.merge(), manifest, None, None, invalid)
        self.assertEqual(qh.EXIT_TICKET_CONFLICT, caught.exception.exit_code)
        self.assertEqual("TICKET_OPERATION_RESULT_MISMATCH", caught.exception.error_code)

    def test_fabricated_create_manifest_is_rejected(self) -> None:
        ledger = self.merge()
        scan = scan_fixture(self.plan)
        legitimate = qh.build_manifest(self.plan, ledger, scan)
        entry = copy.deepcopy(legitimate["entries"][0])
        fabricated = {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "ticket-manifest",
            "run_id": self.plan["run_id"],
            "mode": "auto",
            "target": copy.deepcopy(self.plan["contract"]["ticketing"]["target"]),
            "entries": [entry],
            "counts": {"create": 1, "reuse": 0, "draft": 0, "hold": 0, "suppress": 0},
        }
        record = {
            "tracking_key": entry["tracking_key"],
            "status": "created",
            "verified": True,
            "url": "https://github.com/example/web-app/issues/101",
            "external_id": "101",
        }
        with self.assertRaises(qh.HarnessError) as caught:
            qh.record_ticket_result(self.plan, ledger, fabricated, scan, None, record)
        self.assertEqual(qh.EXIT_VALIDATION, caught.exception.exit_code)

    def test_modified_and_resealed_manifest_fails_canonical_rederivation(self) -> None:
        ledger = self.merge()
        scan = scan_fixture(self.plan)
        manifest = qh.build_manifest(self.plan, ledger, scan)
        tampered = copy.deepcopy(manifest)
        tampered["entries"][0]["operation"] = "hold"
        tampered["entries"][0]["eligible"] = False
        tampered["entries"][0]["reason_codes"] = ["fabricated"]
        tampered["counts"] = {"create": 0, "reuse": 0, "draft": 0, "hold": 1, "suppress": 0}
        tampered = qh.seal_artifact(tampered)
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_manifest(tampered, self.plan, ledger, scan)
        self.assertEqual(qh.EXIT_VALIDATION, caught.exception.exit_code)
        self.assertIn("canonical artifact", caught.exception.message)

    def test_manifest_rejects_wrong_plan_and_ledger_bindings(self) -> None:
        ledger = self.merge()
        scan = scan_fixture(self.plan)
        manifest = qh.build_manifest(self.plan, ledger, scan)
        wrong_plan = copy.deepcopy(self.plan)
        wrong_plan["contract"]["target"]["build_ref"] = "git:different"
        qh.validate_plan(wrong_plan)
        with self.assertRaises(qh.HarnessError):
            qh.validate_manifest(manifest, wrong_plan, ledger, scan)

        wrong_ledger = copy.deepcopy(ledger)
        wrong_ledger["cleanup"][0]["notes"] = "Different but structurally valid cleanup note."
        wrong_ledger = qh.seal_artifact(wrong_ledger)
        qh.validate_ledger(wrong_ledger, self.plan)
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_manifest(manifest, self.plan, wrong_ledger, scan)
        self.assertIn("different ledger", caught.exception.message)

    def test_azure_manifest_uses_six_escaped_html_h2_sections(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["contract"]["ticketing"]["target"] = {
            "target_id": "azure-main",
            "provider": "azure",
            "organization": "example-org",
            "project": "Web Project",
            "work_item_type": "Bug",
            "visibility": "private",
            "private_route_authorized": False,
        }
        qh.validate_plan(plan)
        handoff = copy.deepcopy(self.handoff)
        handoff["findings"][0]["steps"][1]["action"] = "Activate Place order <twice> & inspect."
        qh.validate_handoff(handoff, plan)
        triage = triage_fixture()
        triage["decisions"][0]["ticket_target_id"] = "azure-main"
        qh.validate_triage(triage, plan)
        ledger = qh.merge_run(plan, [("functional.json", handoff)], triage)
        scan_plan = qh.build_scan_plan(plan, ledger)
        self.assertEqual(
            [
                "System.Description",
                "Microsoft.VSTS.TCM.ReproSteps",
                "Microsoft.VSTS.TCM.SystemInfo",
            ],
            scan_plan["required_provider_fields"],
        )
        key = qh.tracking_key(plan["contract"]["ticketing"]["target"], qh.finding_key(IDENTITY))
        scan = {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "tracker-scan",
            "run_id": plan["run_id"],
            "provider_field_validation": provider_field_validation_fixture(plan),
            "searches": [
                {
                    "tracking_key": key,
                    "performed": True,
                    "exact_title": "Rapid checkout submission creates duplicate orders",
                    "metadata_validation": "passed",
                    "matches": [],
                }
            ],
        }
        qh.validate_tracker_scan(scan, plan)
        manifest = qh.build_manifest(plan, ledger, scan)
        qh.validate_manifest(manifest, plan, ledger, scan)
        entry = manifest["entries"][0]
        self.assertIsNone(entry["body_markdown"])
        self.assertEqual(6, entry["body_html"].count("<h2>"))
        self.assertIn("<h2>Acceptance Criteria</h2>", entry["body_html"])
        self.assertNotIn("<twice>", entry["body_html"])
        self.assertIn("&lt;twice&gt; &amp; inspect", entry["body_html"])
        for expected in (
            "Base origin: https://staging.example.test",
            "Browser/profile:",
            f"version {qh.CHROMIUM_VERSION}",
            "OS darwin/arm64",
            "viewport 1440x900",
            "Persona:",
            "Role: functional",
            "Feature flags: Not recorded",
            "Test data: namespace qa-checkout",
            "Anchors: requirement: one-order-per-submit",
            "Hypothesis (not confirmed): Not recorded",
            "Cleanup: completed",
            "Regression scope: checkout.regression.desktop; checkout.ux.desktop",
            "Retest guidance:",
            "Rapidly activating Place order sends two successful order submissions",
        ):
            self.assertIn(expected, entry["body_html"])
        azure_fields = entry["azure_fields"]
        self.assertEqual(
            {
                "System.Description",
                "Microsoft.VSTS.TCM.ReproSteps",
                "Microsoft.VSTS.TCM.SystemInfo",
            },
            set(azure_fields),
        )
        self.assertEqual(entry["body_html"], azure_fields["System.Description"])
        repro_steps = azure_fields["Microsoft.VSTS.TCM.ReproSteps"]
        for expected in (
            "<h3>Detailed finding</h3>",
            "<h3>Preconditions</h3>",
            "<h3>Steps to reproduce</h3>",
            "<h3>Evidence</h3>",
            "<h3>Acceptance criteria</h3>",
            "<h3>Actual behavior</h3>",
            "<h3>Expected results</h3>",
            "&lt;twice&gt; &amp; inspect",
            "At most one order is created.",
        ):
            self.assertIn(expected, repro_steps)
        self.assertTrue(repro_steps.endswith("</ul>"))
        self.assertGreater(
            repro_steps.rfind("<h3>Expected results</h3>"),
            repro_steps.rfind("<h3>Actual behavior</h3>"),
        )
        system_info = azure_fields["Microsoft.VSTS.TCM.SystemInfo"]
        for expected in (
            "<h3>Test environment</h3>",
            "Base origin: https://staging.example.test",
            "Environment: staging",
            "Build: git:abc123",
            "OS darwin/arm64",
            "viewport 1440x900",
        ):
            self.assertIn(expected, system_info)
        results = {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "ticket-results",
            "run_id": plan["run_id"],
            "manifest_digest": qh.document_digest(manifest),
            "results": [
                {
                    "tracking_key": entry["tracking_key"],
                    "status": "created",
                    "verified": True,
                    "url": "https://dev.azure.com/example-org/Web%20Project/_workitems/edit/17",
                    "external_id": "17",
                    "attachments": attachment_results(entry),
                    "verified_fields": [
                        {
                            "reference_name": reference_name,
                            "content_digest": qh.document_digest(content),
                        }
                        for reference_name, content in sorted(azure_fields.items())
                    ],
                    "field_verification_evidence": (
                        "Azure Work Item Get returned all mapped fields after creation."
                    ),
                }
            ],
        }
        missing_readback = copy.deepcopy(results)
        del missing_readback["results"][0]["verified_fields"]
        del missing_readback["results"][0]["field_verification_evidence"]
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_ticket_results(
                missing_readback,
                plan["run_id"],
                expected_manifest_digest=qh.document_digest(manifest),
                manifest=manifest,
            )
        self.assertEqual("TICKET_FIELD_VERIFICATION_MISMATCH", caught.exception.error_code)

        wrong_digest = copy.deepcopy(results)
        wrong_digest["results"][0]["verified_fields"][0]["content_digest"] = (
            "sha256:" + "0" * 64
        )
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_ticket_results(
                wrong_digest,
                plan["run_id"],
                expected_manifest_digest=qh.document_digest(manifest),
                manifest=manifest,
            )
        self.assertEqual("TICKET_FIELD_VERIFICATION_MISMATCH", caught.exception.error_code)

        qh.validate_ticket_results(
            results,
            plan["run_id"],
            expected_manifest_digest=qh.document_digest(manifest),
            manifest=manifest,
        )

    def test_azure_bug_field_mapping_must_be_validated_before_create(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["contract"]["ticketing"]["target"] = {
            "target_id": "azure-main",
            "provider": "azure",
            "organization": "example-org",
            "project": "Web Project",
            "work_item_type": "Bug",
            "visibility": "private",
            "private_route_authorized": False,
        }
        qh.validate_plan(plan)
        triage = copy.deepcopy(self.triage)
        triage["decisions"][0]["ticket_target_id"] = "azure-main"
        ledger = qh.merge_run(plan, [("functional.json", self.handoff)], triage)
        scan = scan_fixture(plan, provider_fields_status="failed")
        scan["searches"][0]["exact_title"] = "Rapid checkout submission creates duplicate orders"
        manifest = qh.build_manifest(plan, ledger, scan)
        self.assertEqual("hold", manifest["entries"][0]["operation"])
        self.assertIn("G022_PROVIDER_FIELD_VALIDATION_FAILED", manifest["entries"][0]["reason_codes"])

    def test_verified_field_cli_arguments_are_strict_and_deterministic(self) -> None:
        first = qh.document_digest("first")
        second = qh.document_digest("second")
        parsed = qh.parse_verified_field_arguments(
            [f"System.Description={second}", f"Microsoft.VSTS.TCM.ReproSteps={first}"]
        )
        self.assertEqual(
            ["Microsoft.VSTS.TCM.ReproSteps", "System.Description"],
            [item["reference_name"] for item in parsed],
        )
        for invalid in (["System.Description"], ["System.Description=sha256:nope"]):
            with self.subTest(invalid=invalid):
                with self.assertRaises(qh.HarnessError) as caught:
                    qh.parse_verified_field_arguments(invalid)
                self.assertEqual(qh.EXIT_USAGE, caught.exception.exit_code)
        with self.assertRaises(qh.HarnessError):
            qh.parse_verified_field_arguments(
                [f"System.Description={first}", f"System.Description={second}"]
            )

    def test_reuse_manifest_entry_cannot_be_recorded_as_created(self) -> None:
        key = qh.tracking_key(self.plan["contract"]["ticketing"]["target"], qh.finding_key(IDENTITY))
        match = {
            "url": "https://github.com/example/web-app/issues/17",
            "external_id": "17",
            "state": "open",
            "title": "[Bug] Rapid checkout submission creates duplicate orders",
            "key_match": True,
            "title_match": True,
            "observed_tracking_key": key,
            "key_evidence": "Exact tracking-key line observed in the issue body.",
            "screenshot_evidence_validation": "passed",
            "screenshot_evidence": existing_screenshot_evidence(),
        }
        manifest = qh.build_manifest(self.plan, self.merge(), scan_fixture(self.plan, matches=[match]))
        invalid = {
            "tracking_key": key,
            "status": "created",
            "verified": True,
            "url": match["url"],
            "external_id": match["external_id"],
        }
        with self.assertRaises(qh.HarnessError) as caught:
            qh.record_ticket_result(self.plan, self.merge(), manifest, scan_fixture(self.plan, matches=[match]), None, invalid)
        self.assertEqual("TICKET_OPERATION_RESULT_MISMATCH", caught.exception.error_code)

    def test_reuse_result_must_match_dedupe_url_and_id(self) -> None:
        key = qh.tracking_key(self.plan["contract"]["ticketing"]["target"], qh.finding_key(IDENTITY))
        match = {
            "url": "https://github.com/example/web-app/issues/17",
            "external_id": "17",
            "state": "open",
            "title": "[Bug] Rapid checkout submission creates duplicate orders",
            "key_match": True,
            "title_match": True,
            "observed_tracking_key": key,
            "key_evidence": "Exact tracking-key line observed in the issue body.",
            "screenshot_evidence_validation": "passed",
            "screenshot_evidence": existing_screenshot_evidence(),
        }
        ledger = self.merge()
        manifest = qh.build_manifest(self.plan, ledger, scan_fixture(self.plan, matches=[match]))
        invalid = {
            "tracking_key": key,
            "status": "reused",
            "verified": True,
            "url": "https://evil.example/issues/17",
            "external_id": "17",
        }
        with self.assertRaises(qh.HarnessError) as caught:
            qh.record_ticket_result(self.plan, ledger, manifest, scan_fixture(self.plan, matches=[match]), None, invalid)
        self.assertEqual("REUSE_RESULT_MISMATCH", caught.exception.error_code)

    def test_finalize_revalidates_result_operation_destination_and_verification(self) -> None:
        ledger = self.merge()
        scan = scan_fixture(self.plan)
        manifest = qh.build_manifest(self.plan, ledger, scan)
        entry = manifest["entries"][0]
        base = {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "ticket-results",
            "run_id": self.plan["run_id"],
            "manifest_digest": qh.document_digest(manifest),
        }
        evil = {
            **base,
            "results": [
                {
                    "tracking_key": entry["tracking_key"],
                    "status": "created",
                    "verified": True,
                    "url": "https://evil.example/example/web-app/issues/55",
                    "external_id": "55",
                }
            ],
        }
        with self.assertRaises(qh.HarnessError) as caught:
            qh.finalize_run(self.plan, ledger, manifest, evil, scan)
        self.assertEqual("TICKET_DESTINATION_MISMATCH", caught.exception.error_code)
        wrong_operation = copy.deepcopy(evil)
        wrong_operation["results"][0].update(
            {
                "status": "reused",
                "url": "https://github.com/example/web-app/issues/55",
            }
        )
        with self.assertRaises(qh.HarnessError) as caught:
            qh.finalize_run(self.plan, ledger, manifest, wrong_operation, scan)
        self.assertEqual("TICKET_OPERATION_RESULT_MISMATCH", caught.exception.error_code)
        unverified = copy.deepcopy(evil)
        unverified["results"][0].update(
            {"verified": False, "url": "https://github.com/example/web-app/issues/55"}
        )
        with self.assertRaises(qh.HarnessError) as caught:
            qh.finalize_run(self.plan, ledger, manifest, unverified, scan)
        self.assertEqual("TICKET_VERIFICATION_MISMATCH", caught.exception.error_code)

    def test_azure_ticket_url_decodes_project_and_requires_exact_route(self) -> None:
        target = {
            "target_id": "azure-main",
            "provider": "azure",
            "organization": "example-org",
            "project": "Web Project",
            "work_item_type": "Bug",
        }
        self.assertTrue(
            qh.ticket_url_matches_target(
                "https://dev.azure.com/example-org/Web%20Project/_workitems/edit/17",
                "17",
                target,
            )
        )
        self.assertFalse(
            qh.ticket_url_matches_target(
                "https://dev.azure.com/example-org/Web%20Project/17/_workitems/edit/99",
                "17",
                target,
            )
        )

    def test_ticket_urls_reject_authority_path_and_unicode_id_confusion(self) -> None:
        github = self.plan["contract"]["ticketing"]["target"]
        invalid_github = [
            ("https://github.com:444/example/web-app/issues/17", "17"),
            ("https://github.com:invalid/example/web-app/issues/17", "17"),
            ("https://user@github.com/example/web-app/issues/17", "17"),
            ("https://github.com/example//web-app/issues/17", "17"),
            ("https://github.com/example/web-app/issues/17?verified=true", "17"),
            ("https://github.com/example/web-app/issues/１７", "１７"),
        ]
        for url, external_id in invalid_github:
            with self.subTest(url=url):
                self.assertFalse(qh.ticket_url_matches_target(url, external_id, github))

        azure = {
            "target_id": "azure-main",
            "provider": "azure",
            "organization": "example-org",
            "project": "Web Project",
            "work_item_type": "Bug",
        }
        for url in (
            "https://dev.azure.com:444/example-org/Web%20Project/_workitems/edit/17",
            "https://user@dev.azure.com/example-org/Web%20Project/_workitems/edit/17",
            "https://dev.azure.com/example-org//Web%20Project/_workitems/edit/17",
        ):
            with self.subTest(url=url):
                self.assertFalse(qh.ticket_url_matches_target(url, "17", azure))

    def test_api_key_headers_are_rejected_before_merge(self) -> None:
        for header in (
            "x-api-key: ABCDEFGHIJKLMNOP",
            "API-Key: abcdefghijklmnop",
        ):
            handoff = copy.deepcopy(self.handoff)
            handoff["executions"][0]["notes"] = header
            with self.subTest(header=header), self.assertRaises(qh.HarnessError) as caught:
                qh.validate_handoff(handoff, self.plan)
            self.assertIn("secret-like value", caught.exception.message)

    def test_shell_unsafe_ticket_arguments_are_rejected(self) -> None:
        unsafe_target = copy.deepcopy(self.plan)
        unsafe_target["contract"]["ticketing"]["target"]["owner"] = "Example$(unsafe)"
        with self.assertRaises(qh.HarnessError):
            qh.validate_plan(unsafe_target)

        unsafe_label = copy.deepcopy(self.plan)
        unsafe_label["contract"]["ticketing"]["requested_labels"] = ["qa`unsafe`"]
        with self.assertRaises(qh.HarnessError):
            qh.validate_plan(unsafe_label)

        unsafe_candidate = copy.deepcopy(self.handoff)
        unsafe_candidate["findings"][0]["title"] = "Checkout $(unsafe)"
        with self.assertRaises(qh.HarnessError):
            qh.validate_handoff(unsafe_candidate, self.plan)

        unsafe_triage = copy.deepcopy(self.triage)
        unsafe_triage["decisions"][0]["canonical_title"] = "Checkout `unsafe`"
        with self.assertRaises(qh.HarnessError):
            qh.validate_triage(unsafe_triage, self.plan)

    def test_finding_requires_a_detailed_description(self) -> None:
        for replacement in (None, "   "):
            with self.subTest(replacement=replacement):
                handoff = copy.deepcopy(self.handoff)
                if replacement is None:
                    del handoff["findings"][0]["description"]
                else:
                    handoff["findings"][0]["description"] = replacement
                with self.assertRaises(qh.HarnessError):
                    qh.validate_handoff(handoff, self.plan)

    def test_cleanup_inventory_discards_current_run_drafts_and_protects_other_state(self) -> None:
        qh.validate_handoff(self.handoff, self.plan)
        ledger = self.merge()
        artifact = ledger["cleanup"][0]["artifacts"][0]
        self.assertEqual("application-draft", artifact["kind"])
        self.assertEqual("discarded", artifact["disposition"])

        retained_without_authority = copy.deepcopy(self.handoff)
        retained_without_authority["cleanup"]["artifacts"][0]["disposition"] = "retained"
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(retained_without_authority, self.plan)
        self.assertIn("retention_basis", caught.exception.message)

        deletes_preexisting = copy.deepcopy(self.handoff)
        deletes_preexisting["cleanup"]["artifacts"][0]["ownership"] = "pre-existing"
        deletes_preexisting["cleanup"]["artifacts"][0]["disposition"] = "deleted"
        deletes_preexisting["cleanup"]["artifacts"][0]["reason"] = "Present before QA."
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(deletes_preexisting, self.plan)
        self.assertIn("must not be deleted", caught.exception.message)

    def test_discovery_cleanup_artifacts_are_included_in_final_inventory(self) -> None:
        plan = plan_fixture(mode="draft")
        plan["contract"]["discovery"] = {
            "policy": "risk-triggered",
            "status": "performed",
            "reasons": ["The authoring workflow was stateful and gated."],
            "agent_id": "workflow-mapper-a",
            "observed_at": "2026-09-02T15:00:00Z",
            "browser_profile": "chrome-desktop",
            "persona": "buyer",
            "evidence": [
                {
                    "evidence_id": "discovery-map",
                    "kind": "ui",
                    "summary": "The gated workflow was mapped.",
                    "redaction_status": "reviewed-safe",
                }
            ],
            "unknowns": [],
            "cleanup": {
                "status": "completed",
                "evidence": [
                    {
                        "evidence_id": "discovery-retention",
                        "kind": "ui",
                        "summary": "The retained draft was identified for focused investigation.",
                        "redaction_status": "reviewed-safe",
                    }
                ],
                "artifacts": [
                    {
                        "artifact_id": "discovery-functional-spec-draft",
                        "kind": "application-draft",
                        "ownership": "current-run",
                        "disposition": "retained",
                        "evidence_ids": ["discovery-retention"],
                        "reason": "Required to investigate the observed state transition.",
                        "retention_basis": "documented-investigation",
                    }
                ],
                "notes": "One current-run draft is retained for the recorded investigation.",
            },
        }
        qh.validate_plan(plan)
        triage = triage_fixture()
        qh.validate_triage(triage, plan)
        ledger = qh.merge_run(
            plan,
            [("functional.json", self.handoff), *self.supporting],
            triage,
        )
        manifest = qh.build_manifest(plan, ledger, None)

        report, _ = qh.finalize_run(plan, ledger, manifest, None)
        retained = next(
            artifact
            for artifact in report["cleanup"]["artifacts"]
            if artifact["artifact_id"] == "discovery-functional-spec-draft"
        )
        self.assertEqual("discovery", retained["phase"])
        self.assertEqual("workflow-mapper-a", retained["agent_id"])
        self.assertEqual("retained", retained["disposition"])
        self.assertEqual(3, report["cleanup"]["artifacts_total"])
        self.assertEqual(1, report["cleanup"]["by_disposition"]["retained"])
        self.assertTrue(
            any(
                "workflow-mapper-a/discovery-functional-spec-draft: retained by documented-investigation"
                in risk
                for risk in report["residual_risk"]
            )
        )

    def test_pending_discovery_cleanup_keeps_final_cleanup_incomplete(self) -> None:
        plan = plan_fixture(mode="draft")
        plan["contract"]["discovery"] = {
            "policy": "risk-triggered",
            "status": "performed",
            "reasons": ["The authoring workflow was stateful and gated."],
            "agent_id": "workflow-mapper-a",
            "observed_at": "2026-09-02T15:00:00Z",
            "browser_profile": "chrome-desktop",
            "persona": "buyer",
            "evidence": [
                {
                    "evidence_id": "discovery-map",
                    "kind": "ui",
                    "summary": "The gated workflow was mapped.",
                    "redaction_status": "reviewed-safe",
                }
            ],
            "unknowns": [],
            "cleanup": {
                "status": "pending",
                "evidence": [],
                "artifacts": [
                    {
                        "artifact_id": "discovery-unsaved-draft",
                        "kind": "application-draft",
                        "ownership": "current-run",
                        "disposition": "not-touched",
                        "evidence_ids": [],
                        "reason": "The discard confirmation is still pending.",
                    }
                ],
                "notes": "The current-run draft still needs to be discarded.",
            },
        }
        qh.validate_plan(plan)
        triage = triage_fixture()
        qh.validate_triage(triage, plan)
        ledger = qh.merge_run(
            plan,
            [("functional.json", self.handoff), *self.supporting],
            triage,
        )
        manifest = qh.build_manifest(plan, ledger, None)

        report, exit_code = qh.finalize_run(plan, ledger, manifest, None)
        self.assertEqual("incomplete", report["cleanup"]["status"])
        self.assertIn("discovery: cleanup pending", report["incomplete_reasons"])
        self.assertEqual(qh.FINAL_INCOMPLETE, exit_code)

    def test_zero_defect_run_requires_run_level_cleanup_evidence(self) -> None:
        pending = copy.deepcopy(self.handoff)
        pending["executions"][0]["status"] = "pass"
        for result in pending["executions"][0]["checkpoint_results"]:
            result["status"] = "pass"
            result["observed"] = "The expected checkpoint state was observed."
        pending["findings"] = []
        pending["cleanup"] = {
            "status": "pending",
            "evidence": [],
            "artifacts": [
                {
                    "artifact_id": "synthetic-checkout-record",
                    "kind": "test-record",
                    "ownership": "current-run",
                    "disposition": "not-touched",
                    "evidence_ids": [],
                    "reason": "Synthetic checkout data still needs removal.",
                }
            ],
            "notes": "Synthetic checkout data still needs removal.",
        }
        qh.validate_handoff(pending, self.plan)
        ledger = qh.merge_run(self.plan, [("functional.json", pending), *self.supporting], None)
        manifest = qh.build_manifest(self.plan, ledger, None)
        report, exit_code = qh.finalize_run(self.plan, ledger, manifest, None)
        self.assertEqual("incomplete", report["completion_status"])
        self.assertEqual(qh.FINAL_INCOMPLETE, exit_code)
        self.assertIn("functional-a: cleanup pending", report["incomplete_reasons"])

        complete = copy.deepcopy(pending)
        complete["cleanup"] = copy.deepcopy(self.handoff["cleanup"])
        qh.validate_handoff(complete, self.plan)
        ledger = qh.merge_run(self.plan, [("functional.json", complete), *self.supporting], None)
        manifest = qh.build_manifest(self.plan, ledger, None)
        report, exit_code = qh.finalize_run(self.plan, ledger, manifest, None)
        self.assertEqual("complete", report["completion_status"])
        self.assertEqual("pass", report["verdict"])
        self.assertEqual(qh.FINAL_PASS, exit_code)

    def test_all_blocked_noncritical_run_without_browser_evidence_is_incomplete(self) -> None:
        plan = plan_fixture(mode="off")
        plan["contract"]["scope"][0]["critical"] = False
        for case in plan["coverage"]:
            case["critical"] = False
            case["risk"] = "low"
            case.pop("capture_spec_id")
        plan["contract"]["capture"] = {"screenshots": "not-required"}
        qh.validate_plan(plan)
        source_handoffs = [("functional.json", self.handoff), *self.supporting]
        blocked_handoffs = []
        for index, (filename, source) in enumerate(source_handoffs, start=1):
            handoff = copy.deepcopy(source)
            handoff.pop("capture_indexes")
            handoff["findings"] = []
            handoff["executions"][0]["status"] = "blocked"
            handoff["executions"][0]["blocked_reason"] = "Interactive browser capability is unavailable."
            handoff["executions"][0].pop("capture_index_digests")
            handoff["executions"][0]["evidence"] = [
                {
                    "evidence_id": f"blocked-{index}-text",
                    "kind": "text",
                    "summary": "Browser launch was attempted but unavailable.",
                    "redaction_status": "reviewed-safe",
                }
            ]
            handoff["executions"][0]["checkpoint_results"] = [
                {
                    "checkpoint_id": checkpoint["checkpoint_id"],
                    "status": "blocked",
                    "observed": "The browser could not be launched for this checkpoint.",
                    "evidence_ids": [f"blocked-{index}-text"],
                    "reason": "Interactive browser capability is unavailable.",
                }
                for checkpoint in next(
                    case
                    for case in plan["coverage"]
                    if case["case_id"] == handoff["executions"][0]["case_id"]
                )["checkpoints"]
            ]
            handoff["cleanup"] = {
                "status": "not-required",
                "evidence": [],
                "artifacts": [],
                "notes": "No application mutation occurred.",
            }
            qh.validate_handoff(handoff, plan)
            blocked_handoffs.append((filename, handoff))
        ledger = qh.merge_run(plan, blocked_handoffs, None)
        manifest = qh.build_manifest(plan, ledger, None)
        report, exit_code = qh.finalize_run(plan, ledger, manifest, None)
        self.assertEqual("incomplete", report["completion_status"])
        self.assertEqual("blocked", report["verdict"])
        self.assertEqual(qh.FINAL_INCOMPLETE, exit_code)
        self.assertTrue(any("no browser execution" in reason for reason in report["incomplete_reasons"]))
        self.assertTrue(any("no reviewed browser UI evidence" in reason for reason in report["incomplete_reasons"]))

    def test_finalize_distinguishes_known_failure_from_incomplete_run(self) -> None:
        ledger = self.merge()
        scan = scan_fixture(self.plan)
        manifest = qh.build_manifest(self.plan, ledger, scan)
        report, exit_code = qh.finalize_run(self.plan, ledger, manifest, None, scan)
        self.assertEqual("fail", report["known_test_outcome"])
        self.assertEqual("incomplete", report["completion_status"])
        self.assertEqual(qh.FINAL_INCOMPLETE, exit_code)

        entry = manifest["entries"][0]
        results = {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "ticket-results",
            "run_id": self.plan["run_id"],
            "manifest_digest": qh.document_digest(manifest),
            "results": [
                {
                    "tracking_key": entry["tracking_key"],
                    "status": "created",
                    "verified": True,
                    "url": "https://github.com/example/web-app/issues/20",
                    "external_id": "20",
                    "attachments": attachment_results(entry),
                }
            ],
        }
        qh.validate_ticket_results(
            results,
            self.plan["run_id"],
            expected_manifest_digest=qh.document_digest(manifest),
            manifest=manifest,
        )
        report, exit_code = qh.finalize_run(self.plan, ledger, manifest, results, scan)
        self.assertEqual("complete", report["completion_status"])
        self.assertEqual("fail", report["verdict"])
        self.assertEqual(qh.FINAL_FAIL, exit_code)
        self.assertEqual("published", report["tickets"]["status"])
        self.assertEqual("created", report["tickets"]["findings"][0]["disposition"])
        self.assertEqual(
            "https://github.com/example/web-app/issues/20",
            report["tickets"]["findings"][0]["url"],
        )
        self.assertEqual("track-and-retest", report["tickets"]["next_action"]["kind"])
        self.assertEqual("complete", report["cleanup"]["status"])
        self.assertEqual(2, report["cleanup"]["artifacts_total"])
        self.assertEqual(2, report["cleanup"]["by_disposition"]["discarded"])

    def test_auto_hold_makes_run_incomplete(self) -> None:
        ledger = self.merge()
        manifest = qh.build_manifest(self.plan, ledger, None)
        report, exit_code = qh.finalize_run(self.plan, ledger, manifest, None)
        self.assertEqual("incomplete", report["completion_status"])
        self.assertEqual(qh.FINAL_INCOMPLETE, exit_code)
        self.assertTrue(any("G009_TRACKER_SEARCH_MISSING" in reason for reason in report["incomplete_reasons"]))

    def test_noncritical_low_finding_is_pass_with_issues(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["contract"]["scope"][0]["critical"] = False
        plan["coverage"][0]["critical"] = False
        plan["coverage"][0]["risk"] = "low"
        qh.validate_plan(plan)
        triage = copy.deepcopy(self.triage)
        triage["decisions"][0]["severity"] = "low"
        qh.validate_triage(triage, plan)
        ledger = qh.merge_run(plan, [("functional.json", self.handoff), *self.supporting], triage)
        scan = scan_fixture(plan)
        manifest = qh.build_manifest(plan, ledger, scan)
        entry = manifest["entries"][0]
        results = {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "ticket-results",
            "run_id": plan["run_id"],
            "manifest_digest": qh.document_digest(manifest),
            "results": [
                {
                    "tracking_key": entry["tracking_key"],
                    "status": "created",
                    "verified": True,
                    "url": "https://github.com/example/web-app/issues/22",
                    "external_id": "22",
                    "attachments": attachment_results(entry),
                }
            ],
        }
        report, exit_code = qh.finalize_run(plan, ledger, manifest, results, scan)
        self.assertEqual("pass-with-issues", report["verdict"])
        self.assertEqual(qh.FINAL_PASS_WITH_ISSUES, exit_code)

    def test_sole_not_a_defect_finding_does_not_create_issue_verdict(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["contract"]["scope"][0]["critical"] = False
        plan["coverage"][0]["critical"] = False
        plan["coverage"][0]["risk"] = "low"
        qh.validate_plan(plan)
        triage = copy.deepcopy(self.triage)
        triage["decisions"][0].update(
            {"disposition": "not-a-defect", "notes": "Behavior matches the approved requirement."}
        )
        qh.validate_triage(triage, plan)
        ledger = qh.merge_run(plan, [("functional.json", self.handoff), *self.supporting], triage)
        scan = scan_fixture(plan)
        manifest = qh.build_manifest(plan, ledger, scan)
        report, exit_code = qh.finalize_run(plan, ledger, manifest, None, scan)
        self.assertEqual("pass", report["verdict"])
        self.assertEqual(qh.FINAL_PASS, exit_code)

    def test_full_loop_maps_ticket_fix_pr_and_independent_retest(self) -> None:
        plan = remediation_plan_fixture()
        qh.validate_plan(plan)
        triage = triage_fixture()
        triage["decisions"][0].update(
            {
                "root_cause_cluster": "checkout-submit-idempotency",
                "root_cause_rationale": "The duplicate successful POST proves one submit idempotency failure.",
                "root_cause_evidence_ids": ["ev-a-network"],
            }
        )
        ledger = qh.merge_run(plan, [("functional.json", self.handoff), *self.supporting], triage)
        scan = scan_fixture(plan)
        ticket_manifest = qh.build_manifest(plan, ledger, scan)
        ticket_entry = ticket_manifest["entries"][0]
        ticket_results = {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "ticket-results",
            "run_id": plan["run_id"],
            "manifest_digest": qh.document_digest(ticket_manifest),
            "results": [
                {
                    "tracking_key": ticket_entry["tracking_key"],
                    "status": "created",
                    "verified": True,
                    "url": "https://github.com/example/web-app/issues/23",
                    "external_id": "23",
                    "attachments": attachment_results(ticket_entry),
                }
            ],
        }
        remediation = qh.build_remediation_plan(
            plan, ledger, ticket_manifest, ticket_results, scan
        )
        qh.validate_remediation_plan(
            remediation, plan, ledger, ticket_manifest, ticket_results, scan
        )
        self.assertEqual(1, len(remediation["clusters"]))
        self.assertEqual([], remediation["decisions"])
        cluster = remediation["clusters"][0]
        fix_handoff = {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "fix-handoff",
            "run_id": plan["run_id"],
            "remediation_plan_digest": qh.document_digest(remediation),
            "cluster_id": cluster["cluster_id"],
            "source": {"agent_id": "fixer-checkout", "role": "fixer"},
            "attempt": 1,
            "status": "fixed",
            "base_sha": "a" * 40,
            "worktree": "/tmp/qa-fix-checkout-submit-idempotency",
            "root_cause": "The submit action did not lock after the first accepted request.",
            "changed_files": ["src/checkout/submit.ts"],
            "commit": {
                "message": (
                    "fix(checkout): prevent duplicate order submission\n\n"
                    "Lock the action after the first accepted request.\n\n"
                    "Refs: #23\n"
                    f"QA-Run: {plan['run_id']}\n"
                    "Tests: pnpm test passed"
                ),
                "policy_source": "conventional-commits",
                "validator_argv": [],
                "validation_status": "passed",
                "evidence": "Fallback policy and required trailers passed.",
            },
            "tests": [
                {
                    "command_argv": ["pnpm", "test"],
                    "status": "passed",
                    "evidence": "Repository test suite passed.",
                }
            ],
            "patch_digest": "sha256:" + "b" * 64,
            "blockers": [],
        }
        qh.validate_fix_handoff(fix_handoff, plan, remediation)
        fix_handoffs = [("checkout-submit-idempotency.json", fix_handoff)]
        commit_results = {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "commit-results",
            "run_id": plan["run_id"],
            "remediation_plan_digest": qh.document_digest(remediation),
            "fix_handoffs_digest": qh.document_digest([fix_handoff]),
            "results": [
                {
                    "cluster_id": cluster["cluster_id"],
                    "commit_sha": "c" * 40,
                    "parent_sha": "a" * 40,
                    "message_digest": qh.document_digest(fix_handoff["commit"]["message"]),
                    "patch_digest": fix_handoff["patch_digest"],
                    "verification_evidence": "Lead read the commit and parent from Git.",
                }
            ],
        }
        qh.validate_commit_results(commit_results, plan, remediation, fix_handoffs)
        pr_manifest = qh.build_pr_manifest(
            plan, remediation, fix_handoffs, commit_results
        )
        qh.validate_pr_manifest(
            pr_manifest,
            plan,
            remediation,
            fix_handoffs,
            commit_results,
        )
        pr_entry = pr_manifest["entries"][0]
        pr_results = {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "pr-results",
            "run_id": plan["run_id"],
            "manifest_digest": qh.document_digest(pr_manifest),
            "results": [
                {
                    "cluster_id": cluster["cluster_id"],
                    "status": "created",
                    "verified": True,
                    "provider": "github",
                    "url": "https://github.com/example/web-app/pull/24",
                    "external_id": "24",
                    "base_sha": "a" * 40,
                    "head_branch": cluster["branch"],
                    "commit_sha": "c" * 40,
                    "draft": True,
                    "title_digest": qh.document_digest(pr_entry["title"]),
                    "body_digest": qh.document_digest(pr_entry["body"]),
                    "commit_message_digest": pr_entry["commit_message_digest"],
                    "patch_digest": pr_entry["patch_digest"],
                    "commit_verification_evidence": "GitHub returned the expected head commit.",
                }
            ],
        }
        qh.validate_pr_results(pr_results, plan, pr_manifest)
        criterion_ref = cluster["acceptance_criteria"][0]["criterion_ref"]
        retest = {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "retest-handoff",
            "run_id": plan["run_id"],
            "remediation_plan_digest": qh.document_digest(remediation),
            "pr_manifest_digest": qh.document_digest(pr_manifest),
            "pr_results_digest": qh.document_digest(pr_results),
            "cluster_id": cluster["cluster_id"],
            "source": {"agent_id": "regression-retest", "role": "regression"},
            "attempt": 1,
            "attempt_id": "checkout-submit-retest-01",
            "observed_at": "2026-09-03T20:00:00Z",
            "status": "pass",
            "target": {"kind": "preview", "url": "https://preview.example.test"},
            "capture_indexes": [capture_index_fixture("checkout.regression.desktop", "retest", phase="retest")],
            "evidence": [
                {
                    "evidence_id": "retest-ui",
                    "kind": "screenshot",
                    "path": "artifacts/retest/02-observed-bug.png",
                    "redaction_status": "reviewed-safe",
                    "capture": {
                        "capture_index_digest": capture_index_fixture(
                            "checkout.regression.desktop", "retest", phase="retest"
                        )["content_digest"],
                        "checkpoint_id": "observed-bug",
                        "sha256": capture_index_fixture(
                            "checkout.regression.desktop", "retest", phase="retest"
                        )["captures"][0]["sha256"],
                        "sidecar_path": "artifacts/retest/02-observed-bug.png.json",
                    },
                }
            ],
            "acceptance_criteria": [
                {
                    "criterion_ref": criterion_ref,
                    "status": "pass",
                    "observed": "Rapid activation created one order.",
                    "evidence_ids": ["retest-ui"],
                }
            ],
            "adjacent_regression": [
                {
                    "case_id": "checkout.regression.desktop",
                    "status": "pass",
                    "observed": "The adjacent checkout path remained intact.",
                    "evidence_ids": ["retest-ui"],
                }
            ],
            "blockers": [],
        }
        qh.validate_retest_handoff(retest, plan, remediation, pr_manifest, pr_results)
        self_retest = copy.deepcopy(retest)
        self_retest["source"]["agent_id"] = "fixer-checkout"
        with self.assertRaises(qh.HarnessError):
            qh.validate_retest_handoff(
                self_retest, plan, remediation, pr_manifest, pr_results
            )
        resolution = {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "resolution-results",
            "run_id": plan["run_id"],
            "remediation_plan_digest": qh.document_digest(remediation),
            "pr_results_digest": qh.document_digest(pr_results),
            "clusters": [
                {
                    "cluster_id": cluster["cluster_id"],
                    "status": "ready-for-review",
                    "pr_url": "https://github.com/example/web-app/pull/24",
                    "pr_ready": True,
                    "provider_state": "ready",
                    "provider_state_verified": True,
                    "tracker_links_verified": True,
                    "ticket_state": "open",
                    "provider_readback_evidence": "PR and ticket links were read back.",
                    "verification_summary": "Repository checks and browser retest passed.",
                }
            ],
        }
        report, exit_code = qh.finalize_run(
            plan,
            ledger,
            ticket_manifest,
            ticket_results,
            scan,
            remediation_plan=remediation,
            pr_manifest=pr_manifest,
            pr_results=pr_results,
            retest_handoffs=[retest],
            resolution_results=resolution,
        )
        self.assertEqual(qh.FINAL_FAIL, exit_code)
        self.assertEqual("complete", report["completion_status"])
        self.assertEqual("continue-remediation", report["tickets"]["next_action"]["kind"])
        self.assertEqual("ready-for-review", report["remediation"]["clusters"][0]["status"])
        self.assertEqual("c" * 40, report["remediation"]["clusters"][0]["commit_sha"])

    def test_screenshot_attachment_failure_records_partial_and_blocks_created(self) -> None:
        ledger = self.merge()
        scan = scan_fixture(self.plan)
        manifest = qh.build_manifest(self.plan, ledger, scan)
        entry = manifest["entries"][0]
        failed_attachments = [
            {
                "evidence_id": attachment["evidence_id"],
                "status": "failed",
                "verified": False,
                "reason": "The provider did not expose an attachment upload endpoint.",
                **(
                    {"sha256": attachment["sha256"]}
                    if attachment["kind"] == "screenshot"
                    else {}
                ),
            }
            for attachment in entry["attachments"]
        ]
        results = {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "ticket-results",
            "run_id": self.plan["run_id"],
            "manifest_digest": qh.document_digest(manifest),
            "results": [
                {
                    "tracking_key": entry["tracking_key"],
                    "status": "partial",
                    "verified": False,
                    "url": "https://github.com/example/web-app/issues/25",
                    "external_id": "25",
                    "attachments": failed_attachments,
                }
            ],
        }
        qh.validate_ticket_results(results, self.plan["run_id"], manifest=manifest)
        invalid_created = copy.deepcopy(results)
        invalid_created["results"][0]["status"] = "created"
        invalid_created["results"][0]["verified"] = True
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_ticket_results(
                invalid_created, self.plan["run_id"], manifest=manifest
            )
        self.assertEqual("TICKET_ATTACHMENT_REQUIRED", caught.exception.error_code)

    def test_fix_retry_history_selects_only_the_second_attempt(self) -> None:
        first = {"cluster_id": "checkout-submit", "attempt": 1, "status": "failed"}
        second = {"cluster_id": "checkout-submit", "attempt": 2, "status": "fixed"}
        latest = qh.latest_fix_handoffs(
            [("checkout-submit-01.json", first), ("checkout-submit-02.json", second)]
        )
        self.assertIs(second, latest["checkout-submit"])
        with self.assertRaises(qh.HarnessError) as caught:
            qh.latest_fix_handoffs([("checkout-submit-02.json", second)])
        self.assertEqual("FIX_ATTEMPT_SEQUENCE_INVALID", caught.exception.error_code)
        remediation = {
            "run_id": "checkout-run-001",
            "decisions": [],
            "clusters": [
                {
                    "cluster_id": "checkout-submit",
                    "title": "Checkout submission fails",
                    "finding_keys": ["qaf-v1-" + "a" * 24],
                    "tracking_keys": ["qa-v1-" + "b" * 24],
                    "evidence": [
                        {
                            "evidence_id": "checkout-failure",
                            "kind": "screenshot",
                            "summary": "artifacts/checkout-failure.png",
                        }
                    ],
                    "max_fix_attempts": 2,
                }
            ],
        }
        exhausted = {"cluster_id": "checkout-submit", "attempt": 2, "status": "failed"}
        queue = qh.build_decision_queue(
            remediation,
            [("checkout-submit-01.json", first), ("checkout-submit-02.json", exhausted)],
        )
        self.assertEqual("fix-attempts-exhausted", queue["decisions"][0]["blocker"])
        self.assertTrue(queue["decisions"][0]["evidence"])
        self.assertEqual(
            queue["decisions"][0]["recommended_option"],
            queue["decisions"][0]["options"][0]["option_id"],
        )

    def test_pr_urls_reject_empty_path_segments(self) -> None:
        github = remediation_plan_fixture()["contract"]["remediation"]["source_repository"]
        self.assertFalse(
            qh.pr_url_matches_source(
                "https://github.com/Example//Web-App/pull/17", "17", github
            )
        )
        azure = {
            "provider": "azure-repos",
            "organization": "contoso",
            "project": "PeopleOps",
            "repo": "Web",
        }
        self.assertFalse(
            qh.pr_url_matches_source(
                "https://dev.azure.com/contoso//PeopleOps/_git/Web/pullrequest/17",
                "17",
                azure,
            )
        )

    def test_repository_pr_template_is_content_bound_and_rendered(self) -> None:
        headings = remediation_plan_fixture()["contract"]["remediation"]["pull_request"][
            "required_sections"
        ]
        template = "# Project pull request\n\n" + "\n\n".join(
            f"## {heading}\n\nReplace this section." for heading in headings
        )
        generated = "\n\n".join(
            f"## {heading}\n\nGenerated {heading}." for heading in headings
        )
        rendered = qh.render_repository_pr_body(template, generated, headings)
        self.assertTrue(rendered.startswith("# Project pull request"))
        self.assertIn("Replace this section", rendered)
        self.assertIn("---", rendered)
        self.assertIn("Generated Browser Retest.", rendered)


if __name__ == "__main__":
    unittest.main()
