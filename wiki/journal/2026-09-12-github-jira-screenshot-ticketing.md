---
topics: [qa-team-architecture, jira-ticket-delivery, qa-execution-simplification]
plans: [2026-09-12-github-and-jira-ticketing-with-verified-screenshots-0b4918e004.md]
issue: "https://github.com/jfusco/qa-team/issues/48"
issues: ["https://github.com/jfusco/qa-team/issues/48"]
---
# GitHub and Jira ticketing with verified screenshots

[JFusco/qa-team#48](https://github.com/JFusco/qa-team/issues/48) replaces Azure Boards ticket creation with one developer-selected GitHub or Jira destination. The tracking issue uses the five-section creator template and verified enhancement/documentation labels. Implementation began from fetched origin/main `747bab7e298ec0c927dbfdd9a83251680459f377` on `codex/github-jira-screenshot-ticketing`.

The Lead remains responsible for triage, duplicate checks, evidence review, and publishing through the provider creator skill. Explicit upfront filing authorization derives validated FILE selections after readiness checks and limits. Explicit per-finding choices override that default. FIX keeps separate source authorization and requires no ticket. Missing destination information holds filing while safe QA continues. Azure Repos remediation and draft PR support remain available independently of ticket providers.

Both providers default screenshot delivery to off. An explicit finding-evidence option seals reviewed image IDs, paths, captions, filenames, and hashes through the manifest, review, action, accepted receipts, and final human/JSON handoffs. GitHub uses the fixed five-section body with gh body-file and repeated attach arguments; saved content permits only the expected native asset URL substitutions. Jira retains its deterministic ADF formatter, discovered native fields, and REST uploader. Reuse adds only missing selected images while preserving other ticket content and metadata. Durable progress retains known partial identities and uncertain attempts without replacement creates.

Run schema v13, review v4, selection v2, ticket action v2, and Jira upload state v2 reject stale or removed payload shapes. Historical artifacts and executed records remain intact, with supersession links where needed. Unfinished incompatible runs regenerate current authority. The Jira state update permits additive bundles while requiring prior selected file descriptors to remain unchanged.

## Live acceptance

The [detailed report](../../docs/github-jira-ticketing-verification.md) and its committed browser proof images record both real tests:

- [GitHub #49](https://github.com/JFusco/qa-team/issues/49): newly created in the private repository, bug label, correct five sections, two native images visibly loaded after reload. Initial reuse, one additional image, and final reconciliation used the same issue and images. The original body and metadata remained intact.
- [Jira CEC-7](https://verndale.atlassian.net/browse/CEC-7): newly created Bug, exact Description/native reproduction/actual/expected fields, numeric issue ID 1364841, attachments 1125907 and 1125910, visible full-screen previews, board 9121 backlog visibility, and Sprint unset. Final reconciliation uploaded zero new attachments.

Each provider exercised sealed QA-to-creator actions and accepted delivery receipts for create, reuse, additional image, and repeat reconciliation. Synthetic handoff scaffolding was disclosed; the browser fixture observations and PNG captures were real and reviewed. No autonomous specialist or production defect is claimed. The user closed #49 during the test and then explicitly authorized reopening that same issue; the closed state correctly produced partial delivery. Jira automation created CEC-8/CEC-9 subtasks, which were retained.

## Validation

The affected 83-test run passed, including provider selection, stale authority, removed Azure payloads, intake authorization, preserved Azure Repos, screenshot integrity, partial progress, uncertain retries, additive reuse, and final per-image reporting. The separate nine-test browser suite passed. Ruff, gradual mypy, skill validation, setup syntax, and CMS catalog checks passed. The full repository suite passed all 701 tests in 641.042 seconds with loopback and Chromium access. The earlier sandbox-only browser failures were environmental and passed in this complete rerun. The final 83-test follow-up also covers the last contract-validation correction.

Graphify was updated through its native AST-only command. The graph remains code-focused; committed browser evidence is excluded from extraction. Plan discovery recovered the exact approved Codex plan, and this delivery archives it with the implementation evidence and durable topic updates.
