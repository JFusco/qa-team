---
status: "partial"
executed: true
evidence: ["JFusco/qa-team#128; scripts/schemas/mapper-draft.v16.json; scripts/tests/unit/test_mapper_discovery.py"]
source_tool: "codex"
source: "/Users/joe.fusco/.codex/review-inputs/mapper-implementation-20261004/live-reasons-repair-plan.md"
topics: ["mapper-discovery"]
digest: "37a80c2061a6712ec5597e5c04343fe5a7cb1a149842d34ef19a3d8d9b8bbe77"
---

# Align Mapper author reasons with native validation

This is a separate repair of NEW-LIVE-001 after the original Mapper review completed. Base: released QA Team v5.0.0, exact commit 92c100398d29d32fbb950beabc32df528071948b. Delivery: JFusco/qa-team#128. User requested Codex Sol 6.1 xhigh review and repair, release/pin/live verification and merge when ready.

1. Require at least one authored explanation for every Mapper disposition in the closed nested author schema. Add minItems: 1 and a plain description to reasons. State the same rule in Mapper instructions.
2. Preserve every existing native reasons, receipt, authority, operation, result and stop guard. Do not change native apply semantics, navigation scope, model routing, budget, the three-round cap or retry behavior.
3. Add focused native boundary tests for empty reasons and explained probing, and strengthen existing blocked, complete and round-limit cases only where they protect distinct propagation or validation failures. Use disposable fixtures; preserve sealed bytes on denial.
4. Validate updated schema semantics separately with a real JSON Schema validator already available outside the repository. Current official OpenAI documentation lists minItems support for base-model arrays. Verify the pinned consumer protocol passes the real schema unchanged and label that as local fixture evidence; a provider acceptance claim requires a future actual attempt.
5. Record this repair, the blocked live evidence and checks in the native wiki. Run focused checks, full native verify:ci, release:preflight and release:preflight:selftest. Independently recheck the exact revised sources and fresh evidence with Codex Sol 6.1 xhigh.
6. Follow normal issue-linked delivery, merge only after checks/recheck pass, and monitor normal Quality-to-Release publication. Pin and archive the exact resulting release commit in the consumer without rewriting any older archive or original review.

The saved failed run is immutable diagnostic evidence. Do not repair its draft, invent its reasons, resolve its reconciliation state, replay it, or start a replacement paid attempt automatically. Review the full starting URL against the requested Projects entry separately before seeking authorization for another fresh attempt.

Compatibility source checked 2026-10-05: https://developers.openai.com/api/docs/guides/structured-outputs. Official documentation lists minItems/maxItems as supported array constraints for base models and separately excludes them for fine-tuned models. This documents compatibility; it is not provider execution evidence.
