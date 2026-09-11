#!/usr/bin/env python3
"""Adversarial proof that finalization consumes persisted recall authority."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qa_harness_lib.core import HarnessError, atomic_write_json, seal_artifact
from qa_harness_lib.memory.lifecycle import (
    MEMORY_SELECTION_RELATIVE_PATH,
    PLAN_IMPACT_RELATIVE_PATH,
    PLAN_QUERY_RELATIVE_PATH,
    PLAN_RESULTS_RELATIVE_PATH,
)

from scripts.tests.unit.test_memory_run_finalization_v2 import _prepared, _reduce


def _read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class MemoryPersistedRecallGateTests(unittest.TestCase):
    def _assert_no_mutation(
        self, value: dict, catalog_before: dict
    ) -> None:
        self.assertEqual(catalog_before, value["store"].load())
        self.assertFalse(
            (
                value["run_dir"]
                / "learning"
                / "finalization-transaction.json"
            ).exists()
        )

    def test_selection_only_cannot_substitute_for_persisted_recall(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _prepared(
                Path(temporary), canonical_lifecycle=False
            )
            before = value["store"].load()

            with self.assertRaises(HarnessError) as raised:
                _reduce(value)

            self.assertEqual(
                "LEARNING_FINALIZATION_RECALL_INCOMPLETE",
                raised.exception.error_code,
            )
            self.assertEqual(
                ["impact", "query", "results"],
                raised.exception.details["missing"],
            )
            self._assert_no_mutation(value, before)

    def test_each_missing_recall_artifact_blocks_before_catalog_mutation(
        self,
    ) -> None:
        for relative_path in (
            PLAN_QUERY_RELATIVE_PATH,
            PLAN_RESULTS_RELATIVE_PATH,
            MEMORY_SELECTION_RELATIVE_PATH,
            PLAN_IMPACT_RELATIVE_PATH,
        ):
            with self.subTest(relative_path=relative_path):
                with tempfile.TemporaryDirectory() as temporary:
                    value = _prepared(Path(temporary))
                    before = value["store"].load()
                    (value["run_dir"] / relative_path).unlink()

                    with self.assertRaises(HarnessError) as raised:
                        _reduce(value)

                    self.assertEqual(
                        "LEARNING_FINALIZATION_RECALL_INCOMPLETE",
                        raised.exception.error_code,
                    )
                    self._assert_no_mutation(value, before)

    def test_resealed_noncanonical_plan_query_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _prepared(Path(temporary))
            before = value["store"].load()
            query_path = value["run_dir"] / PLAN_QUERY_RELATIVE_PATH
            query = _read(query_path)
            query["limits"] = {**query["limits"], "total": 39}
            atomic_write_json(query_path, seal_artifact(query))

            with self.assertRaises(HarnessError) as raised:
                _reduce(value)

            self.assertEqual(
                "LEARNING_FINALIZATION_QUERY_MISMATCH",
                raised.exception.error_code,
            )
            self._assert_no_mutation(value, before)

    def test_supplied_plan_cannot_replace_canonical_run_plan(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _prepared(Path(temporary))
            before = value["store"].load()
            plan_path = value["run_dir"] / "plan.json"
            stored = _read(plan_path)
            stored["contract"]["objective"] = "A different valid objective."
            intake = dict(stored["contract"]["intake"])
            intake["discovery_boundary"] = {
                **intake["discovery_boundary"],
                "objective": stored["contract"]["objective"],
            }
            stored["contract"]["intake"] = seal_artifact(intake)
            atomic_write_json(plan_path, stored)

            with self.assertRaises(HarnessError) as raised:
                _reduce(value)

            self.assertEqual(
                "LEARNING_FINALIZATION_PLAN_MISMATCH",
                raised.exception.error_code,
            )
            self._assert_no_mutation(value, before)

    def test_resealed_noncanonical_plan_impact_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _prepared(Path(temporary))
            before = value["store"].load()
            impact_path = value["run_dir"] / PLAN_IMPACT_RELATIVE_PATH
            impact = _read(impact_path)
            for row in impact["case_bindings"]:
                row["memory_ids"] = []
            impact["selected_memory_ids"] = []
            impact["counts"] = {
                **impact["counts"],
                "cases_with_memory": 0,
                "specialist_binding_count": 0,
                "unique_record_count": 0,
            }
            impact["status"] = "no-memory"
            atomic_write_json(impact_path, seal_artifact(impact))

            with self.assertRaises(HarnessError) as raised:
                _reduce(value)

            self.assertEqual(
                "LEARNING_FINALIZATION_IMPACT_MISMATCH",
                raised.exception.error_code,
            )
            self._assert_no_mutation(value, before)


if __name__ == "__main__":
    unittest.main()
