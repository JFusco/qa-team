---
title: Record absent assertions and safe development diagnostics
date: 2026-10-05
topics: [companion-skills-and-evaluations]
plans: [2026-10-05-record-live-observation-results-56042ca955.md]
issue: 'https://github.com/jfusco/qa-team/issues/136'
issues: ['https://github.com/jfusco/qa-team/issues/136']
---

# Record absent assertions and safe development diagnostics

[JFusco/qa-team#136](https://github.com/JFusco/qa-team/issues/136) repairs two reproduced native blockers from the authorized QA Operations attempt on QA Team 5.0.2. The text observer correctly emitted an empty value with `present: false` for a missing requested target, but native result validation rejected it after validating the absence marker. The persistence guard also treated the harmless literal console status `[HMR] connected` as malformed serialized data.

Native validation now accepts only the already validated explicit text absence. Empty text without an absence marker and empty URL results remain invalid. Expected/observed comparison retains the marker, so absence records a mismatch against a nonempty text requirement and cannot satisfy an empty-value expectation. An existing empty-value control remains distinct and may match. The persistence guard permits only the exact HMR literal; credential-bearing fields, nested or encoded structures, and malformed HMR/refresh extensions remain blocked before evidence is written. No action, assertion, timeout, authorization, cleanup, or sealed-receipt contract is relaxed.

The boundary tests cover valid and invalid absence shapes, the existing strict empty-string rules, harmless status persistence, and eight residual credential scenarios. Public `browser-call-complete` tests record absent text as mismatched, distinguish absent from present empty-value controls, and inspect native after-sidecars and closed calls. A real disposable HTTP/Chromium fixture drives the shipped `execute-browser-queue` command: navigation preserves the console status verbatim, the requested missing text completes with a mismatch and actual observation evidence, and the owned host binding closes. These are local fixtures, independent of provider or product evidence. Pre-fix receipts reproduce the boundary and public CLI failures.

The [executed plan](../plans/2026-10-05-record-live-observation-results-56042ca955.md) is archived as partial because independent review, hosted Quality, release, consumer pin adoption, and fresh live QA belong to the coordinator's subsequent gates. Focused checks, five fresh browser repetitions without retries, the full repository gate, and release preflight receipts are retained outside the checkout in the implementation handoff.

The original connected run `5efc714e-818e-4a34-8c63-db26d1c807cc` remains cancelled/not-run and has no final native QA report. Its policy workflow read the real control value as `read-write`; the requested overview text was absent. Owned worker/tab resources were closed and the original project limits restored. Historical native files, failed diagnostics, reconciled receipts, and provider state remain unchanged. Local acceptance does not establish a completed live QA outcome.
