# Jira Cloud field mapping

Discover accessible sites/cloud IDs, project metadata, issue types, and the selected
type's create metadata using connected Jira tools. Common tools include
`getAccessibleAtlassianResources`, `getJiraIssueTypeMetaWithFields`,
`createJiraIssue`, `getJiraIssue`, and `searchJiraIssuesUsingJql`. Newer Rovo servers
also expose deferred tools through discovery. Inspect the actual tool schemas.

The corresponding REST v3 create-metadata endpoints are
`/issue/createmeta/{projectIdOrKey}/issuetypes` and
`/issue/createmeta/{projectIdOrKey}/issuetypes/{issueTypeId}`. Follow pagination;
do not use the deprecated all-project metadata endpoint. Capture the exact field
ID, name, schema, required flag, writable operations, default availability, and
allowed values. A required field without a usable value/default blocks filing.

## Bug field contract

The four meanings below apply to Bugs in every project. The meanings are stable;
their provider representation is discovered. Resolve field IDs, names, schemas,
allowed operations, and writable availability from the selected project's current
Bug create metadata on every request. A site that exposes no dedicated writable
field still retains the meaning in Description. Do not load a customer fixture,
project allowlist, or remembered field ID. For non-Bug issue types, use
type-appropriate fields instead of applying this table automatically.

| Meaning | Candidate field names | Fallback |
| --- | --- | --- |
| Reproduction | Steps to Reproduce, Reproduction Steps, Repro Steps | Description section |
| Current behavior | Actual Results, Actual Behavior, Current Behavior | Description section |
| Expected behavior | Expected Results, Expected Behavior | Description section |
| System information | System Information, System Info, text Environment | Description section |

Match meanings and schemas, not name fragments. A name with several candidate
IDs needs an explicit ID choice. Validate overrides against the selected project's
current Bug create metadata. `Project Environment` is usually a dropdown identifying QA/UAT/etc.
Map only known deployment environments to an exact allowed option; do not place
OS/browser details there.

REST v3 Description, text Environment, and textarea custom fields accept ADF.
Plain string custom fields accept strings; option fields normally use an option
ID object. Follow the connected tool's documented conversion rules: some tools
accept Markdown descriptions but raw JSON custom fields. The final reviewed
payload must capture the actual submitted representation. If a tool cannot
preserve custom rich-text fields, stop before creation and report that limitation.

The current Rovo `createJiraIssue` supports `contentFormat: "adf"` and an ADF
Description object, with labels/custom fields in `additional_fields`. Use the
metadata-verified project key and issue-type name for its dedicated selector
parameters and confirm the saved numeric IDs on read-back. Pass every other
canonical field unchanged. Request `responseContentFormat: "adf"` on read-back
and explicitly include every custom field; default reads omit custom fields.
Create metadata can report `issuetype.operations: []` because the type is a
create selector; validate its selected ID/name against `allowedValues`. This
does not make another field with empty operations writable.

ADF text nodes contain literal strings, not HTML-escaped or Markdown-escaped text.
Use real heading, paragraph, and list nodes; do not paste JSON into a rich-text UI.
Use [the shared formatter](ticket-format.md) for the exact section order, bold
labels, numbered steps, and system-information rows. Use its native-field outputs
to keep Description and custom-field content consistent. An authorized existing
ticket formatting edit uses `editJiraIssue` with only the changed fields in
`fields`, `contentFormat: "adf"`, followed by an explicit ADF read of those fields.
For verification, compare the saved values to those submitted. Expanded project,
issue-type, or option objects may include extra display properties: compare their
IDs. Label order is immaterial. Rich-text structure and content must remain intact;
report unsupported conversion as a mismatch rather than silently accepting loss.

## Duplicate and backlog checks

Use a supplied deterministic tracking key as a label and preserve
`Tracking key: <key>` in Description. Search `project = <id> AND labels = "<key>"`
with safe structured JQL; inspect returned issues for the exact marker. Search
the title separately and compare candidate titles directly, because JQL summary
search is full-text matching. Use the current `/search/jql` API where applicable.

A created project issue appears on a board only when its filter and status rules
match. Leave Sprint unset for a requested backlog creation, then inspect the
backlog. Do not alter board filters or create replacement issues for visibility
problems.

Sources: [Jira issues API](https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issues/),
[Jira search](https://developer.atlassian.com/cloud/jira/platform/rest/v3/api-group-issue-search/),
[Rovo tools](https://developer.atlassian.com/cloud/rovo-mcp/guides/supported-tools/).
