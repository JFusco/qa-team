# Screenshot delivery

Screenshots are optional. A user request to file a ticket with specific screenshots
authorizes those files at that Jira destination. QA uses the screenshots listed in
its current FILE action. Do not collect unrelated files or upload a whole run folder.

## Prepare the exact files

Inspect each supplied or captured image. Keep secrets and unrelated personal data
out of the selected evidence. Accept PNG, JPEG, or WebP with a matching extension
and image signature, up to 20 MiB per file or the site's lower advertised limit.
If an image needs redaction, prepare and review the changed image before creating
the bundle; do not alter approved bytes during upload.

For standalone use, save a JSON array of sources:

```json
[
  {
    "evidence_id": "checkout-error",
    "path": "/absolute/path/screenshot.png",
    "caption": "What the screenshot actually shows.",
    "redaction_status": "reviewed-safe"
  }
]
```

Run from the installed skill directory:

```bash
python3 -B scripts/jira_attachments.py prepare \
  --sources /absolute/path/sources.json \
  --stage-dir /absolute/path/staged \
  --out /absolute/path/bundle.json
```

The helper keeps identical bytes and names each file
`qa-<evidence-id>-<full-sha256>.<extension>`. It sorts by evidence ID, records size,
image type, hash, and caption, and rejects changed files and conflicting staging
files. The staged paths stay local. Use a concise stable evidence ID, not a person's
name or an operating-system path. Repeated preparation produces the same bundle.

Add each filename and factual caption as a bullet in the fixed Evidence section
before a standalone create. The helper's `description` command accepts `--bundle`,
`--description` (an ADF JSON file), and `--out`; it preserves all existing rich nodes
and section content. For an existing ticket, re-read before this authorized Evidence
edit, compare against the source snapshot, and read the saved Description back.
QA already seals filename/caption references; never edit its selected Description.
Jira's Attachments area supplies native previews and file access. Do not fabricate
ADF media IDs, use local paths as links, or claim inline embedding was verified.

## Direct API upload

The default upload path is `scripts/jira_upload.py`. It uses Jira REST directly;
no browser session, file chooser, extension permission, or upload MCP tool is needed.
It accepts existing environment configuration only:

- `ATLASSIAN_SITE_URL` (HTTPS site origin) or `ATLASSIAN_SITE_NAME` (tenant name).
- `ATLASSIAN_USER_EMAIL` and `ATLASSIAN_API_TOKEN` (`JIRA_API_TOKEN` is a fallback).
- For a scoped API token that requires the Atlassian gateway, explicitly pass the
  metadata-verified `--cloud-id`. Without it, requests use the tenant's REST URL.

Never print credentials, put them in command arguments or artifact JSON, collect
browser cookies, or commit a populated environment file. A missing credential is
a configuration blocker, not a reason to change transports without the user.

Run from the skill directory, using the saved issue's verified numeric identities:

```bash
python3 -B scripts/jira_upload.py preflight \
  --issue-url https://example.atlassian.net/browse/WEB-12 \
  --issue-id 1234 --project-id 100 --issue-type-id 1 \
  --bundle /absolute/path/bundle.json \
  --state /absolute/path/jira-upload-state.json \
  --out /absolute/path/upload-result.json \
  --issue-out /absolute/path/jira-readback.json
```

Use `upload` in place of `preflight` to send the pending files. Keep the **same
state path for this issue and bundle on every invocation**, including after an
interruption. Pass `--tracking-key` and repeated `--required-label` when supplied;
QA's command supplies these from the selected action. Add repeated `--field` IDs
when the read-back export must include native fields for later ticket verification.
The example IDs illustrate shape and must not be copied as real target metadata.

The uploader verifies the authenticated account, same-site destination, issue ID,
key, project/type IDs, attachment settings, issue permissions, and the site's size
limit. It rechecks file bytes and issue identity immediately before each upload.
The request is multipart `POST /rest/api/3/issue/{id}/attachments`, with a `file`
part and `X-Atlassian-Token: no-check`. Authentication is never forwarded through
redirects. Creation and field editing still use the connected Jira tools.

Exact filename/size/type matches reuse the saved numeric attachment ID. Duplicate
names and conflicting metadata fail reconciliation. Each POST is recorded to the
durable state **before** it is sent; one process at a time can use that state file.
An uncertain or accepted-but-unverified request is held across later runs until a
matching attachment appears. Do not delete the state or choose a new path to bypass
that hold. Jira has no attachment idempotency key; separate state files do not
provide a cross-process deduplication guarantee.

The result records `ready` (preflight), `complete`, `partial`, or `blocked`, verified
metadata receipts, and created/reused attachment IDs. `--issue-out` is the final
issue export. If authentication, upload, or read-back fails, inspect the result and
state and retain the known ticket as partial. No automatic transport fallback,
blind POST retry, replacement issue, or attachment deletion occurs.

## Other transports

When the user chooses a connector upload, discover its actual schema first.
Rovo documents `uploadAttachmentToJiraIssue`, but some connections do not expose it.
For an explicitly selected browser route, use the signed-in issue's attachment
picker and the supported file chooser. These paths still use the preparation and
reconciliation helper; a successful tool or picker call alone proves nothing.

The helper rechecks staged bytes on every reconciliation. Remote verification is
explicitly **Jira metadata verification**; it does not prove a hash of downloaded
remote bytes. If a download capability is available and byte verification is
required, separately compare the downloaded SHA-256. Do not claim that stronger
check based on the filename alone.

If an upload times out, re-read the same issue before doing anything else. A fresh
missing match does not by itself prove an in-flight request failed: hold until the
outcome is resolved. A definitive pre-upload rejection can be retried after fixing
its cause. Missing files or an unresolved upload leave that issue **partial**;
never create a replacement ticket or erase existing attachments.

Sources: [Jira attachment API and permissions](https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-attachments/),
[API token authentication](https://developer.atlassian.com/cloud/jira/platform/basic-auth-for-rest-apis/),
and [Rovo supported tools](https://developer.atlassian.com/cloud/rovo-mcp/guides/supported-tools/).
