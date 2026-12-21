---
title: Preserve sealed read-only errors during incomplete closure
topics: [readonly-lead-closure]
issue: 'https://github.com/jfusco/qa-team/issues/160'
issues: ['https://github.com/jfusco/qa-team/issues/160']
---

# Preserve sealed read-only errors during incomplete closure

CEC-154 exposed a mismatch between native tool-error records and the existing safe read-only interruption closure. The reducer accepted interrupted results but refused an otherwise identical sealed error, retaining a claim after its worker stopped.

Only the terminal-status predicate changed. Ownership, no-open-call, prior completion and whole-queue mutation guards remain. Parameterized regressions cover both statuses, reject future mutation queues and invented passing checkpoints, and verify original call bytes survive ordinary release and interrupted handoff.

The baseline reproduced the error-specific fence; 35 focused tests and 748 unit tests (3 skipped) passed the prototype. Normal repository and hosted checks govern delivery. This record does not claim CEC-154 acceptance or a successful live closure.

Issue: [JFusco/qa-team 160](https://github.com/JFusco/qa-team/issues/160).

The first hosted readiness run on PR 161 failed an existing Linux detached-child
cleanup assertion without including the result or tracker diagnosis. The test
now retains the original cleanup return and tracker error in its failure
message. It executes the same cleanup calls with unchanged deadlines,
ownership checks, signals and assertions. This improves evidence for the
disposable test only; it neither fixes nor diagnoses a live helper case.
The next readiness failure moved to a different fake-process case. The shared
fixture helper now records the unchanged stop and confirmation returns for all
fake trials, so a future assertion includes the failed phase and tracker error
without adding another process inspection or signal.
