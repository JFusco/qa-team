---
date: "2026-09-05"
topics:
  - qa-team-architecture
plans:
  - 2026-09-05-evidence-backed-cross-run-qa-memory-89c9dca872.md
---
# Add evidence-backed cross-run QA memory

## What changed

The v8 QA harness now has an optional, team-shareable memory layer whose artifacts remain separate from canonical run data. New commands initialize an exact application/environment/tenant namespace, seal a current-run query, retrieve one deterministic catalog snapshot, bind matches to exact plan cases and roles, derive candidates only from a revalidated finalized run, promote eligible or explicitly approved knowledge, inspect immutable audit history, revoke exact records, and prune expired objects.

The first release retains source-tagged workflows, validated finding history, distinct-run flaky-path statistics, regression relationships, and structured redacted console excerpts. Deterministic score and byte/count caps control retrieval and packet projections. Complete variant and console-context checks keep mismatches with the Lead, and current evidence remains authoritative. Promotion enforces source digests, exact final-report rederivation, safety and sensitivity gates, recurrence thresholds, structured known-console approval, expiry, namespace compatibility, and atomic catalog mutation.

The durable store uses sealed JSON catalogs and record revisions, content-addressed safe excerpts, immutable source-keyed promotion receipts, and a rebuildable SQLite/FTS index with deterministic JSON fallback. Lifecycle operations are namespace-locked; forgetting leaves a tombstone and pruning removes only expired memory objects. Memory-off runs retain byte-identical v8 behavior.

Documentation and evals now describe future-run retrieval, promotion thresholds, security boundaries, console matching, lifecycle controls, and the deferred scope: screenshots and visual comparison, cross-tenant learning, synchronization, and direct v9 plan fields.

## Adversarial review

An attacker-controlled-artifact review found and fixed five boundary weaknesses before delivery: incomplete portable absolute-path filtering and unbounded namespace labels, a byte limit too small for the canonical empty result, malformed approval details reaching a non-deterministic error path, resealed sidecars bypassing result-order or selection-uniqueness guarantees, and recurrence metrics trusting multiple claimed runs from one observation. Validators now enforce portable path rejection, bounded descriptors, a representable `no-memory` floor, pre-mutation approval shape checks, canonical rank and binding sets, one observation per source run, own-run support claims, and aggregates rederived from their provenance.

The full attack conditions, impact, fixes, tests, and residual trust boundary are in the [cross-run QA memory adversarial review](../../references/memory-adversarial-review.md).

## Why

Prior v8 runs preserved strong evidence but each run started without durable knowledge of proven workflows, historical defects, recurrent flaky paths, related regression surfaces, or expected console noise. The new layer lets later runs use reviewed history to focus fresh testing without weakening provenance, authorization, current-evidence, duplicate-check, or verdict requirements.

## Evidence

- [Executed plan](../plans/2026-09-05-evidence-backed-cross-run-qa-memory-89c9dca872.md)
- [QA team architecture](../topics/qa-team-architecture.md)
- [GitHub issue JFusco/qa-team#22](https://github.com/JFusco/qa-team/issues/22)
- Local branch `codex/issue-22-qa-memory-retention`, based on `66a6ba507db5bb8a6649684bcd9be76bfe0c722d`
- `scripts/qa_harness_lib/memory/` and `scripts/qa_harness_lib/cli/memory_commands.py`
- [Adversarial review](../../references/memory-adversarial-review.md)
- Focused memory, console, and architecture suites passed
- `pnpm run test:unit` passed 263 tests, including the dedicated adversarial suite
- `pnpm validate` passed setup syntax, Playwright/Chromium doctor, CMS catalog validation, 263 unit tests, skill/eval validation, and wiki integrity
