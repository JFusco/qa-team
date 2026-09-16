---
topics: [jira-ticket-delivery]
plans: [2026-09-12-jira-screenshot-uploads-through-rest-6c3b0a4129.md]
---
# Jira API screenshot uploads

The user requested a direct API route after the initial screenshot upload used
Chrome because the connected Jira tools did not expose an upload operation.
Added a standalone REST client and upload orchestrator to the globally installed
Jira creator, and a QA command that revalidates current FILE authority before
invoking that companion. The existing global symlinks make the change available
to both the creator and QA Team without another installation.

Authentication uses the existing same-site Jira email/API token environment
configuration. Credentials never enter command arguments or artifacts. The upload
client verifies account, issue/project/type identity, tracking marker, labels,
open state, attachment settings, permission, and size limits. Scoped-token gateway
routing requires an explicit cloud ID and verifies its server site. Requests refuse
redirects instead of forwarding credentials. Ticket creation and native-field
mapping continue through the existing connector workflow.

Prepared screenshot bytes are rechecked immediately before a multipart POST. A
durable state file records each attempt before sending and serializes calls using
that same path. Remote filename/size/type matches reuse saved attachment IDs;
unknown outcomes remain held across subsequent calls. A known rejection can be
retried after its cause is resolved. Separate state paths do not supply global
idempotency. There is no automatic browser fallback or attachment deletion.

Live proof on retained mock [CEC-4](https://verndale.atlassian.net/browse/CEC-4):

- Existing configured API credentials authenticated and had upload permission.
- Uploaded the approved duplicate-Description screenshot directly through REST,
  using the distinct `api-upload-verification` evidence ID for the actual POST.
- New attachment ID **1125901**, PNG, **13,985 bytes**. The prior browser test
  attachment **1125898** remains, giving two intentionally retained mock attachments.
- Repeated the API upload with the same state: zero new attachments, same saved ID.
- Appended the exact filename and factual mock caption in the existing Evidence
  section. Description ADF read-back matches exactly, and all other requested
  fields and attachment objects are unchanged by that edit.
- Uploads preserved the native reproduction/actual/expected fields, system
  information, labels, environment option, Sprint, project/type, status, priority,
  and assignee. Expanded identity objects use different `self` URLs between MCP
  gateway and tenant REST; their IDs and substantive content agree.
- No browser interaction was used for this API test. Remote attachment proof is
  metadata verification; no claim of downloaded-byte hashing is made.

All 547 unit tests, 137 integration tests, and the 54 focused Jira/architecture tests
pass, including multipart byte preservation,
credential/site checks, missing permissions, timeout recovery, repeated completion,
state locking and binding, standalone execution, and current QA selection/bundle
gates. Ruff, configured and companion mypy checks, and both skill validators pass.
The maintained tests are in [test_jira_api_upload.py](../../scripts/tests/unit/test_jira_api_upload.py).

Local live evidence is in `/private/tmp/qa-jira-api/live-proof.json`, with the upload
and repeat results, durable state, and before/after issue exports beside it. These
temporary files are verification artifacts, not runtime installation dependencies.
As of 2026-09-16, this historical upload implementation is root-owned rather than part
of the global creator package. See [the QA API command](../../references/jira-cloud.md#direct-api-command).
