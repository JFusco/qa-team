#!/usr/bin/env python3
"""Black-box deterministic memory lifecycle tests."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh

from scripts.tests.unit.harness_plan_fixtures import plan_fixture
from scripts.tests.unit.test_memory_binding import materialize_canonical_learning_run
from scripts.tests.unit.test_memory_cli import run_cli
from scripts.tests.unit.test_memory_promotion import PROMOTION_OUTCOME_BUCKETS
from scripts.tests.unit.test_memory_retrieval import retrieve


QUERY_AS_OF = "2026-09-05T15:12:00Z"


def _plan_for_run(run_id: str) -> dict:
    plan = plan_fixture(mode="off")
    plan["run_id"] = run_id
    intake = dict(plan["contract"]["intake"])
    intake.pop("content_digest")
    intake["run_id"] = run_id
    plan["contract"]["intake"] = qh.seal_artifact(intake)
    return qh.validate_plan(plan)


def finalize_canonical_run(run: dict, *, evaluated_at: str) -> dict:
    report_path = run["run_dir"] / "report.json"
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
        "--learning-evaluated-at",
        evaluated_at,
        "--out",
        str(report_path),
    )
    if code not in {qh.FINAL_PASS, qh.FINAL_PASS_WITH_ISSUES, qh.FINAL_FAIL}:
        raise AssertionError(error)
    return json.loads(report_path.read_text(encoding="utf-8"))


class MemoryTwoRunEndToEndTests(unittest.TestCase):
    def test_promote_retrieve_bind_report_forget_and_prune_across_two_runs(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            workspace = root / "workspace"
            run_one = materialize_canonical_learning_run(
                workspace,
                plan=_plan_for_run("checkout-run-001"),
                functional_pass=False,
                as_of=QUERY_AS_OF,
            )
            first_report = finalize_canonical_run(
                run_one, evaluated_at=QUERY_AS_OF
            )
            self.assertEqual("read-write", first_report["learning"]["effective_mode"])
            first_learning = run_one["run_dir"] / "learning"
            for name in (
                "candidates.json",
                "contradiction-quarantine.json",
                "promotion.json",
                "review-queue.json",
                "report.json",
            ):
                self.assertTrue((first_learning / name).is_file(), name)
            promotion = json.loads(
                (first_learning / "promotion.json").read_text(encoding="utf-8")
            )
            self.assertEqual(QUERY_AS_OF, promotion["evaluated_at"])
            for bucket in PROMOTION_OUTCOME_BUCKETS:
                self.assertIsInstance(promotion[bucket], list)
            self.assertTrue(promotion["activated"])

            source_bytes = {
                path.relative_to(run_one["run_dir"]).as_posix(): path.read_bytes()
                for path in run_one["run_dir"].rglob("*.json")
            }
            memory_dir = run_one["memory_dir"]
            run_two = materialize_canonical_learning_run(
                workspace,
                plan=_plan_for_run("checkout-run-002"),
                functional_pass=True,
                as_of=QUERY_AS_OF,
            )
            query_path = run_two["run_dir"] / "learning" / "plan-query.json"
            results_path = run_two["run_dir"] / "learning" / "plan-results.json"
            selection_path = run_two["run_dir"] / "learning" / "selection.json"
            results = json.loads(results_path.read_text(encoding="utf-8"))
            self.assertEqual("checkout-run-002", results["run_id"])
            self.assertIn(results["status"], {"matched", "matched-with-omissions"})
            self.assertTrue(results["matches"])
            self.assertEqual(
                {"checkout-run-001"},
                {
                    observation["run_id"]
                    for match in results["matches"]
                    for observation in match["record"]["observations"]
                },
            )
            selection = json.loads(selection_path.read_text(encoding="utf-8"))
            self.assertEqual("advisory-only", selection["authority"])
            self.assertFalse(selection["satisfies_current_run_evidence"])
            selected = [
                match
                for row in selection["selections"]
                for match in row["memories"]
            ]
            self.assertTrue(selected)

            report = finalize_canonical_run(run_two, evaluated_at=QUERY_AS_OF)
            self.assertEqual("partial", report["learning"]["status"])
            self.assertEqual("memory-review", report["learning"]["next_action"])
            self.assertEqual("advisory-only", report["learning"]["authority"])
            self.assertFalse(report["learning"]["satisfies_current_run_evidence"])
            self.assertGreater(report["learning"]["delivery"]["binding_count"], 0)
            self.assertEqual(
                report["learning"]["delivery"]["binding_count"],
                report["learning"]["feedback"]["entry_count"],
            )
            for field in ("verdict", "completion_status", "coverage", "checkpoints", "findings"):
                self.assertEqual(run_two["baseline_report_value"][field], report[field])

            catalog_path = memory_dir / "checkout-staging" / "catalog.json"
            catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
            selected_ids = {item["record"]["memory_id"] for item in selected}
            forgotten_record = next(
                item for item in catalog["records"] if item["memory_id"] in selected_ids
            )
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
                {forgotten_record["memory_id"]},
                {item["memory_id"] for item in final_catalog["tombstones"]},
            )
            for name, expected in source_bytes.items():
                self.assertEqual(expected, (run_one["run_dir"] / name).read_bytes())


if __name__ == "__main__":
    unittest.main()
