"""CLI handlers for explicitly non-authoritative performance telemetry."""
from __future__ import annotations

from typing import Any, Callable

from ..benchmark import build_matched_benchmark_report
from ..core import EXIT_OK, read_json
from ..performance import (
    load_performance_spans,
    record_performance_span,
)
from ..performance_summary import summarize_performance_spans

Emit = Callable[[Any], None]


def _record_span(args: Any, emit: Emit) -> int:
    path = record_performance_span(args.run_dir, read_json(args.input))
    emit(
        {
            "ok": True,
            "command": "telemetry-span-record",
            "output": str(path),
            "non_authoritative": True,
        }
    )
    return EXIT_OK


def _summary(args: Any, emit: Emit) -> int:
    spans = [
        span
        for run_dir in args.run_dir
        for span in load_performance_spans(run_dir)
    ]
    emit(
        {
            "ok": True,
            "command": "telemetry-summary",
            "summary": summarize_performance_spans(spans),
        }
    )
    return EXIT_OK


def _benchmark(args: Any, emit: Emit) -> int:
    before_spans = [
        span
        for run_dir in args.before_run_dir
        for span in load_performance_spans(run_dir)
    ]
    after_spans = [
        span
        for run_dir in args.after_run_dir
        for span in load_performance_spans(run_dir)
    ]
    emit(
        {
            "ok": True,
            "command": "telemetry-benchmark",
            "report": build_matched_benchmark_report(
                read_json(args.input), before_spans, after_spans
            ),
        }
    )
    return EXIT_OK


def _reuse_summary(args: Any, emit: Any) -> int:
    from ..memory.effort import reuse_summary
    emit(reuse_summary(args.run_dir.resolve()))
    return 0


PERFORMANCE_COMMANDS = {
    "workflow-reuse-summary": _reuse_summary,
    "telemetry-span-record": _record_span,
    "telemetry-summary": _summary,
    "telemetry-benchmark": _benchmark,
}


__all__ = ["PERFORMANCE_COMMANDS"]
