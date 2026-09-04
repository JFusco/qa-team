---
status: "implemented"
executed: true
evidence: ["scripts/qa_harness_lib/intake.py; scripts/qa_harness_lib/intake_lineage.py; scripts/qa_harness_lib/routing.py; scripts/tests/unit/test_intake_contract.py; scripts/tests/unit/test_harness_architecture.py"]
source_tool: "repository"
source: "/Users/joe.fusco/Projects/qa-team/.codex-adversarial-review-plan.md"
topics: ["qa-team-architecture"]
digest: "8eaa8d0b8927a3fa2a3a60402097aa96a1b28c8b4e70c9ae8e6fe6d0bff09d6d"
---

# Adversarial Review and Hardening of Lead QA v8

## Objective

Attack the current v8 intake, Mapper routing, module-boundary, and compatibility changes as an untrusted caller; document every reproduced issue; fix the issues; and prove the corrected branch with the complete repository gate.

## Review targets

- Intake answer validation, sanitization, and cross-revision lineage.
- Lead-to-Mapper context completeness and authority boundaries.
- Selective blocking across cases, roles, scopes, and ticket operations.
- CMS non-production publication-policy enforcement.
- Public Python compatibility after module extraction.
- Installer payload completeness, import cycles, file-size limits, and full regression behavior.

## Completion criteria

- Each reproduced issue has a regression test and a durable review record.
- All validated findings are fixed without weakening fail-closed behavior.
- Every Python file remains below 1,000 lines.
- `pnpm validate` passes.
- The branch is committed with a detailed message and pushed to its matching remote branch.
