---
title: Deterministic QA execution and result delivery
---

# Deterministic QA execution and result delivery

[JFusco/qa-team#41](https://github.com/JFusco/qa-team/issues/41) replaces repetitive coordination with executable assignment compilation, bounded typed referrals, shared scheduling preparation, and validated result delivery. The aim is useful verified coverage and clear decisions, not file count.

Ordinary QA leaves ticketing off. Provider setup, draft preparation and writes happen only when requested. The later GitHub/Jira delivery contract restores explicit provider screenshot opt-ins, selected bundles, and per-image receipts; tracker scans remain focused on identity and metadata. Visual evidence, QA reports, and retests keep screenshots through the capture index and handoff contracts. Ticket readiness, write authorization and delivery are separate. Authorized finding-to-fix-to-PR-to-independent-retest has no ticket prerequisite.

The Lead interprets request ambiguity; typed question gates enforce affected scope/case/role restrictions. Material unknowns require questions even for simple checks. Referrals cannot bypass those gates. Valid remembered procedures remain available when product regressions are discovered, with procedure validity and product conformance reported independently.

Implementation and measured verification: [execution record](../../docs/qa-execution-simplification.md). Operator guides: [Glean project 16](https://app.glean.com/projects/16). Existing learning settings and immutable history are retained.

The corrective [ticket screenshot cleanup](../journal/2026-09-12-ticket-screenshot-cleanup.md) removed the residual screenshot outcome command and all ticket attachment compatibility fields. The breaking shape change is explicit in `browser-qa/v12` and `browser-qa-action-review/v3`; old unfinished runs must restart under the current template. The six existing Glean artifacts were updated in place in reverse edit order and verified in their saved 01-through-06 project order.

The follow-up [adversarial review](../journal/2026-09-12-adversarial-qa-execution-review.md) made provider failure terminal and reportable instead of entering an impossible immutable-result retry loop. Partial results prove an existing ticket identity and never authorize a replacement; failed results contain an exact message and no remote-state claim. The final handoff preserves those details and excludes a partially created ticket from new cut requests. Manual commands and `run-next` now share the same canonical ticket paths. Provider draft fields fail closed, and `package.json` is the single runtime skill-version authority.

A verified Lead takeover records actual runtime provenance or explicit `unreported`; it must never masquerade as the planned specialist model. The live device-targets CRUD acceptance covered 22 accepted calls, create/edit/delete, cleanup and final handoff. The native authenticated session required an explicit bridge and is not evidence of native specialist continuation.

The [GitHub/Jira screenshot delivery](../../docs/github-jira-ticketing-verification.md) change removes Azure Boards, preserves Azure Repos remediation, and derives validated FILE selections from upfront filing authorization after readiness checks. Explicit choices and separate FIX authority remain intact. Current contracts are browser-qa/v13, action-review/v4, action-selection/v2, and ticket-action/v2; the earlier cleanup remains historical context.
