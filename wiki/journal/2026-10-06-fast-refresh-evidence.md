---
title: Preserve safe Fast Refresh console evidence
date: 2026-10-06
topics: [companion-skills-and-evaluations]
plans: [2026-10-06-fast-refresh-evidence-guard-repair-8f7bd92e64.md]
issue: 'https://github.com/jfusco/qa-team/issues/141'
issues: ['https://github.com/jfusco/qa-team/issues/141']
---

# Preserve safe Fast Refresh console evidence

[JFusco/qa-team#141](https://github.com/JFusco/qa-team/issues/141) corrects a reproducible persistence false positive. Ordinary `[Fast Refresh] rebuilding` and `[Fast Refresh] done in 123ms` console strings passed secret scanning but failed the serialized credential-field heuristic because their opening bracket looked like malformed JSON. Installed Next.js 16.3.2 emits these formats.

The guard now accepts only the complete rebuilding status and the complete done status with a nonnegative ASCII integer duration, alongside its existing exact HMR exception. It preserves the original bytes. Secret scanning, credential parent fields, nested/encoded/escaped credential keys, malformed serialization and the depth limit retain their rejection behavior. Arbitrary status suffixes and other bracket-prefixed strings remain denied before evidence persistence.

The regression-before run failed exactly three new safe Fast Refresh cases on the unchanged guard. After the correction, the public queue boundary module passed 11 tests and the disposable Chromium module passed 16. The changed Chromium scenario passed five fresh repetitions without retries, retaining all three development statuses and its missing-text mismatch, completion and lane cleanup assertions. The unchanged full `pnpm run verify:ci` gate passed all 898 tests; Ruff, configured mypy, release preflight/selftest and wiki integrity passed. Independent Codex Sol 6.1 xhigh review found no material findings. These receipts are local source/fixture proof, not connected acceptance. The first browser attempt ran zero tests because the fresh clone lacked Chromium; that failed prerequisite receipt remains preserved alongside the passing run after normal pinned-browser installation.

A connected Mapper attempt independently accepted its result with 12 valid citations, then stopped with `browser-evidence-needs-redaction` during a policy click. The rejected in-memory observation was not persisted, so this correction is not proof of that live failure's exact cause. The attempt remains cancelled with QA not-run, infrastructure unknown and native whole-run cleanup pending. Owned resources were closed and exact original budgets restored. Current and historical native evidence remain immutable; no same-run replacement, replay or additional paid attempt is part of this delivery.

The separate policy-case plan omitted the user-required Open project activation. It needs explicit per-case fresh trusted input and a real review gate before execution setup. This guard correction does not alter saved application cases, Mapper citation validation, generic navigation semantics, release/pin artifacts or registered model policy.
