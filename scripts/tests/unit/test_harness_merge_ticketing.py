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


class HarnessMergeTicketingTests(unittest.TestCase):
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
        regression = handoff_fixture("functional-a", "functional", "b")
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
        uncertain = handoff_fixture("functional-a", "functional", "b")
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
        conflicting = handoff_fixture("functional-a", "functional", "b")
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
        regression = handoff_fixture("functional-a", "functional", "b")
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
        refresh_plan_intake(plan)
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
                    "legacy_key_match": False,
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
                            "legacy_tracking_key": None,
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
                    "legacy_tracking_key": None,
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


if __name__ == "__main__":
    unittest.main()
