---
date: "2026-09-04"
topics:
  - qa-team-architecture
plans:
  - 2026-09-04-python-module-readability-cleanup-1d89452e81.md
---
# Keep Python modules bounded and role-oriented

## What changed

Every repository Python file now stays below 1,000 lines. The browser-QA harness was decomposed into explicit CMS execution, tracker validation, ticket rendering, remediation retest/decision, shared remediation lifecycle, and CLI authority modules. Package exports and the CLI remain compatible, while the installer now preflights every new runtime file.

The prior 3,787-line harness unit-test file was replaced with focused contract, merge/ticketing, security/finalization, and remediation suites. Reusable plan and result builders live in two fixture modules. The architecture suite now rejects oversized repository Python files and cyclic harness imports.

The intake tests also make the Lead/Mapper boundary executable: the Mapper receives the Lead-owned minimum-safe discovery brief and instructions to return source-tagged evidence, but receives no acceptance-criteria authority and is forbidden from inventing expected behavior.

## Why

Large mixed-responsibility files consume unnecessary model context, hide ownership seams, and make targeted review harder. The hard ceiling turns readability into a maintained architecture property instead of a one-time cleanup.

## Evidence

- [Executed plan](../plans/2026-09-04-python-module-readability-cleanup-1d89452e81.md)
- [QA team architecture](../topics/qa-team-architecture.md)
- `scripts/qa_harness_lib/`
- `scripts/tests/unit/test_harness_architecture.py`
- `scripts/tests/unit/test_intake_contract.py`
- `pnpm validate`: 207 tests passed, with the pinned Playwright doctor, CMS catalog, skill validator, and wiki integrity check also passing
