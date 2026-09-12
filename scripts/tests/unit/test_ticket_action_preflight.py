#!/usr/bin/env python3
"""Focused pre-write authorization coverage for provider ticket actions."""

from __future__ import annotations

import copy
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import qa_harness as qh

from scripts.tests.unit.harness_plan_fixtures import plan_fixture, remediation_plan_fixture
from scripts.tests.unit.harness_result_fixtures import (
    action_selection_fixture,
    handoff_fixture,
    materialize_handoff_authority_fixture,
    merge_run_fixture,
    scan_fixture,
    supporting_handoffs,
    triage_fixture,
)
from scripts.tests.unit.test_memory_cli import run_cli, write_json


class TicketActionPreflightTests(unittest.TestCase):
    def setUp(self) -> None:
        self.plan = remediation_plan_fixture()
        qh.validate_plan(self.plan)
        self.handoffs = [("functional.json", handoff_fixture()), *supporting_handoffs()]
        self.triage = triage_fixture()
        self.ledger = merge_run_fixture(self.plan, self.handoffs, self.triage)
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

    def test_file_seals_the_exact_create_payload_without_attachments(self) -> None:
        for selected_action in ("FILE",):
            with self.subTest(selected_action=selected_action):
                result = qh.build_ticket_action(
                    self.plan,
                    self.ledger,
                    self.manifest,
                    self.review,
                    self.selection(selected_action),
                    self.entry["tracking_key"],
                    self.scan,
                )
                self.assertEqual("browser-qa-ticket-action/v1", result["schema_version"])
                self.assertEqual(selected_action, result["selected_action"])
                self.assertEqual("create", result["provider_operation"])
                self.assertEqual(self.manifest["target"], result["provider_payload"]["target"])
                for field in (
                    "title", "body_markdown", "body_html", "azure_fields",
                    "requested_labels", "requested_tags", "retry_policy",
                ):
                    self.assertEqual(self.entry[field], result["provider_payload"][field])
                self.assertNotIn("attachments", result["provider_payload"])
                qh.verify_artifact_seal(result, "ticket-action:$")

    def test_none_and_held_or_unscanned_items_never_authorize(self) -> None:
        with self.assertRaises(qh.HarnessError):
            qh.build_ticket_action(
                self.plan,
                self.ledger,
                self.manifest,
                self.review,
                self.selection(),
                self.entry["tracking_key"],
                self.scan,
            )

        held_manifest = qh.build_manifest(self.plan, self.ledger, None)
        held_review = qh.build_developer_action_review(
            self.plan, self.ledger, held_manifest
        )
        held_selection = action_selection_fixture(held_review)
        self.assertEqual("hold", held_manifest["entries"][0]["operation"])
        with self.assertRaises(qh.HarnessError):
            qh.build_ticket_action(
                self.plan,
                self.ledger,
                held_manifest,
                held_review,
                held_selection,
                held_manifest["entries"][0]["tracking_key"],
            )

        draft_plan = plan_fixture(mode="draft")
        draft_plan["contract"]["ticketing"]["target"] = copy.deepcopy(
            self.plan["contract"]["ticketing"]["target"]
        )
        qh.validate_plan(draft_plan)
        draft_ledger = merge_run_fixture(draft_plan, self.handoffs, self.triage)
        draft_manifest = qh.build_manifest(draft_plan, draft_ledger, None)
        draft_review = qh.build_developer_action_review(
            draft_plan, draft_ledger, draft_manifest
        )
        self.assertEqual("scan-required", draft_review["items"][0]["ticket_readiness"])
        draft_selection = action_selection_fixture(draft_review)
        with self.assertRaises(qh.HarnessError):
            qh.build_ticket_action(
                draft_plan,
                draft_ledger,
                draft_manifest,
                draft_review,
                draft_selection,
                draft_manifest["entries"][0]["tracking_key"],
            )

    def test_stale_current_authority_is_rejected(self) -> None:
        changed_plan = copy.deepcopy(self.plan)
        changed_plan["contract"]["remediation"]["source_repository"]["base_sha"] = "b" * 40
        qh.validate_plan(changed_plan)
        with self.assertRaises(qh.HarnessError):
            qh.build_ticket_action(
                changed_plan,
                self.ledger,
                self.manifest,
                self.review,
                self.selection("FILE"),
                self.entry["tracking_key"],
                self.scan,
            )

    def test_cli_requires_canonical_triage_and_scan_inputs(self) -> None:
        required = [
            "--plan", "plan.json", "--ledger", "ledger.json",
            "--handoffs-dir", "handoffs", "--manifest", "manifest.json",
            "--action-review", "review.json", "--action-selection", "selection.json",
            "--tracking-key", self.entry["tracking_key"], "--out", "action.json",
        ]
        code, _, errors = run_cli("ticket-action", *required)
        self.assertEqual(qh.EXIT_USAGE, code)
        self.assertEqual("USAGE_ERROR", errors[0]["error"]["code"])

    def test_cli_advertises_only_provider_record_outcomes(self) -> None:
        harness = Path(__file__).resolve().parents[2] / "qa_harness.py"
        action_help = subprocess.run(
            [sys.executable, "-B", str(harness), "ticket-action", "--help"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        self.assertIn("selected FILE action", action_help)
        self.assertNotIn("FILE or FIX", action_help)

        record_help = subprocess.run(
            [sys.executable, "-B", str(harness), "record-ticket", "--help"],
            check=True,
            capture_output=True,
            text=True,
        ).stdout
        self.assertIn("{created,failed,partial,reused}", record_help)
        for impossible in ("drafted", "held", "suppressed"):
            self.assertNotIn(impossible, record_help)

    def test_scanned_draft_resolves_to_effective_create(self) -> None:
        plan = plan_fixture(mode="draft")
        plan["contract"]["ticketing"]["target"] = copy.deepcopy(
            self.plan["contract"]["ticketing"]["target"]
        )
        qh.validate_plan(plan)
        ledger = merge_run_fixture(plan, self.handoffs, self.triage)
        scan = scan_fixture(plan)
        manifest = qh.build_manifest(plan, ledger, scan)
        review = qh.build_developer_action_review(plan, ledger, manifest, scan)
        selection = action_selection_fixture(review, file=("Q1",))
        result = qh.build_ticket_action(
            plan,
            ledger,
            manifest,
            review,
            selection,
            manifest["entries"][0]["tracking_key"],
            scan,
        )
        self.assertEqual("draft", manifest["entries"][0]["operation"])
        self.assertEqual("create", result["provider_operation"])

    @staticmethod
    def _without_capture(handoff: dict) -> dict:
        handoff = copy.deepcopy(handoff)
        handoff["capture_indexes"] = []
        execution = handoff["executions"][0]
        execution["capture_index_digests"] = []
        screenshot = execution["evidence"][0]
        execution["evidence"][0] = {
            "evidence_id": screenshot["evidence_id"],
            "kind": "ui",
            "summary": "The duplicate-order result was visible in the application.",
            "redaction_status": "reviewed-safe",
        }
        return handoff

    def test_cli_emits_and_atomically_writes_preflight_before_provider_work(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan = remediation_plan_fixture()
            repository = root / "source"
            repository.mkdir()
            subprocess.run(
                ["git", "init", "-q", "-b", "main", str(repository)], check=True
            )
            subprocess.run(
                ["git", "-C", str(repository), "config", "user.email", "qa@example.test"],
                check=True,
            )
            subprocess.run(
                ["git", "-C", str(repository), "config", "user.name", "QA Test"],
                check=True,
            )
            (repository / "README.md").write_text("initial\n", encoding="utf-8")
            subprocess.run(
                ["git", "-C", str(repository), "add", "README.md"], check=True
            )
            subprocess.run(
                ["git", "-C", str(repository), "commit", "-q", "-m", "initial"],
                check=True,
            )
            source = plan["contract"]["remediation"]["source_repository"]
            source["path"] = str(repository)
            source["base_sha"] = subprocess.run(
                ["git", "-C", str(repository), "rev-parse", "HEAD"],
                check=True,
                capture_output=True,
                text=True,
            ).stdout.strip()
            plan["contract"]["capture"]["screenshots"] = "best-effort"
            qh.validate_plan(plan)
            raw_handoffs = [
                ("functional.json", self._without_capture(handoff_fixture())),
                *supporting_handoffs(),
            ]
            bound_handoffs = materialize_handoff_authority_fixture(
                root, plan, raw_handoffs
            )
            triage = triage_fixture()
            ledger = merge_run_fixture(plan, bound_handoffs, triage)
            scan = scan_fixture(plan)
            manifest = qh.build_manifest(plan, ledger, scan)
            review = qh.build_developer_action_review(plan, ledger, manifest, scan)
            selection = action_selection_fixture(review, file=("Q1",))
            paths = {
                name: write_json(root / f"{name}.json", value)
                for name, value in {
                    "plan": plan,
                    "triage": triage,
                    "ledger": ledger,
                    "scan": scan,
                    "manifest": manifest,
                    "review": review,
                    "selection": selection,
                }.items()
            }
            output_path = root / "tickets" / "actions" / "Q1.json"
            code, stdout, stderr = run_cli(
                "ticket-action",
                "--plan", str(paths["plan"]),
                "--handoffs-dir", str(root / "handoffs"),
                "--triage", str(paths["triage"]),
                "--ledger", str(paths["ledger"]),
                "--tracker-scan", str(paths["scan"]),
                "--manifest", str(paths["manifest"]),
                "--action-review", str(paths["review"]),
                "--action-selection", str(paths["selection"]),
                "--tracking-key", manifest["entries"][0]["tracking_key"],
                "--out", str(output_path),
            )
            self.assertEqual(0, code, stderr)
            saved = json.loads(output_path.read_text(encoding="utf-8"))
            self.assertEqual([saved], stdout)
            self.assertEqual("FILE", saved["selected_action"])
            self.assertEqual("create", saved["provider_operation"])

            record_args = [
                "--plan", str(paths["plan"]),
                "--handoffs-dir", str(root / "handoffs"),
                "--triage", str(paths["triage"]),
                "--ledger", str(paths["ledger"]),
                "--tracker-scan", str(paths["scan"]),
                "--manifest", str(paths["manifest"]),
                "--action-review", str(paths["review"]),
                "--action-selection", str(paths["selection"]),
                "--tracking-key", manifest["entries"][0]["tracking_key"],
                "--status", "created",
                "--url", "https://github.com/Example/Web-App/issues/31",
                "--external-id", "31",
                "--verified",
            ]
            results_path = root / "tickets" / "results.json"
            code, _, errors = run_cli(
                "record-ticket",
                *record_args,
                "--ticket-action", str(output_path),
                "--results", str(results_path),
            )
            self.assertEqual(qh.EXIT_OK, code, errors)
            result = json.loads(results_path.read_text(encoding="utf-8"))["results"][0]
            self.assertEqual(qh.document_digest(saved), result["ticket_action_digest"])

            skipped_results = root / "tickets" / "skipped-results.json"
            code, output, errors = run_cli(
                "record-ticket", *record_args, "--results", str(skipped_results)
            )
            self.assertEqual(qh.EXIT_USAGE, code)
            self.assertEqual([], output)
            self.assertFalse(skipped_results.exists())

            forged = qh.seal_artifact({**saved, "provider_operation": "reuse"})
            forged_path = write_json(root / "forged-action.json", forged)
            rejected_results = root / "tickets" / "forged-results.json"
            code, output, errors = run_cli(
                "record-ticket",
                *record_args,
                "--ticket-action", str(forged_path),
                "--results", str(rejected_results),
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertEqual([], output)
            self.assertIn("current per-finding", errors[0]["error"]["message"])
            self.assertFalse(rejected_results.exists())

            fix_selection = action_selection_fixture(review, fix=("Q1",))
            fix_selection_path = write_json(root / "fix-selection.json", fix_selection)
            fix_output = root / "tickets" / "actions" / "fix.json"
            fix_args = [
                "--plan", str(paths["plan"]),
                "--handoffs-dir", str(root / "handoffs"),
                "--triage", str(paths["triage"]),
                "--ledger", str(paths["ledger"]),
                "--tracker-scan", str(paths["scan"]),
                "--manifest", str(paths["manifest"]),
                "--action-review", str(paths["review"]),
                "--action-selection", str(fix_selection_path),
                "--tracking-key", manifest["entries"][0]["tracking_key"],
            ]
            code, _, errors = run_cli(
                "ticket-action", *fix_args, "--out", str(fix_output)
            )
            self.assertEqual(qh.EXIT_VALIDATION, code, errors)
            self.assertFalse(fix_output.exists())
            qh.verify_fix_source_base(plan, {"selected_action": "FIX"})

            (repository / "README.md").write_text("changed\n", encoding="utf-8")
            subprocess.run(
                ["git", "-C", str(repository), "add", "README.md"], check=True
            )
            subprocess.run(
                ["git", "-C", str(repository), "commit", "-q", "-m", "advance"],
                check=True,
            )
            stale_output = root / "tickets" / "actions" / "stale-fix.json"
            code, output, errors = run_cli(
                "ticket-action", *fix_args, "--out", str(stale_output)
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertEqual([], output)
            self.assertIn("explicit FILE selection", errors[0]["error"]["message"])
            with self.assertRaises(qh.HarnessError) as caught:
                qh.verify_fix_source_base(plan, {"selected_action": "FIX"})
            self.assertIn("base ref no longer resolves", caught.exception.message)
            self.assertFalse(stale_output.exists())


if __name__ == "__main__":
    unittest.main()
