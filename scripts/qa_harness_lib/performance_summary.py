"""Deterministic summaries derived from non-authoritative performance spans."""
from __future__ import annotations

import hashlib
import math
import random
from collections import defaultdict
from statistics import median
from typing import Any, Mapping, Sequence

from .core import fail, has_secret
from .performance import (
    PERFORMANCE_SCHEMA_VERSION,
    _coordination_rates,
    _critical_path,
    _delegation_wait,
    _distribution,
    _execution_mode,
    _overlap_metrics,
    _role_shape,
    _round,
    validate_performance_span,
)

__all__ = ["summarize_performance_spans"]


PERFORMANCE_SUMMARY_KIND = "qa-performance-summary"
SUMMARY_BOOTSTRAP_ROOT_SEED = 20_260_911
SUMMARY_BOOTSTRAP_SAMPLES = 10_000


def _median_ci95(
    values: Sequence[float], *, distribution_id: str
) -> dict[str, Any]:
    ordered = sorted(float(value) for value in values)
    material = f"{SUMMARY_BOOTSTRAP_ROOT_SEED}:{distribution_id}".encode("utf-8")
    seed = int.from_bytes(hashlib.sha256(material).digest()[:8], "big")
    interval = {
        "statistic": "median",
        "method": "deterministic-seeded-percentile-bootstrap",
        "confidence": 0.95,
        "seed": seed,
        "samples": SUMMARY_BOOTSTRAP_SAMPLES,
        "low": None,
        "high": None,
    }
    if not ordered:
        return interval
    generator = random.Random(seed)
    count = len(ordered)
    estimates = sorted(
        float(
            median(
                ordered[generator.randrange(count)]
                for _ in range(count)
            )
        )
        for _ in range(SUMMARY_BOOTSTRAP_SAMPLES)
    )
    low_index = math.floor(0.025 * (SUMMARY_BOOTSTRAP_SAMPLES - 1))
    high_index = math.ceil(0.975 * (SUMMARY_BOOTSTRAP_SAMPLES - 1))
    interval.update(
        low=_round(estimates[low_index]),
        high=_round(estimates[high_index]),
    )
    return interval


def _distribution_with_ci(
    values: Sequence[float], *, distribution_id: str
) -> dict[str, Any]:
    return {
        **_distribution(values),
        "median_ci95": _median_ci95(values, distribution_id=distribution_id),
    }


def _run_summary(run_id: str, spans: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    path = _critical_path(spans)
    successful_actions = sum(
        span["phase"] == "browser-action" and span["outcome"] == "succeeded"
        for span in spans
    )
    elapsed_ms = path["observed_run_envelope_ms"]
    throughput = (
        None
        if elapsed_ms in (None, 0)
        else _round(successful_actions * 60_000 / float(elapsed_ms))
    )
    return {
        "run_id": run_id,
        "span_count": len(spans),
        "role_shape": _role_shape(spans),
        "execution_mode": _execution_mode(spans),
        "critical_path": path,
        "delegation_wait": _delegation_wait(spans),
        "throughput": {
            "successful_browser_actions": successful_actions,
            "actions_per_minute": throughput,
            "basis": "observed-run-envelope",
        },
        "overlap": _overlap_metrics(spans),
        **_coordination_rates(spans),
    }


def _cohort_summary(
    key: tuple[str, str],
    runs: Sequence[dict[str, Any]],
    spans: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    path_values = [
        run["critical_path"]["elapsed_ms"]
        for run in runs
        if run["critical_path"]["elapsed_ms"] is not None
    ]
    throughput_values = [
        run["throughput"]["actions_per_minute"]
        for run in runs
        if run["throughput"]["actions_per_minute"] is not None
    ]
    action_values = [
        span["elapsed_ms"] for span in spans if span["phase"] == "browser-action"
    ]
    return {
        "execution_mode": key[0],
        "role_shape": key[1],
        "run_count": len(runs),
        "span_count": len(spans),
        "critical_path_ms": _distribution_with_ci(
            path_values,
            distribution_id=f"{key[0]}:{key[1]}:critical-path-ms",
        ),
        "browser_action_duration_ms": _distribution_with_ci(
            action_values,
            distribution_id=f"{key[0]}:{key[1]}:browser-action-duration-ms",
        ),
        "throughput_actions_per_minute": _distribution_with_ci(
            throughput_values,
            distribution_id=f"{key[0]}:{key[1]}:throughput-actions-per-minute",
        ),
        "overlap": _overlap_metrics(spans),
        **_coordination_rates(spans),
    }


def summarize_performance_spans(values: Sequence[Any]) -> dict[str, Any]:
    """Derive benchmark metrics without influencing run authority."""

    spans = [
        validate_performance_span(value, f"performance-spans:[{index}]")
        for index, value in enumerate(values)
    ]
    identities = [(span["run_id"], span["span_id"]) for span in spans]
    if len(identities) != len(set(identities)):
        fail(
            "performance summary input contains duplicate run/span identity",
            "performance-spans:$",
        )
    by_run_spans: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for span in spans:
        by_run_spans[span["run_id"]].append(span)
    runs = [
        _run_summary(run_id, by_run_spans[run_id])
        for run_id in sorted(by_run_spans)
    ]
    by_cohort_runs: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for run in runs:
        by_cohort_runs[(run["execution_mode"], run["role_shape"])].append(run)
    cohorts = []
    for key in sorted(by_cohort_runs):
        cohort_runs = by_cohort_runs[key]
        run_ids = {run["run_id"] for run in cohort_runs}
        cohort_spans = [span for span in spans if span["run_id"] in run_ids]
        cohorts.append(_cohort_summary(key, cohort_runs, cohort_spans))
    summary = {
        "schema_version": PERFORMANCE_SCHEMA_VERSION,
        "kind": PERFORMANCE_SUMMARY_KIND,
        "non_authoritative": True,
        "authority_effect": "none",
        "timing_source": "monotonic-spans-not-filesystem-mtime",
        "latency_pooling": "separate-by-execution-mode-and-role-shape",
        "run_count": len(runs),
        "span_count": len(spans),
        "run_ids": sorted(by_run_spans),
        "runs": runs,
        "cohorts": cohorts,
        "overall_coordination_rates": _coordination_rates(spans),
    }
    if has_secret(summary):  # pragma: no cover - derived bounded fields
        fail("performance summary contains a secret-like value", "performance-summary:$")
    return summary
