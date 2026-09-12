#!/usr/bin/env python3
"""Focused deterministic QA harness contract tests."""

from __future__ import annotations

import contextlib
import copy
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh

from scripts.tests.unit.harness_plan_fixtures import (
    cms_plan_fixture,
    cms_publish_trace_fixture,
    plan_fixture,
    refresh_plan_intake,
    remediation_plan_fixture,
)
from scripts.tests.unit.harness_result_fixtures import (
    IDENTITY,
    capture_index_fixture,
    handoff_fixture,
    materialize_capture_index_files,
    merge_run_fixture,
    provider_field_validation_fixture,
    scan_fixture,
    supporting_handoffs,
    triage_fixture,
)


class HarnessContractFinalizationTests(unittest.TestCase):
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
        return merge_run_fixture(
            self.plan,
            handoffs or [("functional.json", self.handoff), *self.supporting],
            self.triage,
        )

    def bound_runtime_404(
        self, finding: dict, evidence_id: str
    ) -> tuple[dict, dict]:
        occurrence = {
            "occurrence_id": "checkout-visible-404",
            "phase": "execution",
            "actor_id": "lead",
            "browser_resource_id": "chrome-tab",
            "action": "Submit order",
            "state": "submitting-payment",
            "route": "/orders",
            "method": "POST",
            "resource_type": "fetch",
            "result_class": "http-error",
            "status_code": 404,
            "redirects": 0,
            "retries": 0,
            "duration_ms": 80,
            "correlation_id": "request-404",
            "user_visible": True,
            "unexpected": True,
            "recovered": True,
            "ui_impact": "Checkout displayed an error before recovering.",
            "evidence_ids": [evidence_id],
            "observed_at": "2026-09-05T19:00:00Z",
            "redaction_status": "reviewed-safe",
        }
        occurrence["symptom_fingerprint"] = qh.network_symptom_fingerprint(
            occurrence
        )
        decision = {
            "decision_id": "placeholder",
            "occurrence_id": occurrence["occurrence_id"],
            "disposition": "validated-defect",
            "candidate_title": "Checkout request returns a visible 404",
            "finding_key": finding["finding_key"],
            "related_occurrence_id": None,
            "rationale": "The visible request failure is part of this recorded checkout defect.",
            "next_action": "File the bound finding and retest the failed request.",
            "evidence_ids": [evidence_id],
            "lead_reviewed": True,
            "finding_binding": {
                "occurrence_digest": qh.document_digest(occurrence),
                "symptom_fingerprint": occurrence["symptom_fingerprint"],
                "finding_identity_digest": qh.document_digest(finding["identity"]),
                "finding_reproduction_digest": qh.document_digest(
                    finding["primary_reproduction"]
                ),
                "correspondence_rationale": (
                    "The same network evidence is retained by the failed checkout reproduction."
                ),
            },
        }
        decision["decision_id"] = qh.observation_decision_id(decision)
        return occurrence, decision

    def test_finalization_reports_intentionally_skipped_roles_without_gaps(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["contract"]["completion_tier"] = "focused"
        plan["coverage"] = [plan["coverage"][0]]
        plan["agent_assignments"] = [plan["agent_assignments"][0]]
        refresh_plan_intake(plan)
        qh.validate_plan(plan)
        ledger = merge_run_fixture(plan, [("functional.json", self.handoff)], self.triage)
        scan = scan_fixture(plan)
        manifest = qh.build_manifest(plan, ledger, scan)
        report, _ = qh.finalize_run(plan, ledger, manifest, None, scan)
        skipped = {item["role"] for item in report["orchestration"]["skipped_roles"]}
        self.assertTrue({"regression", "ux-accessibility", "cms-authoring"}.issubset(skipped))
        self.assertFalse(any(reason.startswith("role ") for reason in report["incomplete_reasons"]))
        agent = report["orchestration"]["agents"][0]
        self.assertNotIn("name", agent)
        self.assertEqual("Functional QA Specialist", agent["title"])
        self.assertEqual("functional_qa_specialist", agent["task_label"])
        self.assertEqual(agent["assigned_actor"]["agent_id"], agent["agent_id"])
        self.assertEqual("specialist", agent["actual_executors"][0]["execution_role"])
        self.assertGreater(agent["context_bytes"], 0)
        self.assertTrue(agent["context_digest"].startswith("qap-v1-"))

    def test_final_report_summarizes_planned_checkpoint_dispositions(self) -> None:
        ledger = self.merge()
        scan = scan_fixture(self.plan)
        manifest = qh.build_manifest(self.plan, ledger, scan)
        report, _ = qh.finalize_run(self.plan, ledger, manifest, None, scan)
        self.assertEqual(9, report["checkpoints"]["total"])
        self.assertEqual(8, report["checkpoints"]["by_disposition"]["pass"])
        self.assertEqual(1, report["checkpoints"]["by_disposition"]["fail"])
        self.assertEqual("auto", report["tickets"]["mode"])
        self.assertEqual("actions-ready", report["tickets"]["status"])
        self.assertEqual("pending", report["tickets"]["findings"][0]["disposition"])
        self.assertEqual(
            "derive-intake-filing-selection",
            report["tickets"]["next_action"]["kind"],
        )
        self.assertFalse(report["tickets"]["next_action"]["required"])

    def test_final_report_names_an_invoked_mapper_separately(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["contract"]["discovery"] = {
            "policy": "risk-triggered",
            "status": "performed",
            "reasons": ["The workflow required browser discovery."],
            "agent_id": "workflow-mapper",
            "model": "gpt-5.6-luna",
            "reasoning_effort": "low",
            "observed_at": "2026-09-02T15:00:00Z",
            "browser_profile": "chrome-desktop",
            "persona": "buyer",
            "evidence": [{
                "evidence_id": "mapper-navigation",
                "kind": "ui",
                "summary": "The Mapper observed the workflow boundary.",
                "redaction_status": "reviewed-safe",
            }],
            "unknowns": [],
            "cleanup": {
                "status": "completed",
                "evidence": [],
                "artifacts": [],
                "notes": "No discovery mutation remained.",
            },
        }
        refresh_plan_intake(plan)
        ledger = merge_run_fixture(
            plan,
            [("functional.json", self.handoff), *self.supporting],
            self.triage,
        )
        report, _ = qh.finalize_run(
            plan, ledger, qh.build_manifest(plan, ledger, scan_fixture(plan)),
            None, scan_fixture(plan),
        )
        mapper = next(
            actor
            for actor in report["orchestration"]["actors"]
            if actor["role"] == "mapper"
        )
        self.assertEqual(
            ("Workflow Mapper", "workflow-discovery"),
            (mapper["title"], mapper["invocation"]),
        )

    def test_final_report_keeps_product_and_orchestration_verdicts_independent(self) -> None:
        ledger = self.merge()
        scan = scan_fixture(self.plan)
        manifest = qh.build_manifest(self.plan, ledger, scan)
        orchestration = qh.build_orchestration_summary(
            self.plan["run_id"],
            [],
            [{"incident_id": "lead-browser-fallback", "status": "recovered"}],
        )
        report, _ = qh.finalize_run(
            self.plan,
            ledger,
            manifest,
            None,
            scan,
            orchestration_summary=orchestration,
            observation_log=qh.build_observation_log(self.plan["run_id"]),
        )
        self.assertIn(
            report["product_verdict"],
            {"pass", "pass-with-issues", "fail", "product-blocked", "not-determined"},
        )
        self.assertEqual("recovered", report["qa_orchestration_status"])
        self.assertEqual("recovered", report["orchestration"]["status"])
        self.assertEqual(
            [{"incident_id": "lead-browser-fallback", "status": "recovered"}],
            report["orchestration"]["incidents"],
        )

    def test_untriaged_network_anomaly_is_qa_blocked_not_product_blocked(self) -> None:
        ledger = self.merge()
        scan = scan_fixture(self.plan)
        manifest = qh.build_manifest(self.plan, ledger, scan)
        occurrence = {
            "occurrence_id": "interview-visible-404",
            "phase": "execution",
            "actor_id": "lead",
            "browser_resource_id": "chrome-tab",
            "action": "Open interview context",
            "state": "interview-loading",
            "route": "/api/interview/context",
            "method": "GET",
            "resource_type": "fetch",
            "result_class": "http-error",
            "status_code": 404,
            "redirects": 0,
            "retries": 0,
            "duration_ms": 80,
            "correlation_id": "request-404",
            "user_visible": True,
            "unexpected": True,
            "recovered": True,
            "ui_impact": "The interview displayed an error before recovering.",
            "evidence_ids": ["network-404"],
            "observed_at": "2026-09-05T19:00:00Z",
            "redaction_status": "reviewed-safe",
        }
        occurrence["symptom_fingerprint"] = qh.network_symptom_fingerprint(
            occurrence
        )
        observations = qh.build_observation_log(
            self.plan["run_id"], [occurrence]
        )
        report, exit_code = qh.finalize_run(
            self.plan,
            ledger,
            manifest,
            None,
            scan,
            observation_log=observations,
        )
        self.assertEqual("qa-orchestration-blocked", report["qa_orchestration_status"])
        self.assertNotEqual("product-blocked", report["product_verdict"])
        self.assertEqual("incomplete", report["completion_status"])
        self.assertEqual(qh.FINAL_INCOMPLETE, exit_code)
        self.assertEqual("unreconciled", report["observations"]["status"])
        self.assertEqual(
            "network-observation-triage-missing",
            report["orchestration"]["blockers"][-1]["code"],
        )
        item = report["developer_action_board"]["network_action_items"][0]
        self.assertEqual("N1", item["action_id"])
        self.assertEqual(404, item["reproduction_state"]["status_code"])
        self.assertIn("Network action items", report["developer_action_board"]["markdown"])

    def test_recovered_visible_404_pending_reproduction_cannot_finalize_complete(self) -> None:
        ledger = self.merge()
        scan = scan_fixture(self.plan)
        manifest = qh.build_manifest(self.plan, ledger, scan)
        occurrence, _ = self.bound_runtime_404(
            ledger["findings"][0],
            next(
                item["evidence_id"]
                for item in ledger["findings"][0]["evidence"]
                if item["kind"] == "network"
            ),
        )
        observations = qh.build_observation_log(self.plan["run_id"], [occurrence])
        pending = {
            "decision_id": "placeholder",
            "occurrence_id": occurrence["occurrence_id"],
            "disposition": "needs-focused-reproduction",
            "candidate_title": "Checkout request returns a visible 404",
            "finding_key": None,
            "related_occurrence_id": None,
            "rationale": "Recovery does not erase the user-visible failure.",
            "next_action": "Reproduce once in the retained authenticated tab.",
            "evidence_ids": occurrence["evidence_ids"],
            "lead_reviewed": True,
        }
        pending["decision_id"] = qh.observation_decision_id(pending)
        triage = qh.reconcile_observations(observations, [pending])
        report, exit_code = qh.finalize_run(
            self.plan,
            ledger,
            manifest,
            None,
            scan,
            observation_log=observations,
            observation_triage=triage,
        )
        self.assertEqual(qh.FINAL_INCOMPLETE, exit_code)
        self.assertEqual("incomplete", report["completion_status"])
        self.assertEqual("action-required", report["observations"]["status"])
        self.assertEqual(
            "observation-action-required",
            report["developer_action_board"]["status"],
        )
        self.assertEqual(
            "network-observation-reproduction-pending",
            report["orchestration"]["blockers"][-1]["code"],
        )

    def test_validated_network_defect_requires_the_target_findings_exact_evidence(self) -> None:
        ledger = self.merge()
        scan = scan_fixture(self.plan)
        manifest = qh.build_manifest(self.plan, ledger, scan)
        finding = ledger["findings"][0]
        network_evidence_id = next(
            item["evidence_id"]
            for item in finding["evidence"]
            if item["kind"] == "network"
        )
        occurrence, decision = self.bound_runtime_404(
            finding, network_evidence_id
        )
        observations = qh.build_observation_log(
            self.plan["run_id"], [occurrence]
        )
        observation_triage = qh.reconcile_observations(
            observations, [decision]
        )
        report, _ = qh.finalize_run(
            self.plan,
            ledger,
            manifest,
            None,
            scan,
            observation_log=observations,
            observation_triage=observation_triage,
        )
        self.assertEqual("complete", report["observations"]["status"])
        self.assertEqual(
            finding["finding_key"],
            report["observations"]["decisions"][0]["finding_key"],
        )

        unrelated_occurrence, unrelated_decision = self.bound_runtime_404(
            finding, "unrelated-network-404"
        )
        unrelated_log = qh.build_observation_log(
            self.plan["run_id"], [unrelated_occurrence]
        )
        unrelated_triage = qh.reconcile_observations(
            unrelated_log, [unrelated_decision]
        )
        with self.assertRaises(qh.HarnessError) as caught:
            qh.finalize_run(
                self.plan,
                ledger,
                manifest,
                None,
                scan,
                observation_log=unrelated_log,
                observation_triage=unrelated_triage,
            )
        self.assertIn("absent from the target finding", caught.exception.message)

    def test_draft_final_report_requests_target_before_filing_authorization(self) -> None:
        plan = plan_fixture(mode="draft")
        qh.validate_plan(plan)
        triage = triage_fixture()
        qh.validate_triage(triage, plan)
        ledger = merge_run_fixture(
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

    def test_resolved_draft_prepares_duplicate_scan_before_action_selection(self) -> None:
        plan = plan_fixture(mode="draft")
        plan["contract"]["ticketing"]["target"] = copy.deepcopy(
            self.plan["contract"]["ticketing"]["target"]
        )
        qh.validate_plan(plan)
        triage = triage_fixture()
        qh.validate_triage(triage, plan)
        ledger = merge_run_fixture(
            plan,
            [("functional.json", self.handoff), *self.supporting],
            triage,
        )
        manifest = qh.build_manifest(plan, ledger, None)
        report, _ = qh.finalize_run(plan, ledger, manifest, None)
        self.assertEqual("preparation-required", report["tickets"]["status"])
        self.assertEqual(
            "continue-ticket-preparation",
            report["tickets"]["next_action"]["kind"],
        )
        self.assertFalse(report["tickets"]["next_action"]["required"])
        self.assertIn(
            "| ID | Finding | Classification | Severity |",
            report["developer_action_board"]["markdown"],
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
        ledger = merge_run_fixture(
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
            "model": "gpt-5.6-luna",
            "reasoning_effort": "low",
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
        refresh_plan_intake(plan)
        qh.validate_plan(plan)
        ledger = merge_run_fixture(plan, [("functional.json", self.handoff), *self.supporting], self.triage)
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
        refresh_plan_intake(value)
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
        self.assertIn("unknown field", caught.exception.message)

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

    def test_azure_boards_target_is_rejected(self) -> None:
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
        self.assertIn("unknown field", caught.exception.message)

    def test_unneeded_roles_are_not_required_or_packetized(self) -> None:
        value = copy.deepcopy(self.plan)
        value["contract"]["completion_tier"] = "focused"
        value["coverage"] = [value["coverage"][0]]
        value["agent_assignments"] = [value["agent_assignments"][0]]
        refresh_plan_intake(value)
        qh.validate_plan(value)
        packets = qh.build_agent_packets(value)["packets"]
        self.assertEqual(["functional-a"], [packet["agent_id"] for packet in packets])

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
        value["source"]["roles"] = ["regression"]
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_handoff(value, self.plan)
        self.assertIn("planned assignment", caught.exception.message)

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
        refresh_plan_intake(plan)
        qh.validate_plan(plan)
        handoff = qh.build_template("handoff", "qa-run-001")
        qh.validate_handoff(handoff, plan)
        qh.validate_triage(qh.build_template("triage", "qa-run-001"), plan)
        tracker = qh.build_template("tracker-scan", "qa-run-001")
        self.assertEqual(1, len(tracker["searches"]))
        self.assertEqual(1, len(tracker["searches"][0]["matches"]))
        match = tracker["searches"][0]["matches"][0]
        self.assertNotIn("screenshot_evidence", match)
        self.assertNotIn("screenshot_evidence_validation", match)
        self.assertNotIn("screenshot_evidence_notes", match)
        tracker["searches"][0]["matches"] = []
        qh.validate_tracker_scan(tracker, plan)

if __name__ == "__main__":
    unittest.main()
