---
title: Preserve sealed read-only errors during incomplete closure
topics: [readonly-lead-closure]
---

# Preserve sealed read-only errors during incomplete closure

CEC-154 exposed a mismatch between native tool-error records and the existing safe read-only interruption closure. The reducer accepted interrupted results but refused an otherwise identical sealed error, retaining a claim after its worker stopped.

Only the terminal-status predicate changed. Ownership, no-open-call, prior completion and whole-queue mutation guards remain. Parameterized regressions cover both statuses, reject future mutation queues and invented passing checkpoints, and verify original call bytes survive ordinary release and interrupted handoff.

The baseline reproduced the error-specific fence; 35 focused tests and 748 unit tests (3 skipped) passed the prototype. Normal repository and hosted checks govern delivery. This record does not claim CEC-154 acceptance or a successful live closure.

Issue: [JFusco/qa-team 160](https://github.com/JFusco/qa-team/issues/160).
