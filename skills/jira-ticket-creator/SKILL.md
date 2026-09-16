---
name: jira-ticket-creator
description: Draft, create, or reformat Jira Cloud tickets with a deterministic template, discovered fields, and saved-content verification. Use for direct Jira requests or an explicitly authorized exact ticket payload from any calling workflow.
---

# Jira Ticket Creator

Create actionable Jira Cloud tickets using the selected project's actual fields.
Work directly from the user's request by default. A calling workflow may optionally
supply an exact payload and narrower authority, but ordinary Jira work requires no
run directory or external orchestration artifact.

## Resolve the request and connection

- A draft request prepares content. An explicit create/open/file request authorizes
  that ticket once required facts are resolved; do not ask for approval again.
  A destination link alone is not a creation request.
- An explicit request to reformat an existing ticket authorizes that ticket's
  formatting edit. Follow the existing-ticket workflow below; do not create a copy.
- Treat caller-supplied constraints as optional and additive. When a caller
  explicitly authorizes a mutation and supplies exact fields,
  preserve that payload and scope. Otherwise use the ordinary direct-request flow.
  Never look for an approval record, selection file, tracking key, or run artifact
  unless the current request actually supplies one.
- Use connected authenticated Atlassian/Jira tools. Discover their current schemas;
  tool names and content formats vary between connector versions. If available,
  use `discover` and `executeRead`/`executeWrite` to access deferred tools.
  This skill supplies no credentials. If required capabilities are absent, retain
  the draft and name them.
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

For every Bug, retain description and impact, preconditions, numbered steps,
current behavior, expected behavior, acceptance criteria, reviewed-safe evidence,
and system information. These meanings belong to the Bug type across projects;
they are not a customer or project profile. Discover the selected project's current
Bug create metadata and map dedicated reproduction, actual-result,
expected-result, and system-information fields by meaning and schema. Never reuse
field IDs from another project or a previous ticket. Keep the complete ticket
understandable in Description too. If a requested dedicated field is unavailable
or ambiguous in current metadata, resolve that discrepancy before filing rather
than quietly dropping the mapping.

Put known OS/release, browser/version, viewport, screen dimensions, scale,
environment/build, and relevant persona information in the system-information
field, or a **System Information** section in Description. A deployment-environment
dropdown is not a system-information text field. Distinguish viewport from
browser-reported screen size in CSS pixels (which may be emulated), configured
profiles from observed runtime values, and kernel release from OS marketing version.
Missing facts are `Not recorded`; never copy example runtime values as observations.

## Render Bug content deterministically

Read [the deterministic Bug formatting contract](references/ticket-format.md). For
Bug drafts and creates without an exact pre-rendered payload, put the resolved facts
into its content JSON and run the bundled `scripts/jira_format.py`. Use its ADF
Description, native-field documents, and matching preview verbatim. Do not
improvise headings, bold labels, list styles, or section order. The helper works
without a Jira connection or another workflow.

Start directly with the description text and impact; Jira already supplies the
Description field label, so never add another Description heading in its body.
Follow with the same seven named sections, real numbered reproduction steps,
bulleted observations and evidence, and bold system-information labels. Keep
unknown values as `Not recorded`. For a non-defect section that does not apply,
use an explicit `Not applicable` with the factual reason; never invent a defect.
The formatter sorts browser profiles by ID, preserves meaningful list order,
and has no time-dependent or random output. Its format version stays local and
is not an extra Jira field.

For tasks, stories, and other non-defect types, use concise type-appropriate content
and the target project's discovered fields instead of forcing the Bug template.
Use the formatter only when the user explicitly asks for that structure. Do not
invent a reproduction, requirement, owner, priority, or root cause. Preserve project
defaults unless the request or established policy supplies a value.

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
  and requested metadata. Ordinary reuse is read-only; do not change an existing
  ticket's fields or labels merely to make it satisfy a new payload.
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

## Honor optional exact inputs

When a caller supplies an explicitly authorized exact ticket payload, use its
project, issue type, summary, ADF/native fields, labels, and tracking key without
reformatting or filling in defaults. Verify destination metadata
and provider capabilities, but do not mutate caller-owned content to make it fit.
If Jira requires a different representation or the exact payload is stale, return
the conflict and ask the caller for a replacement payload.

This mode is optional. A normal user request is complete authority for the specific
draft, create, or reformat operation it explicitly asks for once the
required destination and facts are resolved. Do not impose another workflow's
approval vocabulary or artifact requirements on direct use.

This skill does not upload attachments. Preserve attachments already present when
reformatting a ticket, but do not add, replace, or delete them. When a request
requires an attachment, do not silently omit it; report the boundary and ask
whether the user wants the supported ticket-only operation.
