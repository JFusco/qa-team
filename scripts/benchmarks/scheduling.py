#!/usr/bin/env python3
"""Measure a synthetic two-worker scheduling batch using existing telemetry.

Run against a source tree containing the run-next fixtures. One warm-up and ten
measured invocations include profiling equally for each revision. It dispatches
no browser work and supplies no evidence of product QA throughput.
"""

import sys
import json
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from collections import Counter

root = Path(sys.argv[1])
sys.path[:0] = [str(root), str(root / "scripts")]
from scripts.tests.unit.test_run_next import materialize_unstarted_run  # noqa: E402
from scripts.tests.unit.test_memory_cli import run_cli  # noqa: E402
from qa_harness_lib.performance import build_performance_span  # noqa: E402

with tempfile.TemporaryDirectory() as tmp:
    run_dir, plan = materialize_unstarted_run(Path(tmp))
    argv = ["run-next", "--run-dir", str(run_dir), "--evaluated-at", "2026-09-10T14:10:00Z"]
    code, out, err = run_cli(*argv)
    assert code == 0, err
    action = out[-1]["actions"][0]
    code, out, err = run_cli(*action["argv"][1:])
    assert code == 0, err
    samples = []
    for iteration in range(11):
        counts = Counter()

        def profile(frame, event, arg):
            if event == "call" and "/qa_harness_lib/" in frame.f_code.co_filename:
                name = frame.f_code.co_name
                if name in {
                    "reduce_run_next",
                    "build_agent_packets",
                    "build_assignment_execution_queue",
                    "validate_plan",
                    "load_run_next_snapshot",
                }:
                    counts[name] += 1

        sys.setprofile(profile)
        started_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
        start = time.monotonic_ns()
        code, out, err = run_cli(*argv)
        end = time.monotonic_ns()
        ended_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
        sys.setprofile(None)
        assert code == 0, err
        span = build_performance_span(
            run_id="scheduling-batch",
            runtime_instance_id="local-python",
            span_id=f"batch-{iteration}",
            phase="run",
            outcome="succeeded",
            role="lead",
            execution_mode="not-applicable",
            started_at=started_at,
            ended_at=ended_at,
            started_monotonic_ns=start,
            ended_monotonic_ns=end,
        )
        samples.append(
            {
                "warm_up": iteration == 0,
                "counts": dict(counts),
                "actions": [a["reason_code"] for a in out[-1]["actions"]],
                "elapsed_ms": span["elapsed_ms"],
                "span": span,
            }
        )
    print(
        json.dumps(
            {
                "kind": "synthetic-scheduling-microbenchmark",
                "root": str(root),
                "samples": samples,
                "limitations": [
                    "Synthetic accepted coverage and browser authority; no browser work or finding verification measured.",
                    "Profiler enabled identically on both revisions; durations are diagnostic, not end-to-end speedup.",
                ],
                "completed_coverage": 0,
                "unnecessary_launches": 0,
                "time_to_first_verified_finding": None,
                "recovery_correctness": None,
            },
            indent=2,
        )
    )
