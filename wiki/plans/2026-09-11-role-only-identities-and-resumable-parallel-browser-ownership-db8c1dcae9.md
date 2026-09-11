---
status: "partial"
executed: true
evidence: ["JFusco/qa-team#39", "Role-only v11/v3 contract and legacy-schema rejection in scripts/tests/unit/test_harness_contract.py and scripts/tests/unit/test_memory_contract.py", "Lane CAS, deterministic scheduling, crash recovery, binding fencing, worker loops, and fake-adapter overlap in scripts/tests/unit/test_orchestration_state_store.py, scripts/tests/unit/test_orchestration_scheduler.py, scripts/tests/unit/test_browser_bindings.py, and scripts/tests/unit/test_worker_turn.py", "Matched benchmark gates in scripts/tests/unit/test_performance_benchmark.py; current-task CUA canary re-listed and reclaimed one tab across worker turns but exposed no opaque resume/revoke primitive", "Post-implementation COS canary caught and fixed parallel_browser_execution rejection in preflight/run-next setup readers; focused tests passed; Lead-owned device-target CRUD persisted and cleaned up with one accessibility draft finding"]
source_tool: "repository"
source: "/private/tmp/role-only-resumable-browser-plan.md"
topics: ["qa-team-architecture"]
digest: "db8c1dcae9403fe170b0afecdd215b7c7031901e60491f839d433727248ca0d5"
---

# Role-Only Identities and Resumable Parallel Browser Ownership

## Summary

This replacement plan explicitly folds in the optimization. The same issue and branch will remove persona names and make specialist browser ownership durable across turns, while adding the scheduling and state-safety work required for genuine parallel execution.

## Issue and Branch

GitHub CLI authentication must first be repaired; the current `GH_TOKEN` and saved `JFusco` credentials are invalid. After access and labels are verified:

- **Issue:** `[Task] Use role-only QA identities and resumable parallel browser ownership`
- **Labels:** `enhancement`, `documentation`
- **Branch:** `codex/<issue-number>-role-only-resumable-browser`
- **Base:** current `main` (`929975e`), preserving existing unstaged Graphify changes

Use this fixed issue body:

```markdown
## Summary
Remove human persona names from QA Team while retaining clear role titles, and make specialist browser ownership resumable so independent roles can execute concurrently without Lead replay.

## Context
Persona names currently propagate through plans, packets, orchestration state, progress output, final reports, and learning traces. Browser execution also falls back to a run-wide Lead-owned mode when resumable specialist handoff is unavailable. The reducer selects only one active or ready assignment, browser completion assumes one globally open call, and concurrent state replacements are not protected against lost updates.

Recent COS artifacts confirm that browser delegation and serial round trips contributed to long envelopes, although those runs also included harness development, tests, locked-machine time, and debugging. The historical duration bands remain hypotheses rather than SLAs.

## Details
- Replace persona-bearing identities and task labels with role-only identities and titles.
- Introduce a clean browser-qa/v11 and memory-v3 contract with no legacy migration.
- Track durable browser bindings per assignment and resume the original worker through an opaque runtime handle.
- Replace run-wide browser mode with assignment-local specialist-owned or Lead-fallback lanes.
- Atomically reserve deterministic, conflict-free ready assignments and dispatch them together.
- Add assignment-scoped run-next loops so workers execute their own action queues without Lead coordination between every browser action.
- Protect orchestration state with interprocess locking plus global and assignment-lane compare-and-swap guards.
- Add non-authoritative monotonic performance tracing and matched benchmark reporting.

## Expected Outcome
No QA persona names appear in maintained identities or visible output. Capability-positive specialists can yield and resume their original browser contexts, independent assignments demonstrate overlapping execution, and one specialist failure does not degrade unrelated lanes. Shared browser, authentication, mutation, namespace, or knowledge dependencies remain serialized. Concurrency produces no lost claim, lease, call, lineage, handoff, or evidence updates.

## Additional Notes
Existing v10/v2 beta runs and catalogs are not migrated or resumed. External COS artifacts and Git history remain untouched. Runtime resume tokens must remain in the provider secret store and never enter run artifacts. Historical mtime measurements are artifact-write envelopes, not runtime telemetry.
```

Create and verify the issue before creating the dependent branch.

## Public Contract Changes

- Agent identity becomes `{agent_id, title, role}`; assignment identity adds `{roster_slot, task_label}`.
- Remove `name` and `target_agent_name` from all QA identity surfaces.
- Use role-only task labels: `qa_lead`, `workflow_mapper`, `functional_qa_specialist`, `regression_qa_specialist`, `ux_accessibility_specialist`, and `cms_authoring_specialist`, with deterministic `_2`, `_3`, etc. suffixes.
- Never use title or `task_label` as an ownership, scheduling, lineage, or join key; use `assignment_id`.
- Move to `browser-qa/v11` and `browser-qa-memory/v3`. Reject legacy shapes without readers, adapters, or migrations.
- Change `run-next` to emit a sealed `run-next-batch` containing a disposition, snapshot digest, and zero or more independently sealed actions.
- Add `run-next --assignment-id ID` for the worker-local loop.
- Add sealed `parallel_browser_execution: auto|off`, defaulting to `auto`; `off` is the rollback path.

## Resumable Ownership and Parallel Scheduling

- Define a runtime browser-binding interface with `probe`, `open`, `resume`, and `revoke`.
- Persist only binding ID, generation, assignment, browser/tab identity, and attestation digests. Keep opaque resume credentials in the CUA/runtime secret store.
- Cache capability probes by runtime session, adapter/version, and browser identity: positive results for 10 minutes, negative results for 5 minutes, with a 30-second probe deadline. Invalidate a positive result after bind or resume failure.
- Separate durable bindings from the existing 300-second attachment lease. Every worker turn resumes the binding, performs one read-only liveness check, and receives a fresh lease.
- End or yield the worker-local loop by 240 seconds so lease renewal happens before expiry.
- After one permitted 10-second same-binding recovery attempt, revoke and fence the specialist generation. Lead fallback may attach only after confirmed revocation or transfer; otherwise block that lane.
- Derive execution mode per assignment so unrelated specialists continue if one lane falls back.
- Add `orchestration-schedule-ready`, guarded by global state digest, to reserve a deterministic maximal conflict-free set ordered by `(knowledge_wave, execution_wave, assignment_id)`.
- Respect runtime-advertised specialist capacity and Lead capacity of one. Continue enforcing tab, authentication-state, mutable-record, namespace, execution-dependency, and knowledge-dependency locks.
- Dispatch each newly reserved worker once. The worker then drives its own scoped `run-next` loop until completion, fallback, blocking, or timed yield.

## Concurrency-Safe State

- Introduce an `OrchestrationStore` using mandatory `fcntl.flock` on `orchestration/.state.lock`.
- Retain `state.json` as the authoritative snapshot rather than introducing a second event-sourced authority.
- Add global generation/digest guards for scheduling and finalization.
- Add per-assignment lane revision and digest guards for claims, bindings, leases, calls, release, fallback, and handoff. Under the lock, reload current state, revalidate dependencies and resource fencing, merge unrelated-lane changes, and reject stale same-lane work.
- Model lanes as `pending`, `reserved`, `active`, `fallback-pending`, `blocked`, or `completed`, with assignment-local execution mode, binding generation, and open call.
- Permit at most one open browser call per lane rather than globally. Complete calls by explicit `call_id`, allowing independent lanes to finish out of order.
- Preserve immutable sidecar-first writes followed by atomic snapshot replacement. Exact retries reconcile a valid sidecar after a crash without duplicating the browser action.

## Performance Evidence

- Add immutable, non-authoritative timing spans for run phases, packet readiness, scheduling, dispatch, probe/open/resume/revoke, fallback, browser actions, waits, and finalization.
- Record UTC correlation timestamps and monotonic elapsed duration from the supervising or worker process. Never use telemetry for leases, ordering, verdicts, evidence, or memory.
- Produce a separate performance summary with median, p90, confidence interval, attachment success/fallback rates, action throughput, overlap, and critical-path attribution.
- Benchmark learning-only, short and long single-role, parallel multi-role, forced degraded, and fault/recovery cohorts separately.
- Use one warm-up and at least ten matched before/after repetitions per cohort on the same host, browser, fixture, and seeded data.
- Acceptance requires measurable multi-role overlap, a 95% bootstrap confidence interval showing reduced delegation wait and critical-path time, and no more than 10% regression in single-role median or p90 latency. Correctness, evidence, and cleanup must have zero regression.

## Verification and Delivery

- Cover role-only identity validation, stale-name rejection, and deterministic same-role labels.
- Test probe caching, token non-persistence, resume/revoke fencing, assignment-local fallback, unknown mutation outcomes, and expired bindings.
- Test deterministic ready-set selection, conflicting locks, runtime capacity, two-process independent updates, same-lane races, crash recovery, and out-of-order call completion.
- Demonstrate two fake-adapter workers overlapping, then run a capability-positive CUA canary. The issue is not complete until the real runtime supports and passes durable resume.
- Keep one branch but use ordered commits: identity/schema, state lanes/CAS, browser bindings/worker loop, telemetry/benchmarks, then documentation and regression coverage.
- Run targeted tests, complete `pnpm verify:ci`, Graphify regeneration, and wiki checks.
