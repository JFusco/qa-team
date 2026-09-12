# QA Team handoff

The QA Lead supplies a current `ticket-action` generated after a digest-bound
`FILE` selection. Its `provider_payload` identifies Jira, the resolved target,
finding/tracking keys, exact title and fields, requested labels, and retry policy.
The surrounding action binds the reviewed artifacts and effective create/reuse
operation. Loading this skill does not turn an unselected draft into write authority.

For `create`, use exactly `provider_payload.jira_fields`. The Markdown body is the
human preview; the JSON field map is the provider payload. If tool transport
requires a different representation, have QA Team regenerate/review the exact
payload before writing. Never silently drop fields or substitute site defaults.
For Rovo, the verified project/type selectors may use the target's key/name
parameters; confirm that read-back returns the target's bound numeric IDs. Use
`contentFormat: "adf"` and preserve Description/custom ADF objects without
conversion. Request all written fields and `responseContentFormat: "adf"`.
The preview is derived from the exact ADF Description using the shared
`jira-ticket-v1` formatter. Do not apply standalone formatting to an already
selected action or reuse operation.

For `reuse`, read the supplied identity and verify its exact tracking marker,
project, open state, and requested metadata. Do not update its fields, labels,
comments, or status. When `jira_attachments` is present, FILE also authorizes that
exact screenshot bundle on the matched issue. Reconcile existing filenames before
uploading missing files. With no selected bundle, reuse remains read-only.

## Selected screenshots

QA enables `contract.ticketing.jira_screenshots: finding-evidence` only when the
user requests screenshots for Jira. The default is `off`. Capture-index-bound
source paths, SHA-256 values, stable filenames, and captions travel in the manifest,
action review, and `provider_payload.jira_attachments`. Never substitute a nearby
file, add a screenshot after selection, or silently omit a requested file.

Read [screenshot delivery](screenshots.md). After generating a current ticket action,
stage its files using QA Team's `jira-stage-screenshots` command with `--ticket-action`,
`--artifacts-root`, `--stage-dir`, and `--out`. It confines relative source paths to
the run and verifies their bytes against the capture hashes. Staging is not write
authority: the Lead must still ensure the action is current immediately before
uploading. Standalone operations use the bundled helper instead of importing QA.

Use QA's `jira-upload-screenshots` command with the current plan, handoffs, triage,
ledger, tracker scan, manifest, action review/selection, ticket action, and tracking
key, plus `--attachment-bundle`, `--issue-url`, `--issue-id`, `--state`, `--out`, and
`--issue-out`. It rederives current authority before invoking the standalone REST
uploader. `--preflight` performs checks without uploading; `--api-gateway` uses the
resolved cloud ID for a scoped token. Keep the same v2 state file for the issue on retries. A newly selected bundle may
add images while retaining every previously selected filename and hash unchanged.
Old v1 states are rejected and remain historical; reconcile their uploads before
regenerating an unfinished run. The subprocess reads existing environment credentials; none enter QA
artifacts. Authentication failures hold delivery without a browser fallback.
See QA's [operator command example](../../../references/jira-cloud.md#direct-api-command).

Upload after issue identity is verified. Creation uses the selected Description's
filename/caption references; reuse preserves existing Description. Read `attachment`
alongside all written fields. Pass the staged `--attachment-bundle` to `jira-verify`.
Successful results require `jira_attachment_receipts` for every selected image;
record their JSON array with `record-ticket --jira-attachment-receipts FILE`.
Partial outcomes may retain already verified receipts and must explain missing
files. The final summary preserves those receipts. Default ticket delivery without
screenshots does not require them.

Return the normalized result: tracking key, ticket-action digest, status
(`created`, `reused`, `partial`, or `failed`), verified flag, and a precise message
for failure/partial outcomes. Known remote identities include both the numeric
`jira_issue_id` and issue key in `external_id`, plus the canonical browse URL.
Successful creation additionally returns applied labels, one canonical JSON
SHA-256 digest per written field, and direct field-verification evidence.

QA Team's `jira-verify` helper can compare exported read-back to the exact action
and prepare these values. The Lead must still submit the result through
`record-ticket`, which revalidates current authority; a result file alone is not
an accepted receipt. Do not import the harness for standalone Jira requests.

Respect the action's retry limit. An uncertain Jira create with no immediate
search match is held for reconciliation, never automatically repeated. Record a
known partially verified ticket against its original identity. Preserve local
evidence and the unresolved outcome; never describe it as fully created.
