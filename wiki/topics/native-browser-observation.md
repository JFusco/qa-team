---
title: Native browser observation timing
---
# Native browser observation timing

A typed browser action executes once. Its read-only expected predicate may settle later, particularly after client-side navigation or streamed UI. The Playwright host polls the predicate within the original operation deadline and rechecks exact target/origin identity throughout the wait. Polling never repeats the action or replaces actual observations with expected values.

An unmet expectation returns the last actual observed value. A text or value target that remains absent through the operation deadline returns an explicit `present: false` observation and completes as a mismatch, including when the expected value is an empty string. A lost sealed tab or forbidden origin remains a host failure. The native executor and binding/receipt authority are unchanged.

The exact-tab perimeter also covers child-page navigation. Chromium may expose a popup's first document request before creating its frame; an out-of-scope request in that state is denied at the browser-context boundary, and child pages opened by the sealed tab are closed. Bounded console, uncaught page-error, response, and request-failure buffers use cursors across action boundaries, so an anomaly emitted between calls is attached once to the next completed observation.

Canonical completion requires nonempty evidence IDs for each planned checkpoint action, including interruptions, before sealing its after-sidecar or advancing its assignment lane. Paired artifact validation enforces the same rule. Accessibility readiness remains exempt because it is excluded from handoff checkpoints. Rejection preserves the original open call and lane guards for corrected resubmission; the executor saves an actual sanitized observation and later includes the same evidence in the handoff. Exact evidence matching remains unchanged. See the [checkpoint evidence correction](../journal/2026-09-24-browser-checkpoint-evidence.md).

The integration reproduction occurred in QA Operations' `connected-native-loop-a`: the click returned the old `/projects` URL before the project detail route loaded. That attempt remains stopped and cannot be reclassified as a completed live run. See the [implementation record](../journal/2026-09-13-native-browser-observation-wait.md).

The queue returns an explicit `released` status after the native release-confirm command succeeds. Its supervising worker must still validate the completed lane, absent binding, and absent open call; a successful transport response alone does not establish a product verdict.

A stopped run may reconcile a still-active binding through the public `browser-binding-revoke` command with a sealed `run-cancelled` provider receipt. The receipt must match the exact run, assignment, binding generation, and current lane authority, and the assignment cannot have an unresolved browser call. A successful cancellation clears the binding and worker reference, preserves the provider revocation, and leaves a terminal evidence-linked `qa-orchestration/run-cancelled` blocker. It never returns the lane to the available pool. See the [cancellation implementation record](../journal/2026-09-13-native-browser-cancellation.md).
