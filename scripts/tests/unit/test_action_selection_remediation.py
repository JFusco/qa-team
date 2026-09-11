#!/usr/bin/env python3
"""Focused tests for digest-bound developer action enforcement."""

from __future__ import annotations

import copy
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import qa_harness as qh
from qa_harness_lib.tickets.manifest_build import _sequence_entries

from scripts.tests.unit.harness_plan_fixtures import plan_fixture, remediation_plan_fixture
from scripts.tests.unit.harness_result_fixtures import (
    action_selection_fixture,
    attachment_results,
    existing_screenshot_evidence,
    handoff_fixture,
    merge_run_fixture,
    scan_fixture,
    supporting_handoffs,
    triage_fixture,
)


class ActionSelectionRemediationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.plan = remediation_plan_fixture()
        qh.validate_plan(self.plan)
        self.ledger = merge_run_fixture(
            self.plan,
            [("functional.json", handoff_fixture()), *supporting_handoffs()],
            triage_fixture(),
        )
        self.scan = scan_fixture(self.plan)
        self.manifest = qh.build_manifest(self.plan, self.ledger, self.scan)
        self.entry = self.manifest["entries"][0]
        self.review = qh.build_developer_action_review(
            self.plan, self.ledger, self.manifest, self.scan
        )

    def selection(self, action: str | None = None) -> dict:
        return action_selection_fixture(
            self.review,
            file=("Q1",) if action == "FILE" else (),
            fix=("Q1",) if action == "FIX" else (),
        )

    def ticket_results(self, action: str = "FIX") -> dict:
        selection = self.selection(action)
        ticket_actions = qh.ticket_action_digests_by_tracking(
            self.plan, self.ledger, self.manifest, self.review, selection, self.scan
        )
        return {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "ticket-results",
            "run_id": self.plan["run_id"],
            "manifest_digest": qh.document_digest(self.manifest),
            "results": [
                {
                    "tracking_key": self.entry["tracking_key"],
                    "ticket_action_digest": ticket_actions[self.entry["tracking_key"]],
                    "status": "created",
                    "verified": True,
                    "url": "https://github.com/example/web-app/issues/23",
                    "external_id": "23",
                    "attachments": attachment_results(self.entry, "23"),
                }
            ],
        }

    def build(self, selection: dict, results: dict | None) -> dict:
        return qh.build_remediation_plan(
            self.plan,
            self.ledger,
            self.manifest,
            results,
            self.scan,
            action_review=self.review,
            action_selection=selection,
        )

    def test_only_fix_selection_enters_remediation(self) -> None:
        for action, selected_results in (
            ("FILE", self.ticket_results("FILE")), (None, None)
        ):
            with self.subTest(action=action), self.assertRaises(qh.HarnessError) as caught:
                self.build(self.selection(action), selected_results)
            self.assertIn("at least one selected FIX", caught.exception.message)

        fix = self.selection("FIX")
        results = self.ticket_results()
        fix_plan = self.build(fix, results)
        self.assertEqual(1, len(fix_plan["clusters"]))
        self.assertEqual(qh.document_digest(self.review), fix_plan["action_review_digest"])
        self.assertEqual(qh.document_digest(fix), fix_plan["action_selection_digest"])
        qh.validate_remediation_plan(
            fix_plan,
            self.plan,
            self.ledger,
            self.manifest,
            results,
            self.scan,
            action_review=self.review,
            action_selection=fix,
        )

    def test_fix_requires_a_verified_created_or_reused_ticket(self) -> None:
        fix = self.selection("FIX")
        blocked = self.build(fix, None)
        self.assertEqual([], blocked["clusters"])
        self.assertIn(
            "ticket-not-verified",
            {item["blocker"] for item in blocked["decisions"]},
        )

        unverified = self.ticket_results()
        unverified["results"][0].update(
            {
                "status": "failed",
                "verified": False,
                "url": None,
                "external_id": None,
                "message": "Provider write failed before verification.",
            }
        )
        unverified["results"][0].pop("attachments")
        blocked = self.build(fix, unverified)
        self.assertEqual([], blocked["clusters"])
        self.assertIn(
            "ticket-not-verified",
            {item["blocker"] for item in blocked["decisions"]},
        )

    def test_unselected_provider_results_and_writes_are_rejected(self) -> None:
        deferred = self.selection()
        with self.assertRaises(qh.HarnessError) as caught:
            self.build(deferred, self.ticket_results())
        self.assertIn("current FILE or FIX selection", caught.exception.message)
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_ticket_action_authorization(
                self.review,
                deferred,
                self.entry["tracking_key"],
                plan=self.plan,
                ledger=self.ledger,
                manifest=self.manifest,
                scan=self.scan,
            )
        self.assertIn("not authorized", caught.exception.message)

    def test_action_bound_plan_requires_current_authority(self) -> None:
        fix = self.selection("FIX")
        remediation = self.build(fix, self.ticket_results())
        with self.assertRaises(qh.HarnessError) as caught:
            qh.validate_remediation_plan(
                remediation,
                self.plan,
                self.ledger,
                self.manifest,
                self.ticket_results(),
                self.scan,
            )
        self.assertIn("requires its review and selection", caught.exception.message)

    def test_cli_accepts_optional_action_authority_paths(self) -> None:
        parser = qh.build_parser()
        common = [
            "--plan", "plan.json", "--ledger", "ledger.json",
            "--handoffs-dir", "handoffs", "--manifest", "manifest.json",
            "--action-review", "review.json", "--action-selection", "selection.json",
        ]
        remediation = parser.parse_args(
            ["remediation-plan", *common, "--out", "remediation.json"]
        )
        self.assertEqual(Path("selection.json"), remediation.action_selection)
        finalization = parser.parse_args(
            ["finalize", *common, "--out", "report.json"]
        )
        self.assertEqual(Path("review.json"), finalization.action_review)

    def test_cli_action_selection_accepts_only_typed_input(self) -> None:
        parser = qh.build_parser()
        arguments = [
            "action-selection",
            "--plan", "plan.json",
            "--ledger", "ledger.json",
            "--handoffs-dir", "handoffs",
            "--manifest", "manifest.json",
            "--review", "review.json",
            "--input", "selection-input.json",
            "--out", "selection.json",
        ]
        parsed = parser.parse_args(arguments)
        self.assertEqual(Path("selection-input.json"), parsed.input)
        self.assertFalse(hasattr(parsed, "reply"))
        self.assertFalse(hasattr(parsed, "reply_file"))
        with self.assertRaises(qh.HarnessError) as caught:
            parser.parse_args([*arguments, "--reply", "FILE Q1"])
        self.assertIn("unrecognized arguments", caught.exception.message)

    def test_finalizer_records_selection_and_deferral_is_not_missing_ticket(self) -> None:
        deferred = self.selection()
        report, _ = qh.finalize_run(
            self.plan,
            self.ledger,
            self.manifest,
            None,
            self.scan,
            action_review=self.review,
            action_selection=deferred,
        )
        self.assertEqual(deferred["selection_id"], report["developer_action_board"]["selection_id"])
        self.assertFalse(
            any("missing ticket result" in reason for reason in report["incomplete_reasons"])
        )
        self.assertEqual("deferred-by-user", report["tickets"]["status"])
        self.assertEqual(
            "deferred-by-user", report["tickets"]["findings"][0]["disposition"]
        )
        self.assertEqual("none", report["tickets"]["next_action"]["kind"])
        self.assertEqual("not-requested", report["remediation"]["status"])
        self.assertEqual("selected", report["developer_action_board"]["status"])
        self.assertNotIn("reply_syntax", report["developer_action_board"])
        self.assertNotIn("Reply with:", report["developer_action_board"]["markdown"])

    def test_none_preserves_held_and_suppressed_non_actionable_rows(self) -> None:
        held_manifest = qh.build_manifest(self.plan, self.ledger, None)
        held_review = qh.build_developer_action_review(
            self.plan, self.ledger, held_manifest
        )
        held_selection = action_selection_fixture(held_review)
        self.assertEqual([], held_selection["deferred_by_user"])
        self.assertEqual("non-actionable", held_selection["bindings"][0]["action"])
        held_summary = qh.summarize_ticket_handoff(
            held_manifest, {}, held_review, held_selection
        )
        self.assertEqual("held", held_summary["findings"][0]["disposition"])
        self.assertEqual("publishing-incomplete", held_summary["status"])
        _, held_incomplete = qh.summarize_ticket_completion(
            held_manifest,
            {},
            qh.selected_actions_by_tracking(held_selection),
        )
        self.assertTrue(any("ticket handling held" in item for item in held_incomplete))

        triage = copy.deepcopy(triage_fixture())
        triage["decisions"][0].update({
            "disposition": "not-a-defect",
            "notes": "Behavior matches the approved requirement.",
        })
        ledger = merge_run_fixture(
            self.plan,
            [("functional.json", handoff_fixture()), *supporting_handoffs()],
            triage,
        )
        manifest = qh.build_manifest(self.plan, ledger, self.scan)
        review = qh.build_developer_action_review(
            self.plan, ledger, manifest, self.scan
        )
        selection = action_selection_fixture(review)
        self.assertEqual([], selection["deferred_by_user"])
        self.assertEqual("non-actionable", selection["bindings"][0]["action"])
        summary = qh.summarize_ticket_handoff(manifest, {}, review, selection)
        self.assertEqual("suppressed", summary["findings"][0]["disposition"])
        self.assertEqual("no-tickets-needed", summary["status"])

    def test_file_only_selection_does_not_require_a_remediation_plan(self) -> None:
        selection = self.selection("FILE")
        report, _ = qh.finalize_run(
            self.plan,
            self.ledger,
            self.manifest,
            self.ticket_results("FILE"),
            self.scan,
            action_review=self.review,
            action_selection=selection,
        )
        self.assertEqual("not-requested", report["remediation"]["status"])

    def test_selected_file_promotes_a_scanned_draft_to_verified_creation(self) -> None:
        plan = plan_fixture(mode="draft")
        plan["contract"]["ticketing"]["target"] = copy.deepcopy(
            self.plan["contract"]["ticketing"]["target"]
        )
        qh.validate_plan(plan)
        ledger = merge_run_fixture(
            plan,
            [("functional.json", handoff_fixture()), *supporting_handoffs()],
            triage_fixture(),
        )
        scan = scan_fixture(plan)
        manifest = qh.build_manifest(plan, ledger, scan)
        entry = manifest["entries"][0]
        self.assertEqual("draft", entry["operation"])
        review = qh.build_developer_action_review(plan, ledger, manifest, scan)
        selection = action_selection_fixture(review, file=("Q1",))
        actions = qh.selected_actions_by_tracking(selection)
        record = {
            "tracking_key": entry["tracking_key"],
            "ticket_action_digest": qh.ticket_action_digests_by_tracking(
                plan, ledger, manifest, review, selection, scan
            )[entry["tracking_key"]],
            "status": "created",
            "verified": True,
            "url": "https://github.com/example/web-app/issues/24",
            "external_id": "24",
            "attachments": attachment_results(entry, "24"),
        }
        results, _ = qh.record_ticket_result(
            plan, ledger, manifest, scan, None, record,
            authorized_actions=actions,
            authorized_ticket_action_digests=qh.ticket_action_digests_by_tracking(
                plan, ledger, manifest, review, selection, scan
            ),
        )
        qh.validate_ticket_results(
            results, plan["run_id"], manifest=manifest,
            authorized_actions=actions,
            authorized_ticket_action_digests=qh.ticket_action_digests_by_tracking(
                plan, ledger, manifest, review, selection, scan
            ),
        )

    def test_unscanned_draft_requests_preparation_before_file_selection(self) -> None:
        plan = plan_fixture(mode="draft")
        plan["contract"]["ticketing"]["target"] = copy.deepcopy(
            self.plan["contract"]["ticketing"]["target"]
        )
        qh.validate_plan(plan)
        ledger = merge_run_fixture(
            plan,
            [("functional.json", handoff_fixture()), *supporting_handoffs()],
            triage_fixture(),
        )
        manifest = qh.build_manifest(plan, ledger, None)
        review = qh.build_developer_action_review(plan, ledger, manifest)
        item = review["items"][0]
        self.assertEqual("scan-required", item["ticket_readiness"])
        self.assertEqual("PREPARE", item["recommended_action"])
        self.assertNotIn("FILE", item["available_actions"])

    def test_scanned_draft_promotion_respects_new_ticket_cap(self) -> None:
        entries = [
            {
                "operation": "draft",
                "eligible": False,
                "reason_codes": [],
                "dedupe": {
                    "search_performed": True,
                    "exact_key_match_count": 0,
                    "title_only_match_count": 0,
                },
            }
            for _ in range(2)
        ]
        _sequence_entries(entries, 1)
        self.assertEqual("draft", entries[0]["operation"])
        self.assertEqual("hold", entries[1]["operation"])
        self.assertIn(
            "G016_NEW_TICKET_LIMIT_REACHED", entries[1]["reason_codes"]
        )

    def test_exact_existing_ticket_can_be_selected_as_file_and_reused(self) -> None:
        key = self.entry["tracking_key"]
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
        manifest = qh.build_manifest(self.plan, self.ledger, scan)
        entry = manifest["entries"][0]
        self.assertEqual("reuse", entry["operation"])
        review = qh.build_developer_action_review(
            self.plan, self.ledger, manifest, scan
        )
        self.assertIn("FILE", review["items"][0]["available_actions"])
        self.assertEqual("FIX", review["items"][0]["recommended_action"])
        selection = action_selection_fixture(review, file=("Q1",))
        actions = qh.selected_actions_by_tracking(selection)
        ticket_actions = qh.ticket_action_digests_by_tracking(
            self.plan, self.ledger, manifest, review, selection, scan
        )
        results, _ = qh.record_ticket_result(
            self.plan,
            self.ledger,
            manifest,
            scan,
            None,
            {
                "tracking_key": key,
                "ticket_action_digest": ticket_actions[key],
                "status": "reused",
                "verified": True,
                "url": match["url"],
                "external_id": match["external_id"],
            },
            authorized_actions=actions,
            authorized_ticket_action_digests=ticket_actions,
        )
        qh.validate_ticket_results(
            results,
            self.plan["run_id"],
            manifest=manifest,
            authorized_actions=actions,
            authorized_ticket_action_digests=ticket_actions,
        )

    def test_held_provider_row_keeps_a_complete_nonfileable_draft(self) -> None:
        manifest = qh.build_manifest(self.plan, self.ledger, None)
        self.assertEqual("hold", manifest["entries"][0]["operation"])
        review = qh.build_developer_action_review(
            self.plan, self.ledger, manifest
        )
        item = review["items"][0]
        self.assertEqual([], item["available_actions"])
        self.assertTrue(item["reason_codes"])
        self.assertIsNotNone(item["ticket_draft"])
        self.assertFalse(item["ticket_draft"]["exact_for_filing"])
        self.assertTrue(item["ticket_draft"]["body"])


if __name__ == "__main__":
    unittest.main()
