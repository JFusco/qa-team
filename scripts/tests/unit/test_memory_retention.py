#!/usr/bin/env python3
"""Concurrency and bounded aggregate-retention tests for QA memory."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh
from qa_harness_lib.memory.store import MemoryStore

from scripts.tests.unit.test_memory_cli import run_cli
from scripts.tests.unit.test_memory_promotion import (
    derive_candidates,
    init_memory,
    materialize_completed_run,
    promotion_evaluated_at,
)


def promote(
    run: dict[str, Any],
    candidates_path: Path,
    memory_dir: Path,
    output: Path,
    *,
    expected_catalog_digest: str | None = None,
) -> tuple[int, list[dict[str, Any]], list[dict[str, Any]]]:
    arguments = [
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
        "--evaluated-at",
        promotion_evaluated_at(candidates_path),
    ]
    if expected_catalog_digest is not None:
        arguments.extend(["--expected-catalog-digest", expected_catalog_digest])
    arguments.extend(["--out", str(output)])
    return run_cli(*arguments)


def catalog(memory_dir: Path) -> dict[str, Any]:
    return MemoryStore(memory_dir, "checkout-staging").load()


def rapid_flake(value: dict[str, Any]) -> dict[str, Any]:
    return next(
        item
        for item in value["records"]
        if item["memory_kind"] == "flaky-path"
        and item["aggregate_payload"]["case_id"]
        == "checkout.rapid-submit.desktop"
    )


class MemoryConcurrencyAndRetentionTests(unittest.TestCase):
    def test_concurrent_promotions_use_locking_and_catalog_compare_and_swap(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            run = materialize_completed_run(root / "run")
            memory_dir = root / "memory"
            initialized = init_memory(memory_dir)
            candidates_path = root / "candidates.json"
            code, _, error = derive_candidates(run, memory_dir, candidates_path)
            self.assertEqual(qh.EXIT_OK, code, error)
            command = [
                sys.executable,
                "-B",
                str(Path(__file__).resolve().parents[2] / "qa_harness.py"),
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
                "--evaluated-at",
                promotion_evaluated_at(candidates_path),
                "--expected-catalog-digest",
                initialized["catalog_digest"],
            ]
            processes = [
                subprocess.Popen(
                    [*command, "--out", str(root / f"concurrent-{index}.json")],
                    cwd=Path(__file__).resolve().parents[3],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                )
                for index in range(2)
            ]
            completed: list[tuple[int, str, str]] = []
            for process in processes:
                stdout, stderr = process.communicate(timeout=30)
                completed.append((process.returncode, stdout, stderr))

            self.assertEqual(
                [qh.EXIT_OK, qh.EXIT_MERGE_CONFLICT],
                sorted(code for code, _, _ in completed),
            )
            loser_stderr = next(
                stderr
                for code, _, stderr in completed
                if code == qh.EXIT_MERGE_CONFLICT
            )
            diagnostic = json.loads(loser_stderr.strip().splitlines()[-1])
            self.assertEqual(
                "MEMORY_CATALOG_CONFLICT", diagnostic["error"]["code"]
            )
            self.assertEqual(
                1,
                sum(
                    (root / f"concurrent-{index}.json").is_file()
                    for index in range(2)
                ),
            )

            stored = catalog(memory_dir)
            self.assertEqual(1, stored["generation"])
            qh.validate_memory_artifact(stored, "memory-catalog")
            for record in stored["records"]:
                revision = (
                    memory_dir
                    / "checkout-staging"
                    / "records"
                    / record["memory_id"]
                    / f"{record['content_digest'].split(':', 1)[1]}.json"
                )
                self.assertEqual(
                    record, json.loads(revision.read_text(encoding="utf-8"))
                )
            transient_names = {
                path.name
                for path in (memory_dir / "checkout-staging").rglob("*")
                if path.name.startswith((".catalog.json.", ".index-"))
            }
            self.assertEqual(set(), transient_names)

    def test_flake_metrics_activate_only_after_mixed_outcomes_in_three_runs(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            memory_dir = root / "memory"
            init_memory(memory_dir)
            last: tuple[dict[str, Any], Path, dict[str, Any]] | None = None
            for index, functional_pass in enumerate((False, True, True), start=1):
                run = materialize_completed_run(
                    root / f"run-{index}",
                    run_id=f"checkout-run-00{index}",
                    functional_pass=functional_pass,
                )
                candidates_path = root / f"candidates-{index}.json"
                code, _, error = derive_candidates(
                    run, memory_dir, candidates_path
                )
                self.assertEqual(qh.EXIT_OK, code, error)
                candidates = json.loads(candidates_path.read_text(encoding="utf-8"))
                flake = next(
                    item
                    for item in candidates["candidates"]
                    if item["memory_kind"] == "flaky-path"
                    and item["record"]["observations"][0]["payload"]["case_id"]
                    == "checkout.rapid-submit.desktop"
                )
                code, _, error = promote(
                    run,
                    candidates_path,
                    memory_dir,
                    root / f"promotion-{index}.json",
                )
                self.assertEqual(qh.EXIT_OK, code, error)
                stored = catalog(memory_dir)
                record = next(
                    item
                    for item in stored["records"]
                    if item["memory_id"] == flake["memory_id"]
                )
                self.assertEqual(
                    "active" if index == 3 else "candidate", record["status"]
                )
                self.assertEqual(
                    index, len(set(record["aggregate_payload"]["run_ids"]))
                )
                last = (run, candidates_path, stored)

            self.assertIsNotNone(last)
            run, candidates_path, stored = last
            record = rapid_flake(stored)
            self.assertEqual(
                {
                    "pass": 2,
                    "fail": 1,
                    "blocked": 0,
                    "needs-product-decision": 0,
                    "not-run": 0,
                },
                record["aggregate_payload"]["outcome_counts"],
            )
            code, _, error = promote(
                run,
                candidates_path,
                memory_dir,
                root / "promotion-replay-third-run.json",
                expected_catalog_digest=stored["content_digest"],
            )
            self.assertEqual(qh.EXIT_OK, code, error)
            self.assertEqual(
                stored["content_digest"], catalog(memory_dir)["content_digest"]
            )

    def test_statistical_regression_edge_requires_three_joint_failure_runs(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            memory_dir = root / "memory"
            init_memory(memory_dir)
            for index in range(1, 4):
                run = materialize_completed_run(
                    root / f"edge-run-{index}",
                    run_id=f"checkout-run-00{index}",
                    regression_fail=True,
                )
                candidates_path = root / f"edge-candidates-{index}.json"
                code, _, error = derive_candidates(
                    run, memory_dir, candidates_path
                )
                self.assertEqual(qh.EXIT_OK, code, error)
                candidates = json.loads(candidates_path.read_text(encoding="utf-8"))
                edge = next(
                    item
                    for item in candidates["candidates"]
                    if item["memory_kind"] == "regression-edge"
                    and item["record"]["observations"][0]["payload"]["basis"]
                    == "statistical"
                    and item["record"]["observations"][0]["payload"][
                        "left_case_id"
                    ]
                    == "checkout.rapid-submit.desktop"
                    and item["record"]["observations"][0]["payload"][
                        "right_case_id"
                    ]
                    == "checkout.regression.desktop"
                )
                code, _, error = promote(
                    run,
                    candidates_path,
                    memory_dir,
                    root / f"edge-promotion-{index}.json",
                )
                self.assertEqual(qh.EXIT_OK, code, error)
                record = next(
                    item
                    for item in catalog(memory_dir)["records"]
                    if item["memory_id"] == edge["memory_id"]
                )
                self.assertEqual(
                    "active" if index == 3 else "candidate", record["status"]
                )
                aggregate = record["aggregate_payload"]
                self.assertEqual(index, aggregate["support_count"])
                self.assertEqual(
                    {
                        f"checkout-run-00{run_number}"
                        for run_number in range(1, index + 1)
                    },
                    set(aggregate["joint_failure_run_ids"]),
                )

    def test_flake_retention_keeps_only_latest_twenty_runs_inside_ninety_days(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            memory_dir = root / "memory"
            init_memory(memory_dir)
            dates = [date(2026, 5, 1)] + [
                date(2026, 8, 16) + timedelta(days=offset)
                for offset in range(21)
            ]
            for index, observed_date in enumerate(dates, start=1):
                run = materialize_completed_run(
                    root / f"retention-run-{index}",
                    run_id=f"checkout-run-{index:03d}",
                    functional_pass=index % 2 == 0,
                    observation_date=observed_date.isoformat(),
                )
                candidates_path = root / f"retention-candidates-{index}.json"
                code, _, error = derive_candidates(
                    run, memory_dir, candidates_path
                )
                self.assertEqual(qh.EXIT_OK, code, error)
                code, _, error = promote(
                    run,
                    candidates_path,
                    memory_dir,
                    root / f"retention-promotion-{index}.json",
                )
                self.assertEqual(qh.EXIT_OK, code, error)

            record = rapid_flake(catalog(memory_dir))
            expected_runs = {
                f"checkout-run-{index:03d}" for index in range(3, 23)
            }
            self.assertEqual(20, len(record["observations"]))
            self.assertEqual(
                expected_runs,
                {item["run_id"] for item in record["observations"]},
            )
            self.assertEqual(
                expected_runs, set(record["aggregate_payload"]["run_ids"])
            )
            self.assertEqual("2026-08-17T15:10:00Z", record["first_observed_at"])
            self.assertEqual("2026-09-05T15:10:00Z", record["last_observed_at"])
            expected_expiry = datetime.fromisoformat(
                "2026-09-05T15:10:00+00:00"
            ) + timedelta(days=90)
            self.assertEqual(
                expected_expiry.isoformat().replace("+00:00", "Z"),
                record["expires_at"],
            )

            revisions = list(
                (
                    memory_dir
                    / "checkout-staging"
                    / "records"
                    / record["memory_id"]
                ).glob("*.json")
            )
            self.assertEqual(1, len(revisions))
            stored_text = revisions[0].read_text(encoding="utf-8")
            self.assertNotIn("checkout-run-001", stored_text)
            self.assertNotIn("checkout-run-002", stored_text)
            self.assertEqual(record, json.loads(stored_text))


if __name__ == "__main__":
    unittest.main()
