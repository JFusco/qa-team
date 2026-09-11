#!/usr/bin/env python3
"""Persisted learning-failure authority regressions."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh

from scripts.tests.unit.test_memory_binding import (
    materialize_canonical_learning_run,
)
from scripts.tests.unit.test_memory_cli import run_cli
from scripts.tests.unit.test_memory_e2e import finalize_canonical_run
from scripts.tests.unit.test_orchestration_knowledge_gate import learning_plan
from scripts.tests.unit.run_next_test_fixtures import single_run_next_action


EVALUATED_AT = "2026-09-10T14:10:00Z"


class MemoryFinalizationFailureTests(unittest.TestCase):
    def test_receipt_rederives_blocked_terminal_report_and_recovers(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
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
            injected = qh.HarnessError(
                qh.EXIT_VALIDATION,
                "INJECTED_RETENTION_FAILURE",
                "injected after the product report became final",
                path="learning/promotion.json",
            )
            with patch(
                "qa_harness_lib.cli.finalization_learning.reduce_persisted_learning",
                side_effect=injected,
            ):
                report = finalize_canonical_run(run, evaluated_at=EVALUATED_AT)

            failure_path = run_dir / "learning" / "finalization-failure.json"
            failure = json.loads(failure_path.read_text(encoding="utf-8"))
            qh.verify_artifact_seal(failure, "learning-finalization-failure:$")
            self.assertEqual(
                run["baseline_report_value"]["verdict"], report["verdict"]
            )
            self.assertEqual("blocked", report["learning"]["status"])
            self.assertEqual(
                failure["content_digest"],
                report["learning"]["failure"]["authority_digest"],
            )

            code, output, errors = run_cli(
                "run-next",
                "--run-dir",
                str(run_dir),
                "--evaluated-at",
                EVALUATED_AT,
            )
            self.assertEqual(qh.EXIT_OK, code, errors)
            action = single_run_next_action(output)
            self.assertEqual("complete", action["action_kind"])
            self.assertEqual(
                "run-complete-learning-blocked", action["reason_code"]
            )
            self.assertEqual(
                "memory-doctor", action["learning_diagnosis"]["next_action"]
            )

            tampered = dict(failure)
            tampered.pop("content_digest")
            tampered["projected_report_digest"] = "sha256:" + "0" * 64
            qh.atomic_write_json(failure_path, qh.seal_artifact(tampered))
            code, _, errors = run_cli(
                "run-next",
                "--run-dir",
                str(run_dir),
                "--evaluated-at",
                EVALUATED_AT,
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertEqual(
                "RUN_NEXT_FINAL_REPORT_MISMATCH",
                errors[0]["error"]["code"],
            )

            qh.atomic_write_json(failure_path, failure)
            recovered = finalize_canonical_run(run, evaluated_at=EVALUATED_AT)
            self.assertFalse(failure_path.exists())
            self.assertNotEqual("blocked", recovered["learning"]["status"])
            self.assertEqual(report["verdict"], recovered["verdict"])


if __name__ == "__main__":
    unittest.main()
