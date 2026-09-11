#!/usr/bin/env python3
"""Sealed public-contract tests for the canonical ``run-next`` tail."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh
from qa_harness_lib.constants import SKILL_VERSION
from qa_harness_lib.orchestration.run_next_contract import (
    HARNESS_PATH,
    validate_run_next_action,
)
from scripts.tests.unit.test_memory_binding import (
    materialize_canonical_learning_run,
)
from scripts.tests.unit.test_memory_cli import run_cli
from scripts.tests.unit.test_orchestration_knowledge_gate import learning_plan


EVALUATED_AT = "2026-09-10T14:10:00Z"


class RunNextTailContractTests(unittest.TestCase):
    def _materialize_tail(self, workspace: Path) -> tuple[Path, dict]:
        plan = learning_plan()
        run = materialize_canonical_learning_run(
            workspace,
            plan=plan,
            records=[],
            functional_pass=True,
            as_of="2026-09-01T00:00:00Z",
        )
        run_dir = run["run_dir"]
        qh.atomic_write_json(
            run_dir / "intake.json", plan["contract"]["intake"]
        )
        qh.atomic_write_json(
            run_dir / "tickets" / "manifest.json",
            json.loads(run["manifest"].read_text(encoding="utf-8")),
        )
        return run_dir, run

    def _run_next(self, run_dir: Path) -> dict:
        code, output, errors = run_cli(
            "run-next",
            "--run-dir",
            str(run_dir),
            "--evaluated-at",
            EVALUATED_AT,
        )
        self.assertEqual(qh.EXIT_OK, code, errors)
        self.assertEqual(1, len(output))
        action = validate_run_next_action(output[0])
        unsealed = {
            key: value
            for key, value in action.items()
            if key != "content_digest"
        }
        self.assertEqual(
            qh.document_digest(unsealed), action["content_digest"]
        )
        return action

    def _write_pending_report(self, run_dir: Path, run_id: str) -> Path:
        report_path = run_dir / "report.json"
        qh.atomic_write_json(
            report_path,
            qh.seal_artifact(
                {
                    "schema_version": qh.SCHEMA_VERSION,
                    "skill_version": SKILL_VERSION,
                    "kind": "qa-run-report",
                    "run_id": run_id,
                    "status": "pending",
                }
            ),
        )
        return report_path

    def _assert_command_action(
        self,
        action: dict,
        *,
        reason: str,
        argv: list[str],
        paths: dict[str, Path],
    ) -> None:
        self.assertEqual("command", action["action_kind"])
        self.assertEqual(reason, action["reason_code"])
        self.assertTrue(action["automatic"])
        self.assertEqual("python3", action["command"])
        self.assertEqual([HARNESS_PATH, *argv], action["argv"])
        self.assertEqual(
            {name: str(path.resolve()) for name, path in sorted(paths.items())},
            action["paths"],
        )
        self.assertIsNone(action["assignment"])
        self.assertIsNone(action["required_input"])
        self.assertIsNone(action["learning_diagnosis"])
        self.assertIsNone(action["execution_action"])

    def test_missing_ledger_emits_and_executes_sealed_merge_action(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            run_dir, run = self._materialize_tail(Path(temporary))
            self._write_pending_report(run_dir, run["plan_value"]["run_id"])
            ledger_path = run_dir / "ledger.json"
            ledger_path.unlink()

            action = self._run_next(run_dir)
            self._assert_command_action(
                action,
                reason="ledger-merge-required",
                argv=[
                    "merge",
                    "--plan",
                    str(run_dir / "plan.json"),
                    "--run-dir",
                    str(run_dir),
                    "--handoffs-dir",
                    str(run_dir / "handoffs"),
                    "--triage",
                    str(run_dir / "triage.json"),
                    "--out",
                    str(ledger_path),
                ],
                paths={"handoffs": run_dir / "handoffs", "ledger": ledger_path},
            )
            self.assertNotIn(
                "ledger", {row["name"] for row in action["authority_digests"]}
            )

            code, _, errors = run_cli(*action["argv"][1:])
            self.assertEqual(qh.EXIT_OK, code, errors)
            self.assertTrue(ledger_path.is_file())

    def test_missing_feedback_emits_and_executes_sealed_feedback_action(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            run_dir, _ = self._materialize_tail(Path(temporary))
            feedback_path = run_dir / "learning" / "feedback.json"
            feedback_path.unlink()

            action = self._run_next(run_dir)
            self._assert_command_action(
                action,
                reason="feedback-seal-required",
                argv=[
                    "learning-feedback",
                    "--run-dir",
                    str(run_dir),
                    "--plan",
                    str(run_dir / "plan.json"),
                    "--ledger",
                    str(run_dir / "ledger.json"),
                ],
                paths={
                    "feedback": feedback_path,
                    "packet-index": run_dir / "packets" / "index.json",
                },
            )
            self.assertIn(
                "ledger", {row["name"] for row in action["authority_digests"]}
            )

            code, _, errors = run_cli(*action["argv"][1:])
            self.assertEqual(qh.EXIT_OK, code, errors)
            self.assertTrue(feedback_path.is_file())

    def test_pending_report_emits_and_executes_sealed_finalization_action(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            run_dir, run = self._materialize_tail(Path(temporary))
            report_path = self._write_pending_report(
                run_dir, run["plan_value"]["run_id"]
            )

            action = self._run_next(run_dir)
            self._assert_command_action(
                action,
                reason="finalization-required",
                argv=[
                    "finalize",
                    "--plan",
                    str(run_dir / "plan.json"),
                    "--ledger",
                    str(run_dir / "ledger.json"),
                    "--handoffs-dir",
                    str(run_dir / "handoffs"),
                    "--manifest",
                    str(run_dir / "tickets" / "manifest.json"),
                    "--out",
                    str(report_path),
                    "--triage",
                    str(run_dir / "triage.json"),
                    "--runtime-observations",
                    str(
                        run_dir
                        / "observations"
                        / "runtime-observations.json"
                    ),
                    "--learning-evaluated-at",
                    EVALUATED_AT,
                ],
                paths={"report": report_path},
            )
            authority_names = {
                row["name"] for row in action["authority_digests"]
            }
            self.assertIn("memory-feedback", authority_names)
            self.assertIn("ticket-manifest", authority_names)

            code, _, errors = run_cli(*action["argv"][1:])
            self.assertEqual(qh.FINAL_PASS, code, errors)
            report = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertEqual("final-report", report["kind"])
            self.assertEqual("complete", report["completion_status"])


if __name__ == "__main__":
    unittest.main()
