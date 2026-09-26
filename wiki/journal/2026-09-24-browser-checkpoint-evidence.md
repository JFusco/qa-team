---
topics: [native-browser-observation]
plans: [2026-09-24-require-browser-checkpoint-evidence-before-sealing-0a28348bfc.md]
issues: ["https://github.com/jfusco/qa-team/issues/94"]
issue: "https://github.com/jfusco/qa-team/issues/94"
---

# Reject empty checkpoint evidence before sealing

[Issue #94](https://github.com/JFusco/qa-team/issues/94) closes an early-validation gap in manual browser completion. A Lead-owned QA Operations run completed its browser actions with empty evidence lists, sealed those results, and released its claims. Its handoff then could satisfy neither the nonempty checkpoint evidence requirement nor exact matching against the sealed results. The reported application cases passed; the harness could not produce a valid receipt. The original `regression-testsigma-seams-local` run remains preserved and untouched.

Two guards now require nonempty stable evidence IDs for packet-compiled checkpoint actions, including interrupted results: one before completion seals anything and one in paired before/after validation. Accessibility readiness keeps its existing empty-evidence behavior because it is excluded from handoff checkpoint projection. Downstream matching remains unchanged, with no new schema or recovery mechanism.

The executor saves a real sanitized observation and includes the same ID and evidence record in the handoff. Invalid completion leaves the open call, sidecars, state digest, and lane guards unchanged for correction without repeating the browser action. Tests cover direct and CLI rejection/resubmission, sealed-artifact validation, readiness success and interruption, and a Lead-owned run through release, handoff validation, merge, and finalization. Existing tests retain mismatched handoff rejection and automated host observation coverage.
