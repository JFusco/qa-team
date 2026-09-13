---
title: Native browser cancellation reconciliation
plans: [2026-09-13-reconcile-stopped-native-browser-bindings-eb067e21e2.md]
topics: [native-browser-observation]
issue: "https://github.com/jfusco/qa-team/issues/53"
issues: ["https://github.com/jfusco/qa-team/issues/53", "https://github.com/jfusco/qa-team/issues/54", "https://github.com/jfusco/qa-team/issues/55"]
---
# Native browser cancellation reconciliation

A stopped run could leave a provider-revoked native browser binding attached to an active assignment lane. The schema already described `run-cancelled`, but the public revocation command rejected it, so operators had no fenced path to reconcile the durable state.

The command now accepts a sealed, provider-confirmed `run-cancelled` revocation for the exact run, assignment, binding, generation, and lane authority. It clears the binding and worker reference, records the revocation, and moves the lane to a terminal `qa-orchestration/run-cancelled` blocker whose evidence IDs come from the provider receipt. The lane cannot be scheduled or re-attested for reuse.

Cancellation fails closed when the lane authority is stale or a browser call is unresolved. Tests verify both rejection paths, the terminal blocker and evidence lineage, and rejection of a later binding attestation. The browser lifecycle regression was also aligned with the reducer's explicit `released` result before requesting its handoff action.

This path reconciles future confirmed cancellations. It does not rewrite the stopped QA Operations attempt that exposed the gap; that attempt remains unchanged as historical evidence.
