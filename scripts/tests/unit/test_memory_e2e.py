#!/usr/bin/env python3
"""Two-run black-box memory lifecycle test."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh

from scripts.tests.unit.test_memory_binding import bind_selection
from scripts.tests.unit.test_memory_cli import run_cli
from scripts.tests.unit.test_memory_promotion import (
    derive_candidates,
    init_memory,
    materialize_completed_run,
)
from scripts.tests.unit.test_memory_retrieval import make_query, retrieve


class MemoryTwoRunEndToEndTests(unittest.TestCase):
    def test_promote_retrieve_bind_report_forget_and_prune_across_two_runs(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run_one = materialize_completed_run(
                root / "run-one", run_id="checkout-run-001"
            )
            source_bytes = {
                name: path.read_bytes()
                for name, path in run_one.items()
                if isinstance(path, Path) and path.is_file()
            }
            memory_dir = root / "memory"
            initialized = init_memory(memory_dir)
            candidates_path = root / "run-one-candidates.json"
            code, _, error = derive_candidates(
                run_one, memory_dir, candidates_path
            )
            self.assertEqual(qh.EXIT_OK, code, error)

            promotion_path = root / "run-one-promotion.json"
            code, _, error = run_cli(
                "memory-promote",
                "--candidates",
                str(candidates_path),
                "--memory-dir",
                str(memory_dir),
                "--plan",
                str(run_one["plan"]),
                "--ledger",
                str(run_one["ledger"]),
                "--handoffs-dir",
                str(run_one["handoffs_dir"]),
                "--manifest",
                str(run_one["manifest"]),
                "--triage",
                str(run_one["triage"]),
                "--report",
                str(run_one["report"]),
                "--expected-catalog-digest",
                initialized["catalog_digest"],
                "--out",
                str(promotion_path),
            )
            self.assertEqual(qh.EXIT_OK, code, error)

            run_two = materialize_completed_run(
                root / "run-two", run_id="checkout-run-002"
            )
            query_path = make_query(
                root,
                memory_dir,
                intake=run_two["plan_value"]["contract"]["intake"],
                name="run-two-query",
            )
            results_path = root / "run-two-results.json"
            results = retrieve(query_path, memory_dir, results_path)
            self.assertEqual("checkout-run-002", results["run_id"])
            self.assertEqual("matched", results["status"])
            self.assertTrue(results["matches"])
            self.assertEqual(
                {"checkout-run-001"},
                {
                    observation["run_id"]
                    for match in results["matches"]
                    for observation in match["record"]["observations"]
                },
            )

            selection_path = root / "run-two-selection.json"
            selection = bind_selection(
                run_two["plan"], results_path, selection_path
            )
            self.assertEqual("advisory-only", selection["authority"])
            self.assertFalse(selection["satisfies_current_run_evidence"])
            selected = [
                match
                for row in selection["selections"]
                for match in row["memories"]
            ]
            self.assertTrue(selected)

            report_path = root / "run-two-report-with-memory.json"
            code, _, error = run_cli(
                "finalize",
                "--plan",
                str(run_two["plan"]),
                "--handoffs-dir",
                str(run_two["handoffs_dir"]),
                "--triage",
                str(run_two["triage"]),
                "--ledger",
                str(run_two["ledger"]),
                "--manifest",
                str(run_two["manifest"]),
                "--memory-selection",
                str(selection_path),
                "--out",
                str(report_path),
            )
            self.assertIn(
                code,
                {qh.FINAL_PASS, qh.FINAL_PASS_WITH_ISSUES, qh.FINAL_FAIL},
                error,
            )
            report = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertGreater(report["memory"]["selected_records"], 0)
            for field in ("verdict", "completion_status", "coverage", "checkpoints", "findings"):
                self.assertEqual(run_two["report_value"][field], report[field])

            catalog_path = memory_dir / "checkout-staging" / "catalog.json"
            catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
            forgotten_record = selected[0]["record"]
            forget_path = root / "forgotten.json"
            code, _, error = run_cli(
                "memory-forget",
                "--memory-dir",
                str(memory_dir),
                "--namespace-id",
                "checkout-staging",
                "--memory-id",
                forgotten_record["memory_id"],
                "--expected-digest",
                forgotten_record["content_digest"],
                "--expected-catalog-digest",
                catalog["content_digest"],
                "--out",
                str(forget_path),
            )
            self.assertEqual(qh.EXIT_OK, code, error)

            after_forget = json.loads(catalog_path.read_text(encoding="utf-8"))
            after_forget_results = retrieve(
                query_path, memory_dir, root / "after-forget-results.json"
            )
            self.assertNotIn(
                forgotten_record["memory_id"],
                {
                    match["record"]["memory_id"]
                    for match in after_forget_results["matches"]
                },
            )

            prune_path = root / "pruned.json"
            code, _, error = run_cli(
                "memory-prune",
                "--memory-dir",
                str(memory_dir),
                "--namespace-id",
                "checkout-staging",
                "--as-of",
                "2100-01-01T00:00:00Z",
                "--expected-catalog-digest",
                after_forget["content_digest"],
                "--out",
                str(prune_path),
            )
            self.assertEqual(qh.EXIT_OK, code, error)
            final_catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
            self.assertEqual([], final_catalog["records"])
            self.assertEqual(
                [forgotten_record["memory_id"]],
                [item["memory_id"] for item in final_catalog["tombstones"]],
            )
            for name, expected in source_bytes.items():
                self.assertEqual(expected, run_one[name].read_bytes())


if __name__ == "__main__":
    unittest.main()
