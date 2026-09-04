---
status: "implemented"
executed: true
evidence: ["GitHub JFusco/qa-team#18; local branch codex/issue-18-lead-qa-intake; scripts/qa_harness_lib/intake.py; scripts/tests/unit/test_intake_contract.py; pnpm validate (205 tests)"]
source_tool: "repository"
source: "/Users/joe.fusco/Projects/qa-team/.lead-qa-adaptive-intake-plan.md"
topics: ["qa-team-architecture"]
digest: "3fc518d6c4ceeffc4ca8393683f3e7fad3a956bb04c7611b632deaf460299081"
---

# Lead QA Adaptive Intake and Deployment Gate

## Summary

Add a Lead-owned, two-stage interview before agent routing in `browser-qa/v8`.

- Trigger only when a CMS, branching, gated, stateful, form-based, multi-step, cross-module, or multi-persona signal coexists with a material unknown affecting safety, expected behavior, coverage, or routing.
- Resolve discoverable facts before questioning the user.
- Ask up to three related questions per adaptive batch.
- Allow independent work to continue while unanswered questions block only affected mapper, role, case, or ticket operations.

## GitHub issue and branch

- Target `JFusco/qa-team` and validate requested labels.
- Create or reuse `[Feature] Add adaptive Lead QA intake before agent deployment` without duplicates.
- Work from verified `main` on `codex/issue-<issue-number>-lead-qa-intake`.
- Do not push, open a PR, merge, or release.

## Implementation

- Replace the one-question restriction with Lead-owned adaptive intake and preserve independent ticket routing and the existing non-production CMS publish-and-restore grant.
- Advance current run artifacts to `browser-qa/v8`; reject v7 and earlier artifacts with a restart message.
- Add a sealed, revisioned intake artifact with complexity rationale, minimum discovery boundary, bounded batches, question/answer provenance, affected targets, role assessments, blocked work, and explicit gates.
- Add `template --kind intake`, `validate --kind intake`, `mapper-packet --intake`, and `bind-intake` interfaces.
- Require `contract.intake` in plans and cross-check its seal, lineage, discovery evidence/state, role assessments, affected plan entities, and routing.
- Omit only blocked specialist work from packets and carry exact question IDs into final incomplete reasons and residual risk.
- Update README, direct guidance, behavioral evals, unit tests, and context wiki history.

## Acceptance criteria

- Simple and fully specified complex runs record intake as not required without questioning.
- Complex runs with material unknowns produce bounded, source-backed question batches.
- Access or safety blockers stop mapper packets while unrelated product or ticket questions do not.
- Post-discovery questions cite mapper evidence without turning observations into requirements.
- CMS questions selectively block CMS work and never re-request non-production publication permission.
- Validators enforce provenance, target impact, revision digests, batch limits, recommendations, and gates.
- Finalization names selectively blocked roles/cases and exact question IDs.
- v7 artifacts receive the documented restart-with-v8 error.
- Unit tests, skill validation, behavioral eval validation, full `pnpm validate`, and wiki build/check pass.
