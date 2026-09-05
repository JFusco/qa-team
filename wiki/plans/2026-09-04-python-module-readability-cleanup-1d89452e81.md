---
status: "implemented"
executed: true
evidence: ["scripts/qa_harness_lib; scripts/tests/unit; 207 Python unit and capture tests"]
source_tool: "repository"
source: "/Users/joe.fusco/Projects/qa-team/.codex-python-module-readability-plan.md"
topics: ["qa-team-architecture"]
digest: "1d89452e81c58c2bd7f2a5c4a2f6b1d18b5b1f6225fa6f2daa5661c8b626a412"
---

# Python Module Readability Cleanup

## Objective

Keep every repository Python file below 1,000 lines and make the browser-QA implementation easier for humans and models to navigate without changing its public behavior.

## Work

- Split the oversized harness modules along existing responsibility boundaries: CMS execution, tracker validation, ticket rendering, remediation retry/decision primitives, and CLI authority loading.
- Split the monolithic harness unit test file into focused suites with shared fixture modules.
- Preserve the package-level API, command-line interface, sealed-artifact behavior, and acyclic import graph.
- Update installer payload checks and tests for all new runtime modules.
- Add an architecture test that rejects any repository Python file at or above 1,000 lines.
- Add a contract test that preserves the Lead-owned brief and prevents the Workflow Mapper from inventing acceptance criteria.
- Run the full unit, skill, CMS, Playwright, setup, and wiki validation chain.

## Completion criteria

- No repository Python file has 1,000 or more lines.
- Focused tests and shared fixtures replace the prior test monolith.
- Existing public imports and CLI entry points continue to work.
- The full repository validation passes.
