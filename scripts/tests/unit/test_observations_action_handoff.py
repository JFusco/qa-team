#!/usr/bin/env python3
"""Focused tests for run-wide anomalies and typed developer handoff."""
from __future__ import annotations

import copy
import concurrent.futures
import threading
import time
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qa_harness_lib.core import HarnessError, document_digest
from qa_harness_lib.cli.authority import _runtime_observation_path
from qa_harness_lib.execution.capture import validate_capture_contract
from qa_harness_lib.execution.observations import (
    append_network_observation,
    build_observation_log,
    network_symptom_fingerprint,
    observation_decision_id,
    reconcile_observations,
    validate_observation_log,
    validate_observation_triage,
)
from qa_harness_lib.execution.report_context import (
    append_runtime_observation_action_board,
    summarize_runtime_observations,
)
from qa_harness_lib.tickets.manifest import gate_reasons
from qa_harness_lib.tickets.action_review import (
    ACTION_SELECTION_INPUT_SCHEMA_VERSION,
    build_action_selection_from_input,
)
from qa_harness_lib.tickets.rendering import render_developer_action_board
from qa_harness_lib.tickets.screenshots import (
    build_screenshot_outcomes,
    resolve_screenshot_outcome,
    screenshot_outcome_map,
    validate_screenshot_outcomes,
)
from qa_harness_lib.tickets.summary import (
    build_developer_action_review,
    summarize_ticket_handoff,
    validate_action_review,
    validate_action_selection,
)
from qa_harness_lib.tickets.tracking import validate_ticket_record_against_manifest
from scripts.tests.unit.test_memory_cli import run_cli, write_json


def occurrence(
    occurrence_id: str,
    *,
    phase: str = "intake",
    status_code: int = 404,
    recovered: bool = True,
) -> dict:
    value = {
        "occurrence_id": occurrence_id,
        "phase": phase,
        "actor_id": "lead",
        "browser_resource_id": "chrome:tab-17",
        "action": "Open interview context",
        "state": "interview-loading",
        "route": "/api/interview/context",
        "method": "GET",
        "resource_type": "fetch",
        "result_class": "http-error",
        "status_code": status_code,
        "redirects": 0,
        "retries": 0,
        "duration_ms": 81,
        "correlation_id": "request-17",
        "user_visible": True,
        "unexpected": True,
        "recovered": recovered,
        "ui_impact": "The interview initially displayed an error before recovering.",
        "evidence_ids": [f"ev-{occurrence_id}"],
        "observed_at": "2026-09-05T19:00:00Z",
        "redaction_status": "reviewed-safe",
    }
    value["symptom_fingerprint"] = network_symptom_fingerprint(value)
    return value


class ObservationConcurrencyTests(unittest.TestCase):
    def test_parallel_writers_and_retries_preserve_accepted_evidence(self) -> None:
        from qa_harness_lib.cli import commands
        from qa_harness_lib.core import read_json

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            log_path = root / "observations/runtime-observations.json"
            log_path.parent.mkdir()
            write_json(log_path, build_observation_log("run-1"))
            inputs = []
            for number in range(8):
                path = root / f"input-{number}.json"
                write_json(path, occurrence(f"occ-{number}"))
                inputs.append(path)
            start = threading.Barrier(len(inputs))

            def slow_read(path):
                value = read_json(path)
                if path == log_path:
                    time.sleep(0.02)  # Force overlap between reads and writes.
                return value

            def submit(path):
                start.wait(timeout=10)
                return commands._record_observation(
                    SimpleNamespace(run_dir=root, input=path), lambda _: None
                )

            with mock.patch.object(commands, "validated_run_dir", return_value=(root, "run-1")), \
                    mock.patch.object(commands, "read_json", side_effect=slow_read):
                with concurrent.futures.ThreadPoolExecutor(max_workers=len(inputs)) as workers:
                    self.assertEqual([0] * len(inputs), list(workers.map(submit, inputs)))
                before_retry = read_json(log_path)
                with concurrent.futures.ThreadPoolExecutor(max_workers=len(inputs)) as workers:
                    self.assertEqual([0] * len(inputs), list(workers.map(submit, inputs)))
            accepted = validate_observation_log(read_json(log_path), "run-1")
            self.assertEqual({f"occ-{n}" for n in range(8)}, {x["occurrence_id"] for x in accepted["occurrences"]})
            self.assertEqual(before_retry, accepted)

    def test_conflicting_retry_cannot_replace_evidence(self) -> None:
        accepted = occurrence("occ-1")
        log = build_observation_log("run-1", [accepted])
        changed = {**accepted, "duration_ms": 900}
        with self.assertRaises(HarnessError):
            append_network_observation(log, changed)
        self.assertEqual(81, log["occurrences"][0]["duration_ms"])


def decision(
    occurrence_id: str,
    disposition: str = "needs-focused-reproduction",
    *,
    finding_key: str | None = None,
) -> dict:
    value = {
        "decision_id": "placeholder",
        "occurrence_id": occurrence_id,
        "disposition": disposition,
        "candidate_title": "Interview context request returns a visible 404",
        "finding_key": finding_key,
        "related_occurrence_id": None,
        "rationale": "The original visible failure remains relevant despite recovery.",
        "next_action": "Run one focused reproduction while the authenticated tab is available.",
        "evidence_ids": [f"ev-{occurrence_id}"],
        "lead_reviewed": True,
    }
    value["decision_id"] = observation_decision_id(value)
    return value


def validated_defect_decision(
    observed: dict, finding_key: str, identity: dict, reproduction: dict
) -> dict:
    value = decision(
        observed["occurrence_id"],
        "validated-defect",
        finding_key=finding_key,
    )
    value["evidence_ids"] = list(observed["evidence_ids"])
    value["finding_binding"] = {
        "occurrence_digest": document_digest(observed),
        "symptom_fingerprint": observed["symptom_fingerprint"],
        "finding_identity_digest": document_digest(identity),
        "finding_reproduction_digest": document_digest(reproduction),
        "correspondence_rationale": (
            "The occurrence evidence records the failed request produced by this reproduction."
        ),
    }
    value["decision_id"] = observation_decision_id(value)
    return value


def minimal_review_inputs() -> tuple[dict, dict, dict]:
    finding_key = "qaf-v1-" + "1" * 24
    plan = {
        "run_id": "run-1",
        "contract": {
            "remediation": {"mode": "off"},
        },
    }
    ledger = {
        "findings": [
            {
                "finding_key": finding_key,
                "triage": {
                    "disposition": "validated",
                    "lead_reviewed": True,
                    "expected_behavior_confirmed": True,
                },
                "sensitivity": {"classification": "none", "public_safe": True},
                "impact_observations": ["The user cannot finish the interview."],
                "evidence": [
                    {
                        "evidence_id": "ev-network-404",
                        "kind": "network",
                        "summary": "GET /api/interview/context returned 404.",
                    }
                ],
            }
        ]
    }
    manifest_entry = {
        "finding_key": finding_key,
        "tracking_key": "qa-v1-" + "2" * 24,
        "operation": "draft",
        "reason_codes": [],
        "severity": "high",
        "title": "[Bug] Interview context request returns 404",
        "body_markdown": "## Summary\n\nComplete draft body.",
        "body_html": None,
        "azure_fields": None,
        "attachments": [],
        "requested_labels": ["bug", "qa"],
        "requested_tags": [],
        "dedupe": {
            "search_performed": True,
            "matched_external_id": None,
            "matched_url": None,
        },
        "screenshot": {
            "mode": "best-effort",
            "status": "unavailable-session",
            "reason": "The observing authenticated browser session ended.",
            "evidence_ids": [],
        },
    }
    manifest = {
        "run_id": "run-1",
        "target": {
            "target_id": "github-main",
            "provider": "github",
            "owner": "example",
            "repo": "app",
        },
        "entries": [manifest_entry],
    }
    return plan, ledger, manifest


class ObservationTests(unittest.TestCase):
    def test_occurrences_from_early_and_late_phases_are_retained(self) -> None:
        first = occurrence("obs-intake", phase="intake")
        later = occurrence("obs-cleanup", phase="final-cleanup", status_code=500, recovered=False)
        later["observed_at"] = "2026-09-05T20:00:00Z"
        log = build_observation_log("run-1", [later, first])
        self.assertEqual(["obs-intake", "obs-cleanup"], [item["occurrence_id"] for item in log["occurrences"]])
        validate_observation_log(log, "run-1")
        appended = append_network_observation(
            build_observation_log("run-1"), first
        )
        self.assertEqual(1, len(appended["occurrences"]))

    def test_every_occurrence_requires_one_terminal_disposition(self) -> None:
        log = build_observation_log("run-1", [occurrence("obs-404")])
        with self.assertRaises(HarnessError) as caught:
            reconcile_observations(log, [])
        self.assertIn("every network anomaly", caught.exception.message)

    def test_recovered_visible_404_cannot_be_silently_dismissed(self) -> None:
        log = build_observation_log("run-1", [occurrence("obs-404")])
        dismissed = decision("obs-404", "expected-not-defect")
        dismissed["candidate_title"] = None
        dismissed["decision_id"] = observation_decision_id(dismissed)
        with self.assertRaises(HarnessError) as caught:
            reconcile_observations(log, [dismissed])
        self.assertIn("404", caught.exception.message)

        triage = reconcile_observations(log, [decision("obs-404")])
        validate_observation_triage(triage, log)
        self.assertEqual(1, triage["counts"]["needs-focused-reproduction"])

        explicitly_dismissed = decision("obs-404", "expected-not-defect")
        explicitly_dismissed["rationale"] = (
            "The product owner confirmed the named maintenance response is expected."
        )
        explicitly_dismissed["next_action"] = "Keep the named non-defect in the run report."
        explicitly_dismissed["decision_id"] = observation_decision_id(explicitly_dismissed)
        dismissed_triage = reconcile_observations(log, [explicitly_dismissed])
        self.assertEqual(1, dismissed_triage["counts"]["expected-not-defect"])

    def test_stable_run_finalization_requires_the_canonical_observation_artifact(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            code, _, errors = run_cli(
                "init-run", "--workspace-root", str(workspace), "--run-id", "run-1",
                "--as-of", "2026-09-10T14:00:00Z"
            )
            self.assertEqual(0, code, errors)
            plan_path = workspace / ".qa" / "runs" / "run-1" / "plan.json"
            args = SimpleNamespace(plan=plan_path, runtime_observations=None)
            expected = plan_path.parent / "observations" / "runtime-observations.json"
            self.assertEqual(
                expected.resolve(),
                _runtime_observation_path(args, {"run_id": "run-1"}).resolve(),
            )
            args.runtime_observations = workspace / "substitute.json"
            with self.assertRaises(HarnessError) as substituted:
                _runtime_observation_path(args, {"run_id": "run-1"})
            self.assertIn("canonical runtime-observations", substituted.exception.message)
            args.runtime_observations = None
            expected.unlink()
            with self.assertRaises(HarnessError) as caught:
                _runtime_observation_path(args, {"run_id": "run-1"})
            self.assertIn("stable-run finalization requires", caught.exception.message)

    def test_recovered_404_pending_reproduction_is_named_and_actionable(self) -> None:
        observed = occurrence("obs-actionable")
        log = build_observation_log("run-1", [observed])
        triage = reconcile_observations(log, [decision("obs-actionable")])
        summary, blockers = summarize_runtime_observations(
            "run-1", {"findings": []}, log, triage
        )
        self.assertEqual("action-required", summary["status"])
        item = summary["unresolved_action_items"][0]
        self.assertEqual("N1", item["action_id"])
        self.assertEqual(
            "Interview context request returns a visible 404",
            item["candidate_title"],
        )
        self.assertEqual("/api/interview/context", item["reproduction_state"]["route"])
        self.assertEqual(404, item["reproduction_state"]["status_code"])
        self.assertTrue(item["recovered"])
        self.assertIn("initially displayed an error", item["impact"])
        self.assertEqual("network-observation-reproduction-pending", blockers[0]["code"])
        rendered = append_runtime_observation_action_board("ticket board", summary)
        self.assertIn("Network action items", rendered)
        self.assertIn("N1", rendered)
        self.assertIn("recovered=true", rendered)
        self.assertIn("REPRO:", rendered)

    def test_network_product_decision_retains_its_own_blocker_domain(self) -> None:
        observed = occurrence("obs-decision")
        log = build_observation_log("run-1", [observed])
        triage = reconcile_observations(
            log, [decision("obs-decision", "needs-product-decision")]
        )
        summary, blockers = summarize_runtime_observations(
            "run-1", {"findings": []}, log, triage
        )
        self.assertEqual(
            "DECISION", summary["unresolved_action_items"][0]["recommended_action"]
        )
        self.assertEqual("product-decision", blockers[0]["domain"])
        self.assertEqual("await-user", blockers[0]["recoverability"])

    def test_routes_must_exclude_query_strings(self) -> None:
        unsafe = occurrence("obs-query")
        unsafe["route"] = "/api/interview?token=redacted"
        unsafe["symptom_fingerprint"] = network_symptom_fingerprint(unsafe)
        with self.assertRaises(HarnessError) as caught:
            build_observation_log("run-1", [unsafe])
        self.assertIn("without query", caught.exception.message)

    def test_validated_defect_requires_exact_occurrence_binding(self) -> None:
        observed = occurrence("obs-bound-404")
        log = build_observation_log("run-1", [observed])
        unbound = decision(
            observed["occurrence_id"],
            "validated-defect",
            finding_key="qaf-v1-" + "1" * 24,
        )
        with self.assertRaises(HarnessError) as caught:
            reconcile_observations(log, [unbound])
        self.assertIn("occurrence and finding binding", caught.exception.message)

        bound = validated_defect_decision(
            observed,
            unbound["finding_key"],
            {"route_pattern": "/interview"},
            {"steps": ["Open the interview."]},
        )
        triage = reconcile_observations(log, [bound])
        validate_observation_triage(triage, log)

        mismatched = copy.deepcopy(bound)
        mismatched["finding_binding"]["occurrence_digest"] = "sha256:" + "0" * 64
        mismatched["decision_id"] = observation_decision_id(mismatched)
        with self.assertRaises(HarnessError) as caught:
            reconcile_observations(log, [mismatched])
        self.assertIn("recorded network occurrence", caught.exception.message)

    def test_cli_appends_and_reconciles_the_canonical_run_log(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            code, _, errors = run_cli(
                "init-run",
                "--workspace-root",
                str(workspace),
                "--run-id",
                "run-1",
                "--as-of",
                "2026-09-10T14:00:00Z",
            )
            self.assertEqual(0, code, errors)
            run_dir = workspace / ".qa" / "runs" / "run-1"
            baseline = json.loads(
                (run_dir / "observations" / "runtime-observations.json").read_text(
                    encoding="utf-8"
                )
            )
            self.assertEqual([], baseline["occurrences"])
            validate_observation_log(baseline, "run-1")
            occurrence_path = write_json(
                workspace / "occurrence.json", occurrence("obs-404")
            )
            code, output, errors = run_cli(
                "record-observation",
                "--run-dir",
                str(run_dir),
                "--input",
                str(occurrence_path),
            )
            self.assertEqual(0, code, errors)
            self.assertEqual(1, output[0]["total"])
            decisions_path = write_json(
                workspace / "decisions.json", [decision("obs-404")]
            )
            code, output, errors = run_cli(
                "reconcile-observations",
                "--run-dir",
                str(run_dir),
                "--input",
                str(decisions_path),
            )
            self.assertEqual(0, code, errors)
            triage = json.loads(
                (run_dir / "observations" / "triage.json").read_text(
                    encoding="utf-8"
                )
            )
            self.assertEqual(1, len(triage["decisions"]))


class ScreenshotPolicyTests(unittest.TestCase):
    def test_capture_contract_supports_all_three_modes(self) -> None:
        self.assertEqual(("off", set()), validate_capture_contract({"screenshots": "off"}, "capture:$"))
        enabled = {
            "screenshots": "best-effort",
            "adapter": "playwright",
            "playwright_version": "1.62.1",
            "browser_engine": "chromium",
            "initial_index_path": "capture-index.json",
            "retest_index_path": "retest-capture-index.json",
            "repro_specs": [
                {
                    "spec_id": "interview-error",
                    "assertion_timeout_ms": 10000,
                    "steps": [
                        {"kind": "action", "action": "goto", "url": "/interview"},
                        {
                            "kind": "checkpoint",
                            "checkpoint_id": "error",
                            "filename": "01-error.png",
                            "locator": {"strategy": "css", "value": "main"},
                            "assertion": {"type": "visible"},
                            "masks": [],
                        },
                    ],
                }
            ],
        }
        self.assertEqual("best-effort", validate_capture_contract(enabled, "capture:$")[0])
        enabled["screenshots"] = "required"
        self.assertEqual("required", validate_capture_contract(enabled, "capture:$")[0])

    def test_enabled_capture_requires_an_exact_per_finding_outcome(self) -> None:
        plan = {"contract": {"capture": {"screenshots": "best-effort"}}}
        finding = {"finding_key": "qaf-v1-" + "1" * 24, "evidence": []}
        with self.assertRaises(HarnessError) as caught:
            resolve_screenshot_outcome(plan, finding)
        self.assertIn("exact failure reason", caught.exception.message)

        artifact = build_screenshot_outcomes(
            "run-1",
            [
                {
                    "finding_key": finding["finding_key"],
                    "mode": "best-effort",
                    "status": "unavailable-session",
                    "reason": "The observing authenticated tab was no longer available.",
                    "evidence_ids": [],
                }
            ],
        )
        validate_screenshot_outcomes(artifact, "run-1")
        self.assertEqual(
            "The observing authenticated tab was no longer available.",
            screenshot_outcome_map(artifact)[finding["finding_key"]]["reason"],
        )

    def test_best_effort_missing_screenshot_does_not_add_required_gate(self) -> None:
        finding = {
            "triage": {
                "lead_reviewed": True,
                "disposition": "validated",
                "expected_behavior_confirmed": True,
                "duplicate_resolution": "not-applicable",
            },
            "identity": {"workflow_id": "interview", "action_id": "load-context"},
            "occurrence": {"observed": 1},
            "confidence": "confirmed",
            "reproduction_mode": "deterministic",
            "evidence": [
                {"kind": "network", "redaction_status": "reviewed-safe"}
            ],
            "evidence_dimensions": ["network"],
            "sensitivity": {
                "redaction_reviewed": True,
                "secret_pattern_detected": False,
                "classification": "none",
                "public_safe": True,
            },
            "acceptance_criteria": [{"outcome": "The context loads without a 404."}],
        }
        plan = {
            "contract": {
                "capture": {"screenshots": "best-effort"},
                "ticketing": {
                    "required_evidence": ["network"],
                    "mode": "draft",
                    "target": {
                        "visibility": "private",
                        "private_route_authorized": False,
                    },
                },
            },
            "workflows": [
                {
                    "workflow_id": "interview",
                    "steps": [
                        {
                            "step_id": "load-context",
                            "source": {"kind": "requirement"},
                        }
                    ],
                }
            ],
        }
        reasons = gate_reasons(finding, plan, set(), None, None)
        self.assertNotIn("G023_PLAYWRIGHT_SCREENSHOT_REQUIRED", reasons)
        plan["contract"]["capture"]["screenshots"] = "required"
        self.assertNotIn(
            "G023_PLAYWRIGHT_SCREENSHOT_REQUIRED",
            gate_reasons(finding, plan, set(), None, None),
        )

    def test_best_effort_upload_failure_does_not_invalidate_created_ticket(self) -> None:
        entry = {
            "tracking_key": "qa-v1-" + "2" * 24,
            "operation": "create",
            "requested_labels": [],
            "requested_tags": [],
            "attachments": [
                {
                    "evidence_id": "shot-1",
                    "kind": "screenshot",
                    "sha256": "sha256:" + "a" * 64,
                }
            ],
        }
        manifest = {
            "attachment_policy": "best-effort",
            "target": {
                "provider": "github",
                "owner": "example",
                "repo": "app",
            },
            "entries": [entry],
        }
        result = {
            "tracking_key": entry["tracking_key"],
            "status": "created",
            "verified": True,
            "url": "https://github.com/example/app/issues/12",
            "external_id": "12",
            "attachments": [
                {
                    "evidence_id": "shot-1",
                    "status": "failed",
                    "verified": False,
                    "reason": "Attachment upload failed.",
                    "sha256": "sha256:" + "a" * 64,
                }
            ],
        }
        validate_ticket_record_against_manifest(
            result, manifest, "result:$", authorized_action="FILE"
        )
        required = copy.deepcopy(manifest)
        required["attachment_policy"] = "required"
        validate_ticket_record_against_manifest(
            result, required, "result:$", authorized_action="FILE"
        )

        summary = summarize_ticket_handoff(
            {
                "mode": "auto",
                "target": manifest["target"],
                "entries": [
                    {
                        **entry,
                        "finding_key": "qaf-v1-" + "1" * 24,
                        "title": "Interview context request fails",
                        "severity": "high",
                        "reason_codes": [],
                        "screenshot": {
                            "mode": "best-effort",
                            "status": "local-only",
                            "reason": "Captured locally.",
                            "evidence_ids": ["shot-1"],
                        },
                    }
                ],
            },
            {entry["tracking_key"]: result},
        )
        self.assertEqual("created", summary["findings"][0]["disposition"])
        self.assertEqual("local-only", summary["findings"][0]["screenshot"]["status"])


class DeveloperActionTests(unittest.TestCase):
    def build_review(self) -> dict:
        plan, ledger, manifest = minimal_review_inputs()
        with mock.patch("qa_harness_lib.tickets.action_review.validate_ledger"), mock.patch(
            "qa_harness_lib.tickets.action_review.validate_manifest"
        ):
            return build_developer_action_review(plan, ledger, manifest)

    def test_review_contains_full_draft_and_visible_screenshot_failure(self) -> None:
        review = self.build_review()
        self.assertRegex(review["review_id"], r"^rv-[0-9a-f]{12}$")
        self.assertEqual("Q1", review["items"][0]["action_id"])
        self.assertEqual("unavailable-session", review["items"][0]["screenshot"]["status"])
        self.assertEqual("## Summary\n\nComplete draft body.", review["items"][0]["ticket_draft"]["body"])
        manifest_target = {
            "target_id": "github-main",
            "provider": "github",
            "owner": "example",
            "repo": "app",
        }
        self.assertEqual(
            manifest_target,
            review["items"][0]["action_context"]["ticket_target"],
        )
        self.assertEqual(["bug", "qa"], review["items"][0]["action_context"]["requested_labels"])
        rendered = render_developer_action_board(review)
        self.assertIn("unavailable-session: The observing authenticated browser session ended.", rendered)
        self.assertIn("Complete draft body.", rendered)
        self.assertNotIn("Attachments:", rendered)
        self.assertIn("Destination: GitHub example/app (target github-main)", rendered)
        self.assertIn('Requested labels: ["bug","qa"]', rendered)
        self.assertIn("Requested tags: []", rendered)
        self.assertEqual(manifest_target, review["ticket_target"])

    def test_existing_ticket_identity_is_visible_and_sealed(self) -> None:
        plan, ledger, manifest = minimal_review_inputs()
        entry = manifest["entries"][0]
        entry["operation"] = "reuse"
        entry["dedupe"].update(
            {
                "matched_external_id": "17",
                "matched_url": "https://github.com/example/app/issues/17",
            }
        )
        with mock.patch("qa_harness_lib.tickets.action_review.validate_ledger"), mock.patch(
            "qa_harness_lib.tickets.action_review.validate_manifest"
        ):
            review = build_developer_action_review(plan, ledger, manifest)
        validate_action_review(review)
        existing = review["items"][0]["action_context"]["existing_ticket"]
        self.assertEqual(
            {
                "external_id": "17",
                "url": "https://github.com/example/app/issues/17",
            },
            existing,
        )
        rendered = render_developer_action_board(review)
        self.assertIn(
            "Existing ticket: 17 — https://github.com/example/app/issues/17",
            rendered,
        )

    def test_azure_fix_displays_exact_target_metadata_and_source_authority(self) -> None:
        plan, ledger, manifest = minimal_review_inputs()
        source = {
            "provider": "azure-repos",
            "path": "/tmp/example-azure-app",
            "base_branch": "main",
            "base_sha": "b" * 40,
            "organization": "ExampleOrg",
            "project": "Web-App",
            "repo": "Frontend",
        }
        plan["contract"]["remediation"] = {
            "mode": "auto",
            "source_repository": source,
        }
        manifest["target"] = {
            "target_id": "azure-main",
            "provider": "azure",
            "organization": "ExampleOrg",
            "project": "Web-App",
            "work_item_type": "Bug",
        }
        manifest["entries"][0]["requested_labels"] = []
        manifest["entries"][0]["requested_tags"] = ["Customer Impact", "QA"]
        with mock.patch("qa_harness_lib.tickets.action_review.validate_ledger"), mock.patch(
            "qa_harness_lib.tickets.action_review.validate_manifest"
        ):
            review = build_developer_action_review(plan, ledger, manifest)
        validate_action_review(review)
        item = review["items"][0]
        self.assertEqual(["FILE", "FIX"], item["available_actions"])
        self.assertEqual(source, item["action_context"]["fix_source_repository"])
        rendered = render_developer_action_board(review)
        self.assertIn(
            "Destination: Azure Boards ExampleOrg/Web-App (Bug; target azure-main)",
            rendered,
        )
        self.assertIn('Requested tags: ["Customer Impact","QA"]', rendered)
        self.assertIn(
            "FIX source: Azure Repos ExampleOrg/Web-App/Frontend; "
            f"path=/tmp/example-azure-app; base=main@{'b' * 40}",
            rendered,
        )

        missing_path = copy.deepcopy(review)
        del missing_path["items"][0]["action_context"]["fix_source_repository"]["path"]
        with self.assertRaises(HarnessError):
            validate_action_review(missing_path)

    def test_typed_selection_is_bound_disjoint_and_defers_unmentioned_items(self) -> None:
        review = self.build_review()
        base = {
            "schema_version": ACTION_SELECTION_INPUT_SCHEMA_VERSION,
            "kind": "action-selection-input",
            "review_id": review["review_id"],
        }
        selection = build_action_selection_from_input(
            review, {**base, "file": ["Q1"], "fix": []}
        )
        validate_action_selection(selection, review)
        self.assertEqual(["Q1"], selection["file"])
        self.assertEqual([], selection["fix"])
        self.assertEqual([], selection["deferred_by_user"])

        none = build_action_selection_from_input(
            review, {**base, "file": [], "fix": []}
        )
        self.assertEqual(["Q1"], none["deferred_by_user"])
        self.assertEqual("deferred-by-user", none["bindings"][0]["action"])
        with self.assertRaises(HarnessError):
            build_action_selection_from_input(
                review, {**base, "file": ["Q1"], "fix": ["Q1"]}
            )
        with self.assertRaises(HarnessError):
            build_action_selection_from_input(
                review,
                {**base, "review_id": "rv-deadbeefdead", "file": ["Q1"], "fix": []},
            )

    def test_review_id_changes_when_the_ticket_payload_changes(self) -> None:
        first = self.build_review()
        plan, ledger, manifest = minimal_review_inputs()
        manifest["entries"][0]["body_markdown"] += "\n\nChanged."
        with mock.patch("qa_harness_lib.tickets.action_review.validate_ledger"), mock.patch(
            "qa_harness_lib.tickets.action_review.validate_manifest"
        ):
            changed = build_developer_action_review(plan, ledger, manifest)
        self.assertNotEqual(first["review_id"], changed["review_id"])

    def test_selection_rejects_changed_current_authority(self) -> None:
        plan, ledger, manifest = minimal_review_inputs()
        with mock.patch("qa_harness_lib.tickets.action_review.validate_ledger"), mock.patch(
            "qa_harness_lib.tickets.action_review.validate_manifest"
        ):
            review = build_developer_action_review(plan, ledger, manifest)
            selection = build_action_selection_from_input(
                review,
                {
                    "schema_version": ACTION_SELECTION_INPUT_SCHEMA_VERSION,
                    "kind": "action-selection-input",
                    "review_id": review["review_id"],
                    "file": ["Q1"],
                    "fix": [],
                },
            )
            changed = copy.deepcopy(manifest)
            changed["target"]["repo"] = "different-app"
            with self.assertRaises(HarnessError) as caught:
                validate_action_selection(
                    selection,
                    review,
                    plan=plan,
                    ledger=ledger,
                    manifest=changed,
                )
        self.assertIn("canonical authority", caught.exception.message)


if __name__ == "__main__":
    unittest.main()
