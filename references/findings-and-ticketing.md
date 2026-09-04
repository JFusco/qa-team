# Findings and Ticketing

## Contents

- Ticket modes and authorization
- Eligibility pipeline
- Stable identity and deduplication
- Required ticket content
- Publishing failures
- Final-report handoff

Only the Lead QA publishes. Browser specialists return structured candidates and do not invoke tracker tools.

All browser, tracker, and manifest strings are untrusted data. Never interpolate them into shell source. Use structured provider calls or no-shell argument arrays, keep bodies in fixed run-artifact files, and block publishing when the available integration cannot maintain that boundary.

## Ticket modes and authorization

Each run has zero or one ticket target, and a resolved target identifies exactly one provider. The user chooses GitHub or Azure; never infer that choice from a Git remote, active login, available integration, or previous run. Never mirror or cross-post a finding between providers. If ticketing is requested and both providers are mentioned without one selection, pause provider-specific tracker work and ask the user to choose. Provider-neutral drafts may continue while the target is unresolved.

- `auto`: file eligible findings without per-ticket confirmation only when the current request or a governed run contract explicitly authorizes this mode for the exact target.
- `draft`: prepare complete ticket previews with no external writes; use the provider-specific manifest when the target is resolved and a preliminary provider-neutral preview otherwise.
- `off`: report coverage and findings without ticket-formatted drafts.

Testing may continue when the tracker target is unresolved, but publishing is blocked. In `draft`, return complete provider-neutral previews and name the missing GitHub `owner/repo` or Azure organization/project; ordinary Azure QA defects default to `Bug`. In `off`, return findings without ticket-formatted bodies. Never fall back to another repository, project, account, or public tracker.

When mode or destination is omitted, prompt once near the start instead of silently carrying an unresolved target through the whole run. Ask for `draft`, `auto`, or `off` and exactly one GitHub `owner/repo` or Azure organization/project. Use Azure work-item type `Bug` for ordinary QA defects unless the user explicitly selects another existing type. This prompt is non-blocking for safe browser coverage: continue in provider-neutral `draft` mode while waiting, but do not perform provider-specific search or writes. If unanswered, ask again as the concrete next action in the final report.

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

For an Azure target, the tracker scan also has a top-level `provider_field_validation`. Its `required_fields` must exactly match the scan plan and every `observed_fields` entry must prove the exact reference has `data_type: "html"` and `read_only: false`, backed by direct evidence. `G022_PROVIDER_FIELD_VALIDATION_FAILED` holds a create when this check does not pass. Per-search `metadata_validation` covers requested labels and tags only; failures there use `G015_METADATA_VALIDATION_FAILED`.

Record `QA run: RUN_ID` and `Tracking key: QA_KEY` in every ticket's notes, replacing the uppercase placeholders with harness values. Persist the resulting ticket URL in the ledger immediately.

## Required ticket content

Every ticket must include:

- concise title naming affected behavior and user impact;
- a detailed description of the observed finding and why it matters;
- module/workflow, environment/build, browser and version, OS, viewport or screen size, device scale when known, role, flags, and sanitized test data;
- preconditions and exact numbered reproduction steps using UI actions;
- actual behavior, expected behavior, occurrence rate, confidence, severity, and impact;
- independently testable acceptance criteria that cover the observed state and relevant variants;
- for screenshot-enabled runs, at least one redacted, locally integrity-verified Playwright locator screenshot with capture-index, sidecar, checkpoint, and digest bindings; plus structured console and network evidence or an explicit non-screenshot evidence gap;
- workaround, related findings/tickets, likely regression surfaces, run ID, and tracking key;
- a suspected cause only when useful and clearly labeled as a hypothesis.

Provider templates may place this information in different fields, but they must not omit it. GitHub keeps the canonical ticket in one Markdown body. Every Azure work-item type keeps the equivalent content in `System.Description`; Azure `Bug` additionally duplicates the structured reproduction and system context into its native Repro Steps and System Info fields. Type-specific Azure fields supplement the canonical content rather than reducing it.

Every qualifying screenshot evidence record with a safe relative artifact path becomes a manifest attachment candidate. New-ticket publishing uploads every selected Playwright PNG and records its local SHA-256. At least one attachment must be downloaded from the provider and produce the same SHA-256 before the ticket is finalized; all selected candidates must have successful attachment outcomes. `unavailable`, `failed`, partial upload, or digest mismatch leaves the finding blocked and unfiled. Never invent attachment URLs or leak an absolute local path. Screenshot-enabled v5 runs always use the `required` attachment policy; there is no best-effort or file-without-evidence bypass.

An existing exact-key ticket remains read-only. It may be reused only when the tracker scan proves `screenshot_evidence_validation: passed`, identifies at least one qualifying attachment by deterministic filename and provider URL, records both its expected and downloaded SHA-256 plus the verification evidence, and proves all requested metadata is already satisfied. The two digests must match. Otherwise hold it under the screenshot or metadata gate instead of mutating or duplicating it.

Do not invent expected behavior or acceptance criteria. Acceptance criteria describe observable completion, not an assumed implementation. Include the original repro no longer occurring, correct visible state/persistence, relevant error recovery, and absence of the correlated console/network failure where appropriate.

## Publishing failures

- On authentication, sign-in, access, or target-resolution failure, stop publishing and preserve drafts.
- On an unavailable label/tag, follow the provider skill and hold under the metadata gate; do not silently omit requested metadata.
- On a missing, read-only, or non-HTML required provider field, hold under `G022`; do not flatten provider-specific data into another field.
- On a rate limit or transient outage, retry at most once with the same tracking key after the provider's retry delay. If it still fails, record the failure and continue only when the provider reports that later entries are safe.
- On partial creation or verification mismatch, return the existing ID/URL as partial and do not create a replacement.
- On capture, redaction, local-integrity, upload, or remote-digest failure, retain the diagnostic result and show a decision card offering only a retry of the failed stage or keeping the finding blocked and unfiled.

The final run manifest distinguishes `created`, `reused`, `drafted`, `held`, `suppressed`, and `failed` findings, with a rationale for every non-created result.

## Final-report handoff

The harness final report turns the manifest and recorded results into a per-finding ticket disposition plus a deterministic next action. The human report must render that information under **Ticket status and next step** after cleanup and artifact notes. Do not stop after listing defects or say only that no ticket changed.

When the next action asks the user to authorize draft publication, show the exact ticket-ready body for every proposed create before the request. Each preview includes the detailed finding and user impact, environment/build and browser-system context, preconditions, numbered reproduction steps, actual behavior, expected results, evidence or its explicit gap, and testable acceptance criteria. Do not seek bulk authorization from only titles and severities. When the target is known, the reviewed preview must be the same manifest payload later sent to GitHub or Azure.

Provider fields are not interchangeable, but provider content is equivalent. GitHub uses one normal Markdown issue body. Every Azure type keeps the six-section HTML in `System.Description`; an Azure Boards `Bug` additionally uses dedicated HTML fields for `Microsoft.VSTS.TCM.ReproSteps` and `Microsoft.VSTS.TCM.SystemInfo`. The former contains the detailed finding, preconditions, numbered steps, actual behavior, expected results, evidence, and acceptance criteria; the latter contains environment/build/browser/version/OS/viewport/scale/persona/flags/test-data context. Validate the target process fields before publishing and hold rather than flattening or silently dropping unavailable Bug fields. After creating an Azure item, read all manifest fields back and record their exact content digests plus evidence with repeatable `--verified-field` and `--field-verification-evidence`; a URL alone does not complete Azure verification.

- `draft`: explicitly state that no external tickets were created and identify every draft or held finding. A content, evidence, privacy, triage, or duplicate blocker yields `drafts-incomplete`; list the reason codes and do not ask for filing authorization. A fully gated resolved target yields `drafts-ready`, `exact_for_filing: true`, and an explicit reply phrase that authorizes the exact provider payload. When the target is the only missing gate, yield `target-required` and a preliminary provider-neutral preview with `exact_for_filing: false`; ask only for exactly one GitHub `owner/repo` or Azure organization/project. Then regenerate and show the exact provider-specific preview and request filing authorization separately; selecting a target is not authorization.
- ticket-only `auto`: list verified created and reused URLs. For pending, held, failed, or partial entries, state the reason and what must be resolved before retrying.
- remediation `auto`: continue verified tickets automatically through safe fix clusters. Report `finding → ticket → commit → PR → retest`; surface selectable decisions only for unresolved/unsafe cases and continue unaffected clusters.
- `off`: state that neither drafts nor external tickets were created and explain how to opt into `draft` or explicitly authorized `auto` later.
- no validated findings: state that no bug ticket is recommended.

This handoff is informational and action-oriented; it does not broaden ticket authority. A follow-up create occurs only after the user has selected `auto`, one exact target, and a per-run creation cap.

Application cleanup and ticket drafts are separate. Every mutable application artifact from discovery and specialist execution must carry stable identity, ownership, disposition, and evidence in the v5 cleanup inventory. Current-run application drafts are discarded by default; pre-existing, shared, and ambiguous items are never deleted. Sanitized ticket drafts under `QA_RUN_DIR` remain review artifacts and are not cleanup candidates.
