---
title: Requested GitHub issue assets
topics: [companion-skills-and-evaluations]
issue: 'https://github.com/jfusco/qa-team/issues/156'
issues: ['https://github.com/jfusco/qa-team/issues/156']
---

# Requested GitHub issue assets

[JFusco/qa-team#156](https://github.com/JFusco/qa-team/issues/156) adds explicitly requested asset uploads to the standalone GitHub issue skill. Native gh 2.100.0 exposes supported image/video attachments. General files use the authenticated browser picker; absent tooling retains a downloadable local source with an exact limitation. No generic issue-attachment REST endpoint, alternate public host, release or repository-commit fallback is assumed.

The helper preflights files, stages immutable media privately, records attempts before mutation and edits only a known issue. It keeps the exact existing body and uses local-reference rewriting because native append strips trailing whitespace. Persistent content/target receipts and issue locking prevent replay; unresolved attempts block the next asset. Exact body comparisons reject unrelated concurrent additions and arbitrary hosts with GitHub-looking asset paths. Read-back and downloaded-byte matching are separate from rendered proof, which remains explicitly unchecked without a browser.

Focused mutation tests use a native-CLI fixture, never remote test issues or uploads. Independent review identified lost timeout output and sequential pending-verification gaps; both received focused fixes and tests. Live upload, browser authentication/picker operation, private-download access and image/video rendering remain untested by this delivery. Existing unrelated checkout dirt is outside the change.

See [companion skills and evaluations](../topics/companion-skills-and-evaluations.md) for the durable evidence boundary. The executed plan is recorded in the plan ledger.
