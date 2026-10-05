---
title: Preserve confirmed observations at deadlines
date: 2026-10-05
topics: [companion-skills-and-evaluations]
plans: [2026-10-05-preserve-confirmed-observations-at-deadlines-944355785a.md]
issue: 'https://github.com/jfusco/qa-team/issues/131'
issues: ['https://github.com/jfusco/qa-team/issues/131']
---

# Preserve confirmed observations at deadlines

The separately authorized NEW-OBSERVER-001 repair extends [JFusco/qa-team#131](https://github.com/JFusco/qa-team/issues/131) and [PR132](https://github.com/JFusco/qa-team/pull/132) without changing the completed Mapper parameter-schema correction. Text/value read timeouts previously returned a confirmed-absence marker regardless of whether the target existed, allowing a late read to replace an earlier confirmed value.

The shared host now returns the existing empty, absent observation only when a presence count confirms zero matches after a text/value timeout. Otherwise it propagates the read timeout. The unchanged outer deadline catch preserves prior confirmed evidence after a late timeout; an initial or early unavailable read fails closed. A failed count is wrapped locally so even a count error named `TimeoutError` cannot be swallowed by that outer read-timeout catch. Genuine empty values remain present, and newly confirmed absence may replace older evidence. No wire field, deadline, action dispatch, identity, scope, mutation or cleanup contract changed.

Two permanent tests exercise the actual imported host module and JSONL attach/execute/close protocol with a controlled Playwright client and logical clock. Their 26 scenarios cover both predicates, initial/early/late unavailability, confirmed and newly confirmed absence, genuine empty values, non-timeout errors and failed count probes, including timeout-named count errors. They also check one action execution, target identity, connection/cleanup and the existing operation budget. No extracted source or copied polling algorithm forms retained acceptance coverage. The pre-fix source failed 20 scenario assertions; the owning-module and Mapper suite then passed 33 tests.

Both original browser test files remain byte-identical. The companion's original 100 ms `Pending` mismatch/scope/popup case and Playwright's original 100 ms missing-target case each passed five fresh owned fixture repetitions without retries. These local fixtures are separate from product browser or provider evidence.

The two earlier hosted attempts remain failed receipts: each had one failure among 31 tests, in 105.885s and 99.353s. Their traces do not distinguish an initial timeout from a late timeout. Controlled protocol proof establishes the observer contract defect and corrected behavior, without proving the phase or cause of those particular failures. The repair does not guarantee hosted timing success or manufacture an observation when its initial read is unavailable.

The [executed correction plan](../plans/2026-10-05-preserve-confirmed-observations-at-deadlines-944355785a.md) preserves the separate scope. Full native CI, release preflight and independent recheck were pending at documentation freeze; final receipts belong to the external implementation handoff. Hosted Quality must pass on the reviewed revision before ordinary merge and normal release. Consumer pin/archive adoption still waits for the exact verified release. Previously reviewed schema bytes, plans, journals, native guards, stopped live evidence and provider history remain unchanged; no paid QA retry is authorized by this repair.
