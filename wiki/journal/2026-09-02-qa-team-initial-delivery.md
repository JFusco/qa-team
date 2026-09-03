---
date: "2026-09-02"
topics:
  - qa-team-architecture
plans:
  - 2026-09-03-build-and-publish-the-qa-team-skill-805238229c.md
---
# QA team initial delivery

## What changed

The repository now contains the `qa-team` skill, direct browser/UX/regression/provider references, a deterministic Python run harness, workflow and trigger evals, structural validation, and 52 adversarial harness tests. The repository wiki, graph tooling, advisory pre-commit hook, and canonical GitHub synchronization workflows were initialized in the same delivery.

The skill orchestrates a Lead QA plus functional/state, regression, and UX/accessibility ownership. Specialists operate the real browser and return immutable handoffs; only the Lead can triage, deduplicate, or process the ticket queue.

## Why

Browser QA combines nondeterministic observation with consequential external writes. Prose alone was not enough to guarantee role isolation, complete evidence, stable duplicate identity, safe retries, redaction, or honest completion. The harness therefore owns artifact schemas and phase transitions while the skill keeps browser judgment and UX expertise in role-specific guidance.

Automatic GitHub or Azure filing remains convenient, but only after exact authorization, target resolution, tracker search, privacy review, provider validation, and create-cap gates. Generated ticket content is complete enough for a developer to reproduce the problem and verify observable acceptance criteria.

## Evidence

- `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest test_qa_harness.py` — 52 passing tests.
- Official skill quick validation — passed.
- `python3 scripts/validate_skill.py` — valid with no errors or warnings.
- [QA team architecture](../topics/qa-team-architecture.md) records the durable role, lifecycle, evidence, and ticket-safety decisions.
- [Executed delivery plan](../plans/2026-09-03-build-and-publish-the-qa-team-skill-805238229c.md) records the implemented scope.
