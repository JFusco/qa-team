---
status: "implemented"
executed: true
evidence: ["JFusco/qa-team#37; 563 unit tests passed; live COS v10 source and reuse runs"]
source_tool: "repository"
source: "/private/tmp/observable-qa-learning-loop-plan.md"
topics: ["qa-team-architecture"]
digest: "bfda0215e7aa429600b5e463fcd4b2d67b557d0d9a72004ebef9c6be88f5e3d8"
---

# Build an Observable QA Learning Loop

## Summary

- Current verdict: COS never activated the existing memory feature. Its 11 runs and 374 artifacts contain no memory queries, selections, promotions, or packet projections.
- The retention primitives pass 44 memory tests and 7 console-memory tests, but the workflow is too manual and does not prove that agents received or used recalled knowledge.
- Replace the current contracts with a clean learning-loop design:
  - Automatic cross-run recall and retention.
  - Lead-mediated knowledge sharing between risk-dependent execution waves.
- Use ignored project-local `.qa/memory`, guarded hybrid promotion, and start fresh. Do not migrate, backfill, read, or otherwise support legacy QA runs or memory catalogs.

## Implementation Changes

- Replace the current artifact contracts with `browser-qa/v10` and `browser-qa-memory/v2`.
- Update fixtures and validators to the new schemas. Older run and catalog schemas fail fast as unsupported; old COS files may remain on disk but are never considered for learning.
- Add `.qa/config.json`, created by `memory-enable`, containing:
  - Absolute `.qa/memory` path.
  - `off`, `read-only`, or `read-write` mode.
  - Namespace ID, application, environment class, and optional tenant.
  - Guarded-hybrid promotion and on-run-start expiry maintenance.
- Refuse configuration unless `.qa` is ignored by Git. Per-run overrides may narrow configured authority but cannot silently enable or widen it.
- Automate the normal lifecycle:
  - `init-run` creates `learning/session.json`, including an explicit reason when learning is disabled.
  - Mapper preparation performs bounded workflow recall, with a five-record namespace fallback when exact selectors are unavailable.
  - `agent-packets` performs a fresh plan-derived query and binding against the complete catalog.
  - `finalize` validates delivery and feedback, derives candidates for complete runs, promotes safe candidates, and holds review-required candidates.
- Replace numeric-only retrieval thresholds with deterministic rules:
  - Exact finding, case, checkpoint, action, workflow, scope, or state matches qualify.
  - Module, route, or term matches require corroborating context.
  - Browser/persona alone may support Mapper fallback but cannot reach specialists.
  - Results distinguish empty catalog, incompatibility, expiry, weak relevance, and count/byte-cap omissions.
- Store unique records plus case bindings in packets. Trim lowest-ranked records deterministically at 24 KiB and report omissions instead of failing packet generation.
- Require feedback for every delivered binding:
  - Use: `applied`, `consulted-no-change`, or `not-exercised`.
  - Validation: `confirmed`, `contradicted`, or `not-evaluated`.
  - Impact: `added-case`, `raised-risk`, `prioritized-order`, `focused-retest`, `annotation-only`, or `none`.
  - Confirmed and contradicted entries require current attempt, checkpoint, and evidence IDs.
- Finalization loads the persisted packet index and validation receipts. It cannot report memory as delivered or used based on a recomputed packet.
- Add risk-triggered execution waves:
  - Plans distinguish `knowledge_depends_on_assignment_ids` from resource-lock dependencies.
  - Validated findings, blockers, unexplained console/network events, contradictions, and checkpoint gaps can produce sealed peer insights.
  - Only unstarted, explicitly dependent later-wave assignments receive accepted insights.
  - Same-wave delivery, free-form agent memory, stale handoffs, cross-scope data, secrets, and oversized supplements fail closed.
- Add deterministic known-console matching. Exact matches annotate fresh evidence but never suppress it.
- Persist `as_of` and `evaluated_at` for time-dependent decisions.
- Report promotion as `activated`, `updated-active`, `aggregated-pending`, `quarantined`, `held`, or `noop`. Finalized contradictions quarantine the earlier record pending Lead review.

## Public Interfaces and Artifacts

- Add:
  - `memory-enable --workspace-root ...`
  - `memory-doctor --workspace-root ... [--run-id ...]`
  - `memory-review --run-dir ... --approval-file ...`
- Update existing low-level memory commands to accept only v2 artifacts.
- Store run learning artifacts under `.qa/runs/<run-id>/learning/`: session, queries/results, selection, plan impact, peer insights, feedback, console annotations, candidates, promotion receipts, review queue, and learning report.
- Every final report includes a required `learning` summary with:
  - Disabled, complete, partial, or blocked status.
  - Unique records selected and delivered.
  - Source runs and target cases/agents.
  - Use and validation outcomes.
  - Contradictions and the exact next action.
- Post-promotion `learning/report.json` provides catalog health and the trace `source run → record → case/agent → use → fresh evidence`.
- Learning failures do not change the product verdict or ordinary QA completion status. They prevent unsafe catalog writes and remain visible as a separate learning failure.

## Test Plan

- Replace existing memory fixtures with v2-only fixtures; remove legacy-schema compatibility coverage.
- Cover configuration isolation, explicit disabled state, two-phase recall, selector rules, exclusion diagnostics, deterministic timestamps, pruning, and bounded packet compaction.
- Prove persisted delivery: finalization rejects recomputed-only selections, wrong packet digests, and missing feedback.
- Cover peer learning across waves, including stale receipts, same-wave targets, scope leaks, secret-like content, tampering, contradictions, and byte limits.
- Add a current-schema three-run end-to-end scenario:
  1. Run A promotes source-backed memory.
  2. Run B retrieves and consumes it and forwards a validated later-wave insight.
  3. Run C retrieves the confirmed or quarantined updated state.
- Validate COS only as a fresh start: ignore all existing run artifacts, enable the new configuration, and prove reuse between newly generated v10 runs.

## GitHub Delivery

- Target: `JFusco/qa-team`.
- File and verify the issue first with labels `enhancement` and `documentation`.
- Create `codex/qa-learning-loop` from `main` only after issue creation succeeds.
- Use the authenticated keyring credential with the stale inherited `GH_TOKEN` unset.

Issue title: `[Feature] Automate and audit QA learning across runs and agents`

Implementation branch: `codex/qa-learning-loop`.
