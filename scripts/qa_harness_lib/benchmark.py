"""Matched before/after acceptance reports for performance telemetry."""
from __future__ import annotations

import hashlib
import math
import random
from statistics import median
from typing import Any, Mapping, Sequence

from .core import (
    expect_bool,
    expect_enum,
    expect_int,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    fail,
    has_secret,
)
from .performance import (
    EXECUTION_MODES,
    PERFORMANCE_SCHEMA_VERSION,
    validate_performance_span,
)
from .performance_summary import summarize_performance_spans

__all__ = [
    "build_matched_benchmark_report",
    "validate_performance_benchmark_plan",
]


BENCHMARK_PLAN_KIND = "qa-performance-benchmark-plan"
BENCHMARK_REPORT_KIND = "qa-performance-benchmark-report"
ROLE_SHAPES = {"single-role", "multi-role"}
MIN_MATCHED_REPETITIONS = 10
DEFAULT_BOOTSTRAP_SAMPLES = 10_000
MIN_BOOTSTRAP_SAMPLES = 1_000
MAX_BOOTSTRAP_SAMPLES = 100_000
MAX_SINGLE_ROLE_REGRESSION = 0.10


def _validate_pair(value: Any, path: str) -> dict[str, Any]:
    pair = expect_object(value, path)
    expect_keys(
        pair,
        path,
        required={
            "repetition_id",
            "warm_up",
            "before_run_id",
            "after_run_id",
            "before_correctness_passed",
            "after_correctness_passed",
        },
    )
    expect_stable_id(pair["repetition_id"], f"{path}.repetition_id")
    expect_bool(pair["warm_up"], f"{path}.warm_up")
    before_run_id = expect_stable_id(pair["before_run_id"], f"{path}.before_run_id")
    after_run_id = expect_stable_id(pair["after_run_id"], f"{path}.after_run_id")
    if before_run_id == after_run_id:
        fail("matched before and after runs must be distinct", path)
    expect_bool(
        pair["before_correctness_passed"],
        f"{path}.before_correctness_passed",
    )
    expect_bool(
        pair["after_correctness_passed"],
        f"{path}.after_correctness_passed",
    )
    return pair


def _validate_cohort(value: Any, path: str) -> dict[str, Any]:
    cohort = expect_object(value, path)
    expect_keys(
        cohort,
        path,
        required={
            "cohort_id",
            "role_shape",
            "before_execution_mode",
            "after_execution_mode",
            "pairs",
        },
    )
    expect_stable_id(cohort["cohort_id"], f"{path}.cohort_id")
    expect_enum(cohort["role_shape"], f"{path}.role_shape", ROLE_SHAPES)
    for field in ("before_execution_mode", "after_execution_mode"):
        mode = expect_enum(cohort[field], f"{path}.{field}", EXECUTION_MODES)
        if mode == "not-applicable":
            fail("benchmark cohorts require an executable ownership mode", f"{path}.{field}")
    pairs = [
        _validate_pair(pair, f"{path}.pairs[{index}]")
        for index, pair in enumerate(expect_list(cohort["pairs"], f"{path}.pairs", nonempty=True))
    ]
    repetition_ids = [pair["repetition_id"] for pair in pairs]
    if len(repetition_ids) != len(set(repetition_ids)):
        fail("benchmark repetition IDs must be unique within a cohort", f"{path}.pairs")
    warm_ups = [pair for pair in pairs if pair["warm_up"]]
    if len(warm_ups) != 1:
        fail("each cohort requires exactly one matched warm-up pair", f"{path}.pairs")
    measured = [pair for pair in pairs if not pair["warm_up"]]
    if len(measured) < MIN_MATCHED_REPETITIONS:
        fail(
            "each cohort requires at least 10 measured matched repetitions",
            f"{path}.pairs",
        )
    return cohort


def validate_performance_benchmark_plan(
    value: Any,
    path: str = "performance-benchmark-plan:$",
) -> dict[str, Any]:
    """Validate a benchmark design without granting it QA authority."""

    plan = expect_object(value, path)
    if has_secret(plan):
        fail("performance benchmark plan contains a secret-like value", path)
    expect_keys(
        plan,
        path,
        required={
            "schema_version",
            "kind",
            "non_authoritative",
            "benchmark_id",
            "bootstrap_seed",
            "cohorts",
        },
        optional={"bootstrap_samples"},
    )
    if plan["schema_version"] != PERFORMANCE_SCHEMA_VERSION:
        fail("unexpected performance benchmark schema version", f"{path}.schema_version")
    if plan["kind"] != BENCHMARK_PLAN_KIND:
        fail("kind must be qa-performance-benchmark-plan", f"{path}.kind")
    if not expect_bool(plan["non_authoritative"], f"{path}.non_authoritative"):
        fail("performance benchmarks must remain non-authoritative", f"{path}.non_authoritative")
    expect_stable_id(plan["benchmark_id"], f"{path}.benchmark_id")
    expect_int(plan["bootstrap_seed"], f"{path}.bootstrap_seed", minimum=0)
    samples = expect_int(
        plan.get("bootstrap_samples", DEFAULT_BOOTSTRAP_SAMPLES),
        f"{path}.bootstrap_samples",
        minimum=MIN_BOOTSTRAP_SAMPLES,
    )
    if samples > MAX_BOOTSTRAP_SAMPLES:
        fail(
            f"bootstrap_samples must be at most {MAX_BOOTSTRAP_SAMPLES}",
            f"{path}.bootstrap_samples",
        )
    cohorts = [
        _validate_cohort(cohort, f"{path}.cohorts[{index}]")
        for index, cohort in enumerate(expect_list(plan["cohorts"], f"{path}.cohorts", nonempty=True))
    ]
    cohort_ids = [cohort["cohort_id"] for cohort in cohorts]
    if len(cohort_ids) != len(set(cohort_ids)):
        fail("performance benchmark cohort IDs must be unique", f"{path}.cohorts")
    shapes = {cohort["role_shape"] for cohort in cohorts}
    if shapes != ROLE_SHAPES:
        fail(
            "benchmark plan requires both single-role and multi-role cohorts",
            f"{path}.cohorts",
        )
    run_ids = [
        pair[field]
        for cohort in cohorts
        for pair in cohort["pairs"]
        for field in ("before_run_id", "after_run_id")
    ]
    if len(run_ids) != len(set(run_ids)):
        fail("each benchmark run may appear in exactly one matched pair", f"{path}.cohorts")
    return plan


def _round(value: float | int) -> float:
    return round(float(value), 6)


def _p90(values: Sequence[float]) -> float:
    ordered = sorted(values)
    return float(ordered[max(0, math.ceil(0.9 * len(ordered)) - 1)])


def _distribution(values: Sequence[float]) -> dict[str, Any]:
    ordered = sorted(float(value) for value in values)
    if not ordered:
        return {
            "count": 0,
            "median": None,
            "p90": None,
            "deterministic_interval": {
                "method": "observed-range",
                "low": None,
                "high": None,
            },
        }
    return {
        "count": len(ordered),
        "median": _round(median(ordered)),
        "p90": _round(_p90(ordered)),
        "deterministic_interval": {
            "method": "observed-range",
            "low": _round(ordered[0]),
            "high": _round(ordered[-1]),
        },
    }


def _derived_seed(seed: int, cohort_id: str, metric: str) -> int:
    material = f"{seed}:{cohort_id}:{metric}".encode("utf-8")
    return int.from_bytes(hashlib.sha256(material).digest()[:8], "big")


def _bootstrap_median_delta(
    deltas: Sequence[float],
    *,
    seed: int,
    samples: int,
) -> dict[str, Any]:
    if not deltas:
        fail("bootstrap requires at least one paired delta", "performance-benchmark:$")
    generator = random.Random(seed)
    count = len(deltas)
    estimates = sorted(
        float(median([deltas[generator.randrange(count)] for _ in range(count)]))
        for _ in range(samples)
    )
    low_index = math.floor(0.025 * (samples - 1))
    high_index = math.ceil(0.975 * (samples - 1))
    return {
        "statistic": "median-paired-delta",
        "estimate": _round(median(deltas)),
        "ci95": {
            "method": "deterministic-seeded-percentile-bootstrap",
            "confidence": 0.95,
            "seed": seed,
            "samples": samples,
            "low": _round(estimates[low_index]),
            "high": _round(estimates[high_index]),
        },
        "interpretation": "negative-is-faster",
    }


def _paired_metric(
    before: Sequence[float],
    after: Sequence[float],
    *,
    seed: int,
    samples: int,
) -> dict[str, Any]:
    if len(before) != len(after):
        fail("paired benchmark metric lengths differ", "performance-benchmark:$")
    deltas = [after_value - before_value for before_value, after_value in zip(before, after)]
    return {
        "before": _distribution(before),
        "after": _distribution(after),
        "paired_delta": _bootstrap_median_delta(deltas, seed=seed, samples=samples),
    }


def _regression_check(before: float, after: float) -> dict[str, Any]:
    if before == 0:
        ratio = 0.0 if after == 0 else None
        passed = after == 0
    else:
        ratio = (after / before) - 1
        passed = ratio <= MAX_SINGLE_ROLE_REGRESSION + 1e-12
    return {
        "before": _round(before),
        "after": _round(after),
        "regression_ratio": None if ratio is None else _round(ratio),
        "maximum_allowed_regression_ratio": MAX_SINGLE_ROLE_REGRESSION,
        "passed": passed,
    }


def _single_role_gate(
    before_paths: Sequence[float],
    after_paths: Sequence[float],
    before_actions: Sequence[float],
    after_actions: Sequence[float],
) -> dict[str, Any]:
    if not before_actions or not after_actions:
        fail("single-role cohorts require browser-action spans", "performance-benchmark:$")
    before_path_distribution = _distribution(before_paths)
    after_path_distribution = _distribution(after_paths)
    before_action_distribution = _distribution(before_actions)
    after_action_distribution = _distribution(after_actions)
    checks = {
        "critical_path_median": _regression_check(
            before_path_distribution["median"], after_path_distribution["median"]
        ),
        "critical_path_p90": _regression_check(
            before_path_distribution["p90"], after_path_distribution["p90"]
        ),
        "browser_action_median": _regression_check(
            before_action_distribution["median"], after_action_distribution["median"]
        ),
        "browser_action_p90": _regression_check(
            before_action_distribution["p90"], after_action_distribution["p90"]
        ),
    }
    return {
        "applicable": True,
        "checks": checks,
        "passed": all(check["passed"] for check in checks.values()),
    }


def _run_maps(
    before_spans: Sequence[dict[str, Any]],
    after_spans: Sequence[dict[str, Any]],
) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    before_summary = summarize_performance_spans(before_spans)
    after_summary = summarize_performance_spans(after_spans)
    return (
        {run["run_id"]: run for run in before_summary["runs"]},
        {run["run_id"]: run for run in after_summary["runs"]},
    )


def _require_exact_run_sets(
    plan: Mapping[str, Any],
    before_runs: Mapping[str, Any],
    after_runs: Mapping[str, Any],
) -> None:
    expected_before = {
        pair["before_run_id"] for cohort in plan["cohorts"] for pair in cohort["pairs"]
    }
    expected_after = {
        pair["after_run_id"] for cohort in plan["cohorts"] for pair in cohort["pairs"]
    }
    if set(before_runs) != expected_before:
        fail(
            "before telemetry run set does not exactly match the benchmark plan",
            "performance-benchmark:$.before",
        )
    if set(after_runs) != expected_after:
        fail(
            "after telemetry run set does not exactly match the benchmark plan",
            "performance-benchmark:$.after",
        )


def _validate_run_cohort(
    run: Mapping[str, Any],
    *,
    role_shape: str,
    execution_mode: str,
    path: str,
) -> None:
    if run["role_shape"] != role_shape:
        fail("telemetry run does not match the declared role-shape cohort", path)
    if run["execution_mode"] != execution_mode:
        fail("telemetry run does not match the declared execution-mode cohort", path)
    if run["critical_path"]["elapsed_ms"] is None:
        fail("benchmark run requires a critical-path measurement", path)
    if run["delegation_wait"]["elapsed_ms"] is None:
        fail("benchmark run requires an explicit delegation-wait span", path)


def _action_durations(
    spans: Sequence[Mapping[str, Any]], run_ids: set[str]
) -> list[float]:
    return [
        float(span["elapsed_ms"])
        for span in spans
        if span["run_id"] in run_ids and span["phase"] == "browser-action"
    ]


def _cohort_report(
    cohort: Mapping[str, Any],
    before_runs: Mapping[str, dict[str, Any]],
    after_runs: Mapping[str, dict[str, Any]],
    before_spans: Sequence[Mapping[str, Any]],
    after_spans: Sequence[Mapping[str, Any]],
    *,
    root_seed: int,
    bootstrap_samples: int,
) -> dict[str, Any]:
    for pair in cohort["pairs"]:
        _validate_run_cohort(
            before_runs[pair["before_run_id"]],
            role_shape=cohort["role_shape"],
            execution_mode=cohort["before_execution_mode"],
            path=f"performance-benchmark:{cohort['cohort_id']}:{pair['repetition_id']}:before",
        )
        _validate_run_cohort(
            after_runs[pair["after_run_id"]],
            role_shape=cohort["role_shape"],
            execution_mode=cohort["after_execution_mode"],
            path=f"performance-benchmark:{cohort['cohort_id']}:{pair['repetition_id']}:after",
        )
    warm_up = next(pair for pair in cohort["pairs"] if pair["warm_up"])
    measured = [pair for pair in cohort["pairs"] if not pair["warm_up"]]
    before_paths = [
        float(before_runs[pair["before_run_id"]]["critical_path"]["elapsed_ms"])
        for pair in measured
    ]
    after_paths = [
        float(after_runs[pair["after_run_id"]]["critical_path"]["elapsed_ms"])
        for pair in measured
    ]
    before_waits = [
        float(before_runs[pair["before_run_id"]]["delegation_wait"]["elapsed_ms"])
        for pair in measured
    ]
    after_waits = [
        float(after_runs[pair["after_run_id"]]["delegation_wait"]["elapsed_ms"])
        for pair in measured
    ]
    path_metric = _paired_metric(
        before_paths,
        after_paths,
        seed=_derived_seed(root_seed, cohort["cohort_id"], "critical-path"),
        samples=bootstrap_samples,
    )
    wait_metric = _paired_metric(
        before_waits,
        after_waits,
        seed=_derived_seed(root_seed, cohort["cohort_id"], "delegation-wait"),
        samples=bootstrap_samples,
    )
    before_ids = {pair["before_run_id"] for pair in measured}
    after_ids = {pair["after_run_id"] for pair in measured}
    before_actions = _action_durations(before_spans, before_ids)
    after_actions = _action_durations(after_spans, after_ids)
    correctness_passed = all(
        pair["before_correctness_passed"] and pair["after_correctness_passed"]
        for pair in measured
    )
    gates: dict[str, bool] = {
        "minimum_matched_repetitions": len(measured) >= MIN_MATCHED_REPETITIONS,
        "correctness": correctness_passed,
    }
    single_role = {"applicable": False, "checks": {}, "passed": True}
    overlap = {"applicable": False, "passed": True}
    if cohort["role_shape"] == "single-role":
        single_role = _single_role_gate(
            before_paths, after_paths, before_actions, after_actions
        )
        gates["single_role_median_p90_regression"] = single_role["passed"]
    else:
        before_overlap = [
            float(
                before_runs[pair["before_run_id"]]["overlap"][
                    "cross_assignment_overlap_ms"
                ]
            )
            for pair in measured
        ]
        after_overlap = [
            float(
                after_runs[pair["after_run_id"]]["overlap"][
                    "cross_assignment_overlap_ms"
                ]
            )
            for pair in measured
        ]
        after_concurrency = [
            int(after_runs[pair["after_run_id"]]["overlap"]["max_concurrency"])
            for pair in measured
        ]
        overlap_passed = all(value > 0 for value in after_overlap) and all(
            value >= 2 for value in after_concurrency
        )
        overlap = {
            "applicable": True,
            "clock_scope": "within-runtime-and-parallel-group-only",
            "before_cross_assignment_overlap_ms": _distribution(before_overlap),
            "after_cross_assignment_overlap_ms": _distribution(after_overlap),
            "after_positive_run_rate": _round(
                sum(value > 0 for value in after_overlap) / len(after_overlap)
            ),
            "after_minimum_max_concurrency": min(after_concurrency),
            "passed": overlap_passed,
        }
        gates["delegation_wait_ci95_reduction"] = (
            wait_metric["paired_delta"]["ci95"]["high"] < 0
        )
        gates["critical_path_ci95_reduction"] = (
            path_metric["paired_delta"]["ci95"]["high"] < 0
        )
        gates["multi_role_overlap"] = overlap_passed
    return {
        "cohort_id": cohort["cohort_id"],
        "role_shape": cohort["role_shape"],
        "before_execution_mode": cohort["before_execution_mode"],
        "after_execution_mode": cohort["after_execution_mode"],
        "warm_up": {
            "repetition_id": warm_up["repetition_id"],
            "before_run_id": warm_up["before_run_id"],
            "after_run_id": warm_up["after_run_id"],
            "excluded": True,
        },
        "matched_repetitions": len(measured),
        "metrics": {
            "delegation_wait_ms": wait_metric,
            "critical_path_ms": path_metric,
            "browser_action_duration_ms": {
                "before": _distribution(before_actions),
                "after": _distribution(after_actions),
            },
            "single_role_regression": single_role,
            "overlap": overlap,
            "correctness": {
                "source": "benchmark-plan-assertion-non-authoritative",
                "passed": correctness_passed,
            },
        },
        "gates": gates,
        "accepted": all(gates.values()),
    }


def build_matched_benchmark_report(
    plan_value: Any,
    before_values: Sequence[Any],
    after_values: Sequence[Any],
) -> dict[str, Any]:
    """Build a deterministic, non-authoritative matched benchmark report."""

    plan = validate_performance_benchmark_plan(plan_value)
    before_spans = [
        validate_performance_span(value, f"performance-benchmark:before[{index}]")
        for index, value in enumerate(before_values)
    ]
    after_spans = [
        validate_performance_span(value, f"performance-benchmark:after[{index}]")
        for index, value in enumerate(after_values)
    ]
    before_runs, after_runs = _run_maps(before_spans, after_spans)
    _require_exact_run_sets(plan, before_runs, after_runs)
    samples = plan.get("bootstrap_samples", DEFAULT_BOOTSTRAP_SAMPLES)
    cohorts = [
        _cohort_report(
            cohort,
            before_runs,
            after_runs,
            before_spans,
            after_spans,
            root_seed=plan["bootstrap_seed"],
            bootstrap_samples=samples,
        )
        for cohort in plan["cohorts"]
    ]
    report = {
        "schema_version": PERFORMANCE_SCHEMA_VERSION,
        "kind": BENCHMARK_REPORT_KIND,
        "non_authoritative": True,
        "authority_effect": "none",
        "benchmark_id": plan["benchmark_id"],
        "timing_source": "monotonic-spans-not-filesystem-mtime",
        "matching": "explicit-paired-run-ids",
        "warm_up_policy": "exactly-one-matched-pair-per-cohort-excluded",
        "minimum_matched_repetitions": MIN_MATCHED_REPETITIONS,
        "bootstrap": {
            "statistic": "median-paired-delta",
            "confidence": 0.95,
            "root_seed": plan["bootstrap_seed"],
            "samples": samples,
        },
        "cohorts": cohorts,
        "accepted": all(cohort["accepted"] for cohort in cohorts),
    }
    if has_secret(report):  # pragma: no cover - report values are bounded and derived
        fail("performance benchmark report contains a secret-like value", "performance-benchmark:$")
    return report
