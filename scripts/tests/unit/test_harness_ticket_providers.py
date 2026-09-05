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


class HarnessTicketProviderTests(unittest.TestCase):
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
