---
date: "2026-09-05"
topics:
  - qa-team-architecture
plans:
  - 2026-09-05-qa-team-orchestration-and-handoff-upgrade-minimal-revision-316a20cfba.md
---
# QA Team orchestration and handoff upgrade

## What changed

New QA runs now use stable `.qa/references/<reference-set-id>/` and `.qa/runs/<run-id>/` paths, while schema and skill versions remain inside artifacts. Browser execution gained fenced tab ownership, post-claim accessibility verification, per-call deadlines and sidecars, authorized intermediate-state handling, one bounded access-recovery probe, and deterministic Lead takeover on the same attempt lineage.

Specialist handoffs now carry separately stored, digest-bound validator receipts and require independent Lead revalidation. Runtime observations, including recovered user-visible 404s, must receive an explicit disposition. Screenshot capture is best-effort from the observing session and preserves exact failure reasons. The developer action board exposes exact ticket and fix authority and accepts one sealed `FILE`/`FIX` selection that is revalidated immediately before provider mutation.

Product outcome, QA orchestration health, and completion are reported independently. The finalizer executes its deterministic next action before returning routine progress, and recovered execution contributes one effective handoff tip and cleanup identity.

## Why

Prior runs could describe a visible network failure without elevating it to a ticket-ready decision, lose screenshot context after browser ownership changed, or leave a developer to reconstruct which issues were safe to file or fix. The new contracts make those decisions explicit without adding version folders or requiring another “keep going” prompt.

## Evidence

- [Executed upgrade plan](../plans/2026-09-05-qa-team-orchestration-and-handoff-upgrade-minimal-revision-316a20cfba.md)
- [QA team architecture](../topics/qa-team-architecture.md)
- `pnpm run validate`: passed end to end, including the Playwright capture doctor, CMS catalog, 356 unit tests, skill validation, and wiki integrity
- Focused orchestration, handoff, observation, screenshot, action, ticket, memory, and architecture suite: 210 tests passed
- `pnpm run check:setup`: 36 tests passed
- `pnpm run validate:skill`, `pnpm run cms:catalog`, and `pnpm run capture:doctor`: passed
