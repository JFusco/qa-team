---
title: Attribute native QA to deployment observations
topics: [deployment-identity]
plans: [2026-10-07-replace-releases-with-guided-qa-requests-5e4403e450.md]
issue: 'https://github.com/jfusco/qa-team/issues/144'
issues: ['https://github.com/jfusco/qa-team/issues/144']
---

# Attribute native QA to deployment observations

[Issue #144](https://github.com/JFusco/qa-team/issues/144) implements the native prerequisite for [QA Operations #222](https://github.com/JFusco/qa-operations/issues/222). The larger guided-request plan remains partial in this repository; Operations UI, policy, migration and cutover changes belong to its separate delivery.

Browser QA v17 and capture v3 retain verified Git identities, verified opaque build IDs and explicit unverified URL observations. Intake, compiled plans, final reports, capture indexes and sidecars agree on attribution. New templates no longer invent an all-zero commit. Mismatched URL, observation time, identifier or Git SHA fails validation.

A separate historical v16 process preserves the original target and capture v2 validators. It cannot start native execution, write artifacts, acquire write locks or run captures. Pure report reconstruction and learning-validation reads retain original schema values and digests.

Validation uses synthetic native and local browser fixtures. Focused contract checks cover identity variants, wrong or fabricated identifiers, intake-plan disagreement, capture binding and the historical execution/write boundary. Existing URL-redaction coverage now binds its fresh fixture captures to the changed URL. No connected QA, production deployment or release is claimed.

A synthetic canonical learning run produced by the original v16 pin was read through the new historical process using Operations' completed-report and learning-snapshot validators. All 47 fixture files retained identical hashes. The learning snapshot correctly remained partial because its review was pending. This proves archival read compatibility for that fixture, not a new browser observation or learning approval.

The schema change exposed payment-card false positives in native action and browser-call identifiers. The sanitizer now recognizes their exact generated formats while retaining rejection of malformed lookalikes and card data in ordinary text. The three-run learning-loop regression and sanitizer cases pass together.

The native release still requires user merge and the repository's release workflow. Package version and changelog remain owned by that workflow. Operations must adopt the resulting immutable runtime before enabling the new request flow.

The final `pnpm run verify:ci` passed all 902 tests in 761.447 seconds, toolchain and capture checks, skill validation and wiki integrity. Release preflight and its self-test also passed. These are local and fixture checks; no hosted or live-provider acceptance was performed.
