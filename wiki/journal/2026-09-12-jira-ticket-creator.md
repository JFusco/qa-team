---
title: Global Jira ticket creator and verified QA delivery
topics: [jira-ticket-delivery, qa-team-architecture]
plans: [2026-09-12-global-jira-ticket-creator-with-qa-team-integration-1f51924c5e.md]
---

# Global Jira ticket creator and verified QA delivery

The user requested a globally available Jira creator, reusable independently and by QA Team when given a project or board link. The companion is maintained in `skills/jira-ticket-creator` and installed through `~/.agents/skills/jira-ticket-creator`. Both the user's Codex and Claude roots resolve to that same source. Implementation is on `codex/jira-ticket-creator`, tracked by [JFusco/qa-team#45](https://github.com/JFusco/qa-team/issues/45), labeled enhancement and documentation.

The harness now resolves Jira Cloud targets and complete create metadata, maps native text fields and allowed options, generates ADF payloads and project-scoped duplicate JQL, preserves selected `FILE` authority, and verifies every written field before accepting a created result. Receipts and reports retain numeric Jira IDs as well as keys and URLs. The creator owns authenticated remote operations; standalone draft/create requests preserve their respective authority. GitHub/Azure behavior, ordinary QA's off default, and the separate screenshot evidence boundary remain intact.

Live create metadata exposed a non-obvious selector rule: Bug's `issuetype.operations` is empty, while its allowed values establish that Bug ID `1` is valid. Validation accepts that specific create selector without treating ordinary non-writable fields as writable. The metadata also confirmed CEC project ID `33103`, all 20 create fields, the three ADF native fields, QA environment option `11501`, and the configured Medium priority default.

## Live result

The one user-authorized mock was created and retained as [CEC-4](https://verndale.atlassian.net/browse/CEC-4), numeric ID `1364837`, titled `[QA Team Mock] Jira filing integration verification`. Its application behavior and system values are explicitly synthetic; it is not a real CEC defect or an application QA result.

| Content | Verified Jira field |
| --- | --- |
| Description, impact, acceptance criteria, evidence, System Information | `description` as ADF |
| Preconditions and reproduction | `customfield_14103` as ADF |
| Expected behavior | `customfield_14104` as ADF |
| Current behavior | `customfield_14105` as ADF |
| Project Environment | `customfield_11901`, QA option `11501` |
| Destination | Project `33103`, Bug `1` |
| Title and tracking labels | Exact summary; `qa-team`, `qa-team-mock`, `qa-v1-bed1508516af403e4017b6ec` |

All nine submitted fields matched their saved values. The harness's result recorder accepted the created receipt and returned `unchanged` for an identical replay. A second exact-key connector search and read found the same open issue, and a newly derived QA action selected `reuse` with no create fields. Its reused receipt was accepted without any remote update. Total remote mutations: one create.

Sprint read back as null. The authenticated Chrome backlog for board `9121` showed `Backlog (1 work item)` containing the exact CEC-4 title and link with To Do status. No board filter, sprint, assignee, or workflow configuration was changed. Current Rovo preserved Description and custom-field ADF objects with explicit `contentFormat: adf`; read-back requested every written field and `responseContentFormat: adf`.

Raw connector responses, the synthetic action/authority artifacts, accepted created/reused receipts, duplicate evidence, and the browser backlog observation remain local under `/private/tmp/qa-jira-live-verification/`. Raw project and account metadata are not copied into the repository. The calling task did not expose the newly authenticated Jira tools, so a fresh bounded Codex CLI session used the existing authenticated MCP connection to perform discovery and the authorized live test.

## Verification

The focused Jira, existing-provider, filing-preflight, merge/ticketing, and architecture checks passed all 66 tests. The browser suite passed nine tests, and the capture unit checks passed three. Ruff, gradual mypy, main skill validation, and companion skill validation passed. The initial sandboxed suite could not bind loopback ports; the affected browser checks passed with the required local server access. The native Graphify update completed, and the earlier provider-only plan was recorded as superseded by the global-creator plan.

The final consolidated `pnpm run validate` passed all 658 tests in 653.010 seconds, including capture-doctor, CMS catalog validation, main skill validation, and wiki integrity. The live field-verification helper, canonical action revalidation, accepted result recording, and duplicate reuse checks all passed against CEC-4's actual connector read-back.

An independent skill review walked through standalone drafting/creation, a missing required environment, an ambiguous board, exact-key reuse, and the supplied QA `FILE` action using mock metadata and captured tool schemas. It established no concrete instruction defect. This was a static decision walkthrough, not an additional mock-tool or live execution; the separate CEC-4 test supplies the actual connector and ADF round-trip evidence.

See the [executed plan](../plans/2026-09-12-global-jira-ticket-creator-with-qa-team-integration-1f51924c5e.md), [durable Jira topic](../topics/jira-ticket-delivery.md), and [operator reference](../../references/jira-cloud.md).
