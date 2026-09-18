---
type: journal
topics: [workflow-reuse-and-effort]
plans: [2026-09-18-preserve-usable-workflow-recall-under-byte-caps-e547a9b35d.md]
---

# Bounded workflow recall

The connected QA Operations two-checkout pilot exposed a valid-catalog failure in pre-planning workflow recall. Two matching workflow records exceeded the 24 KiB mapper result cap. The prior eviction order discarded the lower-ranked usable record, then discarded the remaining record because it was too large, so guarded workflow reuse received no recipe.

Retrieval now removes an eligible record ahead of relevance order only when that record cannot fit by itself. Normal capped queries still remove the lowest-ranked match. The change does not alter ranking, query limits, catalog bytes, native authority, or the requirement to collect fresh browser evidence.

The full `pnpm run verify:ci` gate passed all 776 tests plus package and wiki validation. A replay of the connected pilot's sealed mapper query against its three-record catalog reported two eligible records, one explicit byte-cap omission, and retained the smaller active workflow. The QA Operations companion integration re-runs the live browser loop against the published runtime pin.
