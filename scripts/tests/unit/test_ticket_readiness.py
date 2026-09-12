"""Ticket drafts and FIX authority are independent of optional delivery."""
from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import qa_harness as qh
from qa_harness_lib.tickets.readiness import build_finding_readiness
from scripts.tests.unit.harness_plan_fixtures import plan_fixture, remediation_plan_fixture
from scripts.tests.unit.harness_result_fixtures import (
    action_selection_fixture, handoff_fixture, merge_run_fixture,
    scan_fixture, supporting_handoffs, triage_fixture,
)


class TicketReadinessTests(unittest.TestCase):
    def inputs(self, plan: dict, scan: dict | None = None) -> tuple[dict, dict]:
        qh.validate_plan(plan)
        ledger = merge_run_fixture(
            plan, [("functional.json", handoff_fixture()), *supporting_handoffs()], triage_fixture()
        )
        return ledger, qh.build_manifest(plan, ledger, scan)

    def test_off_never_generates_a_draft_or_requests_delivery(self) -> None:
        plan = plan_fixture(mode="off")
        ledger, manifest = self.inputs(plan)
        row = build_finding_readiness(plan, ledger, manifest)[0]
        self.assertEqual("not-applicable", row["ticket_readiness"])
        self.assertEqual(["TICKETING_NOT_REQUESTED"], row["reason_codes"])
        self.assertIsNone(row["ticket_draft"])
        self.assertEqual({"status": "not-created"}, row["delivery"])

    def test_unresolved_destination_keeps_a_complete_local_draft(self) -> None:
        plan = plan_fixture(mode="draft")
        ledger, manifest = self.inputs(plan)
        row = build_finding_readiness(plan, ledger, manifest)[0]
        self.assertEqual("needs-info", row["ticket_readiness"])
        self.assertIn("TICKET_DESTINATION_REQUIRED", row["reason_codes"])
        self.assertIsNone(row["ticket_draft"]["destination"])
        self.assertIn("Steps to reproduce", row["ticket_draft"]["body"])
        self.assertNotIn("attachments", row["ticket_draft"])

    def test_complete_draft_is_ready_without_implicit_publication(self) -> None:
        plan = plan_fixture()
        plan["contract"]["ticketing"]["mode"] = "draft"
        plan["contract"]["ticketing"].pop("authorization_source")
        ledger, manifest = self.inputs(plan)
        row = build_finding_readiness(plan, ledger, manifest)[0]
        self.assertEqual("ready", row["ticket_readiness"])
        self.assertEqual("github-issue-creator", row["ticket_draft"]["skill"])
        self.assertEqual(plan["contract"]["ticketing"]["target"], row["ticket_draft"]["destination"])
        self.assertEqual("not-created", row["delivery"]["status"])
        self.assertNotIn("attachments", manifest["entries"][0])

    def test_requested_metadata_must_be_validated(self) -> None:
        plan = plan_fixture()
        plan["contract"]["ticketing"]["requested_labels"] = ["bug"]
        ledger, manifest = self.inputs(plan)
        row = build_finding_readiness(plan, ledger, manifest)[0]
        self.assertEqual("needs-info", row["ticket_readiness"])
        self.assertIn("G015_METADATA_VALIDATION_FAILED", row["reason_codes"])
        scan = scan_fixture(plan)
        scan["searches"][0]["metadata_validation"] = "passed"
        ledger, manifest = self.inputs(plan, scan)
        ready = build_finding_readiness(plan, ledger, manifest, scan)[0]
        self.assertEqual("ready", ready["ticket_readiness"])
        self.assertEqual(["bug"], ready["ticket_draft"]["metadata"]["labels"])

    def test_delivery_failure_does_not_change_draft_readiness(self) -> None:
        plan = plan_fixture()
        scan = scan_fixture(plan)
        ledger, manifest = self.inputs(plan, scan)
        entry = manifest["entries"][0]
        for status in ("failed", "partial"):
            with self.subTest(status=status):
                result = {
                    "tracking_key": entry["tracking_key"],
                    "status": status,
                    "message": "Provider unavailable",
                }
                if status == "partial":
                    result.update(
                        {
                            "url": "https://github.com/example/web-app/issues/31",
                            "external_id": "31",
                        }
                    )
                results = {"results": [result]}
                row = build_finding_readiness(plan, ledger, manifest, scan, results=results)[0]
                self.assertEqual("ready", row["ticket_readiness"])
                self.assertEqual("failed", row["delivery"]["status"])
                self.assertEqual(status, row["delivery"]["provider_status"])

    def test_fix_selection_never_authorizes_ticket_creation(self) -> None:
        plan = remediation_plan_fixture()
        scan = scan_fixture(plan)
        ledger, manifest = self.inputs(plan, scan)
        review = qh.build_developer_action_review(plan, ledger, manifest, scan)
        selection = action_selection_fixture(review, fix=("Q1",))
        self.assertEqual({}, qh.ticket_action_digests_by_tracking(plan, ledger, manifest, review, selection, scan))
        with self.assertRaises(qh.HarnessError):
            qh.build_ticket_action(plan, ledger, manifest, review, selection, manifest["entries"][0]["tracking_key"], scan)
        remediation = qh.build_remediation_plan(plan, ledger, manifest, None, scan, action_review=review, action_selection=selection)
        self.assertEqual(1, len(remediation["clusters"]))
        self.assertEqual([], remediation["clusters"][0]["tickets"])

    def test_unreviewed_finding_cannot_become_fix_ready(self) -> None:
        plan = remediation_plan_fixture()
        ledger, manifest = self.inputs(plan)
        altered = copy.deepcopy(ledger)
        altered["findings"][0]["triage"]["expected_behavior_confirmed"] = False
        altered = qh.seal_artifact(altered)
        manifest = qh.build_manifest(plan, altered, None)
        review = qh.build_developer_action_review(plan, altered, manifest)
        self.assertNotIn("FIX", review["items"][0]["available_actions"])
        with self.assertRaises(qh.HarnessError):
            action_selection_fixture(review, fix=("Q1",))


if __name__ == "__main__":
    unittest.main()
