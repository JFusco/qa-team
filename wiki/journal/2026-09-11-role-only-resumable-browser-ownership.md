---
date: "2026-09-11"
topics:
  - qa-team-architecture
plans:
  - 2026-09-11-role-only-identities-and-resumable-parallel-browser-ownership-db8c1dcae9.md
issue: "https://github.com/JFusco/qa-team/issues/39"
issues: ["https://github.com/JFusco/qa-team/issues/39"]
---
# Role-only identities and resumable parallel browser ownership

## What changed

The QA Team contract now uses `browser-qa/v11` and `browser-qa-memory/v3` without legacy readers or migrations. QA actors carry stable `agent_id`, `title`, and `role` fields; assignments add `roster_slot` and deterministic role-only `task_label` values. Human persona names and `target_agent_name` are rejected rather than normalized. Assignment IDs—not titles or task labels—remain the ownership, scheduling, lineage, and join keys.

The orchestration model now has assignment-local lanes, deterministic conflict-aware batch scheduling, assignment-scoped worker loops, durable browser-binding records, and global plus per-lane compare-and-swap guards under an interprocess file lock. Calls are lane-local and complete by explicit call ID, so independent workers can finish out of order. Sidecar-first state mutation supports exact crash reconciliation, and one failed specialist lane can fall back or block without degrading unrelated lanes.

Non-authoritative monotonic spans and matched benchmark summaries now measure scheduling, binding, action, wait, fallback, and finalization costs without influencing execution authority. Historical COS modification-time envelopes are retained only as artifact-write envelopes, not SLAs or runtime telemetry.

## Verification evidence

- [Issue 39](https://github.com/JFusco/qa-team/issues/39) defines the role-only and durable-resume acceptance boundary.
- [Executed plan](../plans/2026-09-11-role-only-identities-and-resumable-parallel-browser-ownership-db8c1dcae9.md) is archived as `partial`.
- Role-only identity, v11/v3, legacy rejection, and batch contracts are covered by [harness contract tests](../../scripts/tests/unit/test_harness_contract.py), [memory contract tests](../../scripts/tests/unit/test_memory_contract.py), [run-next batch tests](../../scripts/tests/unit/test_run_next_batch.py), and [run-next coordination tests](../../scripts/tests/unit/test_run_next_coordination.py).
- Locking, compare-and-swap, deterministic scheduling, binding fencing, worker turns, fake-adapter overlap, performance gates, and architecture bounds are covered by [state-store tests](../../scripts/tests/unit/test_orchestration_state_store.py), [scheduler tests](../../scripts/tests/unit/test_orchestration_scheduler.py), [browser-binding tests](../../scripts/tests/unit/test_browser_bindings.py), [worker-turn tests](../../scripts/tests/unit/test_worker_turn.py), [benchmark tests](../../scripts/tests/unit/test_performance_benchmark.py), and [architecture tests](../../scripts/tests/unit/test_harness_architecture.py).
- The two focused verification commands run for this record passed 80 tests: 35 orchestration/binding/worker/benchmark/architecture tests and 45 identity/memory/run-next tests.
- [Performance evidence](../../references/performance-telemetry.md) records the COS envelopes as 1,121, 1,013, 1,121, 2,399, and 346 seconds. It also records the 853-second memory wait and 528 seconds spent in the two slow normalization actions. These measurements support the diagnosis that delegation and serial interaction mattered, but locked-machine time, harness development, debugging, and an incomplete CRUD retry prevent treating the historical duration bands as service levels.

## Post-implementation COS canary

The first live v11 canary on `http://localhost:3109/settings/device-targets` caught a setup-reader mismatch before product mutation: `build_initial_orchestration_state` accepted the sealed `parallel_browser_execution` field, while both the preflight CLI and `run-next` bootstrap reader rejected it as unknown. The readers now accept the same optional field, and focused bootstrap/run-next coverage persists and verifies the `auto` value.

The real CUA capability probe remained negative for durable resume/revoke, so the device-target lane correctly ran as `lead-owned-degraded`. The initial sealed product queue also assumed a hyphenated slug/detail redirect; live behavior uses an underscore slug and returns to the catalog. That attempt was stopped as a plan-oracle miss and its temporary target was removed before a corrected Lead-owned CRUD check continued.

The corrected product check created a uniquely named zero-variant target, edited its name and breakpoint, reopened the immutable underscore-slug route to verify persistence, and deleted the target with Tablet selected as the no-op replacement. Both current-run records were removed and the catalog returned to the original Mobile, Tablet, and Desktop rows. No application-origin console errors were observed; repeated listener errors were attributable to the browser-extension baseline.

The product check also confirmed an accessibility finding: the delete dialog leaves initial focus on the background trigger and allows Tab focus to escape to background controls while the modal remains open. The finding remains a provider-neutral draft under the ignored run artifacts; no external ticket was filed.

## Why delivery remains partial

A real CUA canary re-listed and reclaimed the exact same Chrome tab by browser, profile, provider-tab identity, title, and URL in a second worker turn, then repeated a fresh read-only accessibility liveness check. That demonstrates turn-to-turn discovery and reattachment, not durable runtime ownership.

The public CUA surface exposed `markHandoff` but no opaque resume credential or handle and no confirmed revoke or transfer primitive. Closing a tab is not equivalent to revoking a binding. Therefore no concrete runtime adapter can yet satisfy the repository's `probe`, `open`, `resume`, and `revoke` contract without fabricating evidence. Capability-negative runs must continue to degrade or block the affected lane safely, and issue 39 remains open until a capability-positive CUA canary proves durable resume and confirmed revocation.

## Outcome

The repository portion is implemented and covered by focused tests, including overlapping fake-adapter workers and assignment-local failure isolation. The end-to-end runtime acceptance gate is deliberately unresolved. This boundary keeps the optimization in the architecture while preventing re-list/reclaim behavior from being misreported as resumable specialist ownership.
