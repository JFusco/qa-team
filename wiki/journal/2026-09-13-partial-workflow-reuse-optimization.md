---
topics: [workflow-reuse-and-effort]
plans: [2026-09-13-reduce-partial-workflow-reuse-overhead-88b66c5cff.md]
issue: "https://github.com/jfusco/qa-team/issues/70"
issues: ["https://github.com/jfusco/qa-team/issues/70"]
---

# Reduce repeated native bookkeeping with correctness checks

[JFusco/qa-team#70](https://github.com/JFusco/qa-team/issues/70) uses an issue-linked branch from origin/main d1caa4dac9dd3353ec693db7daeda57388f9c3c5. Implementation commits e69fa505413dec47f5a378613c4ffa8f35b6d9a6 and b2172485402cfcb533b9b86fff3ea9dd80d9ae01 add bounded local `run-next --advance`, nonoverlapping logical-command telemetry and bounded successful digest caches for whole/subtree sanitization and secret scanning. They do not cache mutable authority or browser evidence.

The user clarified that correctness is the goal and elapsed savings are a hypothesis to check. The review preserved current coverage and fresh browser actions, bounded content caches, fresh authority checks, explicit inputs/browser/review boundaries, recovery inspection semantics and negative-result accounting. A new real Chromium fixture regression proves a valid remembered recipe still observes a current product mismatch.

The fixed connected series used 15 actual author calls and produced 19 passing runs and one blocked cold browser attempt. Audited complete-pair medians: exact 20.894 → 13.148 s (7.746 s saved, 37.1%, 4/4 faster complete pairs); partial 20.646 → 20.775 s (0.130 s slower, 3/5 slower pairs). Partial author tokens fell by 248 input and 129 output, but this one-step reuse does not demonstrate total elapsed savings. All earlier slower/failed attempts remain accounted for. The unresolved native navigation timeout is tracked separately in [JFusco/qa-team#71](https://github.com/JFusco/qa-team/issues/71).

The evidence audit rederived native finality and checked coverage parity, sealed before/after receipts, fresh host observations, original catalog integrity, actual model counters, command traces and nonoverlapping logical-command spans. Detailed observations and local identifiers remain private; published summaries retain measurements and source hashes. No run was imported into Operations, and no application data, policy or budget was changed.

The full native suite passed 744 tests in 346.878 s. That gate then found a stale wiki graph during documentation edits; regeneration and the final integrity check passed. The added real-browser mismatch regression and existing exact/partial Chromium test passed together; Ruff, mypy and skill validation passed. The new guard tests cover mutation, forbidden parent fields, changed secret rules, cache bounds, path/symlink escapes, role/input boundaries, state-seal revalidation, command failures and bounded advancement. Full hosted Quality validates the final branch including the added browser regression.

The [topic](../topics/workflow-reuse-and-effort.md) records mechanics and connected findings. Operations consumes the exact tested runtime commit. No universal speed claim or replacement of current QA checks is made. The user authorized publishing and merging after green actual-head checks; merge Actions, native release and wiki synchronization are verified afterward.
