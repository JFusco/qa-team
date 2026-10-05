# Jira Cloud tickets

Read this when a user supplies a Jira project/board link or requests Jira drafts or filing. Load the companion [jira-ticket-creator](https://github.com/JFusco/jira-ticket-creator/blob/main/SKILL.md). QA Team owns findings, field mapping, reviews, and authorization; the creator uses connected authenticated Jira tools for metadata, search, creation, and read-back. The harness never authenticates to Jira.

QA Team-specific handoff rules remain in this adapter rather than the globally installed companion. Jira targeting is project-neutral: resolve the requested project and its current Bug create metadata for every run. Never load a saved customer/project fixture or reuse field IDs from a prior project.

## Contents

- [Resolve the destination](#resolve-the-destination)
- [Map and review fields](#map-and-review-fields)
- [File and verify](#file-and-verify)
- [Screenshots](#screenshots)
- [Direct API command](#direct-api-command)

## Resolve the destination

Accept HTTPS `*.atlassian.net` project links, project board/backlog links, or legacy `RapidBoard.jspa?rapidView=BOARD_ID` board links. A board is a filter, not the create destination. Verify accessible resource, project, and issue type identities. Resolve a board-only link to one project or ask for the chosen project when ambiguous. For a link that explicitly names the project, use that verified project and retain the board as context; if its filter is unavailable, record that limitation and verify actual backlog visibility separately.

Export all pages of project/issue-type create metadata into this connector-normalized bundle:

```json
{
  "complete": true,
  "site_url": "https://example.atlassian.net",
  "cloud_id": "00000000-0000-0000-0000-000000000001",
  "project_id": "10000",
  "project_key": "WEB",
  "issue_type_id": "1",
  "issue_type_name": "Bug",
  "fields": ["complete raw create-field objects, including fieldId, name, required, schema and operations"],
  "board": {"id": "42", "project_keys": ["WEB"]},
  "field_values": {}
}
```

The IDs above illustrate shape, not reusable values. `board` is needed only for board URLs; an empty `project_keys` means scope was unavailable and is accepted only when the URL explicitly identifies the project. Preserve raw metadata evidence and pagination completeness. Use `field_values` for supplied or policy-established required options, represented by verified IDs. Do not guess priority, assignee, Sprint, severity, or required custom-field values. Optional `field_map` overrides select exact IDs by semantic key when names are ambiguous.

```bash
python3 -B scripts/qa_harness.py jira-target \
  --url 'https://example.atlassian.net/jira/software/c/projects/WEB/boards/42/backlog' \
  --metadata /absolute/path/create-metadata.json \
  --out /absolute/path/jira-target.json
```

Use the validated result as `contract.ticketing.target`. A supplied target defaults to `draft` unless filing is also authorized. `source_repository` still identifies the code repository independently.

## Map and review fields

The target stores immutable cloud/project/type IDs, display keys, `field_map`, and `field_values`. Every Bug has the project-neutral semantic keys `steps_to_reproduce`, `actual_behavior`, `expected_behavior`, and `system_information`; their actual writable field IDs and formats come only from the selected project's current Bug metadata. Each mapping uses `{field_id, format}` where format is `adf` or `string`. Exact name aliases can resolve standard names such as Steps to Reproduce, Actual Results, Expected Results, and System Information. Duplicate names require an explicit ID. Textarea custom fields, Description, and Environment use Atlassian Document Format (ADF); a dropdown named Project Environment requires an allowed option ID.

The canonical `jira_fields` payload includes project/type IDs, summary, Description, labels, mapped native fields, and explicit required values. Description retains the complete finding, System Information, evidence references, acceptance criteria, and tracking marker. When screenshot delivery is requested, Evidence includes the selected filenames and captions. Browser profiles optionally include `screen`, `os_release`, `user_agent`, and `system_info_source`; only record observed or supplied facts. Physical monitor resolution must not be inferred from viewport or emulated browser screen dimensions.

The shared [deterministic formatter](https://github.com/JFusco/jira-ticket-creator/blob/main/references/ticket-format.md) starts with description text and impact, followed by seven fixed headings, bold labels, numbered reproduction steps, bulleted observations/evidence, and separate system-information rows. Jira supplies the Description field label; the body does not repeat it. The human Markdown preview is derived from the exact ADF Description. Native fields reuse that same section content. The standalone repository owns the formatter. QA Team imports its own regular vendored file at `scripts/qa_harness_lib/tickets/jira_format.py`; the adjacent pin manifest records upstream commit, format version and SHA-256. Normal skill validation verifies these bytes. Update them with `python3 -B scripts/pin_jira_formatter.py --upstream /absolute/path/jira-ticket-creator --commit EXACT_COMMIT`, then run the required gates. Production does not read the global skill installation. Formatting changes require regenerating and selecting a fresh QA draft; never rewrite a selected payload or original receipt.

`tracker-scan.provider_field_validation` uses the existing required/observed fields and evidence plus Jira-only `metadata_complete: true` and the complete `create_metadata` field array. `passed` requires matching writable schemas and valid fixed values. Incomplete metadata prevents a ready-to-file draft. `scan-plan` emits safely quoted, project-scoped JQL for the tracking-key label and a separate title candidate search. Compare titles directly and inspect the exact Description tracking marker. Reuse requires an unambiguous open exact-key match whose requested labels are already satisfied; title-only, closed, and ambiguous matches remain held.

## File and verify

After the reviewed digest-bound `FILE` selection, regenerate `ticket-action` against current artifacts and pass it to the creator. Its `provider_payload.jira_fields` is the exact create contract. Use a connector that preserves ADF and arbitrary custom fields; an unsupported transport is a blocker, not permission to omit fields. A backlog request leaves Sprint unset. Check actual board visibility after creation without changing its filter.

Read every written field back, plus numeric issue ID and key. Expanded identity/option objects compare by ID; label and option-array order are immaterial. Rich-text content and structure must match. The helper prepares field digests and a normalized result from that exported read-back:

```bash
python3 -B scripts/qa_harness.py jira-verify \
  --ticket-action /absolute/path/ticket-action.json \
  --issue /absolute/path/jira-readback.json \
  --evidence 'connector:issue-readback' \
  --out /absolute/path/jira-result.json
```

Submit the result through the current `record-ticket` authority flow; the helper output alone is not an accepted result. Jira results with a known remote identity include `external_id` as the issue key, `jira_issue_id` as the numeric ID string, and the canonical browse URL. Created results require proof for every written field. Reuse preserves issue fields and labels; an explicit screenshot bundle authorizes only its attachment uploads. Preserve a known partial identity and failure reason. An ambiguous create with no immediate search match remains held for reconciliation because indexing may lag; never blindly repeat it or create a replacement.

## Screenshots

When the user requests screenshot attachments, set `contract.ticketing.jira_screenshots`
to `finding-evidence` before generating the plan and review; the default is `off`.
This option requires a resolved Jira target. The manifest selects only screenshot
evidence belonging to the finding and retains its capture binding and review status.
Existing sensitivity gates hold unreviewed or blocked evidence. No screenshot is
invented when a finding has only nonvisual evidence.

The exact files and captions appear in the action review, including on a reuse
action. FILE authorizes that bundle on the verified issue. Source paths remain local
and relative to the QA artifacts root; Description contains deterministic filenames
and captions under Evidence. The native Jira Attachments area provides file access
and previews. An existing exact-key reuse preserves its Description and other fields.

```bash
python3 -B scripts/qa_harness.py jira-stage-screenshots \
  --ticket-action /absolute/path/ticket-action.json \
  --artifacts-root /absolute/path/run \
  --stage-dir /absolute/path/run/jira-staged \
  --out /absolute/path/attachment-bundle.json
```

The staging helper checks actual image bytes against the reviewed capture SHA-256
and confines source paths to the run, including resolved symlinks. QA Team's
repository-owned attachment transport uses existing environment credentials, then
reconciles filenames, sizes, types, and numeric attachment IDs. No browser is needed.
Retry reconciliation holds conflicts and reuses existing matching attachments.
The harness validates authority before invoking this transport; it does not store
credentials. Browser/MCP uploads remain explicitly selected alternatives.

Read `attachment` with the issue fields. Add `--attachment-bundle` to `jira-verify`;
it verifies the bundle against the selected action, rehashes staged files, and
requires every file in the saved issue. Its `jira_attachment_receipts` array goes to
`record-ticket --jira-attachment-receipts /absolute/path/receipts.json` alongside the
normal result arguments. Both create and reuse require these receipts when files
were selected. Missing files, transport failures, or uncertain uploads are partial
with the known issue identity; never create another issue. Remote verification is
metadata verification, not a claim of downloaded-byte hashing.

## Direct API command

Configure `ATLASSIAN_SITE_URL` or `ATLASSIAN_SITE_NAME` plus
`ATLASSIAN_USER_EMAIL` and `ATLASSIAN_API_TOKEN` (`JIRA_API_TOKEN` is a fallback).
For a scoped token that requires the Atlassian gateway, pass `--api-gateway` so the
transport uses the target's metadata-verified cloud ID. Never print or persist these
credentials in run artifacts.
Use the same current authority inputs as `ticket-action`, plus the staged bundle
and saved issue identity. The command below illustrates the argument names; replace
all example paths and IDs with this run's artifacts and verified Jira identities.

```bash
python3 -B scripts/qa_harness.py jira-upload-screenshots \
  --plan /absolute/path/plan.json --ledger /absolute/path/ledger.json \
  --handoffs-dir /absolute/path/handoffs --triage /absolute/path/triage.json \
  --tracker-scan /absolute/path/tracker-scan.json --manifest /absolute/path/manifest.json \
  --action-review /absolute/path/action-review.json \
  --action-selection /absolute/path/action-selection.json \
  --ticket-action /absolute/path/ticket-action.json --tracking-key EXACT_TRACKING_KEY \
  --attachment-bundle /absolute/path/attachment-bundle.json \
  --issue-url https://example.atlassian.net/browse/WEB-12 --issue-id 1234 \
  --state /absolute/path/run/jira-upload-state.json \
  --out /absolute/path/upload-result.json --issue-out /absolute/path/jira-readback.json
```

Add `--preflight` for a read-only check. Add `--api-gateway` only for a scoped API
token requiring the resolved cloud ID. Before invoking the transport, this command
revalidates the plan, canonical ledger, scan, manifest, current selection/action,
destination, and exact screenshot bundle. It supplies required labels and tracking
key automatically. The transport authenticates and validates the actual issue's
identity, open state, labels, permissions, and size limit before uploading.

Keep the same `--state` path for this issue/bundle, including after interruption.
The state records each attempted POST before sending it and prevents an unresolved
attempt from being repeated. A repeated complete upload only reads and reconciles
existing attachments. Different state paths do not provide a shared lock. Re-run
`jira-verify` against `--issue-out` with the bundle, then `record-ticket` with the
receipts. Upload success alone does not accept a QA ticket result.
