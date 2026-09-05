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
    attachment_results,
    capture_index_fixture,
    existing_screenshot_evidence,
    handoff_fixture,
    materialize_capture_index_files,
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
        return qh.merge_run(
            self.plan,
            handoffs or [("functional.json", self.handoff), *self.supporting],
            self.triage,
        )
    def test_finalization_reports_intentionally_skipped_roles_without_gaps(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["contract"]["completion_tier"] = "focused"
        plan["coverage"] = [plan["coverage"][0]]
        plan["agent_assignments"] = [plan["agent_assignments"][0]]
        refresh_plan_intake(plan)
        qh.validate_plan(plan)
        ledger = qh.merge_run(plan, [("functional.json", self.handoff)], self.triage)
        scan = scan_fixture(plan)
        manifest = qh.build_manifest(plan, ledger, scan)
        report, _ = qh.finalize_run(plan, ledger, manifest, None, scan)
        skipped = {item["role"] for item in report["orchestration"]["skipped_roles"]}
        self.assertTrue({"regression", "ux-accessibility", "cms-authoring"}.issubset(skipped))
        self.assertFalse(any(reason.startswith("role ") for reason in report["incomplete_reasons"]))
        agent = report["orchestration"]["agents"][0]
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
            "model": "gpt-5.4-mini",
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
        tracker["searches"][0]["matches"] = []
        qh.validate_tracker_scan(tracker, plan)

if __name__ == "__main__":
    unittest.main()
