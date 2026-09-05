---
status: "implemented"
executed: true
evidence: ["GitHub issue JFusco/qa-team#22; branch codex/issue-22-qa-memory-retention; scripts/qa_harness_lib/memory/; pnpm run test:unit passed 257 tests"]
source_tool: "codex"
source: "Codex task: Evidence-Backed Cross-Run QA Memory"
topics: ["qa-team-architecture"]
digest: "89c9dca8724ce121e89f9cc1ccf1419eab93b8aced27b48b6b3b6a7623b1e07f"
---

# Evidence-Backed Cross-Run QA Memory

## Summary

Add an opt-in, team-shareable memory layer around existing `browser-qa/v8` runs. Retain provenance-bound workflows, validated defects, flaky-path statistics, regression relationships, and structured redacted console excerpts in separate `browser-qa-memory/v1` sidecars without changing canonical v8 artifacts.

## Issue and branch setup

- Create `[Feature] Add evidence-backed cross-run QA memory` in `JFusco/qa-team` with `enhancement` and `documentation` after an exact-title duplicate check.
- Verify the issue URL and labels, fetch `origin/main`, require a clean worktree, record the base SHA, and create `codex/issue-<issue-number>-qa-memory-retention`.
- Do not push, create a pull request, or publish a release.

## Durable store and artifacts

- Add strict sidecars for `memory-query`, `memory-results`, `memory-selection`, `memory-candidates`, `memory-promotion`, catalog records, and `browser-qa-observation/v1` console observations.
- Bind every artifact to the run, exact namespace, authoritative source digests, and its own content digest. Only validated, finalized v8 runs may contribute.
- Require an explicit team-owned memory root and namespace descriptor containing application, environment class, and optional tenant. Never cross application, tenant, or production/staging boundaries.
- Store sealed JSON records and content-addressed safe console excerpts as authority. Keep SQLite/FTS rebuildable with a deterministic JSON fallback.

## CLI and retrieval

- Add `memory-init`, `memory-query`, `memory-retrieve`, `memory-bind`, `memory-candidates`, `memory-promote`, `memory-inspect`, `memory-forget`, and `memory-prune`.
- Extend templates and validation for all sidecars, with optional memory inputs to mapper packets, specialist packets, and finalization.
- Preserve byte-identical v8 behavior when memory is omitted.
- Bound retrieval to 10 records per type, 40 total, and 64 KiB. Scores at least 7,500 may enter applicable specialist packets; scores from 5,500 through 7,499 remain Lead-only. Limit each packet projection to 24 KiB.
- Rank deterministically by entity match, full variant/environment compatibility, evidence strength, freshness, distinct-run recurrence, and regression proximity with stable ties and no embeddings.

## Knowledge and promotion

- Preserve source-tagged workflows. Requirement and user-instruction facts may auto-promote; browser observations remain advisory and require review.
- Preserve target-independent finding history only for Lead-validated, expected-behavior-confirmed, non-sensitive findings with reviewed current evidence. Always require a live tracker scan before reuse.
- Activate a flake only after at least three distinct finalized runs include both pass and fail outcomes; cap history at 20 runs and 90 days.
- Activate evidence-backed shared-root-cause regression edges immediately, but require at least three distinct joint-failure runs for statistical edges.
- Retain only structured redacted console observations tied to exact run, attempt, case, checkpoint, route, state, action, browser, and persona context.
- Activate known console noise only with structured approval and at least three distinct clean finalized runs without correlated console/network failure. Exact mismatches remain unexplained and the live message always remains in current evidence.
- Merge recurrent observations under stable IDs, preserve every provenance record, and quarantine semantic contradictions instead of overwriting history.
- Use the retention defaults: workflow and regression 180 days, finding history 365 days, flaky paths 90 days and 20 runs, console memory 30 days.

## Lifecycle and safety

- Make promotion atomic with optional catalog compare-and-swap plus namespace locking. Reject stale expected digests and keep immutable promotion audit receipts.
- Make `memory-forget` revoke one exact record digest and leave a tombstone; make `memory-prune` remove only expired memory objects and never run or application artifacts.
- Never retain secrets, credentials, cookies, authorization data, authentication storage, personal/customer data, raw request/response bodies, arbitrary page content, screenshot/video artifacts, their paths or digests, ticketing authority, or remediation authority.
- Treat memory as untrusted advisory input. It may prioritize coverage but cannot establish expected behavior, alter a verdict, satisfy current evidence, suppress fresh output, authorize mutation/ticketing/remediation, select a destination, or replace live duplicate checks.
- Return `no-memory` for an empty compatible catalog; fail closed on namespace mismatch, malformed/tampered sidecars, or stale/replayed writes.

## Verification and documentation

- Test strict schemas, provenance, namespace isolation, deterministic ranking and byte/count limits, exact plan binding, full variants, final-report rederivation, security rejection, promotion thresholds, CAS races, immutable receipts, retention/GC, forget/prune, SQLite fallback, and byte-identical memory-off behavior.
- Add a complete two-run promote/retrieve/bind/report/forget/prune test.
- Update the skill, README, harness contract, browser and regression references, and evals.
- Run `pnpm run test:unit` and `pnpm validate`.
- Archive this implemented plan, update the QA architecture topic and a dated journal, rebuild the graph, and run the wiki checks.
