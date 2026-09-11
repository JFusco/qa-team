# Performance telemetry and matched benchmarks

Performance telemetry is diagnostic only. It never participates in run-state,
action, evidence, report, verdict, lease, ordering, safety, or correctness
authority. A telemetry failure must not change a QA result.

## Contents

- [Span storage and clocks](#span-storage-and-clocks)
- [Historical COS artifact assessment](#historical-cos-artifact-assessment)
- [Summaries](#summaries)
- [Matched acceptance benchmark](#matched-acceptance-benchmark)

## Span storage and clocks

Completed spans are stored once at:

```text
.qa/runs/{run-id}/telemetry/spans/{span-id}.json
```

Use `measure_performance_span` in Python, or submit a completed validated span
with:

```text
python3 scripts/qa_harness.py telemetry-span-record \
  --run-dir RUN_DIR --input SPAN_JSON
```

Durations come only from `time.monotonic_ns()`. UTC timestamps aid correlation,
but neither UTC timestamps nor filesystem mtimes determine elapsed time. A
`runtime_instance_id` identifies one comparable monotonic clock domain.

Span payloads are strictly bounded and reject secret-like values. They contain
role titles, not team-member names. `content_digest` is intentionally absent;
every payload carries `non_authoritative: true`.

Useful phase conventions are:

- `run`: observed run envelope only.
- `delegation-wait`: supervisor-observed delegation waiting.
- `browser-attachment`: a specialist binding attempt; set `attachment_kind` to
  `initial-open` or `resume-recovery`.
- `lead-fallback`: a confirmed assignment-local Lead takeover. Link it to the
  failed binding attempt with `parent_span_id` and the same assignment and
  attachment kind.
- `capability-negative-routing`: direct Lead-only routing caused by a negative
  capability result. This is reported separately from fallback.
- `assignment-active`: assignment work used for overlap and critical-path
  analysis.
- `browser-action`: one completed browser action used for latency and
  throughput summaries.

For parallel analysis, an `assignment-active` span needs an `assignment_id` and
`parallel_group_id`. Overlap is calculated only between distinct assignments in
the same runtime and parallel group. Parallel savings are the sum of assignment
active durations minus their interval union. No overlap is inferred across
clock domains.

For critical-path analysis, every `assignment-active` and `delegation-wait`
span must carry `predecessor_span_ids`, including an empty array for DAG roots.
The critical path is the longest weighted dependency chain. When linkage is
missing, summaries expose only the observed run envelope and label the critical
path unavailable.

## Historical COS artifact assessment

The September 11 COS device-target artifacts support the following
first-to-last filesystem-mtime envelopes. Paths below are relative to the
`COS-monorepo` root; after a row names its `.qa/runs/{run-id}` directory,
shorter paths in that row are relative to that run directory.

| Run | Artifact-write envelope | Supporting sequence |
| --- | ---: | --- |
| Source-memory baseline | 1,121 s (18:41) | `.qa/runs/cos-device-target-source-baseline-v10-20260911/run.json` to `learning/reviewed-report.json`. The two largest coordination/finalization write gaps are 426 s (`orchestration/state.json` to `handoffs/functional-device-target-source-baseline.json`) and 441 s (`tickets/manifest.json` to `learning/finalization-transaction.json`); the three browser calls span 61 s from the first before-record to the last after-record. |
| Memory-reuse confirmation | 1,013 s (16:53) | `.qa/runs/cos-device-target-memory-v10-20260911-r2/run.json` to `report.json`. `packets/regression-device-target-memory/packet.json` to `orchestration/setup.json` is 853 s (14:13, 84.2% of the envelope), while its three browser calls span 77 s. This gap also included a locked machine and concurrent test execution, so it cannot be assigned entirely to specialist-resume waiting. |
| UX/normalization check | 1,121 s (18:41) | `.qa/runs/cos-device-target-normalization-v10-20260911-r2/run.json` to `report.json`. Eighteen persisted browser-call pairs include a 181 s navigation pair (`orchestration/browser-calls/qal-v1-e3b4ef9063c3cd4c2229afea/000002-call-2-qaxa-v1-9fcd4b17617198d0f80fc7e7.before.json` to its after-record) and a 347 s Name-field fill/investigation pair (`000009-call-9-qaxa-v1-15ee70596abceebb5a4c248a.before.json` to its after-record in the same directory), totaling 528 s (8:48). |
| Original CRUD run | 2,399 s (39:59) | `.qa/runs/cos-device-target-crud-v10-20260911/run.json` to `orchestration/state.json`. `packets/index.json` to `orchestration/setup.json` alone is 1,575 s (26:15). The final delete attempt has `orchestration/browser-calls/qal-v1-3471aadbfa1c6e44731ddf09/000018-call-18-qaxa-v1-902436af288b579d93fb020f.before.json` but no matching after-record. The persisted artifacts therefore do not show browser Back as the cause of the long envelope; the later Back observation exposed that deletion had not committed. |
| CRUD retry | 346 s (5:46) | `.qa/runs/cos-device-target-crud-v10-20260911-r2/run.json` to `orchestration/state.json`. Eight browser calls were persisted, but call 7's after-record (`orchestration/browser-calls/qal-v1-df08fd5580a6fae952e73cfd/000007-call-7-qaxa-v1-2bdb05dae90adb2aaaaedd18.after.json`) records `mutation_outcome: not-applied`, and call 8 confirms the created name is absent. This was a no-persistent-mutation, incomplete retry, not a successful clean CRUD run. |

These are artifact-write envelopes, not runtime telemetry. Filesystem mtimes can
mix coordination, browser work, test execution, locked-machine time,
finalization, and other pauses; before/after record mtimes likewise bound an
action but do not isolate browser execution time. The completed baseline,
memory-confirmation, and normalization proof runs also record
`browser_execution_mode: lead-owned-degraded`, empty allocations, and
`same_turn_resume: false` in their respective `orchestration/browser-bootstrap.json`
artifacts. That evidence supports resumable specialist ownership as an
optimization target, but it does not yet demonstrate parallel speedup. Any
historical duration bands derived from these runs are planning hypotheses, not
SLAs; use monotonic spans and matched benchmarks for performance claims.

## Summaries

Summarize one or more runs with repeatable arguments:

```text
python3 scripts/qa_harness.py telemetry-summary \
  --run-dir RUN_A --run-dir RUN_B
```

Latency distributions are separated by execution mode and by single-role or
multi-role shape. Reports include median, nearest-rank p90, a deterministic
seeded 95% percentile-bootstrap confidence interval for the median, an
observed-range deterministic interval, attachment and fallback rates,
browser-action throughput, conflict-free overlap, maximum concurrency, and
critical path when the dependency DAG is complete. Summary confidence
intervals estimate each cohort's absolute median; the matched benchmark's
separate interval estimates the paired after-minus-before median delta.

## Matched acceptance benchmark

Run the acceptance calculation with an explicit benchmark plan:

```text
python3 scripts/qa_harness.py telemetry-benchmark \
  --input BENCHMARK_PLAN_JSON \
  --before-run-dir BEFORE_RUN \
  --after-run-dir AFTER_RUN
```

Repeat both run-directory flags for every planned run. The plan must contain
both single-role and multi-role cohorts. Each cohort requires exactly one
matched warm-up pair, which is excluded, and at least ten additional matched
repetitions. Run IDs may appear in only one pair, and observed role shape and
execution mode must match the declared cohort.

The report uses a required root seed and a deterministic 95% percentile
bootstrap confidence interval for the median paired after-minus-before delta.
Negative latency deltas are improvements. Multi-role acceptance requires the
upper confidence bound for delegation wait and critical path to be below zero,
plus measurable conflict-free overlap with concurrency of at least two in every
after run. Single-role median and p90 critical-path and browser-action latency
may regress by no more than 10%.

Each pair also carries before/after correctness assertions. These are benchmark
eligibility inputs only; they do not replace or modify authoritative QA verdict
validation. Any false assertion fails the benchmark correctness gate.
