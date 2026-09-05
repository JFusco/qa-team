#!/usr/bin/env python3
"""Exact final-report authority tests for cross-run QA memory."""

from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh

from scripts.tests.unit.test_memory_binding import bind_selection
from scripts.tests.unit.test_memory_cli import run_cli, write_json
from scripts.tests.unit.test_memory_promotion import (
    init_memory,
    materialize_completed_run,
)
from scripts.tests.unit.test_memory_retrieval import (
    initialize_catalog,
    make_query,
    memory_record,
    retrieve,
)


class MemoryFinalityTests(unittest.TestCase):
    def test_finalize_and_memory_share_exact_report_rederivation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run = materialize_completed_run(root / "run", functional_pass=True)

            reproduced_path = root / "reproduced-report.json"
            code, _, error = run_cli(
                "finalize",
                "--plan",
                str(run["plan"]),
                "--ledger",
                str(run["ledger"]),
                "--handoffs-dir",
                str(run["handoffs_dir"]),
                "--triage",
                str(run["triage"]),
                "--manifest",
                str(run["manifest"]),
                "--out",
                str(reproduced_path),
            )
            self.assertEqual(qh.FINAL_PASS, code, error)
            self.assertEqual(
                run["report_value"],
                json.loads(reproduced_path.read_text(encoding="utf-8")),
            )

            memory_dir = root / "memory"
            init_memory(memory_dir)
            candidates_path = root / "memory-candidates.json"
            canonical_arguments = (
                "memory-candidates",
                "--memory-dir",
                str(memory_dir),
                "--namespace-id",
                "checkout-staging",
                "--plan",
                str(run["plan"]),
                "--ledger",
                str(run["ledger"]),
                "--handoffs-dir",
                str(run["handoffs_dir"]),
                "--triage",
                str(run["triage"]),
                "--manifest",
                str(run["manifest"]),
            )
            code, _, error = run_cli(
                *canonical_arguments,
                "--report",
                str(run["report"]),
                "--out",
                str(candidates_path),
            )
            self.assertEqual(qh.EXIT_OK, code, error)

            forged = copy.deepcopy(run["report_value"])
            forged["cleanup_status"] = "incomplete"
            forged_path = write_json(root / "forged-report.json", forged)
            rejected_path = root / "rejected-candidates.json"
            code, _, error = run_cli(
                *canonical_arguments,
                "--report",
                str(forged_path),
                "--out",
                str(rejected_path),
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertEqual(
                "MEMORY_FINAL_REPORT_MISMATCH", error[-1]["error"]["code"]
            )
            self.assertFalse(rejected_path.exists())

    def test_memory_selection_must_be_replayed_for_candidates_and_promotion(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run = materialize_completed_run(root / "run", functional_pass=True)
            memory_dir = root / "memory"
            initialize_catalog(
                memory_dir,
                records=[memory_record("workflow", run["plan_value"])],
            )
            query_path = make_query(
                root,
                memory_dir,
                intake=run["plan_value"]["contract"]["intake"],
            )
            results_path = root / "memory-results.json"
            retrieve(query_path, memory_dir, results_path)
            selection_path = root / "memory-selection.json"
            bind_selection(run["plan"], results_path, selection_path)

            report_path = root / "report-with-memory.json"
            code, _, error = run_cli(
                "finalize",
                "--plan",
                str(run["plan"]),
                "--ledger",
                str(run["ledger"]),
                "--handoffs-dir",
                str(run["handoffs_dir"]),
                "--triage",
                str(run["triage"]),
                "--manifest",
                str(run["manifest"]),
                "--memory-selection",
                str(selection_path),
                "--out",
                str(report_path),
            )
            self.assertEqual(qh.FINAL_PASS, code, error)

            canonical_arguments = (
                "--memory-dir",
                str(memory_dir),
                "--plan",
                str(run["plan"]),
                "--ledger",
                str(run["ledger"]),
                "--handoffs-dir",
                str(run["handoffs_dir"]),
                "--triage",
                str(run["triage"]),
                "--manifest",
                str(run["manifest"]),
                "--report",
                str(report_path),
            )
            omitted_candidates = root / "omitted-candidates.json"
            code, _, error = run_cli(
                "memory-candidates",
                "--namespace-id",
                "checkout-staging",
                *canonical_arguments,
                "--out",
                str(omitted_candidates),
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertEqual(
                "MEMORY_FINAL_REPORT_MISMATCH", error[-1]["error"]["code"]
            )
            self.assertFalse(omitted_candidates.exists())

            candidates_path = root / "memory-candidates.json"
            code, _, error = run_cli(
                "memory-candidates",
                "--namespace-id",
                "checkout-staging",
                *canonical_arguments,
                "--memory-selection",
                str(selection_path),
                "--out",
                str(candidates_path),
            )
            self.assertEqual(qh.EXIT_OK, code, error)

            catalog_path = memory_dir / "checkout-staging" / "catalog.json"
            catalog_before = catalog_path.read_bytes()
            receipts_dir = memory_dir / "checkout-staging" / "promotions"
            rejected_promotion = root / "rejected-promotion.json"
            code, _, error = run_cli(
                "memory-promote",
                "--candidates",
                str(candidates_path),
                *canonical_arguments,
                "--out",
                str(rejected_promotion),
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertEqual(
                "MEMORY_FINAL_REPORT_MISMATCH", error[-1]["error"]["code"]
            )
            self.assertFalse(rejected_promotion.exists())
            self.assertEqual(catalog_before, catalog_path.read_bytes())
            self.assertEqual([], list(receipts_dir.rglob("*.json")))


if __name__ == "__main__":
    unittest.main()
