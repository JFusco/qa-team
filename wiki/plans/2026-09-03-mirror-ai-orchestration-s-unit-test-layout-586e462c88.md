---
status: "implemented"
executed: true
evidence: ["scripts/tests/unit; package.json; scripts/qa_harness.py; SKILL.md; README.md; 107 unit tests"]
source_tool: "repository"
source: "/Users/joe.fusco/Projects/qa-team/.codex-plan-test-layout.md"
topics: ["qa-team-architecture"]
digest: "586e462c88a2c6a360ffd247c3483fc6c7268edaedbedafa847536f406bf642f"
---

# Mirror ai-orchestration's unit-test layout

## Summary

Move QA-team's Python unit suites into the same `scripts/tests/unit/` structure used by ai-orchestration, centralize the path in package scripts, and make the post-review ticket handoff explicit in both the runtime report and human-facing instructions.

## Implementation

- Move harness, installer, and Git-hook tests into `scripts/tests/unit/`.
- Update repository-root and Python import resolution for the deeper test location.
- Point `check:setup` and `test:unit` at the new paths while leaving CI and hooks on package aliases.
- Update the README repository tree and make the Lead-owned, mode-gated ticketing lifecycle explicit.
- Add deterministic final-report ticket dispositions and a concrete next action for `draft`, `auto`, and `off` runs.
- Require an early ticket-routing prompt when the provider, destination project, or mode is omitted; continue safely in draft mode if the user does not answer during testing.
- Require the human run summary to state whether tickets were created, list per-finding outcomes, and end with the exact continuation needed.
- Preserve historical wiki evidence that names the original test paths, record the new layout, rebuild the graph, and run the full CI verification.

## Constraints

- Follow ai-orchestration's actual `scripts/tests/unit/` convention rather than adding a top-level `tests/` directory.
- Do not commit, push, or open a pull request.
