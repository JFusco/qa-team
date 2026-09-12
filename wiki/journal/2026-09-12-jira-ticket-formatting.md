---
title: Deterministic Jira ticket formatting and CEC-4 update
topics: [jira-ticket-delivery]
plans: [2026-09-12-deterministic-jira-ticket-formatting-683b3f8641.md]
---

# Deterministic Jira ticket formatting and CEC-4 update

The user found [CEC-4](https://verndale.atlassian.net/browse/CEC-4) hard to read and requested bullets, bold text, sections, and deterministic formatting for every ticket. The initial renderer used headings with plain paragraphs, including a long browser-profile line and literal numbered strings. Its QA preview also used the separate GitHub layout rather than the submitted Jira layout.

The shared `jira-ticket-v1` formatter now fixes eight sections: Description, Steps to Reproduce, Current Behavior, Expected Behavior, System Information, Acceptance Criteria, Evidence, and Additional Notes. It emits actual ADF bullet/ordered lists and strong label marks. System Information separates Application, Browser Profiles, and Test Context, with one attribute per labeled row. Missing facts remain Not recorded. Native fields reuse the Description section content, and the human Markdown preview is derived from ADF. The global skill requires the formatter for standalone authoring and documents the separately authorized existing-ticket formatting workflow.

The formatter source lives inside the standalone skill. The QA harness imports a relative symlink to that source, avoiding two implementations while allowing an independently copied skill to run without QA dependencies. A dedicated QA adapter projects existing facts into the content contract. The formatter rejects unknown keys/types, preserves literal content and meaningful list order, sorts profiles by ID, and produces identical JSON bytes for identical facts.

## Live edit and verification

A fresh authenticated read matched all original submitted CEC-4 fields, permitting the retained synthetic QA facts to be reused without overwriting later user changes. A second immediate pre-edit read matched the snapshot, including its update timestamp. Exactly one authorized edit updated Description plus native Steps to Reproduce (`customfield_14103`), Expected Results (`customfield_14104`), and Actual Results (`customfield_14105`). The title and synthetic-test facts were preserved.

All four saved ADF documents matched the exact submitted payload, including structure and formatting marks. Numeric ID `1364837` and key CEC-4 matched. Ten other requested fields remained equal: project, issue type, summary, labels, Project Environment, Sprint, status, priority, assignee, and reporter. Only the expected automatic update timestamp changed. Sprint remained null. There were no creates, comments, or workflow changes in this follow-up.

The refreshed authenticated Jira page visibly rendered the section hierarchy, bullets, numbered steps, and bold labels. DOM inspection confirmed actual H2/H3 elements and strong marks, and matching ordered reproduction lists in Description and the native Steps field. Native current/expected fields rendered as bullets. Connector snapshots, exact update payload, preview, and four per-field digests remain local under `/private/tmp/qa-jira-formatting/`. The original creation receipt under `/private/tmp/qa-jira-live-verification/` was preserved.

## Checks

All 74 focused Jira formatting, Jira ticketing, existing provider, action-preflight, merge/ticketing, and architecture tests passed. Eight new tests cover fixed structure and unknowns, matching previews/native fields, deterministic bytes, standalone CLI isolation, literal and multiline content preservation, native string/system mappings, rejection of formatting loss and preview divergence, and invalid-input rejection. Ruff, gradual mypy, the main skill validator, and the companion skill validator passed. The earlier implementation's full 658-test result remains recorded in its original journal; this follow-up used checks scoped to the formatting change.

See the [executed plan](../plans/2026-09-12-deterministic-jira-ticket-formatting-683b3f8641.md), [format contract](../../skills/jira-ticket-creator/references/ticket-format.md), and [durable Jira topic](../topics/jira-ticket-delivery.md). Work remains on `codex/jira-ticket-creator`, tracked by [JFusco/qa-team#45](https://github.com/JFusco/qa-team/issues/45).

## Follow-up: use Jira's existing Description label

The user pointed out that the embedded Description heading duplicated Jira's own field label. The formatter now begins directly with description text and impact, followed by the seven remaining named sections. The shared preview and heading contract follow the same layout. The global skill explicitly forbids repeating the Description label inside its body. All 22 focused Jira formatting/ticketing tests, Ruff, and both skill validators passed after this correction.

A fresh authenticated read preceded one Description-only edit to CEC-4. Read-back confirmed that the only removed content was the first redundant heading node, all other Description nodes were identical, and the other requested fields were unchanged except the automatic update timestamp. The refreshed Jira DOM showed exactly one Description heading: Jira's own field label. Evidence remains local under `/private/tmp/qa-jira-description-heading/`.
