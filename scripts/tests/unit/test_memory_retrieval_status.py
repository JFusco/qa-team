#!/usr/bin/env python3
"""Fixed-time terminal-status and diagnostic-accounting retrieval tests."""

from __future__ import annotations

import copy
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh

from scripts.tests.unit.harness_plan_fixtures import plan_fixture
from scripts.tests.unit.test_memory_retrieval import (
    AS_OF,
    initialize_catalog,
    make_query,
    memory_record,
    retrieve,
)


class MemoryRetrievalStatusTests(unittest.TestCase):
    def test_terminal_status_and_diagnostic_accounting_matrix(self) -> None:
        plan = plan_fixture(mode="off")

        inactive = copy.deepcopy(
            memory_record("workflow", plan, suffix="inactive")
        )
        inactive.pop("content_digest")
        inactive["status"] = "superseded"
        inactive = qh.seal_artifact(inactive)
        expired = memory_record(
            "workflow",
            plan,
            suffix="expired",
            observed_at="2025-01-01T00:00:00Z",
        )
        incompatible = copy.deepcopy(
            memory_record("workflow", plan, suffix="incompatible")
        )
        incompatible.pop("content_digest")
        incompatible["selectors"]["browser_profiles"] = ["firefox-desktop"]
        incompatible = qh.seal_artifact(incompatible)
        weak = copy.deepcopy(
            memory_record("finding-history", plan, suffix="weak-matrix")
        )
        weak.pop("content_digest")
        weak["selectors"]["personas"] = []
        weak = qh.seal_artifact(weak)
        weak_incompatible = copy.deepcopy(
            memory_record(
                "finding-history", plan, suffix="weak-incompatible"
            )
        )
        weak_incompatible.pop("content_digest")
        weak_incompatible["selectors"]["browser_profiles"] = [
            "firefox-desktop"
        ]
        weak_incompatible = qh.seal_artifact(weak_incompatible)

        scenarios = (
            {
                "name": "expired-precedes-inactive",
                "records": [inactive, expired],
                "status": "expired",
                "diagnostics": {
                    "catalog_records_considered": 2,
                    "excluded_inactive": 1,
                    "excluded_expired": 1,
                },
                "selected": 0,
            },
            {
                "name": "incompatible-terminal",
                "records": [incompatible],
                "status": "incompatible",
                "diagnostics": {
                    "catalog_records_considered": 1,
                    "excluded_incompatible": 1,
                },
                "selected": 0,
            },
            {
                "name": "weak-precedes-incompatible",
                "records": [weak, weak_incompatible],
                "selector": [
                    "case_id=unknown-case",
                    "memory_kinds=finding-history",
                ],
                "status": "weak-relevance",
                "diagnostics": {
                    "catalog_records_considered": 2,
                    "excluded_incompatible": 1,
                    "excluded_weak_relevance": 1,
                },
                "selected": 0,
            },
            {
                "name": "count-omitted",
                "records": [
                    memory_record("workflow", plan, suffix="count-a"),
                    memory_record("workflow", plan, suffix="count-b"),
                ],
                "per_kind": 1,
                "status": "matched-with-omissions",
                "diagnostics": {
                    "catalog_records_considered": 2,
                    "eligible_matches": 2,
                    "omitted_by_count_cap": 1,
                },
                "selected": 1,
            },
            {
                "name": "byte-omitted",
                "records": [
                    memory_record("workflow", plan, suffix="byte-matrix")
                ],
                "max_bytes": 2_048,
                "status": "matched-with-omissions",
                "diagnostics": {
                    "catalog_records_considered": 1,
                    "eligible_matches": 1,
                    "omitted_by_byte_cap": 1,
                },
                "selected": 0,
            },
        )
        diagnostic_counts = (
            "catalog_records_considered",
            "excluded_inactive",
            "excluded_expired",
            "excluded_incompatible",
            "excluded_weak_relevance",
            "eligible_matches",
            "omitted_by_count_cap",
            "omitted_by_byte_cap",
        )

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for scenario in scenarios:
                with self.subTest(scenario=scenario["name"]):
                    scenario_root = root / scenario["name"]
                    memory_dir = scenario_root / "memory"
                    initialize_catalog(memory_dir, records=scenario["records"])
                    query_path = make_query(
                        scenario_root,
                        memory_dir,
                        selector=scenario.get(
                            "selector", "case_id=checkout.rapid-submit.desktop"
                        ),
                        per_kind=scenario.get("per_kind", 10),
                        max_bytes=scenario.get("max_bytes", 65_536),
                        as_of=AS_OF,
                    )
                    results = retrieve(
                        query_path, memory_dir, scenario_root / "results.json"
                    )
                    diagnostics = results["diagnostics"]

                    self.assertEqual(scenario["status"], results["status"])
                    self.assertEqual(scenario["selected"], len(results["matches"]))
                    for field in diagnostic_counts:
                        self.assertEqual(
                            scenario["diagnostics"].get(field, 0),
                            diagnostics[field],
                            field,
                        )
                    self.assertEqual(
                        diagnostics["catalog_records_considered"],
                        diagnostics["excluded_inactive"]
                        + diagnostics["excluded_expired"]
                        + diagnostics["excluded_incompatible"]
                        + diagnostics["excluded_weak_relevance"]
                        + diagnostics["eligible_matches"],
                    )
                    self.assertEqual(
                        diagnostics["eligible_matches"],
                        len(results["matches"])
                        + diagnostics["omitted_by_count_cap"]
                        + diagnostics["omitted_by_byte_cap"],
                    )


if __name__ == "__main__":
    unittest.main()
