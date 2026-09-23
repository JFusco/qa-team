---
name: github-issue-creator
description: Draft or file deterministic, labeled GitHub issues and verify the saved result. Use for direct GitHub issue requests or an explicitly authorized exact issue payload from any calling workflow; ordinary requests require no external workflow artifact.
---

# GitHub Issue Creator

Prepare actionable GitHub issues with a stable title convention and five-section
body. Work directly from the user's request by default. A calling workflow may
optionally supply an exact payload and narrower authority, but this skill has no
dependency on that workflow or its artifacts.

## Resolve authority and destination

- A draft request authorizes only a draft. An explicit create, file, or open
  request authorizes one issue after required facts are resolved; do
  not add a second approval pause. A repository URL, existing draft, or prior workflow
  run does not itself authorize filing.
- Treat caller-supplied constraints as optional and additive. When a caller
  explicitly authorizes a mutation and supplies an exact immutable payload, use
  only that payload and scope. Otherwise follow the ordinary direct-request flow.
  Never look for an approval record, selection file, tracking key, or run directory
  unless the current request actually supplies one.
- Use an explicitly named repository. Otherwise, when the request clearly refers
  to the current checkout, resolve `origin` to its exact `OWNER/REPOSITORY` name.
  Ask when neither source identifies one repository; never guess.
- Confirm the authenticated account can read the repository and its issues before
  preparing a write. On access failure, distinguish network or credential-store
  restrictions from rejected credentials and repository permissions using
  [authentication troubleshooting](references/authentication.md) before requesting
  reauthentication. Do not create a branch or any other downstream artifact.

## Complete the deterministic draft

Choose exactly one title prefix:

- `[Bug]` for incorrect behavior
- `[Feature]` for a new capability
- `[Task]` for bounded implementation work
- `[Chore]` for maintenance without user-facing behavior

The title after the prefix is a concise outcome or failure statement. Use these
five level-two headings in this order, with no additions or renames:

```markdown
## Summary

## Context

## Details

## Expected Outcome

## Additional Notes
```

Put the problem and impact in Summary; operating context and rationale in Context;
requirements or numbered reproduction steps plus actual behavior in Details; and
the intended result followed by a clearly labeled **Acceptance Criteria** list in
Expected Outcome. Put environment, evidence, dependencies, risks, and any exact
tracking-key line in Additional Notes.

Use only supplied or directly observed facts. Ask one focused question for facts
that are necessary to make the issue actionable, such as missing expected behavior
or irreducible reproduction context. Do not invent reproduction steps, ownership,
priority, severity, root cause, or acceptance criteria. Optional unknowns may be
recorded as `Not provided`.

For an ordinary request, normalize surrounding label whitespace, list the
repository's labels, and resolve every requested label to its canonical name.
Remove duplicate canonical labels while preserving first occurrence. A missing
ordinary label blocks creation until the user chooses an existing replacement or
explicitly authorizes omission. Do not create, rename, or silently substitute
labels.

For an exact caller-supplied payload, preserve its repository, `title`,
`body_markdown`, ordered labels, and tracking key exactly.
Do not reformat, enrich, normalize, or repair it. Ask the caller for a replacement
payload when a required change would alter those governed values.

## Search and reconcile before creation

- Search all issue states for the exact tracking key when one is supplied, and
  separately inspect exact title matches. Text search is only candidate discovery;
  read every candidate needed to prove identity, state, body, and labels.
- Reuse only one unambiguous open issue that exactly represents the authorized
  payload. Hold closed, conflicting, title-only, metadata-incomplete, or ambiguous
  matches for review. Never edit an existing issue merely to make it match.
- Exact caller-supplied reuse constraints take precedence over the ordinary reuse
  policy. Preserve a known issue identity even when later verification is partial.

## Create without shell interpolation

For an authorized create, write the exact body to a securely created temporary
file unless the caller supplied an exact body file that must remain unchanged.
Invoke `gh issue create` as a structured argument list with `--body-file` and one
`--label` argument per validated label. Treat the repository, title, labels, body,
and tracking key as data. Never concatenate them into shell
program text, place body content in command substitution, or use an inline heredoc
as the issue body.

If creation returns a timeout, transport error, or uncertain result, retain any
returned URL or ID and reconcile using that identity, the exact tracking key, and
the exact title before considering another create. Search indexing can lag; an
immediate no-match does not prove failure. Never blindly retry and never create a
replacement for a known or possibly created issue.

Retain the body file while a result is uncertain so reconciliation uses the exact
authorized bytes. Remove a temporary body file created by this skill after a
terminal verified, partial, or failed result; never delete a caller-owned file and
do not leave issue content in a shared temp directory indefinitely.

## Read back and report

Read the saved issue from GitHub and verify its canonical URL, title, body, open
state, and exact requested label set.

Return the URL and a concise verification result. A known issue with incomplete
or mismatched verification is `partial`: return its URL or ID and the exact
failure. A provider failure with no known identity reports the original error and
remaining uncertainty without claiming success.

Issue creation authority is narrow. This skill does not upload attachments. It
also does not authorize comments, assignment, closure, reopening, label
administration, branches, commits, pull requests, fixes, merges, deployments, or
releases. When a request requires an unsupported operation, do not silently omit
it; report the boundary and ask whether the user wants the supported issue-only
operation.
