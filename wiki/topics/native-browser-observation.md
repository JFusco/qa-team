---
title: Native browser observation timing
---
# Native browser observation timing

A typed browser action executes once. Its read-only expected predicate may settle later, particularly after client-side navigation or streamed UI. The Playwright host polls the predicate within the original operation deadline and rechecks exact target/origin identity throughout the wait. Polling never repeats the action or replaces actual observations with expected values.

An unmet expectation returns the last actual observed value. A missing initial observation, lost target, or forbidden origin remains a host failure. The native executor and binding/receipt authority are unchanged.

The integration reproduction occurred in QA Operations' `connected-native-loop-a`: the click returned the old `/projects` URL before the project detail route loaded. That attempt remains stopped and cannot be reclassified as a completed live run. See the [implementation record](../journal/2026-09-13-native-browser-observation-wait.md).

The queue returns an explicit `released` status after the native release-confirm command succeeds. Its supervising worker must still validate the completed lane, absent binding, and absent open call; a successful transport response alone does not establish a product verdict.

A stopped run may reconcile a still-active binding through the public `browser-binding-revoke` command with a sealed `run-cancelled` provider receipt. The receipt must match the exact run, assignment, binding generation, and current lane authority, and the assignment cannot have an unresolved browser call. A successful cancellation clears the binding and worker reference, preserves the provider revocation, and leaves a terminal evidence-linked `qa-orchestration/run-cancelled` blocker. It never returns the lane to the available pool. See the [cancellation implementation record](../journal/2026-09-13-native-browser-cancellation.md).
