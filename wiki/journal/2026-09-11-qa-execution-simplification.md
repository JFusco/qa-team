---
title: Simplify QA execution and deterministic result delivery
topics: [qa-execution-simplification]
plans: [2026-09-11-simplify-qa-execution-specialist-handoffs-and-result-delivery-46ba08bf29.md]
---

# Simplify QA execution and deterministic result delivery

Implemented [JFusco/qa-team#41](https://github.com/JFusco/qa-team/issues/41) on `codex/qa-execution-simplification`, created from current `origin/main` at `731a635` in an isolated worktree. The original checkout and its existing graph changes remain intact.

Coordination now compiles eligible assignments from coverage, shares one prepared batch snapshot, persists observations transactionally, validates bounded source-bound referrals, and executes the supported Lead browser path through a concrete host. Final findings have generated dispositions with ticket readiness separate from authorization and delivery. Ordinary QA leaves providers off. Ticket screenshot attachments are removed; QA screenshots, CMS restoration, optional learning, authorized repairs/PRs, and independent retests remain.

Learning retains valid procedures that reveal product regressions. The sealed JSON catalog replaces redundant current storage and the unused SQLite index. Skill guidance uses progressive references, and unittest remains split into unit, integration and browser suites with development-only Ruff and gradual mypy.

The user-requested live device-targets test completed one case with 22 matched browser calls and three persisted mutations: create, edit and remove a disposable breakpoint. All original target values and variant counts remained unchanged; no browser resources were left open. The run exposed and fixed a Lead-provenance restriction: verified Lead execution now preserves reported host values or explicit `unreported`, without weakening specialist routing. A pre-test console anomaly remains an explicitly unconfirmed diagnostic, separate from the passed CRUD coverage.

See the [implementation and verification record](../../docs/qa-execution-simplification.md), [live acceptance report](../../docs/device-targets-live-test.md), and [recorded scheduling measurements](../../docs/scheduling-benchmark.json). The two-worker benchmark reduced packet compilation from two to one and queue compilation from 21 to nine per batch; it establishes no end-to-end QA speedup. Local runtime proof covers Lead execution; specialist parallelism and live CMS/provider certification are not claimed.

The final consolidated suite passed all 643 tests in 588.708 seconds; skill, capture/CMS catalog, wiki, Ruff and gradual mypy checks also passed. The six existing [Glean operator guides](https://app.glean.com/projects/16) were updated in place and their saved 01–06 order verified. They distinguish local verification from the pending merge; ordering maintenance and original artifact links are recorded in the implementation record. The [durable topic](../topics/qa-execution-simplification.md) captures the operating decisions.
