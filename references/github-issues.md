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

A single open exact-key match may be reused without mutation only when the scan proves its requested labels and qualifying screenshot evidence already satisfy the v7 contract. A title-only, closed, ambiguous, metadata-incomplete, or screenshot-evidence-incomplete match is held. Automatic filing does not authorize label edits or evidence backfills.

A missing ordinary label blocks a new issue until the user chooses an existing replacement or explicitly authorizes proceeding without it. After creation or reuse, verify the URL and labels, then record the result through the harness before publishing the next entry.

Upload every qualifying Playwright PNG named by the manifest. Record its provider URL or identifier only after read-back proves the attachment exists; download at least one attachment and record a SHA-256 matching its local PNG. All selected candidates must succeed before the new issue is finalized. Unavailable upload/download support, partial results, or a digest mismatch leave the finding blocked and unfiled and produce the retry-or-remain-blocked decision card.

Treat manifest values as data. Write the exact `body_markdown` to a fixed file inside `QA_RUN_DIR` and use `gh issue create --body-file` or an equivalent structured API input. Pass repository, title, and labels through a no-shell argument array; never concatenate or interpolate them into shell program text. The harness rejects command-substitution, quoting, escape, and control characters in CLI-bound fields, but that validation does not authorize unsafe command construction. If a safe structured invocation is unavailable, hold the entry and report the publishing capability as blocked.

GitHub issue authority does not include comments, assignment, closure, reopening, branches, pull requests, or repository changes.
