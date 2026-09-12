---
topics: [jira-ticket-delivery]
plans: [2026-09-12-jira-screenshot-attachments-cba8744282.md]
---
# Jira screenshot attachments

The user requested screenshot attachments for the global Jira creator and QA filing
flow. Added a standalone image preparation/reconciliation helper and optional
`jira_screenshots: finding-evidence` in the QA ticketing contract. Exact capture-bound
images and captions travel through the manifest, developer review, and FILE action.
Screenshots remain optional and other provider contracts retain their existing behavior.

Preparation preserves bytes, assigns deterministic evidence/hash filenames, checks
review status, signatures, sizes, source hashes, and source-path containment, and refuses
conflicting staging files. Evidence references use the fixed ticket structure. Creation
and reuse require all selected saved-attachment receipts; missing files remain partial.
Existing matching attachments are reused, and uncertain writes are reconciled before retry.

The connected Verndale Rovo session exposed issue/attachment read-back but no callable
upload capability. The documented extension chooser rejected local file selection,
including after the user enabled its file-URL permission. The authenticated native
Chrome picker successfully uploaded the one reviewed user-supplied screenshot to
[CEC-4](https://verndale.atlassian.net/browse/CEC-4). A temporary Desktop staging copy was
removed after verification; the user's original screenshot and the Jira attachment remain.

Live verification:

- Retained mock issue CEC-4, numeric issue ID 1364837, attachment ID 1125898.
- Exactly one attachment; PNG, 13,985 bytes. Local SHA-256 and remote name/size/type match.
- Jira's full-screen preview displays the original duplicate-Description screenshot.
- Evidence caption identifies this as attachment verification and a screenshot from
  before the heading correction, not a CEC application defect.
- Description equals the submitted ADF exactly; labels, native behavior fields, project,
  issue type, environment, Sprint, status, priority, assignee, reporter, and attachment
  objects are unchanged by the caption edit.
- Repeated reconciliation returns zero pending uploads and the same attachment receipt.

Checks include 531 passing unit tests, 137 passing integration tests, and 38 passing
focused Jira/architecture tests. Intake binding also retains the screenshot option
in a normally validated Jira plan.
Standalone copied-skill execution, create/reuse receipts, missing uploads, changed files,
duplicate/conflicting remote attachments, and symlink/path escape rejection are covered
by [the screenshot tests](../../scripts/tests/unit/test_jira_attachments.py). The parser's
Jira registration was extracted into a helper after the architecture limit identified
an oversized function. Ruff and both skill validators pass.

Local live evidence is in `/private/tmp/qa-jira-attachments/verification-summary.json`,
`live-proof.json`, and the before/after issue exports. These temporary artifacts support
this verification and are not required for future standalone use. See the maintained
[screenshot workflow](../../skills/jira-ticket-creator/references/screenshots.md) and
[QA integration guidance](../../references/jira-cloud.md#screenshots).
