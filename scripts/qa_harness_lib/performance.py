"""Non-authoritative monotonic performance spans and benchmark summaries."""
from __future__ import annotations

import json
import math
import os
import re
import tempfile
import time
from collections import Counter, defaultdict
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from statistics import median
from typing import Any, Callable, Iterator, Mapping, Sequence

from .constants import QA_AGENT_ROSTER, RFC3339_RE
from .core import (
    canonical_json,
    expect_bool,
    expect_enum,
    expect_int,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    expect_string,
    fail,
    has_secret,
    read_json,
)
from .orchestration.storage import validate_run_layout

__all__ = [
    "PERFORMANCE_SCHEMA_VERSION",
    "build_performance_span",
    "load_performance_spans",
    "measure_performance_span",
    "performance_span_path",
    "record_performance_span",
    "validate_performance_span",
]


PERFORMANCE_SCHEMA_VERSION = "browser-qa-performance/v1"
PERFORMANCE_SPAN_KIND = "qa-performance-span"
PERFORMANCE_OUTCOMES = {
    "blocked",
    "cancelled",
    "failed",
    "succeeded",
    "timed-out",
}
EXECUTION_MODES = {
    "lead-owned",
    "lead-owned-degraded",
    "not-applicable",
    "specialist-owned",
}


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds").replace(
        "+00:00", "Z"
    )


def _expect_rfc3339(value: Any, path: str) -> str:
    timestamp = expect_string(value, path)
    if not RFC3339_RE.fullmatch(timestamp):
        fail("expected an RFC3339 timestamp", path)
    return timestamp


def _expect_number(value: Any, path: str, *, minimum: float | None = None) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        fail("expected a finite number", path)
    numeric = float(value)
    if not math.isfinite(numeric):
        fail("expected a finite number", path)
    if minimum is not None and numeric < minimum:
        fail(f"number must be at least {minimum}", path)
    return numeric


def validate_performance_span(value: Any, path: str = "performance-span:$") -> dict[str, Any]:
    """Validate telemetry without granting it authority over run behavior."""

    span = expect_object(value, path)
    if has_secret(span):
        fail("performance telemetry contains a secret-like value", path)
    expect_keys(
        span,
        path,
        required={
            "schema_version",
            "kind",
            "non_authoritative",
            "run_id",
            "runtime_instance_id",
            "span_id",
            "phase",
            "outcome",
            "role",
            "title",
            "execution_mode",
            "started_at",
            "ended_at",
            "started_monotonic_ns",
            "ended_monotonic_ns",
            "elapsed_ns",
            "elapsed_ms",
        },
        optional={
            "parent_span_id",
            "predecessor_span_ids",
            "reason",
            "assignment_id",
            "action_id",
            "attachment_kind",
            "parallel_group_id",
        },
    )
    if span["schema_version"] != PERFORMANCE_SCHEMA_VERSION:
        fail("unexpected performance telemetry schema version", f"{path}.schema_version")
    if span["kind"] != PERFORMANCE_SPAN_KIND:
        fail("kind must be qa-performance-span", f"{path}.kind")
    if not expect_bool(span["non_authoritative"], f"{path}.non_authoritative"):
        fail("performance telemetry must remain non-authoritative", f"{path}.non_authoritative")
    expect_stable_id(span["run_id"], f"{path}.run_id")
    expect_stable_id(span["runtime_instance_id"], f"{path}.runtime_instance_id")
    expect_stable_id(span["span_id"], f"{path}.span_id")
    expect_stable_id(span["phase"], f"{path}.phase")
    expect_enum(span["outcome"], f"{path}.outcome", PERFORMANCE_OUTCOMES)
    role = expect_enum(span["role"], f"{path}.role", set(QA_AGENT_ROSTER))
    title = expect_string(span["title"], f"{path}.title")
    if title != QA_AGENT_ROSTER[role]["title"]:
        fail("performance telemetry title must match its role", f"{path}.title")
    expect_enum(span["execution_mode"], f"{path}.execution_mode", EXECUTION_MODES)
    _expect_rfc3339(span["started_at"], f"{path}.started_at")
    _expect_rfc3339(span["ended_at"], f"{path}.ended_at")
    started_ns = expect_int(
        span["started_monotonic_ns"], f"{path}.started_monotonic_ns", minimum=0
    )
    ended_ns = expect_int(
        span["ended_monotonic_ns"], f"{path}.ended_monotonic_ns", minimum=0
    )
    if ended_ns < started_ns:
        fail("monotonic span end precedes its start", f"{path}.ended_monotonic_ns")
    elapsed_ns = expect_int(span["elapsed_ns"], f"{path}.elapsed_ns", minimum=0)
    if elapsed_ns != ended_ns - started_ns:
        fail("elapsed_ns does not match the monotonic interval", f"{path}.elapsed_ns")
    elapsed_ms = _expect_number(span["elapsed_ms"], f"{path}.elapsed_ms", minimum=0)
    if elapsed_ms != round(elapsed_ns / 1_000_000, 6):
        fail("elapsed_ms does not match elapsed_ns", f"{path}.elapsed_ms")
    for field in (
        "parent_span_id",
        "reason",
        "assignment_id",
        "action_id",
        "parallel_group_id",
    ):
        if field in span:
            expect_stable_id(span[field], f"{path}.{field}")
    if "attachment_kind" in span:
        expect_enum(
            span["attachment_kind"],
            f"{path}.attachment_kind",
            {"initial-open", "resume-recovery"},
        )
        if span["phase"] not in {"browser-attachment", "lead-fallback"}:
            fail(
                "attachment_kind requires a browser-attachment or lead-fallback phase",
                f"{path}.attachment_kind",
            )
    if "predecessor_span_ids" in span:
        predecessors = [
            expect_stable_id(item, f"{path}.predecessor_span_ids[{index}]")
            for index, item in enumerate(
                expect_list(span["predecessor_span_ids"], f"{path}.predecessor_span_ids")
            )
        ]
        if len(predecessors) != len(set(predecessors)):
            fail("predecessor span IDs must be unique", f"{path}.predecessor_span_ids")
        if span["span_id"] in predecessors:
            fail("a performance span cannot depend on itself", f"{path}.predecessor_span_ids")
    if span.get("parent_span_id") == span["span_id"]:
        fail("a performance span cannot parent itself", f"{path}.parent_span_id")
    return span


def build_performance_span(
    *,
    run_id: str,
    runtime_instance_id: str,
    span_id: str,
    phase: str,
    outcome: str,
    role: str,
    execution_mode: str,
    started_at: str,
    ended_at: str,
    started_monotonic_ns: int,
    ended_monotonic_ns: int,
    parent_span_id: str | None = None,
    predecessor_span_ids: Sequence[str] | None = None,
    reason: str | None = None,
    assignment_id: str | None = None,
    action_id: str | None = None,
    attachment_kind: str | None = None,
    parallel_group_id: str | None = None,
) -> dict[str, Any]:
    """Build a completed span whose duration comes only from a monotonic clock."""

    elapsed_ns = ended_monotonic_ns - started_monotonic_ns
    span: dict[str, Any] = {
        "schema_version": PERFORMANCE_SCHEMA_VERSION,
        "kind": PERFORMANCE_SPAN_KIND,
        "non_authoritative": True,
        "run_id": run_id,
        "runtime_instance_id": runtime_instance_id,
        "span_id": span_id,
        "phase": phase,
        "outcome": outcome,
        "role": role,
        "title": QA_AGENT_ROSTER.get(role, {}).get("title", ""),
        "execution_mode": execution_mode,
        "started_at": started_at,
        "ended_at": ended_at,
        "started_monotonic_ns": started_monotonic_ns,
        "ended_monotonic_ns": ended_monotonic_ns,
        "elapsed_ns": elapsed_ns,
        "elapsed_ms": round(elapsed_ns / 1_000_000, 6),
    }
    for key, optional in (
        ("parent_span_id", parent_span_id),
        ("reason", reason),
        ("assignment_id", assignment_id),
        ("action_id", action_id),
        ("attachment_kind", attachment_kind),
        ("parallel_group_id", parallel_group_id),
    ):
        if optional is not None:
            span[key] = optional
    if predecessor_span_ids is not None:
        span["predecessor_span_ids"] = list(predecessor_span_ids)
    return validate_performance_span(span)


def _validated_run_dir(run_dir: Path | str) -> Path:
    supplied = Path(run_dir)
    if supplied.is_symlink():
        fail("performance telemetry run directory must not be a symlink", str(supplied))
    resolved = supplied.resolve()
    if resolved.parent.name != "runs" or resolved.parent.parent.name != ".qa":
        fail("performance telemetry requires the .qa/runs/<run-id> layout", str(resolved))
    validate_run_layout(resolved.parents[2], resolved.name)
    return resolved


def performance_span_path(run_dir: Path | str, span_id: str) -> Path:
    """Return the fixed non-authoritative path for one immutable span."""

    return Path(run_dir).resolve() / "telemetry" / "spans" / f"{expect_stable_id(span_id, 'span_id')}.json"


def _prepare_spans_dir(run_dir: Path) -> Path:
    telemetry_dir = run_dir / "telemetry"
    spans_dir = telemetry_dir / "spans"
    for directory in (telemetry_dir, spans_dir):
        if directory.is_symlink():
            fail("performance telemetry directories must not be symlinks", str(directory))
        directory.mkdir(exist_ok=True)
    return spans_dir


def _write_immutable_json(path: Path, value: Mapping[str, Any]) -> None:
    if path.is_symlink():
        fail("performance span path must not be a symlink", str(path))
    if path.exists():
        if canonical_json(read_json(path)) != canonical_json(value):
            fail("performance span is immutable", str(path))
        return
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(value, handle, ensure_ascii=False, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        try:
            os.link(temporary, path)
        except FileExistsError:
            if path.is_symlink() or canonical_json(read_json(path)) != canonical_json(value):
                fail("performance span is immutable", str(path))
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def record_performance_span(run_dir: Path | str, value: Any) -> Path:
    """Create one span exactly once without changing canonical run artifacts."""

    resolved = _validated_run_dir(run_dir)
    span = validate_performance_span(value)
    if span["run_id"] != resolved.name:
        fail("performance span run_id does not match the run directory", "performance-span:$.run_id")
    spans_dir = _prepare_spans_dir(resolved)
    path = spans_dir / f"{span['span_id']}.json"
    _write_immutable_json(path, span)
    return path


@contextmanager
def measure_performance_span(
    run_dir: Path | str,
    *,
    run_id: str,
    runtime_instance_id: str,
    span_id: str,
    phase: str,
    role: str,
    execution_mode: str,
    outcome: str = "succeeded",
    reason: str | None = None,
    parent_span_id: str | None = None,
    predecessor_span_ids: Sequence[str] | None = None,
    assignment_id: str | None = None,
    action_id: str | None = None,
    attachment_kind: str | None = None,
    parallel_group_id: str | None = None,
    clock_ns: Callable[[], int] | None = None,
    wall_clock: Callable[[], str] | None = None,
) -> Iterator[None]:
    """Measure and persist a complete span while preserving caller exceptions."""

    monotonic_clock = clock_ns or time.monotonic_ns
    utc_clock = wall_clock or _utc_now
    started_ns = monotonic_clock()
    started_at = utc_clock()
    try:
        yield
    except BaseException as exc:
        ended_ns = monotonic_clock()
        ended_at = utc_clock()
        exception_name = re.sub(r"[^a-z0-9]+", "-", type(exc).__name__.lower()).strip("-")
        failed = build_performance_span(
            run_id=run_id,
            runtime_instance_id=runtime_instance_id,
            span_id=span_id,
            phase=phase,
            outcome="failed",
            reason=reason or f"exception-{exception_name}",
            role=role,
            execution_mode=execution_mode,
            started_at=started_at,
            ended_at=ended_at,
            started_monotonic_ns=started_ns,
            ended_monotonic_ns=ended_ns,
            parent_span_id=parent_span_id,
            predecessor_span_ids=predecessor_span_ids,
            assignment_id=assignment_id,
            action_id=action_id,
            attachment_kind=attachment_kind,
            parallel_group_id=parallel_group_id,
        )
        record_performance_span(run_dir, failed)
        raise
    ended_ns = monotonic_clock()
    ended_at = utc_clock()
    completed = build_performance_span(
        run_id=run_id,
        runtime_instance_id=runtime_instance_id,
        span_id=span_id,
        phase=phase,
        outcome=outcome,
        reason=reason,
        role=role,
        execution_mode=execution_mode,
        started_at=started_at,
        ended_at=ended_at,
        started_monotonic_ns=started_ns,
        ended_monotonic_ns=ended_ns,
        parent_span_id=parent_span_id,
        predecessor_span_ids=predecessor_span_ids,
        assignment_id=assignment_id,
        action_id=action_id,
        attachment_kind=attachment_kind,
        parallel_group_id=parallel_group_id,
    )
    record_performance_span(run_dir, completed)


def load_performance_spans(run_dir: Path | str) -> list[dict[str, Any]]:
    """Load telemetry only when explicitly requested by a performance consumer."""

    resolved = _validated_run_dir(run_dir)
    spans_dir = resolved / "telemetry" / "spans"
    if not spans_dir.exists():
        return []
    if spans_dir.is_symlink() or not spans_dir.is_dir():
        fail("performance spans path must be a physical directory", str(spans_dir))
    spans: list[dict[str, Any]] = []
    seen: set[str] = set()
    for source in sorted(spans_dir.iterdir()):
        if source.suffix != ".json":
            continue
        if source.is_symlink() or not source.is_file():
            fail("performance span source must be a physical JSON file", str(source))
        span = validate_performance_span(read_json(source), f"{source}:$")
        if span["run_id"] != resolved.name:
            fail("performance span run_id does not match its run directory", f"{source}:$.run_id")
        if source.name != f"{span['span_id']}.json":
            fail("performance span filename must match span_id", str(source))
        if span["span_id"] in seen:
            fail("duplicate performance span_id", f"{source}:$.span_id")
        seen.add(span["span_id"])
        spans.append(span)
    return sorted(
        spans,
        key=lambda item: (
            item["run_id"],
            item["runtime_instance_id"],
            item["started_monotonic_ns"],
            item["span_id"],
        ),
    )


def _round(value: float | int) -> float:
    return round(float(value), 6)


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
    p90_index = max(0, math.ceil(0.9 * len(ordered)) - 1)
    return {
        "count": len(ordered),
        "median": _round(median(ordered)),
        "p90": _round(ordered[p90_index]),
        "deterministic_interval": {
            "method": "observed-range",
            "low": _round(ordered[0]),
            "high": _round(ordered[-1]),
        },
    }


def _rate(numerator: int, denominator: int) -> float | None:
    return None if denominator == 0 else _round(numerator / denominator)


def _coordination_rates(spans: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    attachments = [span for span in spans if span["phase"] == "browser-attachment"]
    attachment_successes = sum(span["outcome"] == "succeeded" for span in attachments)
    binding_attempts = [
        span for span in attachments if span["execution_mode"] == "specialist-owned"
    ]
    attempt_by_id = {
        (span["run_id"], span["span_id"]): span for span in binding_attempts
    }
    confirmed_takeovers = [
        span
        for span in spans
        if span["phase"] == "lead-fallback"
        and span["outcome"] == "succeeded"
        and span["role"] == "lead"
        and span["execution_mode"] == "lead-owned-degraded"
        and (span["run_id"], span.get("parent_span_id")) in attempt_by_id
        and span.get("assignment_id")
        == attempt_by_id[(span["run_id"], span["parent_span_id"])].get(
            "assignment_id"
        )
        and span.get("attachment_kind")
        == attempt_by_id[(span["run_id"], span["parent_span_id"])].get(
            "attachment_kind"
        )
        and attempt_by_id[(span["run_id"], span["parent_span_id"])]["outcome"]
        != "succeeded"
    ]
    fallback_events = [span for span in spans if span["phase"] == "lead-fallback"]
    by_kind: dict[str, dict[str, Any]] = {}
    for kind in ("initial-open", "resume-recovery"):
        kind_attempts = [
            span for span in binding_attempts if span.get("attachment_kind") == kind
        ]
        attempt_ids = {
            (span["run_id"], span["span_id"]) for span in kind_attempts
        }
        kind_takeovers = [
            span
            for span in confirmed_takeovers
            if (span["run_id"], span.get("parent_span_id")) in attempt_ids
            and span.get("attachment_kind") == kind
        ]
        by_kind[kind] = {
            "specialist_binding_attempts": len(kind_attempts),
            "confirmed_assignment_local_lead_takeovers": len(kind_takeovers),
            "fallback_rate": _rate(len(kind_takeovers), len(kind_attempts)),
        }
    capability_negative = [
        span for span in spans if span["phase"] == "capability-negative-routing"
    ]
    return {
        "attachment": {
            "attempts": len(attachments),
            "successes": attachment_successes,
            "failures": len(attachments) - attachment_successes,
            "success_rate": _rate(attachment_successes, len(attachments)),
        },
        "fallback": {
            "specialist_binding_attempts": len(binding_attempts),
            "confirmed_assignment_local_lead_takeovers": len(confirmed_takeovers),
            "unconfirmed_takeover_events": len(fallback_events) - len(confirmed_takeovers),
            "fallback_rate": _rate(len(confirmed_takeovers), len(binding_attempts)),
            "by_attachment_kind": by_kind,
            "unclassified_binding_attempts": sum(
                span.get("attachment_kind") is None for span in binding_attempts
            ),
        },
        "capability_negative_lead_only_routing": {
            "events": len(capability_negative),
            "assignments": len(
                {
                    span["assignment_id"]
                    for span in capability_negative
                    if span.get("assignment_id") is not None
                }
            ),
        },
    }


def _union_and_concurrency(intervals: Sequence[tuple[int, int]]) -> tuple[int, int]:
    if not intervals:
        return 0, 0
    ordered = sorted(intervals)
    union_ns = 0
    start, end = ordered[0]
    for next_start, next_end in ordered[1:]:
        if next_start > end:
            union_ns += end - start
            start, end = next_start, next_end
        else:
            end = max(end, next_end)
    union_ns += end - start
    events = [
        event
        for interval in intervals
        for event in ((interval[0], 1), (interval[1], -1))
    ]
    current = 0
    maximum = 0
    for _, delta in sorted(events, key=lambda event: (event[0], event[1])):
        current += delta
        maximum = max(maximum, current)
    return union_ns, maximum


def _assignment_concurrency(
    spans: Sequence[Mapping[str, Any]],
) -> tuple[int, int, int]:
    events: list[tuple[int, int, str]] = []
    for span in spans:
        if span["elapsed_ns"] == 0:
            continue
        assignment_id = span["assignment_id"]
        events.append((span["started_monotonic_ns"], 1, assignment_id))
        events.append((span["ended_monotonic_ns"], -1, assignment_id))
    active: Counter[str] = Counter()
    union_ns = 0
    overlap_ns = 0
    maximum = 0
    previous: int | None = None
    by_time: dict[int, list[tuple[int, str]]] = defaultdict(list)
    for timestamp, delta, assignment_id in events:
        by_time[timestamp].append((delta, assignment_id))
    for timestamp in sorted(by_time):
        if previous is not None and active:
            union_ns += timestamp - previous
            if len(active) >= 2:
                overlap_ns += timestamp - previous
        for delta, assignment_id in sorted(by_time[timestamp]):
            active[assignment_id] += delta
            if active[assignment_id] <= 0:
                active.pop(assignment_id, None)
        maximum = max(maximum, len(active))
        previous = timestamp
    return union_ns, overlap_ns, maximum


def _overlap_metrics(spans: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    active_spans = [
        span
        for span in spans
        if span["phase"] == "assignment-active"
        and span["outcome"] == "succeeded"
        and span.get("assignment_id") is not None
        and span.get("parallel_group_id") is not None
    ]
    candidates = [span for span in spans if span["phase"] == "assignment-active"]
    by_clock_group: dict[tuple[str, str, str], list[Mapping[str, Any]]] = defaultdict(list)
    for span in active_spans:
        by_clock_group[
            (
                span["run_id"],
                span["runtime_instance_id"],
                span["parallel_group_id"],
            )
        ].append(span)
    serial_ns = sum(span["elapsed_ns"] for span in active_spans)
    union_ns = 0
    cross_assignment_ns = 0
    max_concurrency = 0
    for group_spans in by_clock_group.values():
        group_union, group_overlap, group_concurrency = _assignment_concurrency(
            group_spans
        )
        union_ns += group_union
        cross_assignment_ns += group_overlap
        max_concurrency = max(max_concurrency, group_concurrency)
    savings_ns = max(0, serial_ns - union_ns)
    return {
        "basis": (
            "conflict-free-assignment-active-spans"
            if active_spans
            else "unavailable"
        ),
        "eligible_assignment_active_spans": len(active_spans),
        "excluded_unlinked_assignment_active_spans": len(candidates) - len(active_spans),
        "clock_groups": len(by_clock_group),
        "clock_scope": "within-runtime-and-parallel-group-only",
        "serial_assignment_active_ms": _round(serial_ns / 1_000_000),
        "active_union_ms": _round(union_ns / 1_000_000),
        "parallel_savings_ms": _round(savings_ns / 1_000_000),
        "parallel_savings_ratio": _rate(savings_ns, serial_ns),
        "cross_assignment_overlap_ms": _round(cross_assignment_ns / 1_000_000),
        "max_concurrency": max_concurrency,
    }


def _observed_envelope(spans: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    run_spans = [span for span in spans if span["phase"] == "run"]
    if run_spans:
        elapsed_ns = max(span["elapsed_ns"] for span in run_spans)
        return {
            "elapsed_ms": _round(elapsed_ns / 1_000_000),
            "basis": "longest-run-span",
        }
    by_runtime: dict[str, list[Mapping[str, Any]]] = defaultdict(list)
    for span in spans:
        by_runtime[span["runtime_instance_id"]].append(span)
    envelopes = [
        max(span["ended_monotonic_ns"] for span in group)
        - min(span["started_monotonic_ns"] for span in group)
        for group in by_runtime.values()
        if group
    ]
    if not envelopes:
        return {"elapsed_ms": None, "basis": "unavailable"}
    return {
        "elapsed_ms": _round(max(envelopes) / 1_000_000),
        "basis": "longest-runtime-envelope",
    }


def _critical_path(spans: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    observed = _observed_envelope(spans)
    nodes = [
        span
        for span in spans
        if span["phase"] in {"assignment-active", "delegation-wait"}
    ]
    if not nodes or any("predecessor_span_ids" not in span for span in nodes):
        return {
            "elapsed_ms": None,
            "basis": "insufficient-dependency-linkage",
            "observed_run_envelope_ms": observed["elapsed_ms"],
            "observed_run_envelope_basis": observed["basis"],
        }
    by_id = {span["span_id"]: span for span in nodes}
    if len(by_id) != len(nodes):
        fail("critical-path spans require unique span IDs", "performance-spans:$")
    if any(
        predecessor not in by_id
        for span in nodes
        for predecessor in span["predecessor_span_ids"]
    ):
        return {
            "elapsed_ms": None,
            "basis": "insufficient-dependency-linkage",
            "observed_run_envelope_ms": observed["elapsed_ms"],
            "observed_run_envelope_basis": observed["basis"],
        }
    visiting: set[str] = set()
    memo: dict[str, int] = {}

    def longest_to(span_id: str) -> int:
        if span_id in memo:
            return memo[span_id]
        if span_id in visiting:
            fail("critical-path predecessor graph contains a cycle", "performance-spans:$")
        visiting.add(span_id)
        span = by_id[span_id]
        predecessors = span["predecessor_span_ids"]
        preceding_ns = max((longest_to(item) for item in predecessors), default=0)
        visiting.remove(span_id)
        memo[span_id] = preceding_ns + span["elapsed_ns"]
        return memo[span_id]

    elapsed_ns = max(longest_to(span_id) for span_id in by_id)
    return {
        "elapsed_ms": _round(elapsed_ns / 1_000_000),
        "basis": "longest-explicit-dependency-dag-chain",
        "observed_run_envelope_ms": observed["elapsed_ms"],
        "observed_run_envelope_basis": observed["basis"],
    }


def _delegation_wait(spans: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    waits = [span for span in spans if span["phase"] == "delegation-wait"]
    if not waits:
        return {"elapsed_ms": None, "basis": "unavailable"}
    by_runtime: dict[str, list[Mapping[str, Any]]] = defaultdict(list)
    for span in waits:
        by_runtime[span["runtime_instance_id"]].append(span)
    union_ns = sum(
        _union_and_concurrency(
            [
                (span["started_monotonic_ns"], span["ended_monotonic_ns"])
                for span in runtime_spans
            ]
        )[0]
        for runtime_spans in by_runtime.values()
    )
    return {
        "elapsed_ms": _round(union_ns / 1_000_000),
        "basis": "union-within-runtime-instance",
    }


def _role_shape(spans: Sequence[Mapping[str, Any]]) -> str:
    active = [span for span in spans if span["phase"] == "assignment-active"]
    actions = [span for span in spans if span["phase"] == "browser-action"]
    measured = active or actions
    assignments = {span["assignment_id"] for span in measured if span.get("assignment_id")}
    role_units = assignments or {span["role"] for span in measured}
    return "multi-role" if len(role_units) > 1 else "single-role"


def _execution_mode(spans: Sequence[Mapping[str, Any]]) -> str:
    active = [span for span in spans if span["phase"] == "assignment-active"]
    actions = [span for span in spans if span["phase"] == "browser-action"]
    modes = {span["execution_mode"] for span in (active or actions or list(spans))}
    if len(modes) == 1:
        return next(iter(modes))
    return "mixed"
