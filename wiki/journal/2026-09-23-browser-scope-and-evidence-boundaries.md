---
topics: [native-browser-observation, qa-team-architecture]
plans: [2026-09-23-preserve-typed-browser-scope-and-evidence-100539616c.md]
issues: ['https://github.com/jfusco/qa-team/issues/86']
issue: 'https://github.com/jfusco/qa-team/issues/86'
---

# Browser scope and evidence boundaries

[Issue #86](https://github.com/JFusco/qa-team/issues/86) closes three gaps found in the typed Playwright host. The exact-tab route fence covered the original main frame but did not identify a popup's first document request, text and value observations could fail before returning a typed result, and event slices dropped anomalies emitted between actions.

The host now treats popup document requests without a created frame as unidentifiable navigation and blocks them at the browser-context boundary. Once a child page exists, it belongs to the sealed page set, receives the same navigation fence and is closed. Existing unrelated pages retain their own navigation behavior.

Text and value predicates now return `{ present: false }` with an empty typed value when the locator remains absent through the operation deadline. The canonical observation validator accepts that marker only for absent text/value results, so an expected empty string cannot turn a missing target into a match. The queue records a completed mismatch and preserves its evidence instead of leaving an indeterminate open call.

Console messages, uncaught page errors, responses and failed requests enter bounded 512-event buffers with monotonic cursors. Each successful action drains every retained event since the preceding action, including events emitted while no call is active, and advances the cursor once. Events are neither silently skipped at the next action boundary nor repeated indefinitely.

The real-Chromium suite verifies that an off-origin popup makes no server request, missing text completes with explicit absence, between-action console/page/request failures are delivered once, and the existing exact-target, scope, settling, release, and queue receipts remain valid. All 784 repository tests passed, along with the pinned-browser doctor, CMS catalog check, package validation, and wiki integrity check.
