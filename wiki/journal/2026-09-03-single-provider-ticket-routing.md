---
date: "2026-09-03"
topics:
  - qa-team-architecture
plans:
  - 2026-09-03-enforce-single-provider-ticket-routing-9314cd3e9f.md
---
# Single-provider ticket routing

## What changed

The QA run contract now states explicitly that a run may use at most one ticket provider. The user selects either GitHub Issues or Azure Boards and its exact destination; the Lead may not infer that choice, mirror findings, or cross-post tickets.

The ticketing and harness references document the same invariant. An adversarial harness test proves that mixed-provider fields and a list of multiple targets both fail validation, while a workflow evaluation checks that an ambiguous request mentioning both providers causes one concise selection question rather than automatic routing.

## Why

A defect should have one authoritative lifecycle. Creating parallel GitHub and Azure records fragments ownership, status, discussion, and deduplication, even when both trackers are available. User-selected exclusive routing keeps one source of truth and prevents an agent from making an organizational workflow decision on the user's behalf.

## Evidence

- `pnpm validate` passes the expanded harness test suite, skill validation, and wiki integrity.
- The official skill validator confirms the updated skill package.
- The context-wiki installer dry-run confirms no managed workflow drift.
- [QA team architecture](../topics/qa-team-architecture.md) records the durable routing invariant.
- [Executed routing plan](../plans/2026-09-03-enforce-single-provider-ticket-routing-9314cd3e9f.md) records the implemented scope.
