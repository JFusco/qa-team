#!/usr/bin/env python3
"""Focused deterministic gates for the post-handoff run-next tail."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh
from qa_harness_lib.execution.scan import build_scan_plan
from qa_harness_lib.orchestration.run_next_delivery import (
    reduce_ticket_delivery,
    reduce_tracker_scan,
)
from qa_harness_lib.orchestration.run_next_remediation import (
    reduce_remediation_delivery,
)
from qa_harness_lib.tickets.action_review import (
    ACTION_SELECTION_INPUT_SCHEMA_VERSION,
    build_action_selection_from_input,
)
from scripts.tests.unit.harness_plan_fixtures import (
    plan_fixture,
    remediation_plan_fixture,
)
from scripts.tests.unit.harness_result_fixtures import (
    handoff_fixture,
    merge_run_fixture,
    scan_fixture,
    supporting_handoffs,
    triage_fixture,
)

EVALUATED_AT = "2026-09-10T14:10:00Z"


def _run_directory(root: Path, plan: dict, ledger: dict, triage: dict) -> Path:
    run_dir = root / ".qa" / "runs" / plan["run_id"]
    for relative in ("tickets/actions", "handoffs"):
        (run_dir / relative).mkdir(parents=True, exist_ok=True)
    qh.atomic_write_json(run_dir / "plan.json", plan)
    qh.atomic_write_json(run_dir / "ledger.json", ledger)
    qh.atomic_write_json(run_dir / "triage.json", triage)
    return run_dir


def _ledger(plan: dict, triage: dict) -> dict:
    return merge_run_fixture(
        plan,
        [("functional.json", handoff_fixture()), *supporting_handoffs()],
        triage,
    )


def _selection(review: dict, action: str) -> dict:
    return build_action_selection_from_input(
        review,
        {
            "schema_version": ACTION_SELECTION_INPUT_SCHEMA_VERSION,
            "kind": "action-selection-input",
            "review_id": review["review_id"],
            "file": ["Q1"] if action == "FILE" else [],
            "fix": ["Q1"] if action == "FIX" else [],
        },
    )


def _ticket_results(
    plan: dict,
    manifest: dict,
    ticket_action: dict,
) -> dict:
    entry = manifest["entries"][0]
    return {
        "schema_version": qh.SCHEMA_VERSION,
        "kind": "ticket-results",
        "run_id": plan["run_id"],
        "manifest_digest": qh.document_digest(manifest),
        "results": [
            {
                "tracking_key": entry["tracking_key"],
                "ticket_action_digest": qh.document_digest(ticket_action),
                "status": "created",
                "verified": True,
                "url": "https://github.com/example/web-app/issues/23",
                "external_id": "23",
            }
        ],
    }


def _fixed_handoff(plan: dict, remediation: dict) -> dict:
    cluster = remediation["clusters"][0]
    return {
        "schema_version": qh.SCHEMA_VERSION,
        "kind": "fix-handoff",
        "run_id": plan["run_id"],
        "remediation_plan_digest": qh.document_digest(remediation),
        "cluster_id": cluster["cluster_id"],
        "source": {
            "agent_id": "fixer-checkout",
            "model": "gpt-5.6-terra",
            "reasoning_effort": "medium",
            "roles": ["fixer"],
        },
        "attempt": 1,
        "status": "fixed",
        "base_sha": cluster["base_sha"],
        "worktree": "/tmp/qa-fix-checkout",
        "root_cause": "The submit action accepted a repeated request.",
        "changed_files": ["src/checkout/submit.ts"],
        "commit": {
            "message": (
                "fix(checkout): prevent duplicate submission\n\n"
                "Bind submission to one accepted request.\n\n"
                f"Refs: {cluster['finding_keys'][0]}\n"
                f"QA-Run: {plan['run_id']}\n"
                "Tests: pnpm test passed"
            ),
            "policy_source": "conventional-commits",
            "validator_argv": [],
            "validation_status": "passed",
            "evidence": "The deterministic fallback policy passed.",
        },
        "tests": [
            {
                "command_argv": ["pnpm", "test"],
                "status": "passed",
                "evidence": "The repository test suite passed.",
            }
        ],
        "patch_digest": "sha256:" + "b" * 64,
        "blockers": [],
    }


def _failed_handoff(plan: dict, remediation: dict, attempt: int) -> dict:
    handoff = _fixed_handoff(plan, remediation)
    handoff.update(
        {
            "attempt": attempt,
            "status": "failed",
            "worktree": f"/tmp/qa-fix-checkout-{attempt}",
            "changed_files": [],
            "tests": [],
            "patch_digest": None,
            "blockers": ["repository tests failed"],
        }
    )
    handoff["commit"]["validation_status"] = "blocked"
    return handoff


class RunNextDeliveryTailTests(unittest.TestCase):
    def test_auto_ticketing_uses_intake_selection_and_respects_explicit_input(self) -> None:
        plan = plan_fixture(mode="auto")
        triage = triage_fixture()
        ledger = _ledger(plan, triage)
        with tempfile.TemporaryDirectory() as temporary:
            run_dir = _run_directory(Path(temporary), plan, ledger, triage)
            authorities = {
                "plan": (run_dir / "plan.json", plan),
                "ledger": (run_dir / "ledger.json", ledger),
            }
            action, scan = reduce_tracker_scan(
                run_dir=run_dir,
                run_id=plan["run_id"],
                evaluated_at=EVALUATED_AT,
                plan=plan,
                ledger=ledger,
                authorities=authorities,
            )
            self.assertEqual("tracker-scan-plan-required", action["reason_code"])
            qh.atomic_write_json(
                run_dir / "tickets" / "scan-plan.json",
                build_scan_plan(plan, ledger),
            )
            action, scan = reduce_tracker_scan(
                run_dir=run_dir,
                run_id=plan["run_id"],
                evaluated_at=EVALUATED_AT,
                plan=plan,
                ledger=ledger,
                authorities=authorities,
            )
            self.assertEqual("tracker-scan-results-required", action["reason_code"])
            qh.atomic_write_json(run_dir / "tickets" / "tracker-scan.json", scan_fixture(plan))
            action, scan = reduce_tracker_scan(
                run_dir=run_dir,
                run_id=plan["run_id"],
                evaluated_at=EVALUATED_AT,
                plan=plan,
                ledger=ledger,
                authorities=authorities,
            )
            self.assertIsNone(action)

            manifest = qh.build_manifest(plan, ledger, scan)
            qh.atomic_write_json(run_dir / "tickets" / "manifest.json", manifest)
            action, review, selection = reduce_ticket_delivery(
                run_dir=run_dir,
                run_id=plan["run_id"],
                evaluated_at=EVALUATED_AT,
                plan=plan,
                ledger=ledger,
                manifest=manifest,
                scan=scan,
                authorities=authorities,
            )
            self.assertEqual("developer-action-review-required", action["reason_code"])
            review = qh.build_developer_action_review(plan, ledger, manifest, scan)
            qh.atomic_write_json(run_dir / "tickets" / "action-review.json", review)
            action, _, _ = reduce_ticket_delivery(
                run_dir=run_dir,
                run_id=plan["run_id"],
                evaluated_at=EVALUATED_AT,
                plan=plan,
                ledger=ledger,
                manifest=manifest,
                scan=scan,
                authorities=authorities,
            )
            self.assertEqual("intake-filing-selection-required", action["reason_code"])
            self.assertIn("--from-intake", action["argv"])
            generated = qh.build_intake_action_selection(plan, ledger, manifest, review, scan)
            self.assertEqual("FILE", qh.selected_actions_by_tracking(generated)[manifest["entries"][0]["tracking_key"]])
            # Explicit empty selections override prior filing authorization.
            qh.atomic_write_json(run_dir / "tickets" / "action-selection-input.json", {
                "schema_version": ACTION_SELECTION_INPUT_SCHEMA_VERSION, "kind": "action-selection-input",
                "review_id": review["review_id"], "file": [], "fix": [],
            })
            action, _, _ = reduce_ticket_delivery(
                run_dir=run_dir, run_id=plan["run_id"], evaluated_at=EVALUATED_AT, plan=plan,
                ledger=ledger, manifest=manifest, scan=scan, authorities=authorities,
            )
            self.assertEqual("developer-action-selection-required", action["reason_code"])
            self.assertEqual(ACTION_SELECTION_INPUT_SCHEMA_VERSION, action["required_input"]["schema_id"])
            self.assertIn("--input", action["argv"])
            self.assertNotIn("--reply", action["argv"])
            selection = _selection(review, "FILE")
            qh.atomic_write_json(run_dir / "tickets" / "action-selection.json", selection)
            action, _, _ = reduce_ticket_delivery(
                run_dir=run_dir,
                run_id=plan["run_id"],
                evaluated_at=EVALUATED_AT,
                plan=plan,
                ledger=ledger,
                manifest=manifest,
                scan=scan,
                authorities=authorities,
            )
            self.assertEqual("ticket-action-required", action["reason_code"])
            ticket_action = qh.build_ticket_action(
                plan,
                ledger,
                manifest,
                review,
                selection,
                manifest["entries"][0]["tracking_key"],
                scan,
            )
            qh.atomic_write_json(Path(action["paths"]["ticket-action"]), ticket_action)
            action, _, _ = reduce_ticket_delivery(
                run_dir=run_dir,
                run_id=plan["run_id"],
                evaluated_at=EVALUATED_AT,
                plan=plan,
                ledger=ledger,
                manifest=manifest,
                scan=scan,
                authorities=authorities,
            )
            self.assertEqual("ticket-results-required", action["reason_code"])
            qh.atomic_write_json(
                run_dir / "tickets" / "results.json",
                _ticket_results(plan, manifest, ticket_action),
            )
            action, _, _ = reduce_ticket_delivery(
                run_dir=run_dir,
                run_id=plan["run_id"],
                evaluated_at=EVALUATED_AT,
                plan=plan,
                ledger=ledger,
                manifest=manifest,
                scan=scan,
                authorities=authorities,
            )
            self.assertIsNone(action)

    def test_terminal_provider_failure_reaches_the_final_handoff(self) -> None:
        plan = plan_fixture(mode="auto")
        triage = triage_fixture()
        ledger = _ledger(plan, triage)
        scan = scan_fixture(plan)
        manifest = qh.build_manifest(plan, ledger, scan)
        review = qh.build_developer_action_review(plan, ledger, manifest, scan)
        selection = _selection(review, "FILE")
        entry = manifest["entries"][0]
        ticket_action = qh.build_ticket_action(
            plan,
            ledger,
            manifest,
            review,
            selection,
            entry["tracking_key"],
            scan,
        )
        results = {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "ticket-results",
            "run_id": plan["run_id"],
            "manifest_digest": qh.document_digest(manifest),
            "results": [
                {
                    "tracking_key": entry["tracking_key"],
                    "ticket_action_digest": qh.document_digest(ticket_action),
                    "status": "failed",
                    "verified": False,
                    "message": "Provider rejected the authorized write after the retry budget.",
                }
            ],
        }
        with tempfile.TemporaryDirectory() as temporary:
            run_dir = _run_directory(Path(temporary), plan, ledger, triage)
            for relative, value in (
                ("tickets/manifest.json", manifest),
                ("tickets/action-review.json", review),
                ("tickets/action-selection.json", selection),
                (f"tickets/actions/{entry['tracking_key']}.json", ticket_action),
                ("tickets/results.json", results),
            ):
                qh.atomic_write_json(run_dir / relative, value)
            authorities = {}
            action, returned_review, returned_selection = reduce_ticket_delivery(
                run_dir=run_dir,
                run_id=plan["run_id"],
                evaluated_at=EVALUATED_AT,
                plan=plan,
                ledger=ledger,
                manifest=manifest,
                scan=scan,
                authorities=authorities,
            )
        self.assertIsNone(action)
        self.assertEqual(review, returned_review)
        self.assertEqual(selection, returned_selection)
        self.assertEqual(results, authorities["ticket-results"][1])

        report, _ = qh.finalize_run(
            plan,
            ledger,
            manifest,
            results,
            scan,
            action_review=review,
            action_selection=selection,
        )
        self.assertEqual("publishing-failed", report["tickets"]["status"])
        self.assertFalse(report["tickets"]["next_action"]["required"])
        self.assertEqual("complete", report["completion_status"])
        self.assertEqual([], report["incomplete_reasons"])
        self.assertEqual([], report["result_handoff"]["tickets_ready_to_cut"])
        self.assertEqual(
            "failed", report["result_handoff"]["ticket_delivery"][0]["status"]
        )
        self.assertIn(
            "Provider rejected the authorized write after the retry budget.",
            report["result_handoff"]["markdown"],
        )

    def test_selected_fix_requires_canonical_fix_then_commit_results(self) -> None:
        plan = remediation_plan_fixture()
        plan["contract"]["ticketing"]["mode"] = "off"
        plan["contract"]["ticketing"].pop("target")
        plan["contract"]["ticketing"].pop("authorization_source")
        qh.validate_plan(plan)
        triage = triage_fixture()
        ledger = _ledger(plan, triage)
        scan = None
        manifest = qh.build_manifest(plan, ledger, scan)
        review = qh.build_developer_action_review(plan, ledger, manifest, scan)
        selection = _selection(review, "FIX")
        results = None
        remediation = qh.build_remediation_plan(
            plan,
            ledger,
            manifest,
            results,
            scan,
            action_review=review,
            action_selection=selection,
        )
        with tempfile.TemporaryDirectory() as temporary:
            run_dir = _run_directory(Path(temporary), plan, ledger, triage)
            for relative, value in (
                ("tickets/manifest.json", manifest),
                ("tickets/action-review.json", review),
                ("tickets/action-selection.json", selection),
                ("tickets/remediation-plan.json", remediation),
            ):
                qh.atomic_write_json(run_dir / relative, value)
            self.assertFalse((run_dir / "tickets/results.json").exists())
            self.assertEqual([], remediation["clusters"][0]["tickets"])
            authorities = {}
            action = reduce_remediation_delivery(
                run_dir=run_dir,
                run_id=plan["run_id"],
                evaluated_at=EVALUATED_AT,
                plan=plan,
                ledger=ledger,
                manifest=manifest,
                results=results,
                scan=scan,
                review=review,
                selection=selection,
                authorities=authorities,
            )
            self.assertEqual("fix-handoff-required", action["reason_code"])
            self.assertNotIn("--ticket-results", action["argv"])
            self.assertTrue(action["paths"]["input"].endswith("-attempt-01.json"))
            fix = _fixed_handoff(plan, remediation)
            qh.atomic_write_json(Path(action["paths"]["input"]), fix)
            action = reduce_remediation_delivery(
                run_dir=run_dir,
                run_id=plan["run_id"],
                evaluated_at=EVALUATED_AT,
                plan=plan,
                ledger=ledger,
                manifest=manifest,
                results=results,
                scan=scan,
                review=review,
                selection=selection,
                authorities=authorities,
            )
            self.assertEqual("commit-results-required", action["reason_code"])
            stale = {
                "schema_version": qh.SCHEMA_VERSION,
                "kind": "commit-results",
                "run_id": plan["run_id"],
                "remediation_plan_digest": qh.document_digest(remediation),
                "fix_handoffs_digest": "sha256:" + "0" * 64,
                "results": [],
            }
            qh.atomic_write_json(run_dir / "tickets" / "commit-results.json", stale)
            action = reduce_remediation_delivery(
                run_dir=run_dir,
                run_id=plan["run_id"],
                evaluated_at=EVALUATED_AT,
                plan=plan,
                ledger=ledger,
                manifest=manifest,
                results=results,
                scan=scan,
                review=review,
                selection=selection,
                authorities=authorities,
            )
            self.assertEqual("commit-results-recovery-required", action["reason_code"])

    def test_terminal_fix_decision_closes_without_downstream_artifacts(self) -> None:
        plan = remediation_plan_fixture()
        plan["contract"]["ticketing"]["mode"] = "off"
        plan["contract"]["ticketing"].pop("target")
        plan["contract"]["ticketing"].pop("authorization_source")
        qh.validate_plan(plan)
        triage = triage_fixture()
        ledger = _ledger(plan, triage)
        scan = None
        manifest = qh.build_manifest(plan, ledger, scan)
        review = qh.build_developer_action_review(plan, ledger, manifest, scan)
        selection = _selection(review, "FIX")
        results = None
        remediation = qh.build_remediation_plan(
            plan, ledger, manifest, results, scan,
            action_review=review, action_selection=selection,
        )
        fixes = [
            (f"{remediation['clusters'][0]['cluster_id']}-attempt-{attempt:02d}.json",
             _failed_handoff(plan, remediation, attempt))
            for attempt in (1, 2)
        ]
        queue = qh.build_decision_queue(remediation, fixes, [])
        decisions = {
            "schema_version": qh.SCHEMA_VERSION,
            "kind": "decision-results",
            "run_id": plan["run_id"],
            "decision_queue_digest": qh.document_digest(queue),
            "answers": [
                {
                    "decision_id": queue["decisions"][0]["decision_id"],
                    "selected_option": "keep-draft",
                }
            ],
        }
        with tempfile.TemporaryDirectory() as temporary:
            run_dir = _run_directory(Path(temporary), plan, ledger, triage)
            for relative, value in (
                ("tickets/manifest.json", manifest),
                ("tickets/action-review.json", review),
                ("tickets/action-selection.json", selection),
                ("tickets/remediation-plan.json", remediation),
                ("tickets/decision-queue.json", queue),
                ("tickets/decision-results.json", decisions),
            ):
                qh.atomic_write_json(run_dir / relative, value)
            for filename, handoff in fixes:
                qh.atomic_write_json(run_dir / "fixes" / filename, handoff)
            action = reduce_remediation_delivery(
                run_dir=run_dir, run_id=plan["run_id"], evaluated_at=EVALUATED_AT,
                plan=plan, ledger=ledger, manifest=manifest, results=results,
                scan=scan, review=review, selection=selection, authorities={},
            )
            self.assertIsNone(action)
        report, _ = qh.finalize_run(
            plan, ledger, manifest, results, scan,
            remediation_plan=remediation,
            fix_handoffs=fixes,
            decision_queue=queue,
            decision_results=decisions,
            action_review=review,
            action_selection=selection,
        )
        self.assertEqual("complete", report["remediation"]["status"])


if __name__ == "__main__":
    unittest.main()
