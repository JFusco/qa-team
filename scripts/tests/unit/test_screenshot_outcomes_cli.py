#!/usr/bin/env python3
"""Focused CLI coverage for deterministic screenshot outcome artifacts."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh

from scripts.tests.unit.test_memory_cli import run_cli, write_json


class ScreenshotOutcomesCliTests(unittest.TestCase):
    def test_builder_preserves_exact_failure_reason_and_validates(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            reason = (
                "The observing authenticated tab closed before the image could be captured."
            )
            records = [
                {
                    "finding_key": "qaf-v1-" + "1" * 24,
                    "mode": "best-effort",
                    "status": "unavailable-session",
                    "reason": reason,
                    "evidence_ids": [],
                }
            ]
            input_path = write_json(root / "screenshot-outcomes-input.json", records)
            output_path = root / "screenshot-outcomes.json"

            code, output, errors = run_cli(
                "screenshot-outcomes",
                "--input",
                str(input_path),
                "--run-id",
                "run-1",
                "--out",
                str(output_path),
            )

            self.assertEqual(qh.EXIT_OK, code, errors)
            self.assertEqual(1, len(output))
            self.assertEqual(
                {
                    "ok": True,
                    "command": "screenshot-outcomes",
                    "run_id": "run-1",
                    "outcomes": 1,
                    "output": str(output_path),
                },
                output[0],
            )
            artifact = json.loads(output_path.read_text(encoding="utf-8"))
            self.assertEqual("browser-qa-screenshot-outcomes/v1", artifact["schema_version"])
            self.assertEqual(reason, artifact["outcomes"][0]["reason"])
            qh.validate_screenshot_outcomes(artifact, "run-1")

            code, output, errors = run_cli(
                "validate",
                "--kind",
                "screenshot-outcomes",
                "--input",
                str(output_path),
                "--run-id",
                "run-1",
            )
            self.assertEqual(qh.EXIT_OK, code, errors)
            self.assertEqual(True, output[0]["ok"])

    def test_builder_rejects_a_missing_failure_reason_without_writing(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            input_path = write_json(
                root / "screenshot-outcomes-input.json",
                [
                    {
                        "finding_key": "qaf-v1-" + "1" * 24,
                        "mode": "best-effort",
                        "status": "capture-failed",
                        "evidence_ids": [],
                    }
                ],
            )
            output_path = root / "screenshot-outcomes.json"

            code, output, errors = run_cli(
                "screenshot-outcomes",
                "--input",
                str(input_path),
                "--run-id",
                "run-1",
                "--out",
                str(output_path),
            )

            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertEqual([], output)
            self.assertEqual("VALIDATION_ERROR", errors[0]["error"]["code"])
            self.assertIn("reason", errors[0]["error"]["details"])
            self.assertFalse(output_path.exists())

    def test_pre_manifest_artifact_rejects_provider_attachment_states(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            input_path = write_json(
                root / "screenshot-outcomes-input.json",
                [{
                    "finding_key": "qaf-v1-" + "1" * 24,
                    "mode": "best-effort",
                    "status": "inline-and-attached",
                    "reason": "Provider upload allegedly succeeded.",
                    "evidence_ids": ["ev-visible-404"],
                }],
            )
            output_path = root / "screenshot-outcomes.json"
            code, output, errors = run_cli(
                "screenshot-outcomes",
                "--input", str(input_path),
                "--run-id", "run-1",
                "--out", str(output_path),
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertEqual([], output)
            self.assertEqual("unexpected value", errors[0]["error"]["message"])
            self.assertFalse(output_path.exists())


if __name__ == "__main__":
    unittest.main()
