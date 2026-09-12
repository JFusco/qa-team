# GitHub and Jira ticketing with verified screenshots

Implemented on `codex/github-jira-screenshot-ticketing`, based on fetched `origin/main` at `747bab7e298ec0c927dbfdd9a83251680459f377`. Tracking issue: [JFusco/qa-team#48](https://github.com/JFusco/qa-team/issues/48), verified with `enhancement` and `documentation` labels.

## Team workflow

The developer names one destination and requests drafts or filing at intake, for example: “QA this application and file confirmed bugs to Jira CEC with screenshots.” The Lead triages, checks duplicates, reviews evidence, and publishes through `github-issue-creator` or `jira-ticket-creator`. Upfront filing authorization derives validated FILE selections after readiness and ticket limits. Explicit finding choices take precedence, and fixing code requires separate authorization. Safe QA continues when a missing destination holds filing.

Azure Boards ticket creation is removed. Azure Repos remains available for authorized source remediation and draft PRs. Screenshots default to off; “with screenshots” enables the chosen provider's `finding-evidence` option.

## Real acceptance results — 2026-09-12

Both live delivery tests passed. Each created a new synthetic ticket, uploaded one reviewed browser screenshot, reused it without another upload, added a second reviewed screenshot to the same ticket, and reconciled again without duplicates. Each phase passed the implemented manifest → review → intake selection → sealed FILE action → creator → accepted `record-ticket` receipt flow. Repeating receipt recording returned `unchanged`.

The [controlled checkout fixture](../scripts/tests/fixtures/ticketing-checkout.html) deliberately creates two synthetic orders after repeated activation. Observations and PNGs came from real browser execution and were visually reviewed. Handoff scaffolding was explicit synthetic integration input, not autonomous specialist execution. No real purchase or customer data was used.

| Provider | Retained ticket | Verified saved result |
| --- | --- | --- |
| GitHub | [JFusco/qa-team#49](https://github.com/JFusco/qa-team/issues/49) | Private repository; new issue; `bug` label; exact five-section template; native asset URLs; both images loaded after reload. |
| Jira | [CEC-7](https://verndale.atlassian.net/browse/CEC-7) | New Bug, numeric ID `1364841`; exact ADF Description and native reproduction/expected/actual fields; two verified attachments and visible previews; board `9121` backlog; Sprint unset. |

GitHub saved content differed only by the expected local-image-reference substitution during creation. Additional-image reuse preserved the original body, title, labels, and identity. Jira Description, native fields, labels, project/type, and Project Environment `QA` (`11501`) remained intact. Jira's connector and direct API use different `self` URL hosts; the option ID and value match.

The user closed GitHub #49 as not planned during the test. Reuse correctly stopped with a partial result and retained its identity. After the user's explicit instruction to reopen that same issue, the second-image check completed. Jira project automation also created CEC-8 and CEC-9 as subtasks; those were retained. The delivery test created only CEC-7.

## Per-image proof

| Evidence | Bytes / SHA-256 | GitHub saved asset | Jira attachment | Browser result |
| --- | --- | --- | --- | --- |
| `ev-a-ui` | 151,227 / `bf1fb03960416e9ead1cdf706d135815d779e9728461b14fdff3e7322d2ea926` | [9068919a…](https://github.com/user-attachments/assets/9068919a-bab1-4136-81e5-d1e4d462799a) | `1125907`, PNG | GitHub image loaded at 1940×1352; Jira thumbnail loaded and full-screen preview reviewed. |
| `ev-a-details` | 204,960 / `d892599de2ece5200740b325fdef72cd1adb3ae728a998dbee25fa1a0f7cfd45` | [83f15c95…](https://github.com/user-attachments/assets/83f15c95-76ca-41f0-9736-53a8d8140c06) | `1125910`, PNG | GitHub image loaded at 1940×1826; Jira thumbnail loaded and full-screen preview reviewed. |

Local hashes verify staged upload bytes. GitHub receipts verify saved body references; Jira receipts verify saved attachment name, size, MIME type, and numeric identity. These receipts do not claim a downloaded remote-byte hash. Browser previews supply separate visual proof. The final Jira reconciliation reported zero created attachment IDs and reused both IDs. GitHub final asset URLs and both providers' receipts matched the previous successful two-image reconciliation.

The [machine-readable verification record](evidence/github-jira-ticketing/verification.json) retains phase-specific accepted action/manifest digests, exact filenames and captions, per-image receipts, browser observations, and preserved-field proof. Full local run artifacts and immutable phase snapshots remain under `.qa/ticketing-live-acceptance-20260912/`, including both final delivery handoffs.

## Saved-ticket visual evidence

GitHub #49 showing its additional image, open state, and `bug` label:

![GitHub saved issue with its second image](evidence/github-jira-ticketing/github-saved-second-image.png)

Jira CEC-7's additional image opened from the saved attachment:

![Jira saved second attachment preview](evidence/github-jira-ticketing/jira-saved-second-preview.png)

CEC-7 visible in board 9121's backlog:

![CEC-7 backlog visibility](evidence/github-jira-ticketing/jira-saved-backlog.png)

The first-image proof is also retained for [GitHub](evidence/github-jira-ticketing/github-saved-first-image.png) and [Jira](evidence/github-jira-ticketing/jira-saved-first-preview.png).

## Contract and regression coverage

Current contracts are `browser-qa/v13`, action review v4, action selection v2, ticket action v2, and Jira upload state v2. Removed Azure fields and stale selections are rejected. Historical artifacts remain unchanged; incompatible unfinished runs must regenerate current authority. Durable upload state keeps known ticket identity, verified images, and uncertain attempts; partial delivery never authorizes a replacement ticket.

Regression coverage includes provider exclusivity, Azure rejection, preserved Azure Repos, intake authorization and explicit selection precedence, stale authority, screenshot hashes and missing files, partial progress, uncertain creates, repeat reconciliation, additive reuse, final per-image reporting, and unchanged Jira fields. All 701 repository tests passed, followed by the final affected 83-test check; the separate nine-test browser suite also passed. Ruff, gradual mypy, skill validation, setup syntax, CMS catalog, pinned browser runtime, wiki integrity, and git whitespace checks passed. Graphify outputs were regenerated. The [executed-plan journal](../wiki/journal/2026-09-12-github-jira-screenshot-ticketing.md) records validation and the archived plan.
