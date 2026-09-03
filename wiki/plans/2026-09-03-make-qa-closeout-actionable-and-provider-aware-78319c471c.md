---
status: "implemented"
executed: true
evidence: ["scripts/qa_harness.py; scripts/tests/unit/test_qa_harness.py; SKILL.md; references/findings-and-ticketing.md; references/azure-boards.md"]
source_tool: "repository"
source: "/Users/joe.fusco/Projects/qa-team/.codex-plan-actionable-ticket-closeout.md"
topics: ["qa-team-architecture"]
digest: "78319c471cb35a51423b303bb7ddea2733b2e8f960bbd2273ad26c0b70c3358f"
---

# Make QA closeout actionable and provider-aware

## Summary

Make the end of a browser QA run unambiguous: resolve how findings should be handled, collect the exact tracker project before provider work, produce complete defect content, verify Azure's dedicated Bug fields, and clean up safe current-run application drafts.

## Contract changes

- Ask near the start whether ticket handling is `draft`, `auto`, or `off`, defaulting safely to draft behavior while a response is pending.
- Treat tracker selection and publishing authorization as two distinct decisions. When the provider target is unresolved, ask only for the exact GitHub owner/repository or Azure organization/project; regenerate an exact provider-specific preview before requesting authorization to publish.
- End every report with a deterministic ticket status and next action. State plainly whether tickets were created, remain drafts, or were disabled.
- Require every finding to include a detailed description, reproducible steps, actual and expected behavior, acceptance criteria, evidence, and resolved system/environment context.

## Provider behavior

- Keep GitHub findings as ordinary structured issues.
- Treat Azure QA defects as Azure Boards `Bug` work items. Put the six-section narrative in `System.Description`, the detailed finding and reproduction sequence in `Microsoft.VSTS.TCM.ReproSteps`, and environment details in `Microsoft.VSTS.TCM.SystemInfo`.
- Discover and validate provider field metadata before publishing, including reference name, HTML data type, and writable state.
- Read created Azure Bugs back and compare per-field content digests so a successful create response cannot hide dropped or misplaced content.

## Cleanup behavior

- Inventory application artifacts created by the current QA run and remove safe transient drafts after testing.
- Preserve pre-existing, shared, or ambiguously owned state. Retain a current-run draft only on explicit user request or for a documented investigation.
- Report the final disposition and direct evidence for every cleanup artifact. Ticket previews and issue drafts are deliverables, not application drafts, and remain available for review.

## Validation and migration

- Move the strict artifact contract to `browser-qa/v3`; reject earlier run artifacts rather than silently reinterpret them.
- Extend harness coverage for two-stage targeting, provider-specific previews, Azure field metadata and read-back verification, detailed descriptions, origin sanitization, and draft cleanup safety.
- Update human and harness documentation, archive this executed plan, update the dated journal and architecture topic, then rebuild and verify the wiki graph.
