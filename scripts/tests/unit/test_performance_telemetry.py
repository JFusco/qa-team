#!/usr/bin/env python3
"""Focused coverage for non-authoritative monotonic performance telemetry."""
from __future__ import annotations

import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path


sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qa_harness_lib.core import HarnessError, document_digest
from qa_harness_lib.orchestration.storage import (
    initialize_run_layout,
    validate_run_layout,
)
from qa_harness_lib.performance import (
    build_performance_span,
    load_performance_spans,
    measure_performance_span,
    record_performance_span,
)
from qa_harness_lib.performance_summary import summarize_performance_spans
from scripts.tests.unit.test_memory_cli import run_cli, write_json


def span_fixture(
    run_id: str,
    span_id: str,
    *,
    phase: str,
    start_seconds: int,
    end_seconds: int,
    role: str = "functional",
    execution_mode: str = "specialist-owned",
    outcome: str = "succeeded",
    runtime_instance_id: str = "runtime-a",
    assignment_id: str | None = None,
    action_id: str | None = None,
    parent_span_id: str | None = None,
    predecessor_span_ids: list[str] | None = None,
    attachment_kind: str | None = None,
    parallel_group_id: str | None = None,
) -> dict[str, object]:
    return build_performance_span(
        run_id=run_id,
        runtime_instance_id=runtime_instance_id,
        span_id=span_id,
        phase=phase,
        outcome=outcome,
        role=role,
        execution_mode=execution_mode,
        started_at="2026-09-11T12:00:00Z",
        ended_at="2026-09-11T12:00:01Z",
        started_monotonic_ns=start_seconds * 1_000_000_000,
        ended_monotonic_ns=end_seconds * 1_000_000_000,
        assignment_id=assignment_id,
        action_id=action_id,
        parent_span_id=parent_span_id,
        predecessor_span_ids=predecessor_span_ids,
        attachment_kind=attachment_kind,
        parallel_group_id=parallel_group_id,
    )


class PerformanceTelemetryTests(unittest.TestCase):
    def initialize_run(self, workspace: Path, run_id: str) -> Path:
        return initialize_run_layout(workspace, run_id)["run_dir"]

    def test_measurement_uses_monotonic_time_and_span_is_immutable(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            run_id = "performance-monotonic"
            run_dir = self.initialize_run(Path(temporary), run_id)
            monotonic_values = iter((1_000_000_000, 1_125_000_000))
            wall_values = iter(
                ("2026-09-11T12:00:10Z", "2026-09-11T12:00:00Z")
            )
            with measure_performance_span(
                run_dir,
                run_id=run_id,
                runtime_instance_id="runtime-a",
                span_id="browser-action-a",
                phase="browser-action",
                role="functional",
                execution_mode="specialist-owned",
                assignment_id="functional-a",
                action_id="action-a",
                clock_ns=lambda: next(monotonic_values),
                wall_clock=lambda: next(wall_values),
            ):
                pass

            spans = load_performance_spans(run_dir)
            self.assertEqual(1, len(spans))
            self.assertEqual(125_000_000, spans[0]["elapsed_ns"])
            self.assertEqual(125.0, spans[0]["elapsed_ms"])
            self.assertTrue(spans[0]["non_authoritative"])
            self.assertNotIn("content_digest", spans[0])
            self.assertEqual(
                run_dir / "telemetry" / "spans" / "browser-action-a.json",
                record_performance_span(run_dir, spans[0]),
            )

            changed = copy.deepcopy(spans[0])
            changed["outcome"] = "failed"
            with self.assertRaisesRegex(HarnessError, "immutable"):
                record_performance_span(run_dir, changed)

    def test_telemetry_does_not_change_authoritative_artifacts_or_digests(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            run_id = "performance-authority"
            run_dir = self.initialize_run(workspace, run_id)
            authority_paths = (run_dir / "run.json", run_dir / "report.json")
            before_bytes = [path.read_bytes() for path in authority_paths]
            before_digests = [
                document_digest(json.loads(value)) for value in before_bytes
            ]

            record_performance_span(
                run_dir,
                span_fixture(
                    run_id,
                    "run-span",
                    phase="run",
                    start_seconds=0,
                    end_seconds=5,
                    role="lead",
                    execution_mode="lead-owned",
                ),
            )

            self.assertEqual(before_bytes, [path.read_bytes() for path in authority_paths])
            self.assertEqual(
                before_digests,
                [document_digest(json.loads(path.read_bytes())) for path in authority_paths],
            )
            validate_run_layout(workspace, run_id)

    def test_secret_like_values_are_rejected_before_telemetry_is_created(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            run_id = "performance-secret"
            run_dir = self.initialize_run(Path(temporary), run_id)
            unsafe = span_fixture(
                run_id,
                "secret-span",
                phase="browser-attachment",
                start_seconds=0,
                end_seconds=1,
            )
            unsafe["reason"] = "Authorization: Bearer abcdefghijklmnopqrstuvwxyz"
            with self.assertRaisesRegex(HarnessError, "secret-like"):
                record_performance_span(run_dir, unsafe)
            self.assertFalse((run_dir / "telemetry").exists())

    def test_summary_reports_distributions_rates_throughput_overlap_and_cohorts(self) -> None:
        first_run = "benchmark-single"
        second_run = "benchmark-multi-degraded"
        spans = [
            span_fixture(
                first_run,
                "single-run",
                phase="run",
                start_seconds=0,
                end_seconds=10,
                role="lead",
                execution_mode="specialist-owned",
            ),
            span_fixture(
                first_run,
                "single-attach",
                phase="browser-attachment",
                start_seconds=0,
                end_seconds=1,
                assignment_id="functional-a",
                attachment_kind="initial-open",
            ),
            span_fixture(
                first_run,
                "single-wait",
                phase="delegation-wait",
                start_seconds=0,
                end_seconds=1,
                assignment_id="functional-a",
                predecessor_span_ids=[],
            ),
            span_fixture(
                first_run,
                "single-active",
                phase="assignment-active",
                start_seconds=1,
                end_seconds=6,
                assignment_id="functional-a",
                predecessor_span_ids=["single-wait"],
                parallel_group_id="parallel-a",
            ),
            span_fixture(
                first_run,
                "single-action-a",
                phase="browser-action",
                start_seconds=1,
                end_seconds=4,
                assignment_id="functional-a",
                action_id="action-a",
            ),
            span_fixture(
                first_run,
                "single-action-b",
                phase="browser-action",
                start_seconds=3,
                end_seconds=6,
                assignment_id="functional-a",
                action_id="action-b",
            ),
            span_fixture(
                second_run,
                "degraded-run",
                phase="run",
                start_seconds=0,
                end_seconds=20,
                role="lead",
                execution_mode="lead-owned-degraded",
            ),
            span_fixture(
                second_run,
                "degraded-attach",
                phase="browser-attachment",
                start_seconds=0,
                end_seconds=2,
                role="regression",
                execution_mode="specialist-owned",
                outcome="failed",
                assignment_id="regression-a",
                attachment_kind="resume-recovery",
            ),
            span_fixture(
                second_run,
                "degraded-fallback",
                phase="lead-fallback",
                start_seconds=2,
                end_seconds=3,
                role="lead",
                execution_mode="lead-owned-degraded",
                assignment_id="regression-a",
                parent_span_id="degraded-attach",
                attachment_kind="resume-recovery",
            ),
            span_fixture(
                second_run,
                "capability-negative-route",
                phase="capability-negative-routing",
                start_seconds=2,
                end_seconds=3,
                role="lead",
                execution_mode="lead-owned-degraded",
                assignment_id="ux-accessibility-a",
            ),
            span_fixture(
                second_run,
                "degraded-wait",
                phase="delegation-wait",
                start_seconds=0,
                end_seconds=2,
                role="regression",
                execution_mode="lead-owned-degraded",
                assignment_id="regression-a",
                predecessor_span_ids=[],
            ),
            span_fixture(
                second_run,
                "degraded-active-a",
                phase="assignment-active",
                start_seconds=3,
                end_seconds=8,
                role="regression",
                execution_mode="lead-owned-degraded",
                assignment_id="regression-a",
                predecessor_span_ids=["degraded-wait"],
                parallel_group_id="parallel-a",
            ),
            span_fixture(
                second_run,
                "degraded-active-b",
                phase="assignment-active",
                start_seconds=4,
                end_seconds=9,
                role="ux-accessibility",
                execution_mode="lead-owned-degraded",
                assignment_id="ux-accessibility-a",
                predecessor_span_ids=["degraded-wait"],
                parallel_group_id="parallel-a",
            ),
            span_fixture(
                second_run,
                "degraded-action-a",
                phase="browser-action",
                start_seconds=3,
                end_seconds=8,
                role="regression",
                execution_mode="lead-owned-degraded",
                assignment_id="regression-a",
                action_id="action-c",
            ),
            span_fixture(
                second_run,
                "degraded-action-b",
                phase="browser-action",
                start_seconds=4,
                end_seconds=9,
                role="ux-accessibility",
                execution_mode="lead-owned-degraded",
                assignment_id="ux-accessibility-a",
                action_id="action-d",
            ),
        ]

        summary = summarize_performance_spans(spans)

        self.assertTrue(summary["non_authoritative"])
        self.assertEqual("none", summary["authority_effect"])
        self.assertNotIn("content_digest", summary)
        self.assertEqual(2, summary["run_count"])
        self.assertEqual(2, len(summary["cohorts"]))
        run_map = {run["run_id"]: run for run in summary["runs"]}
        self.assertEqual("single-role", run_map[first_run]["role_shape"])
        self.assertEqual("multi-role", run_map[second_run]["role_shape"])
        self.assertEqual(6_000.0, run_map[first_run]["critical_path"]["elapsed_ms"])
        self.assertEqual(
            10_000.0,
            run_map[first_run]["critical_path"]["observed_run_envelope_ms"],
        )
        self.assertEqual(12.0, run_map[first_run]["throughput"]["actions_per_minute"])
        self.assertEqual(0.0, run_map[first_run]["overlap"]["parallel_savings_ms"])
        self.assertEqual(
            4_000.0,
            run_map[second_run]["overlap"]["cross_assignment_overlap_ms"],
        )
        rates = summary["overall_coordination_rates"]
        self.assertEqual(0.5, rates["attachment"]["success_rate"])
        self.assertEqual(0.5, rates["fallback"]["fallback_rate"])
        self.assertEqual(
            1.0,
            rates["fallback"]["by_attachment_kind"]["resume-recovery"]
            ["fallback_rate"],
        )
        self.assertEqual(1, rates["capability_negative_lead_only_routing"]["events"])
        cohort = next(
            item
            for item in summary["cohorts"]
            if item["execution_mode"] == "lead-owned-degraded"
        )
        self.assertEqual("observed-range", cohort["critical_path_ms"]["deterministic_interval"]["method"])
        self.assertEqual(7_000.0, cohort["critical_path_ms"]["p90"])
        median_ci = cohort["critical_path_ms"]["median_ci95"]
        self.assertEqual(
            "deterministic-seeded-percentile-bootstrap",
            median_ci["method"],
        )
        self.assertEqual(0.95, median_ci["confidence"])
        self.assertEqual(10_000, median_ci["samples"])
        self.assertEqual((7_000.0, 7_000.0), (median_ci["low"], median_ci["high"]))
        self.assertEqual(summary, summarize_performance_spans(spans))

    def test_summary_does_not_infer_critical_path_without_dependency_links(self) -> None:
        run_id = "performance-envelope-only"
        summary = summarize_performance_spans(
            [
                span_fixture(
                    run_id,
                    "run",
                    phase="run",
                    start_seconds=0,
                    end_seconds=12,
                    role="lead",
                    execution_mode="lead-owned",
                ),
                span_fixture(
                    run_id,
                    "active-unlinked",
                    phase="assignment-active",
                    start_seconds=2,
                    end_seconds=8,
                    execution_mode="lead-owned",
                    assignment_id="functional-a",
                    parallel_group_id="parallelizable-work",
                ),
            ]
        )
        path = summary["runs"][0]["critical_path"]
        self.assertIsNone(path["elapsed_ms"])
        self.assertEqual("insufficient-dependency-linkage", path["basis"])
        self.assertEqual(12_000.0, path["observed_run_envelope_ms"])

    def test_cli_records_and_summarizes_explicit_telemetry_only(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            workspace = Path(temporary)
            run_id = "performance-cli"
            run_dir = self.initialize_run(workspace, run_id)
            source = write_json(
                workspace / "span.json",
                span_fixture(
                    run_id,
                    "cli-action",
                    phase="browser-action",
                    start_seconds=1,
                    end_seconds=2,
                    assignment_id="functional-a",
                    action_id="action-a",
                ),
            )
            code, output, errors = run_cli(
                "telemetry-span-record",
                "--run-dir",
                str(run_dir),
                "--input",
                str(source),
            )
            self.assertEqual(0, code, errors)
            self.assertTrue(output[0]["non_authoritative"])

            code, output, errors = run_cli(
                "telemetry-summary",
                "--run-dir",
                str(run_dir),
            )
            self.assertEqual(0, code, errors)
            self.assertEqual(1, output[0]["summary"]["span_count"])
            self.assertEqual(
                "monotonic-spans-not-filesystem-mtime",
                output[0]["summary"]["timing_source"],
            )


if __name__ == "__main__":
    unittest.main()
