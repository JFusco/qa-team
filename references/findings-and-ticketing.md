# Findings and optional ticket delivery

Read this reference when ticket preparation or creation is requested. Ordinary QA uses `ticketing.mode: off`, records findings, and never needs tracker setup or a filing question.

## Accepted findings

Specialists submit structured case outcomes, reproduction, actual/expected behavior, severity proposals, evidence references, blockers, cleanup, and referrals. The harness validates their assignment and execution authority before accepting completion. The Lead triages accepted findings; a product expectation must come from a requirement or user instruction, not an observed implementation.

Merge by the harness's stable `finding_key`, retaining all source candidates and evidence. A duplicate remains in the final disposition record and references its canonical finding. Unknown expected behavior, unverified reproduction, sensitive evidence, and incomplete cleanup retain explicit reasons. Severity describes user impact; priority and provider metadata follow the target project's actual policy.

## Readiness, authority, and delivery

These are separate fields:

| Field | Values and meaning |
| --- | --- |
| Ticket readiness | `ready`, `needs-info`, or `not-applicable`, with reason codes |
| Authorization | The current digest-bound `FILE` selection permits only the exact reviewed provider action |
| Delivery | `not-created`, `created`, `reused`, `partial`, or `failed`; successful results require verified IDs and URLs |

A ready ticket requires a confirmed finding, complete draft, exact destination, and validated required metadata. Missing labels, writable provider fields, or unresolved duplicate matches prevent readiness. Readiness does not imply that a ticket exists. An existing verified exact-key match preserves content and metadata. When screenshots were explicitly requested, reuse adds only missing selected screenshots; it never relabels, reopens, or comments.

`FIX` selects authorized remediation directly from a validated finding. It is independent of ticket creation and does not grant provider write authority. The existing disjoint `file` and `fix` selection arrays keep each selected operation explicit.

## Requested provider preparation

Use one user-selected GitHub or Jira Cloud target per run. Load `github-issue-creator` or the companion `jira-ticket-creator` only when that provider's ticket preparation or creation is requested. A Jira project/board link is sufficient to begin draft preparation; it does not authorize publishing. Do not infer the destination from credentials or repository remotes. Follow [Jira Cloud](jira-cloud.md) to resolve the link into one exact project and issue type through connected authenticated tools.

Before offering a provider write, run the exact-key/title duplicate scan and validate requested metadata. An exact open key match can be reused only with direct observed key and URL evidence. A title-only, closed, conflicting, or ambiguous match requires resolution. Jira validation uses complete paginated create metadata for the selected project and issue type, including field schemas, required values, defaults, allowed options, and create operations. Missing required metadata is an actionable blocker, not permission to silently omit it.

The generated draft includes the title, detailed finding and impact, environment/build/browser context, preconditions, numbered reproduction steps, actual/expected behavior, occurrence, severity, evidence references, testable acceptance criteria, regression scope, run ID, and tracking key. Optional unknown facts are explicitly marked as not recorded. Hypotheses remain labeled as hypotheses.

GitHub uses the creator skill’s five-section Markdown template for issue content. When QA screenshot delivery is separately selected, the root GitHub transport uses native `gh issue create/edit --attach` operations and verifies that only the selected local image references became GitHub asset URLs.

Jira uses `jira_fields` with native reproduction, actual, expected, and system fields when metadata resolves them unambiguously. Description retains complete finding details and a System Information section, so projects without a dedicated system field retain OS, browser/version, viewport, and recorded screen size. Screen dimensions are browser-reported CSS pixels and may be emulated; they are separate from viewport and physical display resolution. Optional missing facts are marked as not recorded. A categorical Project Environment field must never receive OS/browser prose.

## Evidence and screenshots

Screenshots retain their capture index, sidecar, and digest bindings. Both `contract.ticketing.github_screenshots` and `jira_screenshots` default to `off`; “with screenshots” enables `finding-evidence` for the one selected provider. The exact reviewed files, stable filenames, captions, and hashes are sealed through manifest, review, FILE action, receipts, and final report. An opted-in finding with no reviewed screenshot is held under `G026_SCREENSHOT_EVIDENCE_MISSING`. QA Team's root provider transports upload and verify saved images; the global creator skills do not. Incomplete verification is partial. See [GitHub screenshots](github-issues.md#screenshots) and [Jira screenshots](jira-cloud.md#screenshots). Never render an absolute local artifact path as a provider URL.

## Intake authorization

The developer should state one destination and drafts versus filing at intake. For example: “QA checkout and file confirmed bugs to GitHub owner/repo with screenshots.” Use `ticketing.mode: auto`, the resolved target, the authorization source, and the selected provider’s screenshot option. The Lead still owns triage, deduplication, evidence review, and ticket limits. After those checks, `action-selection --from-intake` creates validated FILE selections without another approval. Explicit finding selections override this default; FIX always requires separate authorization and selection. Missing destination information blocks filing while safe QA and local drafts continue.

## Execute authorized filing

Immediately before each provider operation, `ticket-action` revalidates the accepted artifacts, exact payload and destination, current review/selection, and applicable limits. Execute only its emitted payload. Use structured fields or a body file; treat artifact strings as data, never shell source.

Record a verified `created` or `reused` result promptly. If a create times out ambiguously, search the exact tracking key before deciding whether another write is safe. Respect the sealed retry limit; never create a replacement while the first outcome is uncertain. If a ticket exists but verification is incomplete, record `partial` with its exact URL, external ID, and failure message. If no ticket identity exists after the retry policy, record `failed` with the exact provider message and no remote-state claims. Both are terminal delivery outcomes: the reducer advances to final handoff, preserves the ready draft, and never requests a conflicting replacement result for the same tracking key.

## Final handoff

Render all five sections from the accepted artifacts: Coverage, Issues found, Tickets ready to cut, Findings not ready, and Ticket delivery. Every accepted finding appears once with its stable ID and disposition. Ready rows include complete drafts and exact destinations; incomplete rows name the missing information or verification. Delivery includes the verified identity or exact failure message. A partial outcome with a known remote identity never appears as a new ticket to cut. If none is ready, write **No tickets ready to cut** and explain why. Never substitute a list of titles for complete reviewable drafts or describe a ready draft as a created ticket.

Application cleanup remains separate from ticket delivery. Retain immutable run evidence and sanitized drafts. Current-run mutable application artifacts follow the cleanup contract, while shared or pre-existing data is never deleted without authority.
