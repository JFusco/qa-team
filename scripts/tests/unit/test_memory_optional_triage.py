#!/usr/bin/env python3
"""Regression coverage for optional triage in memory finalization."""
from __future__ import annotations

import tempfile
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qa_harness_lib.memory.run_finalization import project_final_report_learning
from scripts.tests.unit.test_memory_run_finalization_v2 import (
    EVALUATED_AT,
    LEARNING_CANDIDATES_RELATIVE_PATH,
    _prepared,
    _read,
    _reduce,
)


class OptionalTriageMemoryFinalizationTests(unittest.TestCase):
    def test_complete_source_backed_read_write_run_needs_no_triage(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            value = _prepared(Path(temporary), triage_absent=True)
            self.assertEqual("complete", value["report"]["completion_status"])
            self.assertIsNone(value["triage"])
            self.assertFalse((value["run_dir"] / "triage.json").exists())

            projected = project_final_report_learning(
                session=value["session"], plan=value["plan"],
                ledger=value["ledger"], handoffs=value["handoffs"], triage=None,
                final_report=value["report"], feedback=value["feedback"],
                console_observations=[], catalog_before=value["store"].load(),
                evaluated_at=EVALUATED_AT,
            )
            self.assertEqual(value["report"], projected)

            learning = _reduce(value)
            candidates = _read(value["run_dir"] / LEARNING_CANDIDATES_RELATIVE_PATH)
            authored = next(
                item for item in candidates["candidates"]
                if item["memory_kind"] == "workflow"
                and "checkpoint_reachability"
                not in item["record"]["observations"][0]["payload"]
            )
            self.assertEqual("source-backed-workflow", authored["promotion_basis"])
            self.assertEqual(("partial", "memory-review"), (
                learning["status"], learning["next_action"]
            ))


if __name__ == "__main__":
    unittest.main()
