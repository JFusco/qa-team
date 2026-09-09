---
date: "2026-09-09"
topics:
  - qa-team-architecture
plans:
  - 2026-09-09-close-qa-team-browser-orchestration-and-delegated-model-gaps-b14f7362af.md
---
# Browser orchestration and model routing gaps

## What changed

The harness now provides the missing producer path for browser authority. A Lead can initialize canonical orchestration state from current generated packets and real browser/tab coordinates, advance the claim handshake, persist immutable before and after sidecars around readiness and product calls, and release the browser into a completed handoff and cleanup lineage without hand-authoring aggregate state.

Routine Luna dispatch now happens before browser ownership. A genuine delegated-runtime rejection can be transformed through one supported command into an immutable capability transition and a new Terra/medium assignment only when exact runtime evidence and explicit user authorization are present. The transition preserves roles and cases, rejects browser/tool failures, and records model-picker visibility as diagnostic context rather than availability proof.

## Why

GitHub issues [JFusco/qa-team#28](https://github.com/JFusco/qa-team/issues/28) and [JFusco/qa-team#29](https://github.com/JFusco/qa-team/issues/29) exposed two fail-closed contracts without supported producer workflows. Specialists could not truthfully create the required browser authority before execution, and Leads had to interpret and hand-edit a Luna-to-Terra escalation after a delegated launch failed. The new commands preserve the strict validators while making their required evidence constructible in the correct order.

## Evidence

- [Executed gap-fix plan](../plans/2026-09-09-close-qa-team-browser-orchestration-and-delegated-model-gaps-b14f7362af.md)
- [QA team architecture](../topics/qa-team-architecture.md)
- Focused browser-orchestration, model-routing, and architecture suite: 45 tests passed
- The generated-packet browser lifecycle test also passed through the canonical specialist handoff-receipt writer
- Full unit suite: 360 tests passed after updating and revalidating the intentionally exact module inventory
- Skill validation passed with no errors or warnings; setup checks and wiki integrity passed
