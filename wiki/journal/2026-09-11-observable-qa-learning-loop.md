---
date: "2026-09-11"
topics:
  - qa-team-architecture
plans:
  - 2026-09-10-build-an-observable-qa-learning-loop-bfda0215e7.md
issue: "https://github.com/JFusco/qa-team/issues/37"
issues: ["https://github.com/JFusco/qa-team/issues/37"]
---
# Observable QA learning loop

## What changed

The QA Team now uses only `browser-qa/v10` and `browser-qa-memory/v2` for new learning-enabled runs. Project-local configuration seals the namespace and effective `off`, `read-only`, or `read-write` authority. `run-next` drives Mapper recall, specialist packet delivery, browser calls, feedback, peer-wave supplements, final retention, review, and diagnosis from persisted artifacts instead of prose claims.

The harness records exact agent names and titles, typed execution actions and observations, immutable delivery receipts, evidence-derived memory use, bounded packet omissions, guarded promotion outcomes, contradictions, and catalog health. Legacy runs and catalogs are never read, migrated, or backfilled.

## Live verification

Fresh COS v10 runs created source-backed device-target knowledge, promoted it through guarded review, recalled the exact record in a later run, delivered it to Lena — Regression QA Specialist, and derived `applied`, `focused-retest`, and `confirmed` feedback from fresh evidence. The source and reuse runs both pass `memory-doctor` with no next action.

A separate Iris — UX & Accessibility Specialist run exercised breakpoint normalization and cancellation. It proved `9a2-7px` becomes `927`, proved Create is enabled through a typed `assert-enabled` action, canceled, reloaded, and proved the scoped target absent. The same run exposed a Name-field reset and several harness edge cases; the harness now records empty observed values, rejects contradictory product verdicts, validates in-progress orchestration state through the public CLI, and accepts clean retention runs without a `triage.json` file while still rejecting malformed supplied triage.

## Evidence

- [Executed learning-loop plan](../plans/2026-09-10-build-an-observable-qa-learning-loop-bfda0215e7.md)
- [QA Team architecture](../topics/qa-team-architecture.md)
- [JFusco/qa-team#37](https://github.com/JFusco/qa-team/issues/37)
- Unit suite: 563 tests passed
- Skill validation: no errors or warnings
- Live catalog source run: `cos-device-target-source-baseline-v10-20260911`
- Live reuse run: `cos-device-target-memory-v10-20260911-r2`

## Outcome

Learning state is now observable only when the deterministic harness can trace source run to record, packet binding, named agent and case, derived use, and fresh evidence. Learning failures remain separate from product and QA-orchestration verdicts and fail closed before unsafe catalog writes.
