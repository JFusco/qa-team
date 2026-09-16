# GitHub Issues Adapter

Read this reference only after the Lead resolves a GitHub target. Load and follow the repository-owned [GitHub Issue Creator](../skills/github-issue-creator/SKILL.md) for the issue-only external write. Before each create or reuse, validate the current action review and selection with `ticket-action`; send only that sealed action's provider payload. The broader manifest is not write authority. When invoking the creator, explicitly constrain it to the selected operation: preparation-only requests do not authorize filing, and an existing target does not grant FILE authority. QA Team's root transport separately handles any explicitly selected screenshots; the global creator neither receives nor uploads them. Do not follow a provider skill default that would broaden these user-approved boundaries.

Preserve the provider skill's title convention and five H2 sections exactly:

1. `Summary`
2. `Context`
3. `Details`
4. `Expected Outcome`
5. `Additional Notes`

Put preconditions, numbered UI reproduction steps, and actual behavior in `Details`. In `Expected Outcome`, state expected behavior followed by a clearly labeled **Acceptance Criteria** list. Put environment, severity, occurrence rate, evidence, regression scope, QA run ID, and the exact tracking-key line in `Additional Notes`.

The context must explicitly name browser and version, OS, viewport or screen size, device scale when known, environment/build, persona, flags, and sanitized test data. Keep these details in the complete fixed template.

Before a create operation:

- search open issues for the exact tracking key and separately check the exact title;
- validate every requested label against the target repository;
- record the scan result in the harness input;
- hold closed or ambiguous matches for Lead review.

The tracking key must be selected as `FILE` in the current digest-bound review, and its successful `ticket-action` preflight must still match the manifest, target, payload, and source/base revision. `NONE` and unmentioned actionable findings remain `deferred-by-user` and must not reach the provider; held, suppressed, and other non-actionable findings retain their canonical dispositions.

A single open exact-key match may be reused only when the scan proves its requested labels already satisfy the current contract. A title-only, closed, ambiguous, metadata-incomplete match is held. After issue-only reconciliation, the root QA transport may add only the explicitly selected missing screenshots; other content and metadata remain intact.

A missing ordinary label blocks a new issue until the user chooses an existing replacement or explicitly authorizes proceeding without it. After creation or reuse, verify the URL and labels, then record the result through the harness before publishing the next entry. Record a partially created issue with its URL, ID, and exact verification failure; record a complete provider failure with its exact message and no remote identity. These terminal results proceed to the final handoff and never trigger an automatic replacement issue.

## Screenshots

Set `contract.ticketing.github_screenshots: finding-evidence` for “with screenshots”; default `off`. `github_attachments` binds reviewed capture paths, IDs, captions, filenames, and SHA-256 hashes. A selected screenshot must pass local file, capture-index, and sidecar verification. Images appear in Additional Notes with deterministic per-image markers.

Use `github-stage-screenshots --ticket-action ACTION --artifacts-root RUN --stage-dir STAGE --out BUNDLE`. Then run `github-publish` with all current plan/handoff/triage/ledger/scan/manifest/review/selection/action inputs, `--tracking-key KEY --attachment-bundle BUNDLE --state STATE --out RESULT --issue-out ISSUE`. `--preflight` revalidates access, issue capability, labels, CLI attachment support, and local files without uploading. `--use-saved-login` omits environment GitHub tokens only from that subprocess when an explicitly selected saved CLI login is needed.

The transport uses `gh issue create --body-file` with repeated `--attach ./filename` arguments. It verifies the saved issue’s identity, title, labels, and exact body, allowing only replacement of selected image references by native GitHub asset URLs. `github-verify` can independently verify a saved issue JSON and generate per-image `github_attachment_receipts`. Read back every selected image and visually verify it loads in the saved issue after reload for live acceptance.

Reuse preserves the existing body and metadata and appends only missing selected screenshots through `gh issue edit --body-file --attach`. Keep the durable state for retries: a pending create or upload is reconciled by exact key and image markers, never blindly resent. A known issue with incomplete or uncertain uploads stays partial with its URL and ID. Record verified receipts through `record-ticket --github-attachment-receipts RECEIPTS` and retain them in the final report. Do not create a replacement ticket after an uncertain result.

Treat manifest values as data. Write the exact `body_markdown` to a fixed file inside `QA_RUN_DIR` and use `gh issue create --body-file` or an equivalent structured API input. Pass repository, title, and labels through a no-shell argument array; never concatenate or interpolate them into shell program text. The harness rejects command-substitution, quoting, escape, and control characters in CLI-bound fields, but that validation does not authorize unsafe command construction. If a safe structured invocation is unavailable, hold the entry and report the publishing capability as blocked.

GitHub issue authority does not include comments, assignment, closure, reopening, branches, pull requests, or repository changes.
