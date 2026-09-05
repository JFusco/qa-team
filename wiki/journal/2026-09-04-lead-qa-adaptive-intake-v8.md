---
date: "2026-09-04"
topics:
  - qa-team-architecture
plans:
  - 2026-09-04-lead-qa-adaptive-intake-and-deployment-gate-3fc518d6c4.md
---
# Add Lead QA adaptive intake and the v8 deployment gate

## What changed

The Lead now owns a sealed, revisioned adaptive intake before discovery and specialist routing. Complexity alone does not trigger an interview: a CMS, branching, gated, stateful, form-based, multi-step, cross-module, or multi-persona signal must coexist with a material unknown affecting safety, expected behavior, coverage, or routing. Simple runs and fully specified complex runs record `not-required` without questioning.

Stage 1 contains related access, safety, expectation, or routing questions in batches of at most three. The Mapper runs only after its own gates resolve. Stage 2 permits one follow-up batch for product decisions exposed by browser discovery, and each question must cite Mapper evidence without elevating observed behavior into a requirement. Question records carry provenance, response shape, recommendation, answer state, affected target categories, and exact gates.

The harness moved current artifacts to `browser-qa/v8`, added `intake` templates and validation, added `mapper-packet --intake` and `bind-intake`, and made `contract.intake` mandatory. Plan validation cross-checks the intake seal, safe boundary, discovery state/evidence, role assessments, and affected plan entities. Packet routing omits only gated roles and cases while continuing independent work. Final reports preserve unresolved questions, blocked work, affected roles, and exact question IDs as incomplete reasons and residual risk. v7 and earlier artifacts fail with a fresh-v8 restart instruction.

CMS intake resolves platform/version, tenant, content, locale, persona, workflow, test-data, and restoration facts before asking. It cannot request non-production publication permission already supplied by the blanket scoped publish-and-restore policy. Ticket questions remain independent and hold only provider-specific activity.

## Why

The earlier one-question guidance could not represent several related blockers, preserve clarification provenance, or selectively gate deployment. The v8 intake makes the Lead's planning decisions inspectable while preventing one unresolved branch, CMS case, or ticket destination from stopping unrelated QA.

## Evidence

- [Executed plan](../plans/2026-09-04-lead-qa-adaptive-intake-and-deployment-gate-3fc518d6c4.md)
- [QA team architecture](../topics/qa-team-architecture.md)
- [GitHub issue JFusco/qa-team#18](https://github.com/JFusco/qa-team/issues/18)
- Local branch `codex/issue-18-lead-qa-intake`
- `scripts/qa_harness_lib/intake.py`
- `scripts/tests/unit/test_intake_contract.py`
- `pnpm validate` passed with 205 unit tests, Playwright doctor, CMS catalog validation, skill/eval validation, and wiki integrity

The requested `enhancement` label was verified. The repository did not contain a `qa` label, and the user accepted proceeding with `enhancement` only before the issue was created.
