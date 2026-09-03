---
date: "2026-09-03"
topics:
  - qa-team-architecture
plans:
  - 2026-09-03-mirror-ai-orchestration-s-unit-test-layout-586e462c88.md
  - 2026-09-03-make-qa-closeout-actionable-and-provider-aware-78319c471c.md
  - 2026-09-03-harden-draft-authorization-and-discovery-cleanup-closeout-8b2c3df523.md
issue: "https://github.com/JFusco/qa-team/issues/4"
issues: ["https://github.com/JFusco/qa-team/issues/4"]
---
# Test layout and explicit ticket handoff

## What changed

The Python unit suites now follow ai-orchestration's `scripts/tests/unit/` convention. Package commands own the deeper paths, while Quality and pre-push continue to call stable package aliases.

The QA closeout contract now prompts near the start for `draft`, `auto`, or `off`. Target selection and publishing authorization are deliberately separate: if the destination is missing, the run asks only for the exact GitHub owner/repository or Azure organization/project, rebuilds an exact provider-specific preview after that selection, and then requests a separate deterministic authorization phrase before any external write. Safe testing can continue in provider-neutral draft mode while the target answer is pending. The finalizer emits the ticket mode, target, preview precision, overall status, one disposition per finding, verified links, and a deterministic next action. Human reports must end with **Ticket status and next step** and plainly state whether tickets were created, are ready as exact drafts, still need a project, are incomplete because a ticket gate is unresolved, or were disabled. A held draft now reports `drafts-incomplete` and never requests filing authorization.

The strict run-artifact contract advanced to `browser-qa/v3`. Every finding now carries a detailed description in addition to reproduction, actual and expected results, acceptance criteria, evidence, and resolved system context. GitHub continues to receive an ordinary structured issue. An Azure QA defect is a `Bug`: the six-section narrative is written as HTML to `System.Description`, the detailed finding and reproduction material to `Microsoft.VSTS.TCM.ReproSteps`, and environment details to `Microsoft.VSTS.TCM.SystemInfo`. Provider preflight records the fields' reference names, HTML types, writable state, and evidence; post-create verification reads the Bug back and matches each field's content digest before the result can be reported as created.

Cleanup is now an evidence-backed artifact inventory spanning discovery and specialist execution. Application drafts created by the current run are discarded or deleted after testing unless the user explicitly retains one or a documented investigation requires it. Pre-existing, shared, and ambiguously owned artifacts are protected from deletion. A pending discovery cleanup keeps the final cleanup and run incomplete, and retained discovery artifacts appear in residual risk. Ticket previews remain reviewable deliverables and are not treated as disposable application drafts.

## Why

A completed QA session could surface validated regressions and cleanup details without telling the user whether bug tickets existed or what input was needed to create them. It also risked conflating selection of a tracker project with authorization to write to that project. The two-stage handoff makes the external-write state and next decision unmistakable while preserving fail-closed authorization. Azure's dedicated Bug fields and read-back proof prevent a nominally successful create call from silently dropping reproduction or system information, and the cleanup inventory avoids leaving transient application drafts behind without risking user-owned data.

## Evidence

- `scripts/tests/unit/test_qa_harness.py` covers draft, automatic, and off-mode handoff; unresolved and resolved target stages; detailed descriptions; provider-field preflight; Azure Bug rendering and read-back verification; origin sanitization; and artifact cleanup safety.
- `pnpm run test:unit`, `python3 -B scripts/validate_skill.py`, and `pnpm run verify:ci` provide the repository-level verification path.
- [Executed plan](../plans/2026-09-03-mirror-ai-orchestration-s-unit-test-layout-586e462c88.md) records the follow-up scope.
- [Actionable closeout plan](../plans/2026-09-03-make-qa-closeout-actionable-and-provider-aware-78319c471c.md) records the provider and cleanup contract.
- [Closeout hardening plan](../plans/2026-09-03-harden-draft-authorization-and-discovery-cleanup-closeout-8b2c3df523.md) records the final authorization and discovery-inventory gates.
- [QA team architecture](../topics/qa-team-architecture.md) records the durable test-layout and ticket-handoff decisions.
