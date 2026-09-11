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
    refresh_plan_knowledge,
    remediation_plan_fixture,
)
from scripts.tests.unit.harness_result_fixtures import (
    IDENTITY,
    action_selection_fixture,
    attachment_results,
    capture_index_fixture,
    checkpoint_result_fixture,
    existing_screenshot_evidence,
    handoff_fixture,
    materialize_capture_index_files,
    merge_run_fixture,
    provider_field_validation_fixture,
    scan_fixture,
    supporting_handoffs,
    triage_fixture,
)


class HarnessSecurityFinalizationTests(unittest.TestCase):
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

    def file_authority(
        self, plan: dict, ledger: dict, manifest: dict, scan: dict
    ) -> tuple[dict, dict, dict[str, str], dict[str, str]]:
        review = qh.build_developer_action_review(plan, ledger, manifest, scan)
        selection = action_selection_fixture(review, file=("Q1",))
        return (
            review,
            selection,
            qh.selected_actions_by_tracking(selection),
            qh.ticket_action_digests_by_tracking(
                plan, ledger, manifest, review, selection, scan
            ),
        )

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
            "model": "gpt-5.6-luna",
            "reasoning_effort": "low",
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
        refresh_plan_intake(plan)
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
            "model": "gpt-5.6-luna",
            "reasoning_effort": "low",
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
        refresh_plan_intake(plan)
        qh.validate_plan(plan)
        triage = triage_fixture()
        qh.validate_triage(triage, plan)
        ledger = merge_run_fixture(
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
            for action_result in result["action_results"]:
                action_result["status"] = "completed"
                action_result["expectation_outcome"] = "matched"
                if action_result["observed"]["predicate"] == "mutation-applied":
                    action_result["observed"]["value"] = True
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
        ledger = merge_run_fixture(self.plan, [("functional.json", pending), *self.supporting], None)
        manifest = qh.build_manifest(self.plan, ledger, None)
        report, exit_code = qh.finalize_run(self.plan, ledger, manifest, None)
        self.assertEqual("incomplete", report["completion_status"])
        self.assertEqual(qh.FINAL_INCOMPLETE, exit_code)
        self.assertIn("functional-a: cleanup pending", report["incomplete_reasons"])

        complete = copy.deepcopy(pending)
        complete["cleanup"] = copy.deepcopy(self.handoff["cleanup"])
        qh.validate_handoff(complete, self.plan)
        ledger = merge_run_fixture(self.plan, [("functional.json", complete), *self.supporting], None)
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
        plan["contract"]["capture"] = {"screenshots": "off"}
        plan["contract"]["ticketing"]["attachment_policy"] = "off"
        refresh_plan_knowledge(plan)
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
                    **checkpoint_result_fixture(
                        case_id=handoff["executions"][0]["case_id"],
                        checkpoint_id=checkpoint["checkpoint_id"],
                        sequence=sequence,
                        status="blocked",
                        observed={"predicate": "accessible", "value": False},
                        evidence_ids=[f"blocked-{index}-text"],
                    ),
                    "reason": "Interactive browser capability is unavailable.",
                }
                for sequence, checkpoint in enumerate(
                    next(
                        case
                        for case in plan["coverage"]
                        if case["case_id"] == handoff["executions"][0]["case_id"]
                    )["checkpoints"],
                    start=1,
                )
            ]
            handoff["cleanup"] = {
                "status": "not-required",
                "evidence": [],
                "artifacts": [],
                "notes": "No application mutation occurred.",
            }
            qh.validate_handoff(handoff, plan)
            blocked_handoffs.append((filename, handoff))
        ledger = merge_run_fixture(plan, blocked_handoffs, None)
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
                    "attachments": attachment_results(entry, "20"),
                }
            ],
        }
        review, selection, authorized_actions, ticket_actions = self.file_authority(
            self.plan, ledger, manifest, scan
        )
        results["results"][0]["ticket_action_digest"] = ticket_actions[entry["tracking_key"]]
        qh.validate_ticket_results(
            results,
            self.plan["run_id"],
            expected_manifest_digest=qh.document_digest(manifest),
            manifest=manifest,
            authorized_actions=authorized_actions,
            authorized_ticket_action_digests=ticket_actions,
        )
        report, exit_code = qh.finalize_run(
            self.plan,
            ledger,
            manifest,
            results,
            scan,
            action_review=review,
            action_selection=selection,
        )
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
        refresh_plan_knowledge(plan)
        qh.validate_plan(plan)
        triage = copy.deepcopy(self.triage)
        triage["decisions"][0]["severity"] = "low"
        qh.validate_triage(triage, plan)
        ledger = merge_run_fixture(plan, [("functional.json", self.handoff), *self.supporting], triage)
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
                    "attachments": attachment_results(entry, "22"),
                }
            ],
        }
        review, selection, _, ticket_actions = self.file_authority(
            plan, ledger, manifest, scan
        )
        results["results"][0]["ticket_action_digest"] = ticket_actions[entry["tracking_key"]]
        report, exit_code = qh.finalize_run(
            plan,
            ledger,
            manifest,
            results,
            scan,
            action_review=review,
            action_selection=selection,
        )
        self.assertEqual("pass-with-issues", report["verdict"])
        self.assertEqual(qh.FINAL_PASS_WITH_ISSUES, exit_code)

    def test_noncritical_untriaged_failure_cannot_report_product_pass(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["contract"]["scope"][0]["critical"] = False
        plan["coverage"][0]["critical"] = False
        plan["coverage"][0]["risk"] = "low"
        refresh_plan_knowledge(plan)
        qh.validate_plan(plan)
        ledger = merge_run_fixture(
            plan,
            [("functional.json", self.handoff), *self.supporting],
            None,
        )
        manifest = qh.build_manifest(plan, ledger, None)

        report, exit_code = qh.finalize_run(plan, ledger, manifest, None)

        self.assertEqual(1, report["coverage"]["by_disposition"]["fail"])
        self.assertEqual("pass-with-issues", report["known_test_outcome"])
        self.assertEqual("pass-with-issues", report["product_verdict"])
        self.assertNotEqual("pass", report["product_verdict"])
        self.assertEqual("incomplete", report["completion_status"])
        self.assertEqual("blocked", report["verdict"])
        self.assertEqual(qh.FINAL_INCOMPLETE, exit_code)

    def test_sole_not_a_defect_finding_does_not_create_issue_verdict(self) -> None:
        plan = copy.deepcopy(self.plan)
        plan["contract"]["scope"][0]["critical"] = False
        plan["coverage"][0]["critical"] = False
        plan["coverage"][0]["risk"] = "low"
        refresh_plan_knowledge(plan)
        qh.validate_plan(plan)
        triage = copy.deepcopy(self.triage)
        triage["decisions"][0].update(
            {"disposition": "not-a-defect", "notes": "Behavior matches the approved requirement."}
        )
        qh.validate_triage(triage, plan)
        ledger = merge_run_fixture(plan, [("functional.json", self.handoff), *self.supporting], triage)
        scan = scan_fixture(plan)
        manifest = qh.build_manifest(plan, ledger, scan)
        report, exit_code = qh.finalize_run(plan, ledger, manifest, None, scan)
        self.assertEqual("pass", report["verdict"])
        self.assertEqual(qh.FINAL_PASS, exit_code)


if __name__ == "__main__":
    unittest.main()
