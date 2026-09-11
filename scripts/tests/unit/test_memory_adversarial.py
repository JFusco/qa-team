#!/usr/bin/env python3
"""Regression tests for issues found during the adversarial memory review."""

from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh

from scripts.tests.unit.test_memory_cli import run_cli, write_json
from scripts.tests.unit.test_memory_binding import bind_selection
from scripts.tests.unit.test_memory_promotion import (
    derive_candidates,
    init_memory,
    materialize_completed_run,
)
from scripts.tests.unit.test_memory_retrieval import (
    initialize_catalog,
    make_query,
    memory_record,
    retrieve,
)


class MemoryAdversarialReviewTests(unittest.TestCase):
    def test_one_observation_cannot_forge_three_run_flake_support(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            plan = materialize_completed_run(Path(temporary) / "run")[
                "plan_value"
            ]
            record = memory_record("flaky-path", plan)
            forged = copy.deepcopy(record)
            observation = copy.deepcopy(forged["observations"][0])
            observation["payload"] = copy.deepcopy(forged["aggregate_payload"])
            observation["payload_digest"] = qh.document_digest(
                observation["payload"]
            )
            observation = qh.seal_artifact(observation)
            forged["observations"] = [observation]
            forged = qh.seal_artifact(forged)

            with self.assertRaises(qh.HarnessError) as raised:
                qh.validate_memory_record(forged)
            self.assertIn("only from its own run", str(raised.exception))

    def test_resealed_results_cannot_override_deterministic_ranking(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan = materialize_completed_run(root / "run")["plan_value"]
            memory_dir = root / "memory"
            initialize_catalog(
                memory_dir,
                records=[
                    memory_record("workflow", plan, suffix="ranking-a"),
                    memory_record("workflow", plan, suffix="ranking-b"),
                ],
            )
            query_path = make_query(root, memory_dir, plan=plan)
            results_path = root / "results.json"
            results = retrieve(query_path, memory_dir, results_path)
            self.assertEqual(2, len(results["matches"]))

            forged = copy.deepcopy(results)
            forged["matches"].reverse()
            for index, match in enumerate(forged["matches"], start=1):
                match["rank"] = index
            forged_path = write_json(root / "forged-results.json", qh.seal_artifact(forged))
            code, _, error = run_cli(
                "validate",
                "--kind",
                "memory-results",
                "--input",
                str(forged_path),
                "--memory-query",
                str(query_path),
            )
            self.assertEqual(qh.EXIT_VALIDATION, code, error)
            self.assertIn("deterministic ranking", error[-1]["error"]["message"])

    def test_resealed_selection_cannot_duplicate_a_specialist_record(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run = materialize_completed_run(root / "run")
            memory_dir = root / "memory"
            initialize_catalog(
                memory_dir,
                records=[memory_record("workflow", run["plan_value"])],
            )
            query_path = make_query(root, memory_dir, plan=run["plan_value"])
            results_path = root / "results.json"
            retrieve(query_path, memory_dir, results_path)
            selection_path = root / "selection.json"
            selection = bind_selection(run["plan"], results_path, selection_path)
            selected_row = next(
                row for row in selection["selections"] if row["memories"]
            )

            forged = copy.deepcopy(selection)
            forged_row = next(
                row for row in forged["selections"]
                if row["case_id"] == selected_row["case_id"]
            )
            forged_row["memories"].append(copy.deepcopy(forged_row["memories"][0]))
            forged_path = write_json(
                root / "forged-selection.json", qh.seal_artifact(forged)
            )
            code, _, error = run_cli(
                "validate",
                "--kind",
                "memory-selection",
                "--input",
                str(forged_path),
                "--plan",
                str(run["plan"]),
                "--memory-results",
                str(results_path),
            )
            self.assertEqual(qh.EXIT_VALIDATION, code, error)
            self.assertIn("unique", error[-1]["error"]["message"])

    def test_malformed_approval_details_fail_before_catalog_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run = materialize_completed_run(root / "run")
            memory_dir = root / "memory"
            initialized = init_memory(memory_dir)
            candidates_path = root / "candidates.json"
            code, _, error = derive_candidates(run, memory_dir, candidates_path)
            self.assertEqual(qh.EXIT_OK, code, error)
            candidates = json.loads(candidates_path.read_text(encoding="utf-8"))
            candidate_id = candidates["candidates"][0]["candidate_id"]
            approval_path = write_json(
                root / "malformed-approval.json",
                {candidate_id: "not-an-object"},
            )

            output = root / "promotion.json"
            code, _, error = run_cli(
                "memory-promote",
                "--candidates",
                str(candidates_path),
                "--memory-dir",
                str(memory_dir),
                "--plan",
                str(run["plan"]),
                "--ledger",
                str(run["ledger"]),
                "--handoffs-dir",
                str(run["handoffs_dir"]),
                "--manifest",
                str(run["manifest"]),
                "--triage",
                str(run["triage"]),
                "--report",
                str(run["report"]),
                "--approval-file",
                str(approval_path),
                "--expected-catalog-digest",
                initialized["catalog_digest"],
                "--evaluated-at",
                candidates["evaluated_at"],
                "--out",
                str(output),
            )
            self.assertEqual(qh.EXIT_VALIDATION, code)
            self.assertIn("expected an object", error[-1]["error"]["message"])
            self.assertFalse(output.exists())
            catalog_path = memory_dir / "checkout-staging" / "catalog.json"
            catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
            self.assertEqual(0, catalog["generation"])
            self.assertEqual([], catalog["records"])


if __name__ == "__main__":
    unittest.main()
