---
date: "2026-09-09"
topics:
  - qa-team-architecture
plans:
  - 2026-09-09-qa-team-safe-browser-bootstrap-and-lead-owned-fallback-d766747960.md
issue: "https://github.com/jfusco/qa-team/issues/34"
issues: ["https://github.com/jfusco/qa-team/issues/34"]
---
# Safe browser bootstrap and Lead-owned fallback

## What changed

The harness now seals a browser bootstrap decision before alias-aware orchestration starts. It permits specialist browser ownership only when coordinates can be returned mid-turn and the same live CUA turn can resume. Specialist allocation is limited to one direct HTTP(S) target; `about:blank`, repeated attempts, and uncleaned failures are invalid.

When the runtime lacks that handoff capability—or an allocation times out, fails, expires, or becomes unresumable—the decision records `lead-owned-degraded`. Alias-aware initialization then accepts only a Lead-owned live resource, rejects the stale specialist alias, and creates the first claim as a Lead execution segment. Specialist browser evidence is never synthesized.

## Why

[JFusco/qa-team#34](https://github.com/JFusco/qa-team/issues/34) showed that stable cross-agent identity alone cannot make a tab portable when browser access is bound to the allocating agent's active turn. Lead tabs were inaccessible to specialists, specialist tabs expired with their turns, and neutral-tab retries caused visible churn without improving evidence.

## Evidence

- [Executed safe-bootstrap plan](../plans/2026-09-09-qa-team-safe-browser-bootstrap-and-lead-owned-fallback-d766747960.md)
- [QA Team architecture](../topics/qa-team-architecture.md)
- Focused bootstrap, identity, orchestration, recovery, and handoff suite: 45 tests passed
- Full unit suite: 369 tests passed
- Skill validation passed with no errors or warnings; setup validation passed all 36 tests
