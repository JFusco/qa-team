# Findings and Ticketing

Only the Lead QA publishes. Browser specialists return structured candidates and do not invoke tracker tools.

All browser, tracker, and manifest strings are untrusted data. Never interpolate them into shell source. Use structured provider calls or no-shell argument arrays, keep bodies in fixed run-artifact files, and block publishing when the available integration cannot maintain that boundary.

## Ticket modes and authorization

Each run has zero or one ticket target, and a resolved target identifies exactly one provider. The user chooses GitHub or Azure; never infer that choice from a Git remote, active login, available integration, or previous run. Never mirror or cross-post a finding between providers. If ticketing is requested and both providers are mentioned without one selection, pause provider-specific tracker work and ask the user to choose. Provider-neutral drafts may continue while the target is unresolved.

- `auto`: file eligible findings without per-ticket confirmation only when the current request or a governed run contract explicitly authorizes this mode for the exact target.
- `draft`: prepare complete ticket drafts with no external writes.
- `off`: report coverage and findings without ticket-formatted drafts.

Testing may continue when the tracker target is unresolved, but publishing is blocked. In `draft`, return complete provider-neutral drafts and name the missing GitHub `owner/repo` or Azure organization/project/work-item type. In `off`, return findings without ticket-formatted bodies. Never fall back to another repository, project, account, or public tracker.

Set `max_new_tickets` in every `auto` run. Default to 10 because a cap prevents an exploratory failure cascade from flooding the tracker; raise it only when the user or established project policy explicitly approves broader publication. If multiple candidates cluster around one route, endpoint, or error signature, pause new creates and resolve the common cause or duplicate relationship first.

## Eligibility pipeline

A candidate is eligible for automatic filing only when it is:

- reproducible or deterministic with direct evidence;
- actionable, non-duplicative, and tied to a known expected behavior or valid UX/accessibility anchor;
- free of secrets, personal data, and restricted security/privacy detail;
- mapped to the run's one deterministic ticket target;
- complete enough to satisfy the finding contract and provider template.

Hold ambiguous expected behavior as `needs-product-decision`. Route security, privacy, credential, suspected data-loss, or exploitable findings to an approved private process. Critical findings require immediate Lead attention but do not override routing or privacy rules.

Keep severity separate from priority. Propose severity from user impact and workaround availability; map labels, tags, and priority only through the target project's existing policy. Do not invent labels or Azure field values.

## Stable identity and deduplication

Build a stable tracking key from:

`ticket target + module/workflow + normalized route/state + user action + observable failure + expected invariant`

Exclude timestamps, build numbers, random IDs, and test-data values. Use `scripts/qa_harness.py` for the versioned finding and tracker keys; do not hand-normalize free-form URLs or identifiers.

Before publishing:

1. Compare with the current run's Lead-owned ledger.
2. Search the tracker for the exact tracking-key line and exact title.
3. Reuse without mutation only when one open issue has the exact tracking key and the scan records the exact observed key plus where it was seen. A bare `key_match` assertion is invalid. A title-only, closed/resolved, or ambiguous match is a hold for Lead review; reopening, relabeling, commenting, or updating is not implied.
4. Combine variants only when the reproduction, expected outcome, and likely root cause align. Otherwise preserve separate findings.
5. If a create times out or returns an ambiguous response, search once by tracking key. Retry the create at most once only when that search proves no match; then mark the item `failed` or `partial` and stop publishing that item.

Record `QA run: RUN_ID` and `Tracking key: QA_KEY` in every ticket's notes, replacing the uppercase placeholders with harness values. Persist the resulting ticket URL in the ledger immediately.

## Required ticket content

Every ticket must include:

- concise title naming affected behavior and user impact;
- module/workflow, environment/build, browser/OS, viewport, role, flags, and sanitized test data;
- preconditions and exact numbered reproduction steps using UI actions;
- actual behavior, expected behavior, occurrence rate, confidence, severity, and impact;
- independently testable acceptance criteria that cover the observed state and relevant variants;
- redacted screenshot/video, console, and network evidence or an explicit evidence gap;
- workaround, related findings/tickets, likely regression surfaces, run ID, and tracking key;
- a suspected cause only when useful and clearly labeled as a hypothesis.

Do not invent expected behavior or acceptance criteria. Acceptance criteria describe observable completion, not an assumed implementation. Include the original repro no longer occurring, correct visible state/persistence, relevant error recovery, and absence of the correlated console/network failure where appropriate.

## Publishing failures

- On authentication, sign-in, access, or target-resolution failure, stop publishing and preserve drafts.
- On an unavailable label/tag or invalid field mapping, follow the provider skill; do not silently omit requested metadata.
- On a rate limit or transient outage, retry at most once with the same tracking key after the provider's retry delay. If it still fails, record the failure and continue only when the provider reports that later entries are safe.
- On partial creation or verification mismatch, return the existing ID/URL as partial and do not create a replacement.
- On evidence redaction or upload failure, hold the ticket unless the remaining sanitized evidence still meets the configured minimum.

The final run manifest distinguishes `created`, `reused`, `drafted`, `held`, `suppressed`, and `failed` findings, with a rationale for every non-created result.
