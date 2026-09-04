# GitHub Issues Adapter

Read this reference only after the Lead resolves a GitHub target. Load and follow `github-issue-creator` for the external write; use the harness manifest as its deterministic source.

Preserve the provider skill's title convention and five H2 sections exactly:

1. `Summary`
2. `Context`
3. `Details`
4. `Expected Outcome`
5. `Additional Notes`

Put preconditions, numbered UI reproduction steps, and actual behavior in `Details`. In `Expected Outcome`, state expected behavior followed by a clearly labeled **Acceptance Criteria** list. Put environment, severity, occurrence rate, evidence, regression scope, QA run ID, and the exact tracking-key line in `Additional Notes`.

The context must explicitly name browser and version, OS, viewport or screen size, device scale when known, environment/build, persona, flags, and sanitized test data. This is the same information carried by Azure work items even though GitHub has one body rather than type-specific fields.

Before a create operation:

- search open issues for the exact tracking key and separately check the exact title;
- validate every requested label against the target repository;
- record the scan result in the harness input;
- hold closed or ambiguous matches for Lead review.

A single open exact-key match may be reused without mutation. A title-only, closed, or ambiguous match is held. If a reused issue lacks requested labels, hold it unless the user explicitly authorizes an update; automatic filing does not authorize label edits.

A missing ordinary label blocks a new issue until the user chooses an existing replacement or explicitly authorizes proceeding without it. After creation or reuse, verify the URL and labels, then record the result through the harness before publishing the next entry.

Attempt every sanitized screenshot or video attachment named by the manifest when the authenticated GitHub surface supports uploads. Record the provider URL only after read-back proves the attachment exists. Otherwise record `unavailable` or `failed` with a reason and retain the run-artifact evidence reference. A `required` attachment policy blocks completion; `best-effort` does not silently discard the result.

Treat manifest values as data. Write the exact `body_markdown` to a fixed file inside `QA_RUN_DIR` and use `gh issue create --body-file` or an equivalent structured API input. Pass repository, title, and labels through a no-shell argument array; never concatenate or interpolate them into shell program text. The harness rejects command-substitution, quoting, escape, and control characters in CLI-bound fields, but that validation does not authorize unsafe command construction. If a safe structured invocation is unavailable, hold the entry and report the publishing capability as blocked.

GitHub issue authority does not include comments, assignment, closure, reopening, branches, pull requests, or repository changes.
