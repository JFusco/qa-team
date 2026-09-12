#!/usr/bin/env python3
"""Focused deterministic QA harness contract tests."""

from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh

from scripts.tests.unit.harness_plan_fixtures import (
    plan_fixture,
)
from scripts.tests.unit.harness_result_fixtures import (
    IDENTITY,
    action_selection_fixture,
    handoff_fixture,
    merge_run_fixture,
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
        return merge_run_fixture(
            self.plan,
            handoffs or [("functional.json", self.handoff), *self.supporting],
            self.triage,
        )

    def file_selection(
        self, plan: dict, ledger: dict, manifest: dict, scan: dict
    ) -> tuple[dict, dict]:
        review = qh.build_developer_action_review(plan, ledger, manifest, scan)
        selection = action_selection_fixture(review, file=("Q1",))
        return review, selection

    def ticket_authority(
        self, plan: dict, ledger: dict, manifest: dict, scan: dict
    ) -> tuple[dict[str, str], dict[str, str]]:
        review, selection = self.file_selection(plan, ledger, manifest, scan)
        return (
            qh.selected_actions_by_tracking(selection),
            qh.ticket_action_digests_by_tracking(
                plan, ledger, manifest, review, selection, scan
            ),
        )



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
        }
        ledger = self.merge()
        scan = scan_fixture(self.plan, matches=[match])
        manifest = qh.build_manifest(self.plan, ledger, scan)
        actions, action_digests = self.ticket_authority(
            self.plan, ledger, manifest, scan
        )
        invalid = {
            "tracking_key": key,
            "ticket_action_digest": action_digests[key],
            "status": "created",
            "verified": True,
            "url": match["url"],
            "external_id": match["external_id"],
        }
        with self.assertRaises(qh.HarnessError) as caught:
            qh.record_ticket_result(
                self.plan,
                ledger,
                manifest,
                scan,
                None,
                invalid,
                authorized_actions=actions,
                authorized_ticket_action_digests=action_digests,
            )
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
        }
        ledger = self.merge()
        scan = scan_fixture(self.plan, matches=[match])
        manifest = qh.build_manifest(self.plan, ledger, scan)
        actions, action_digests = self.ticket_authority(
            self.plan, ledger, manifest, scan
        )
        invalid = {
            "tracking_key": key,
            "ticket_action_digest": action_digests[key],
            "status": "reused",
            "verified": True,
            "url": "https://evil.example/issues/17",
            "external_id": "17",
        }
        with self.assertRaises(qh.HarnessError) as caught:
            qh.record_ticket_result(
                self.plan,
                ledger,
                manifest,
                scan,
                None,
                invalid,
                authorized_actions=actions,
                authorized_ticket_action_digests=action_digests,
            )
        self.assertEqual("REUSE_RESULT_MISMATCH", caught.exception.error_code)

    def test_created_ticket_needs_no_attachment_relations(self) -> None:
        ledger = self.merge()
        scan = scan_fixture(self.plan)
        manifest = qh.build_manifest(self.plan, ledger, scan)
        entry = manifest["entries"][0]
        actions, action_digests = self.ticket_authority(self.plan, ledger, manifest, scan)
        self.assertNotIn("attachments", entry)
        record = {
            "tracking_key": entry["tracking_key"],
            "ticket_action_digest": action_digests[entry["tracking_key"]],
            "status": "created", "verified": True,
            "url": "https://github.com/example/web-app/issues/31", "external_id": "31",
        }
        results, operation = qh.record_ticket_result(
            self.plan, ledger, manifest, scan, None, record,
            authorized_actions=actions, authorized_ticket_action_digests=action_digests,
        )
        self.assertEqual("created", operation)
        self.assertNotIn("attachments", results["results"][0])

    def test_terminal_failure_shapes_distinguish_absent_and_partial_tickets(self) -> None:
        ledger = self.merge()
        scan = scan_fixture(self.plan)
        manifest = qh.build_manifest(self.plan, ledger, scan)
        entry = manifest["entries"][0]
        actions, action_digests = self.ticket_authority(
            self.plan, ledger, manifest, scan
        )
        base = {
            "tracking_key": entry["tracking_key"],
            "ticket_action_digest": action_digests[entry["tracking_key"]],
            "status": "failed",
            "verified": False,
            "message": "The provider rejected the request.",
        }
        qh.record_ticket_result(
            self.plan,
            ledger,
            manifest,
            scan,
            None,
            base,
            authorized_actions=actions,
            authorized_ticket_action_digests=action_digests,
        )

        failed_with_identity = {
            **base,
            "url": "https://github.com/example/web-app/issues/31",
            "external_id": "31",
        }
        with self.assertRaises(qh.HarnessError) as caught:
            qh.record_ticket_result(
                self.plan,
                ledger,
                manifest,
                scan,
                None,
                failed_with_identity,
                authorized_actions=actions,
                authorized_ticket_action_digests=action_digests,
            )
        self.assertIn("use partial", caught.exception.message)

        partial_without_message = {
            **failed_with_identity,
            "status": "partial",
        }
        partial_without_message.pop("message")
        with self.assertRaises(qh.HarnessError) as caught:
            qh.record_ticket_result(
                self.plan,
                ledger,
                manifest,
                scan,
                None,
                partial_without_message,
                authorized_actions=actions,
                authorized_ticket_action_digests=action_digests,
            )
        self.assertIn("terminal provider message", caught.exception.message)

    def test_reused_ticket_needs_no_screenshot_evidence(self) -> None:
        key = qh.tracking_key(
            self.plan["contract"]["ticketing"]["target"], qh.finding_key(IDENTITY)
        )
        match = {
            "url": "https://github.com/example/web-app/issues/17",
            "external_id": "17",
            "state": "open",
            "title": "[Bug] Rapid checkout submission creates duplicate orders",
            "key_match": True,
            "title_match": True,
            "observed_tracking_key": key,
            "key_evidence": "Exact tracking-key line observed in the issue body.",
        }
        ledger = self.merge()
        scan = scan_fixture(self.plan, matches=[match])
        manifest = qh.build_manifest(self.plan, ledger, scan)
        actions, action_digests = self.ticket_authority(
            self.plan, ledger, manifest, scan
        )
        results, _ = qh.record_ticket_result(
                self.plan,
                ledger,
                manifest,
                scan,
                None,
                {
                    "tracking_key": key,
                    "ticket_action_digest": action_digests[key],
                    "status": "reused",
                    "verified": True,
                    "url": match["url"],
                    "external_id": match["external_id"],
                },
                authorized_actions=actions,
                authorized_ticket_action_digests=action_digests,
            )
        self.assertEqual("reused", results["results"][0]["status"])
        self.assertNotIn("attachments", results["results"][0])

    def test_finalize_revalidates_result_operation_destination_and_verification(self) -> None:
        ledger = self.merge()
        scan = scan_fixture(self.plan)
        manifest = qh.build_manifest(self.plan, ledger, scan)
        entry = manifest["entries"][0]
        review, selection = self.file_selection(
            self.plan, ledger, manifest, scan
        )
        action_digests = qh.ticket_action_digests_by_tracking(
            self.plan, ledger, manifest, review, selection, scan
        )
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
                    "ticket_action_digest": action_digests[entry["tracking_key"]],
                    "status": "created",
                    "verified": True,
                    "url": "https://evil.example/example/web-app/issues/55",
                    "external_id": "55",
                }
            ],
        }
        with self.assertRaises(qh.HarnessError) as caught:
            qh.finalize_run(
                self.plan,
                ledger,
                manifest,
                evil,
                scan,
                action_review=review,
                action_selection=selection,
            )
        self.assertEqual("TICKET_DESTINATION_MISMATCH", caught.exception.error_code)
        wrong_operation = copy.deepcopy(evil)
        wrong_operation["results"][0].update(
            {
                "status": "reused",
                "url": "https://github.com/example/web-app/issues/55",
            }
        )
        with self.assertRaises(qh.HarnessError) as caught:
            qh.finalize_run(
                self.plan,
                ledger,
                manifest,
                wrong_operation,
                scan,
                action_review=review,
                action_selection=selection,
            )
        self.assertEqual("TICKET_OPERATION_RESULT_MISMATCH", caught.exception.error_code)
        unverified = copy.deepcopy(evil)
        unverified["results"][0].update(
            {"verified": False, "url": "https://github.com/example/web-app/issues/55"}
        )
        with self.assertRaises(qh.HarnessError) as caught:
            qh.finalize_run(
                self.plan,
                ledger,
                manifest,
                unverified,
                scan,
                action_review=review,
                action_selection=selection,
            )
        self.assertEqual("TICKET_VERIFICATION_MISMATCH", caught.exception.error_code)

if __name__ == "__main__":
    unittest.main()
