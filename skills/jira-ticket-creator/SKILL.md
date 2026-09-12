---
name: jira-ticket-creator
description: Draft, create, reformat, or attach screenshots to Jira Cloud tickets with a deterministic template, discovered fields, and saved-content verification. Use for standalone Jira requests or QA Team's selected Jira filing actions.
---

# Jira Ticket Creator

Create actionable Jira Cloud tickets using the selected project's actual fields.
Work standalone from the user's request, or publish an exact payload supplied by
QA Team. This skill does not require QA Team code for standalone use.

## Resolve the request and connection

- A draft request prepares content. An explicit create/open/file request authorizes
  that ticket once required facts are resolved; do not ask for approval again.
  A destination link alone is not a creation request.
- An explicit request to reformat an existing ticket authorizes that ticket's
  formatting edit. Follow the existing-ticket workflow below; do not create a copy.
- Use connected authenticated Atlassian/Jira tools. Discover their current schemas;
  tool names and content formats vary between connector versions. If available,
  use `discover` and `executeRead`/`executeWrite` to access deferred tools.
  For screenshots, the bundled REST uploader can use the user's configured Jira
  API credentials without a browser or upload MCP tool. This skill supplies no
  credentials. If required capabilities are absent, retain the draft and name them.
- Resolve the supplied HTTPS Jira Cloud site against accessible resources, then
  resolve the exact project and issue type. Defects use the project's Bug type.
  Other requests use the appropriate available type and type-appropriate facts.
- A board is a filtered view, not a creation destination. Read its configuration
  and filter. A project explicitly named in the link identifies the requested
  destination; verify it against metadata. If a board-only link does not identify
  exactly one project, ask for the project. Board location alone is insufficient.

## Discover and populate fields

Read [field mapping](references/field-mapping.md) for project/issue-type metadata,
content formats, and verification. Complete every page of create metadata before
declaring the payload ready. Resolve required custom values and validate options.
Field names are clues; actual field IDs, types, and writable operations are authority.

For Bugs, retain description and impact, preconditions, numbered steps, current
behavior, expected behavior, acceptance criteria, and reviewed-safe evidence.
Use dedicated reproduction, actual-result, and expected-result fields when
available. Keep the complete ticket understandable in Description too. If a user
requires a dedicated field that is unavailable or ambiguous, resolve that decision
before filing rather than quietly dropping the mapping.

Put known OS/release, browser/version, viewport, screen dimensions, scale,
environment/build, and relevant persona information in the system-information
field, or a **System Information** section in Description. A deployment-environment
dropdown is not a system-information text field. Distinguish viewport from
browser-reported screen size in CSS pixels (which may be emulated), configured
profiles from observed runtime values, and kernel release from OS marketing version.
Missing facts are `Not recorded`; never copy example runtime values as observations.

## Render the fixed template

Read [the deterministic formatting contract](references/ticket-format.md). For
standalone drafts and creates, put the resolved facts into its content JSON and
run the bundled `scripts/jira_format.py`. Use its ADF Description, native-field
documents, and matching preview verbatim. Do not improvise headings, bold labels,
list styles, or section order. The helper works without QA Team or a Jira connection.

Start directly with the description text and impact; Jira already supplies the
Description field label, so never add another Description heading in its body.
Follow with the same seven named sections, real numbered reproduction steps,
bulleted observations and evidence, and bold system-information labels. Keep
unknown values as `Not recorded`. For a non-defect section that does not apply,
use an explicit `Not applicable` with the factual reason; never invent a defect.
The formatter sorts browser profiles by ID, preserves meaningful list order,
and has no time-dependent or random output. Its format version stays local and
is not an extra Jira field.

Use concise type-appropriate content for tasks, stories, and other work types.
Do not invent a reproduction, requirement, owner, priority, or root cause.
Preserve project defaults unless the request or established policy supplies a value.

## Reformat an existing ticket

Read its current rich-text fields and identity through the connector first.
Preserve all facts, evidence, links, and attachments while projecting the content
into the same formatter input. Existing rich nodes such as media, mentions, or
links need lossless handling; do not flatten or discard them to fit the helper.
If such nodes cannot be represented, preserve those original nodes in their
corresponding fixed sections and verify them separately.

Prepare the exact field update and matching preview before writing. Only update
the requested rich-text fields and discovered native counterparts. Re-read before
the edit to detect concurrent content changes. Preserve labels, project/type,
status, priority, assignee, Sprint, and other metadata. Use the connector's edit
operation with ADF, then read all changed fields back and compare their content
and structure. Also check unchanged metadata. Reconcile an uncertain edit by
reading the same ticket; do not retry blindly or create a replacement.

## Search, create, and verify

- Before creating, search the selected project for duplicate candidates and read
  likely matches. A text search hit alone is not an exact match. Reuse only an
  unambiguous matching ticket; hold closed, conflicting, or ambiguous matches.
- If a tracking key is supplied, preserve its exact Description line and tracking
  label. Search label equality, then directly verify the key, destination, state,
  and requested metadata. Ordinary reuse is read-only. A selected screenshot
  bundle separately authorizes uploading those files to the verified issue;
  do not change its fields or labels to make it satisfy a new payload.
- Submit structured fields using the connector's documented interface. Never
  silently substitute Markdown for ADF or omit custom fields because a tool lacks
  support. Keep all requested labels; no field or workflow configuration changes.
- After creation, read the issue by returned ID/key and verify project, issue
  type, title, each written field, requested labels, and canonical browse URL.
  If a board was requested, separately verify filter/backlog visibility.
- If creation times out, reconcile the tracking key and any returned identity.
  Search indexing can lag, so an immediate no-match is not proof that creation
  failed. Do not repeat an uncertain create until its outcome is resolved.
- A known ticket with incomplete verification is `partial`; return its identity
  and exact mismatch. Never create a replacement. A failure with no known identity
  reports the provider error and any remaining uncertainty without claiming success.

Return the verified issue key/link and a short field-verification result. Retain
authorized mock tickets for inspection unless the user asks for cleanup.

## Attach screenshots

When screenshots are requested, read [screenshot delivery](references/screenshots.md).
Accept explicitly supplied files or the QA action's exact `jira_attachments` bundle.
Inspect each image before marking it reviewed-safe; preserve its original bytes.
Use the bundled helper for stable filenames, local staging, and duplicate/metadata
checks. Upload after resolving the saved issue identity with `scripts/jira_upload.py`
and configured Jira API credentials; the QA handoff uses `jira-upload-screenshots`
to revalidate its current FILE authority first. Keep the same durable state file
for retries. Then re-read the
issue's attachments. Requested files that are missing or unverified make delivery
partial, even when ticket creation succeeded. A local path is never an attachment.
If the API route is unavailable, report the missing configuration or permission;
do not silently switch to browser interaction. A discovered upload MCP tool or
browser picker remains an option when the user selects that transport.

## QA Team handoff

When QA Team supplies a selected filing action, read
[the QA handoff](references/qa-team-handoff.md). QA Team owns findings, expectation
evidence, draft selection, and payload authority. Publish its exact selected
`jira_fields`; do not rewrite the content or substitute standalone defaults.
QA Team already uses this same formatter before sealing the draft. Never reformat
a selected action after approval; a formatting change requires regenerated QA
artifacts and a current selection. A separately requested edit of an existing
ticket uses the workflow above and does not rewrite the original creation receipt.

Use [the Verndale CEC reference](references/verndale-cec.md) only for that exact
site/project. It records observed mappings to revalidate, not universal field IDs.
