---
title: Adversarial QA execution review
topics: [qa-execution-simplification]
plans: [2026-09-12-adversarial-review-of-qa-execution-simplification-4fcb30b71b.md]
---

# Adversarial QA execution review

An adversarial trace of the ticket screenshot cleanup followed the operator commands and every typed authority through manifest generation, action selection, provider preflight, result recording, reducer recovery, summary generation, and final handoff. The review found that the manual guide used filenames the normal reducer never reads, falsely described a removed compatibility field as accepted, and advertised CLI/result-template states that cannot pass provider preflight.

The most serious runtime defect was an impossible recovery loop. A valid terminal `failed` or `partial` provider result caused `run-next` to request another result for the same tracking key, while the immutable result recorder rejects changed content for that key. The reducer now advances both outcomes to final handoff after the sealed provider retry policy. Failed results require an exact message and forbid remote-state claims. Partial results require an exact message and the existing ticket URL and ID; they cannot trigger a replacement or appear as a new ticket to cut.

A final code-level diff review found that finalization still counted terminal provider failures as incomplete and that a failed result without a URL still passed the ready-to-cut filter. Finalization now treats failed and partial delivery as completed provider work with an explicit failed disposition, and the handoff offers only `not-created` delivery rows for a new ticket. Behavioral checks cover both failed and partial terminal paths.

The final handoff now retains provider messages and identifies an underlying partial outcome. Action-review validation rejects provider/format mismatches, arbitrary Azure field names, non-string provider values, and a `System.Description` that differs from the reviewed body. GitHub and unresolved drafts permit no provider fields. Ticket artifacts continue to reject screenshot and attachment fields, while the browser attachment lease remains the unrelated live-tab ownership control.

Runtime provenance no longer stamps every artifact with stale hard-coded skill version `1.4.0`. The exported value is derived from the installed `package.json`, which setup already requires and installs. Current documentation uses the canonical `tickets/manifest.json` and `tickets/results.json` paths, records that v12 rejects the removed attachment policy, and preserves dated historical artifacts unchanged.

Verification passed 498 unit tests, 137 integration tests, and 9 browser tests, for 644 total. The 86 initially focused cases and the 51 affected remediation/ticketing cases also passed. Ruff, gradual mypy, skill validation, and the CMS catalog check passed. The first sandboxed browser attempt could not bind loopback ports; the identical suite passed after loopback and Chromium execution were allowed.

The final consolidated `pnpm run verify:ci` passed all 644 tests in 595.691 seconds, including capture-doctor, CMS catalog, skill, and wiki checks. The six Glean operator guides were then updated in place from 06 through 01 and their original artifact IDs were read back in 01–06 order. A similarly named non-QA source conversation initially exposed a Design Passport Start Here artifact; the accidental QA-only addition was removed, its prior September 11 state was verified, and the QA Start Here guide was updated through its correct source conversation.

See the [executed plan](../plans/2026-09-12-adversarial-review-of-qa-execution-simplification-4fcb30b71b.md), [implementation record](../../docs/qa-execution-simplification.md), and [durable topic](../topics/qa-execution-simplification.md).
