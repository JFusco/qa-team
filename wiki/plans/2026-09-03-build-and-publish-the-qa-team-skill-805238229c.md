---
status: "implemented"
executed: true
evidence: ["SKILL.md; scripts/qa_harness.py; scripts/test_qa_harness.py (52 passing tests); scripts/validate_skill.py"]
source_tool: "repository"
source: "/Users/joe.fusco/Documents/Codex/2026-09-02/i-wa/work/qa-team-project-plan.md"
topics: ["qa-team-architecture"]
digest: "805238229c03cc97219b68def479841d05cde0de04764167572ad3a3e1cf4bf0"
---

# Build and publish the QA team skill

## Objective

Create a reusable `qa-team` skill that orchestrates hands-on browser testing across one or many modules and workflows, preserves separate Lead, functional/state, regression, and UX/accessibility responsibilities, and safely files confirmed findings to GitHub Issues or Azure Boards when explicitly authorized.

## Delivery plan

1. Define the run contract, browser safety boundary, specialist ownership, immutable handoffs, Lead-only triage, and completion semantics.
2. Author concise skill instructions with direct, selectively loaded references for browser execution, UX/accessibility, regression, role briefs, deterministic artifacts, and provider-specific ticket rules.
3. Implement a standard-library Python harness for plan validation, role packets, handoff validation, deterministic merge, Lead triage, tracker scan planning, gated manifests, idempotent ticket results, and final reports.
4. Add workflow evals, balanced trigger evals, structural validation, and adversarial unit coverage for authority, redaction, deduplication, artifact binding, and fail-closed publishing.
5. Initialize the repository context wiki with GitHub automation, record the durable architecture and delivery rationale, and validate graph freshness.
6. Install the repository at `/Users/joe.fusco/Projects/qa-team`, symlink `/Users/joe.fusco/.agents/skills/qa-team` to it, commit with a detailed message, and push `main` to `git@github.com:JFusco/qa-team.git`.

## Validation

- Run the official skill quick validator and the repository's stricter validator.
- Run all Python harness unit tests without creating bytecode artifacts.
- Exercise the documented CLI lifecycle on deterministic fixtures.
- Run the wiki installer drift check and repository wiki integrity check.
- Run `git diff --check`, verify the installed symlink, and verify the pushed remote branch.
