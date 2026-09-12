# GitHub Issues Adapter

Read this reference only after the Lead resolves a GitHub target. Load and follow `github-issue-creator` for the external write. Before each create or reuse, validate the current action review and selection with `ticket-action`; send only that sealed action's provider payload. The broader manifest is not write authority. When invoking a creator skill, explicitly constrain it to the selected operation: preparation-only requests do not authorize filing, an existing target does not grant FILE authority, and exact-key reuse is read-only. Do not follow a provider skill default that would broaden these user-approved boundaries.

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

The tracking key must be selected as `FILE` in the current digest-bound review, and its successful `ticket-action` preflight must still match the manifest, target, payload, and source/base revision. `NONE` and unmentioned actionable findings remain `deferred-by-user` and must not reach the provider; held, suppressed, and other non-actionable findings retain their canonical dispositions.

A single open exact-key match may be reused without mutation only when the scan proves its requested labels already satisfy the current contract. A title-only, closed, ambiguous, metadata-incomplete match is held. Selected provider filing does not authorize label edits or evidence backfills.

A missing ordinary label blocks a new issue until the user chooses an existing replacement or explicitly authorizes proceeding without it. After creation or reuse, verify the URL and labels, then record the result through the harness before publishing the next entry. Record a partially created issue with its URL, ID, and exact verification failure; record a complete provider failure with its exact message and no remote identity. These terminal results proceed to the final handoff and never trigger an automatic replacement issue.

Screenshots remain QA report and retest evidence. GitHub ticket artifacts contain no attachment controls or dedicated screenshot state; file only the sealed text payload and requested labels.

Treat manifest values as data. Write the exact `body_markdown` to a fixed file inside `QA_RUN_DIR` and use `gh issue create --body-file` or an equivalent structured API input. Pass repository, title, and labels through a no-shell argument array; never concatenate or interpolate them into shell program text. The harness rejects command-substitution, quoting, escape, and control characters in CLI-bound fields, but that validation does not authorize unsafe command construction. If a safe structured invocation is unavailable, hold the entry and report the publishing capability as blocked.

GitHub issue authority does not include comments, assignment, closure, reopening, branches, pull requests, or repository changes.
