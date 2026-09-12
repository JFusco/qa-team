---
status: "implemented"
executed: true
evidence: ["scripts/qa_harness_lib/tickets/jira.py; 66 focused provider and architecture tests passed; CEC-4 verified all nine fields, backlog placement, and read-only duplicate reuse"]
source_tool: "codex"
source: "codex:/Users/joe.fusco/.codex/sessions/2026/09/12/rollout-2026-09-12T08-37-49-01a0959f-bdf6-7fa3-9172-40fe0376811d.jsonl, codex:/Users/joe.fusco/.codex/sessions/2026/09/12/rollout-2026-09-12T08-52-02-01a095ac-c069-76e0-a921-ac99a5120978.jsonl"
topics: ["jira-ticket-delivery"]
digest: "1f51924c5e6e5236a44d1b5952a46aa83b9d6b67b8367af7bbb2b3872c927b22"
---

# Global Jira Ticket Creator with QA Team integration

## Summary

Create `jira-ticket-creator` under [~/.agents/skills/](/Users/joe.fusco/.agents/skills), alongside your GitHub and Azure creators. Both your Codex and Claude skill directories already link there, so one installation serves both.

The skill will handle standalone Jira requests and act as QA Team’s Jira publisher.

## Global skill

- Add `SKILL.md`, minimal UI metadata, and focused references for field mapping and QA Team handoffs.
- Support drafting and creating Jira Cloud tickets from a project/board URL and supplied details. Infer the appropriate available issue type; use Bug for QA defects.
- Use connected Atlassian tools to resolve destinations, discover required fields, search duplicates, create tickets, and verify saved contents. Keep the skill independent of QA Team’s code and artifacts.
- Treat standalone “create/open this ticket” requests as authorization for the requested creation. Draft requests remain drafts; QA Team calls retain their existing filing selection.
- Discover fields per project and issue type. Preserve supplied values, ask only for missing required information, and never silently discard a requested field.
- Verify the returned project, issue type, title, fields, labels, key, and URL. Reconcile uncertain writes before attempting another creation.

The skill provides reusable instructions; authenticated Jira tools remain a separate prerequisite.

## Ticket contents

For CEC, use the fields already inspected:

| Content | Destination |
|---|---|
| Finding description, impact, acceptance criteria, evidence | Description |
| Preconditions and reproduction steps | Steps to Reproduce — `customfield_14103` |
| Expected behavior | Expected Results — `customfield_14104` |
| Current behavior | Actual Results — `customfield_14105` |
| Deployment environment | Project Environment — `customfield_11901` |
| OS, browser/version, viewport, screen dimensions, scale, build | System Information section in Description |

Revalidate these IDs against connected metadata before use. Keep CEC’s mapping scoped to that project; discover mappings elsewhere.

Record known system facts accurately, distinguish viewport from screen dimensions, and mark missing information “Not recorded.”

## QA Team integration

- Extend Jira support through target validation, scans, rendering, manifests, filing preflight, receipts, and reports.
- QA Team owns finding evidence, deterministic payload generation, tracking keys, draft review, and selected `FILE` authority.
- The global creator owns Jira discovery and external operations. It receives the exact selected payload and publishes it without rewriting reviewed content.
- Pass resolved destination, fields, labels, tracking key, operation, retry constraints, and authority digest. Return verified identity, field verification, and `created`, `reused`, `partial`, or `failed` status.
- Normalize equivalent project/board links to the same tracking identity. Resolve ambiguous boards before filing and verify board visibility separately.
- Preserve GitHub/Azure behavior and ordinary QA’s ticketing-off default. Update usage documentation and required repository history/graph outputs.

## Validation and defaults

- Validate the skill and independently exercise standalone drafting, creation requests, missing fields, ambiguous destinations, duplicate handling, and QA-authorized payload preservation using mocked tools.
- Run focused Jira/harness tests, existing provider regression tests, and repository checks.
- After Plan mode ends and Jira tools are connected, create the **one already-authorized mock Bug** in CEC: **[QA Team Mock] Jira filing integration verification**. Clearly identify synthetic content, populate the mapped fields, leave Sprint unset, verify saved contents and board 9121 backlog visibility, then confirm duplicate detection reuses it. Return its link and retain it for inspection.
- Initial scope remains Jira Cloud, connected tools, and QA Team’s **draft-then-select** workflow. No Jira configuration changes, direct API-token integration, or ticket attachments.
