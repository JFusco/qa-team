---
slug: jira-ticket-delivery
---
# Jira ticket delivery

QA Team supports one Jira Cloud destination selected through a project or board link. Ordinary QA retains ticketing off; a supplied Jira destination starts draft preparation, and the current digest-bound `FILE` selection authorizes filing. Explicit upfront filing authorization derives that selection after readiness and ticket limits without another approval pause. The standalone `jira-ticket-creator` skill also accepts direct draft/create requests independently of the QA harness.

The maintained skill source lives in `skills/jira-ticket-creator` in the QA Team checkout. The user's `~/.agents/skills/jira-ticket-creator` symlink points there; their Codex and Claude skills roots share `.agents`, so the same installation serves both. This keeps the global instructions versioned with their QA integration while leaving standalone operation independent of QA code and artifacts. Authenticated Atlassian tools supply ticket operations. Optional QA-only attachment credentials and transport code belong to the root harness rather than the global skill.

The pure Jira adapter resolves complete exported create metadata into a validated target. Cloud ID plus project ID define tracking identity, making equivalent project and board links idempotent. A board is context, not the creation destination. Board-only ambiguity requires a selected project; a link that explicitly identifies the project can proceed with that verified project and separately checked backlog visibility.

Steps to Reproduce, Actual Results, Expected Results, and System Information are a project-neutral Bug contract. For every selected project, their actual writable IDs, schemas, and operations are rediscovered from that project's current Bug create metadata. No customer fixture, project allowlist, or prior issue supplies field authority. Duplicate names require exact IDs; unsupported schemas and missing required values prevent filing. Textarea custom fields use ADF. Project Environment is a categorical option and never receives OS/browser prose. Description retains complete finding context, acceptance criteria, evidence references, and System Information even when native fields also exist. Optional browser-reported screen dimensions are distinct from viewport and physical display resolution; unknown optional facts remain not recorded.

Ticket formatting is deterministic through `jira-ticket-v1`: opening description text and impact followed by seven fixed headings, bold labels, real ordered reproduction lists, observation/evidence bullets, and separate system-information rows. Jira supplies the Description field label; the body must not repeat it as a heading. The standalone skill contains the only formatter source at `skills/jira-ticket-creator/scripts/jira_format.py`; the harness imports a relative symlink to it. A copied standalone skill runs without QA code. QA projects structured facts into that content contract and derives its Markdown preview from the resulting ADF. Native rich-text fields reuse the exact corresponding section content, while native string fields receive readable plain text. Identical facts produce identical output bytes; browser profiles sort by ID, while reproduction and observation order is preserved. Unknown fields are rejected, and missing facts remain `Not recorded`.

An explicit existing-ticket formatting request authorizes an in-place edit of the requested rich-text fields and native counterparts. It starts with a fresh read, preserves content and metadata, detects concurrent changes immediately before editing, and verifies saved rich-text structure and unchanged metadata afterward. This is separate from read-only duplicate reuse and does not rewrite a creation receipt. Formatting changes to pending QA drafts require regeneration and a current selection before filing.

`jira_fields` is sealed through manifest, review, selection, ticket action, and receipt. The creator preserves the payload, uses metadata-verified key/name selectors when the connector requires them, and verifies saved numeric identities. Current Rovo accepts `contentFormat: adf`, custom fields in `additional_fields`, and `responseContentFormat: adf`. Custom fields must be explicitly requested on read-back. Jira create metadata may expose `issuetype.operations: []`; the adapter accepts the selector only when its ID is in the allowed issue types. Other fields still require a create `set` operation.

Searches use a deterministic tracking label and exact Description marker, with a separate title-candidate search. Open exact-key matches satisfying requested labels preserve their issue fields and metadata; an explicit selected screenshot bundle additionally authorizes attachment uploads; title-only, closed, and ambiguous matches are held. An uncertain create is never repeated merely because search indexing has not yet returned it. Known partial identities remain recorded, and no replacement ticket is created. Receipts retain issue key, numeric issue ID, canonical URL, and per-field read-back digests for creation.

The prior CEC verification is historical acceptance evidence only. It used one explicitly synthetic retained mock to exercise live metadata discovery, native reproduction/actual/expected fields, Project Environment, Description system context, exact field read-back, and duplicate reuse. Its project and field IDs are never operational inputs for later tickets. Detailed outcomes belong in the dated journal; it does not represent a real application defect or a browser QA run.

Screenshot delivery is opt-in through `contract.ticketing.jira_screenshots: finding-evidence`
for a resolved Jira target; the default is off. Capture-bound filenames, source hashes,
review status, paths, and captions form `jira_attachments` in the manifest, developer
review, and FILE action. A selected reuse can upload that exact bundle while preserving
the existing issue fields. GitHub has the equivalent explicit screenshot opt-in; Azure Boards is no longer a ticket destination.

The screenshot helper is maintained by the root QA harness in
`jira_attachment_files.py`. It stages byte-identical
PNG/JPEG/WebP images with deterministic evidence/hash filenames, checks signatures and size,
and confines QA sources to their artifacts root. Description references filenames and
captions under Evidence; the Jira Attachments area supplies native previews. No local path
or invented ADF media identity is published as an attachment.

Uploads use the root QA transport, `jira_attachment_api.py` and
`jira_attachment_transport.py`, with same-site Jira API credentials read from the process environment. The QA command
`jira-upload-screenshots` revalidates current plan/ledger/scan/manifest/selection/action
authority and the exact screenshot bundle before invoking that transport. Network and
authentication code remain isolated to this QA-only boundary. No browser or upload MCP tool is needed;
those transports remain explicitly selected alternatives. The current Verndale MCP
connection did not expose an upload tool, and native Chrome upload was verified before
the user requested this API path.

API uploads verify account, exact issue/project/type identity, tracking marker, open
state, labels, permissions, attachment settings, and size limit. Prepared bytes are
rechecked before POST. A durable issue-bound `jira-api-upload-v2` state file retains the exact file descriptors and records each attempt
before sending and serializes invocations using that path. Repeated successful calls
reuse saved attachment IDs; uncertain or accepted-but-unverified uploads remain held
across restarts. Operators must reuse the state path rather than deleting it or creating
a fresh one to bypass a hold. Different state files cannot ensure global idempotency.
Exact filename/size/type reconciliation records numeric attachment IDs and skips existing
uploads; conflicts or uncertain writes stay held for reconciliation.
Local hashes verify source bytes. Remote proof is Jira metadata verification, not a
downloaded-byte hash. Every selected screenshot requires `jira_attachment_receipts` before
creation or reuse can be recorded successful; incomplete uploads retain a partial issue.

See [Jira Cloud operator guidance](../../references/jira-cloud.md), the [global creator](../../skills/jira-ticket-creator/SKILL.md), [QA architecture](qa-team-architecture.md), and [GitHub issue JFusco/qa-team#45](https://github.com/JFusco/qa-team/issues/45).

The [2026-09-12 GitHub/Jira acceptance](../../docs/github-jira-ticketing-verification.md) created CEC-7 through the sealed QA-to-creator handoff, verified native fields and two real browser screenshots, repeated reconciliation without duplicates, and confirmed board 9121 backlog visibility with Sprint unset. A changed bundle may add reviewed images while retaining all previously selected file descriptors and upload progress. The earlier state version is rejected for unfinished delivery.
