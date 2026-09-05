---
date: "2026-09-04"
topics:
  - qa-team-architecture
plans:
  - 2026-09-04-lead-qa-adaptive-intake-and-deployment-gate-3fc518d6c4.md
---
# Simplify the v8 Python harness and organize it by lifecycle

## What changed

The Python follow-up to the Lead QA v8 work is folded into the same architecture topic and executed plan. The flat `scripts/qa_harness_lib/` directory now has one shallow package level:

```text
qa_harness_lib/
  cli/          parsing, authority, command dispatch, artifact validation
  planning/     intake, plan contracts, coverage, templates, routing
  execution/    capture, handoff, ledger, scan, finalization
  cms/          catalog, authoring contract, execution, certification
  tickets/      targets, rendering, manifest, tracking, summaries
  remediation/  fix workflow, PR contracts, retry support, retest
  constants.py  stable schema and status values
  core.py       deterministic serialization and validation primitives
  handoff.py    established compatibility facade
```

Public package and CLI behavior remain stable through explicit exports. Internal modules import their concrete dependencies rather than package aggregates. The CMS catalog and certification work no longer depend back on execution, removing the hidden local-import cycle. Large orchestrators now expose named phases for capture, handoff, ledger merge, ticket validation, and finalization. Template literals remain declarative and are grouped by artifact family rather than wrapped in a generic builder framework.

The installer now validates stable package directories and entry files, then uses the real CLI import smoke test to prove the internal runtime closure. Its tests copy the package tree as a tree, so adding a cohesive module no longer requires editing parallel file inventories. Oversized contract and provider test modules were split by behavior.

## Simplicity constraints

The review used the [RankSage article on AI-generated code verbosity](https://blog.ranksage.ai/why-ai-cant-write-optimized-code-the-verbosity-problem-and-how-to-solve-it-d9339bb9b290) as a risk lens. The implementation adopted bounded modules and control flow, guard-style orchestration, static architecture checks, incremental tests, and an adversarial human-style review. It intentionally rejected registries, factories, dependency injection, dynamic module aliases, and generic schema mechanics because they would add navigation and indirection without reducing domain complexity.

The enforced limits are:

- every repository Python file is below 800 lines;
- no Python source line exceeds 200 characters;
- every non-declarative production function is at most 250 lines;
- production functions are limited to 60 branch nodes and six statement-nesting levels;
- implementation imports are explicit and the complete nested relative-import graph is acyclic;
- the package has exactly one domain-directory level.

## Review findings and fixes

- The earlier sub-1,000-line split still left 500–840-line functions. Capture, handoff, ledger, ticket, and finalization logic was separated into named validation or summarization phases.
- CMS compatibility wrappers concealed a catalog/execution cycle from the old top-level-only graph test. Catalog, contract, execution, and certification now form an acyclic dependency direction, and the guard scans imports inside function bodies too.
- Moving `cli.py` into a package initially broke tests that patch the public `print_json` seam. The error boundary now lives in `cli/__init__.py`, preserving the public seam without dynamic mutation.
- A hand-maintained installer list duplicated every internal module. Stable package preflight plus the CLI import smoke test now covers incomplete runtimes with less coupling.
- Two test files exceeded the new readability ceiling. They are split into contract/finalization and general/provider ticket behavior while retaining the same tests.
- The final import and validation-call scan found several lines over 200 characters. They were expanded in place, and the architecture guard now prevents dense lines from bypassing the file-size goal.

## Evidence

- Largest repository Python file after cleanup: 746 lines (`tickets/manifest.py`)
- Largest non-declarative production function: 249 lines (`cli/parser.py:build_parser`)
- Highest production branch count: 60 (`cms/execution.py:validate_cms_execution_trace`)
- Architecture guard: 8 tests passed
- Full unit suite: 212 tests passed, including the loopback Playwright fixture
- [QA team architecture](../topics/qa-team-architecture.md)
- [Lead QA Adaptive Intake and Deployment Gate](../plans/2026-09-04-lead-qa-adaptive-intake-and-deployment-gate-3fc518d6c4.md)
