#!/usr/bin/env python3
"""Acceptance coverage for matched non-authoritative performance benchmarks."""
from __future__ import annotations

import copy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qa_harness_lib.benchmark import (
    build_matched_benchmark_report,
    validate_performance_benchmark_plan,
)
from qa_harness_lib.core import HarnessError
from scripts.tests.unit.test_memory_cli import run_cli, write_json
from scripts.tests.unit.test_performance_telemetry import span_fixture


def pair_fixture(prefix: str, index: int) -> dict[str, object]:
    return {
        "repetition_id": "warm-up" if index == 0 else f"repetition-{index:02d}",
        "warm_up": index == 0,
        "before_run_id": f"{prefix}-before-{index:02d}",
        "after_run_id": f"{prefix}-after-{index:02d}",
        "before_correctness_passed": True,
        "after_correctness_passed": True,
    }


def benchmark_plan() -> dict[str, object]:
    return {
        "schema_version": "browser-qa-performance/v1",
        "kind": "qa-performance-benchmark-plan",
        "non_authoritative": True,
        "benchmark_id": "specialist-resume-benchmark",
        "bootstrap_seed": 8675309,
        "bootstrap_samples": 1_000,
        "cohorts": [
            {
                "cohort_id": "single-role-control",
                "role_shape": "single-role",
                "before_execution_mode": "specialist-owned",
                "after_execution_mode": "specialist-owned",
                "pairs": [pair_fixture("single", index) for index in range(11)],
            },
            {
                "cohort_id": "multi-role-resume",
                "role_shape": "multi-role",
                "before_execution_mode": "lead-owned-degraded",
                "after_execution_mode": "specialist-owned",
                "pairs": [pair_fixture("multi", index) for index in range(11)],
            },
        ],
    }


def single_role_spans(run_id: str, *, after: bool) -> list[dict[str, object]]:
    active_end = 110 if after else 100
    envelope_end = active_end + 10
    action_end = 31 if after else 30
    return [
        span_fixture(
            run_id,
            "run",
            phase="run",
            start_seconds=0,
            end_seconds=envelope_end,
            role="lead",
        ),
        span_fixture(
            run_id,
            "wait",
            phase="delegation-wait",
            start_seconds=0,
            end_seconds=10,
            assignment_id="functional-a",
            predecessor_span_ids=[],
        ),
        span_fixture(
            run_id,
            "active",
            phase="assignment-active",
            start_seconds=10,
            end_seconds=active_end,
            assignment_id="functional-a",
            predecessor_span_ids=["wait"],
            parallel_group_id="parallelizable-work",
        ),
        span_fixture(
            run_id,
            "action",
            phase="browser-action",
            start_seconds=20,
            end_seconds=action_end,
            assignment_id="functional-a",
            action_id="action-a",
        ),
    ]


def multi_role_spans(run_id: str, *, after: bool) -> list[dict[str, object]]:
    mode = "specialist-owned" if after else "lead-owned-degraded"
    wait_end = 10 if after else 50
    main_end = 70 if after else 100
    secondary_start = 20 if after else 100
    secondary_end = 40 if after else 101
    secondary_predecessor = "wait" if after else "active-a"
    return [
        span_fixture(
            run_id,
            "run",
            phase="run",
            start_seconds=0,
            end_seconds=110 if after else 120,
            role="lead",
            execution_mode=mode,
        ),
        span_fixture(
            run_id,
            "wait",
            phase="delegation-wait",
            start_seconds=0,
            end_seconds=wait_end,
            role="regression",
            execution_mode=mode,
            assignment_id="regression-a",
            predecessor_span_ids=[],
        ),
        span_fixture(
            run_id,
            "active-a",
            phase="assignment-active",
            start_seconds=wait_end,
            end_seconds=main_end,
            role="regression",
            execution_mode=mode,
            assignment_id="regression-a",
            predecessor_span_ids=["wait"],
            parallel_group_id="parallelizable-work",
        ),
        span_fixture(
            run_id,
            "active-b",
            phase="assignment-active",
            start_seconds=secondary_start,
            end_seconds=secondary_end,
            role="ux-accessibility",
            execution_mode=mode,
            assignment_id="ux-accessibility-a",
            predecessor_span_ids=[secondary_predecessor],
            parallel_group_id="parallelizable-work",
        ),
        span_fixture(
            run_id,
            "action-a",
            phase="browser-action",
            start_seconds=20,
            end_seconds=30,
            role="regression",
            execution_mode=mode,
            assignment_id="regression-a",
            action_id="action-a",
        ),
        span_fixture(
            run_id,
            "action-b",
            phase="browser-action",
            start_seconds=40,
            end_seconds=50,
            role="ux-accessibility",
            execution_mode=mode,
            assignment_id="ux-accessibility-a",
            action_id="action-b",
        ),
    ]


def benchmark_spans(
    plan: dict[str, object],
) -> tuple[list[dict[str, object]], list[dict[str, object]]]:
    before: list[dict[str, object]] = []
    after: list[dict[str, object]] = []
    for cohort in plan["cohorts"]:
        for pair in cohort["pairs"]:
            if cohort["role_shape"] == "single-role":
                before.extend(single_role_spans(pair["before_run_id"], after=False))
                after.extend(single_role_spans(pair["after_run_id"], after=True))
            else:
                before.extend(multi_role_spans(pair["before_run_id"], after=False))
                after.extend(multi_role_spans(pair["after_run_id"], after=True))
    return before, after


class PerformanceBenchmarkTests(unittest.TestCase):
    def test_matched_report_applies_reproducible_acceptance_gates(self) -> None:
        plan = benchmark_plan()
        before, after = benchmark_spans(plan)

        first = build_matched_benchmark_report(plan, before, after)
        second = build_matched_benchmark_report(plan, before, after)

        self.assertEqual(first, second)
        self.assertTrue(first["non_authoritative"])
        self.assertNotIn("content_digest", first)
        self.assertTrue(first["accepted"])
        cohorts = {cohort["cohort_id"]: cohort for cohort in first["cohorts"]}
        single = cohorts["single-role-control"]
        multi = cohorts["multi-role-resume"]
        self.assertEqual(10, single["matched_repetitions"])
        self.assertTrue(single["warm_up"]["excluded"])
        self.assertEqual(
            10,
            single["metrics"]["critical_path_ms"]["before"]["count"],
        )
        self.assertEqual(
            0.1,
            single["metrics"]["single_role_regression"]["checks"]
            ["critical_path_p90"]["regression_ratio"],
        )
        self.assertLess(
            multi["metrics"]["delegation_wait_ms"]["paired_delta"]["ci95"]["high"],
            0,
        )
        self.assertLess(
            multi["metrics"]["critical_path_ms"]["paired_delta"]["ci95"]["high"],
            0,
        )
        self.assertEqual(
            1.0,
            multi["metrics"]["overlap"]["after_positive_run_rate"],
        )
        self.assertTrue(multi["gates"]["multi_role_overlap"])

    def test_plan_rejects_missing_warm_up_and_too_few_repetitions(self) -> None:
        missing_warm_up = benchmark_plan()
        for pair in missing_warm_up["cohorts"][0]["pairs"]:
            pair["warm_up"] = False
        with self.assertRaisesRegex(HarnessError, "exactly one matched warm-up"):
            validate_performance_benchmark_plan(missing_warm_up)

        too_small = benchmark_plan()
        too_small["cohorts"][0]["pairs"] = too_small["cohorts"][0]["pairs"][:-1]
        with self.assertRaisesRegex(HarnessError, "at least 10"):
            validate_performance_benchmark_plan(too_small)

    def test_report_rejects_cohort_mismatch_and_gates_correctness(self) -> None:
        plan = benchmark_plan()
        before, after = benchmark_spans(plan)
        target_run = plan["cohorts"][0]["pairs"][1]["after_run_id"]
        mismatched = copy.deepcopy(after)
        for span in mismatched:
            if span["run_id"] == target_run and span["phase"] in {
                "assignment-active",
                "browser-action",
            }:
                span["execution_mode"] = "lead-owned-degraded"
        with self.assertRaisesRegex(HarnessError, "execution-mode cohort"):
            build_matched_benchmark_report(plan, before, mismatched)

        incorrect = copy.deepcopy(plan)
        incorrect["cohorts"][1]["pairs"][1]["after_correctness_passed"] = False
        report = build_matched_benchmark_report(incorrect, before, after)
        self.assertFalse(report["accepted"])
        multi = next(
            cohort for cohort in report["cohorts"] if cohort["role_shape"] == "multi-role"
        )
        self.assertFalse(multi["gates"]["correctness"])

    def test_cli_emits_the_matched_report_without_persisting_authority(self) -> None:
        plan = benchmark_plan()
        before, after = benchmark_spans(plan)
        with tempfile.TemporaryDirectory() as temporary:
            source = write_json(Path(temporary) / "benchmark.json", plan)
            with mock.patch(
                "qa_harness_lib.cli.performance_commands.load_performance_spans",
                side_effect=(before, after),
            ):
                code, output, errors = run_cli(
                    "telemetry-benchmark",
                    "--input",
                    str(source),
                    "--before-run-dir",
                    str(Path(temporary) / "before"),
                    "--after-run-dir",
                    str(Path(temporary) / "after"),
                )
        self.assertEqual(0, code, errors)
        self.assertTrue(output[0]["report"]["accepted"])
        self.assertEqual("none", output[0]["report"]["authority_effect"])


if __name__ == "__main__":
    unittest.main()
