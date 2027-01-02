# Workflow reuse and measured effort

[JFusco/qa-team#67](https://github.com/JFusco/qa-team/issues/67) adds opt-in `memory-enable --workflow-reuse`. Exact compact workflow references and individual shared steps compile from bounded, scoped recall before plan authoring. Current requirement sources, coverage, persona/browser compatibility, prerequisites, sealed lineage and Mapper gates remain mandatory. Route bindings change only typed URL paths within allowed origins. Ambiguous, missing or invalid procedures require targeted discovery or a supplied current fallback.

The existing guarded browser queue executes every requested action and assertion afresh. Compiler receipts prove procedure selection, not product success. The summary separately derives exercise and product conformance from validated browser-call receipts. Memory validity, QA outcome, infrastructure state and effort remain independent. The rollout is default-off; enabling it is a workspace configuration choice.

Command spans use monotonic durations and cannot change command success. `workflow-reuse-summary` exposes compiled/fallback decisions, fresh browser operations and measured phase costs. Missing model or total elapsed counters remain null. QA Operations owns actual model-turn/token and end-to-end timing projection, comparative baselines and the Effort & savings view ([JFusco/qa-operations#17](https://github.com/JFusco/qa-operations/issues/17)). Counts of remembered records never imply savings.

## Real local fixture benchmark, 2026-09-13

`python3 scripts/benchmark_workflow_reuse.py --out /tmp/reuse-benchmark --pairs 5` uses live Codex gpt-5.6-luna (low) for cold procedure authoring and real Chromium for both lanes. Warm runs compile the existing procedure without a model call. The related-route case binds `/products/a` to `/products/b`. Ordering alternates, each lane retains identical coverage and executes two (exact) or three (related) fresh browser actions. Timings include authoring/setup, memory recall and compilation, guards, receipt writes and browser execution. Initial memory acquisition, broader production discovery and production QA are outside this benchmark.

Across five pairs per scenario, median elapsed reduction was 5,525 ms exact and 7,566 ms related-route; median input/output reductions were 7,550/182 and 7,698/303 respectively, with one fewer model turn. All measured gate metrics improved. These are synthetic-target measurements, not a claim about all live runs. Earlier development pilots failed malformed/unsupported model output validation before acceptance; the final strict-output run completed all ten pairs. The machine-readable [observations](../evidence/workflow-reuse-benchmark-2026-09-13.json) retain every final trial, coverage and receipt digests and phase overhead. The benchmark script retains raw model events locally for inspection.

Validation: full `pnpm run verify:ci` passed 720 tests; the later focused suite passed 11 tests including actual Chromium exact/related routes, stale records, scope escapes, prerequisite/ambiguity rejection and tamper detection. CI repeats the guarded browser regression without billable model calls.

## Reduce partial-reuse lifecycle overhead

[JFusco/qa-team#70](https://github.com/JFusco/qa-team/issues/70) follows the connected QA Operations benchmark, where partial reuse saved tokens but ran slower overall. The runtime adds Lead-only `run-next --advance`: up to 32 canonical local bookkeeping commands execute in one process, with a fresh reducer evaluation after every transition. The normal reducer remains available for inspection and assignment-scoped work. Every input, browser action, provider write, remediation and review decision remains an explicit boundary. Repeated actions are not replayed, the final result stays the existing sealed batch, and all local command paths/authorities must remain in the current run.

Successful context-free sanitization is memoized by a SHA-256 of canonical JSON bytes, with at most 1,024 whole-value digests, 4,096 recursive-subtree digests, and 2,048 secret-scan keys (bound to the exact regex rules), and no retained raw payloads. Parent field checks still run before reusing a validated child. Each call recomputes the hash; changed data is rescanned. This does not cache current configuration, namespace, expiry, artifact seals, plan/receipt authority or browser guards. Failed inputs are not cached, and diagnostics retain the current caller's path.

Advancement records nonoverlapping spans for each internal reducer and command, including local finalization/manifest work. Recorded logical commands and actual process/tool invocations are separate metrics. The Operations worker explicitly opts into advancement for normal execution and preserves ordinary `next` for inspection and terminal recovery. Its runtime pin targets implementation `b2172485402cfcb533b9b86fff3ea9dd80d9ae01`.


## Correctness and benefit are separate acceptance criteria

The user clarified that the goal is reliable reuse, with savings measured rather than assumed. A warm run can legitimately cost more when validating a small reused segment costs more than authoring it again. Timing is a diagnostic and reported outcome; a faster run with weaker coverage is a regression.

Validation requires the same current requirements and coverage, fresh browser assertions for reused actions, correct partial reuse without skipping new steps, current scope/persona/expiry checks, explicit fallback for stale or missing recipes, rejected tampering and changed authority, preserved browser/input/review boundaries, and unchanged application/catalog data. Existing compiler, guarded Chromium, authority and adversarial tests cover these conditions; the new cache and advancement tests exercise the additional risks of keeping validation work in one process.

The connected timing experiment covers exact and partial reuse on one short, read-only QA Operations workflow. Report each paired difference, median, range, faster/slower pair count, all failures and author/native/browser work separately. Five pairs describe this experiment; they do not establish a population-wide performance claim. Stale/invalid/ambiguous reuse and fallback are correctness regressions in the deterministic suite, not measured connected timing scenarios. Larger workflows, large catalogs, a changed live UI, realistic initial discovery and full Operations import/review are additional benchmark dimensions before broader savings claims. No speed threshold can override a correctness failure.


The follow-up correctness review checked the native sanitizer and secret-scan caches, local-command allowlist/role/path bounds, fresh reducer transitions, worker recovery semantics, unchanged benchmark requirements and browser-operation parity. No product checks were removed. A new real Chromium fixture regression compiles a valid remembered recipe expecting Ready, observes the current Pending value, and requires exercised reuse with product conformance fail and a sealed mismatched browser observation. The isolated fixture is a negative regression, separate from the connected timing site.

## Connected follow-up results

The fixed QA Operations follow-up used native `b2172485402cfcb533b9b86fff3ea9dd80d9ae01` and completed 19/20 passing runs with 1 failures. Exact and partial cases keep the same requested browser checks; every passing run has two cases, six checkpoints and eight fresh calls.

Exact: cold median 20.894 s, reuse median 13.148 s; difference of medians +7.746 s saved, median paired saving +7.753 s, reuse faster in 4/4 pairs.

Related: cold median 20.646 s, reuse median 20.775 s; difference of medians -0.130 s saved, median paired saving -0.130 s, reuse faster in 2/5 pairs.

[Final observations](../evidence/partial-reuse-optimization-2026-09-13.json), [paired variation](../evidence/partial-reuse-optimization-paired-analysis-2026-09-13.json), and [correctness review](../evidence/reuse-correctness-review-2026-09-13.json) are retained here. The [Operations topic](https://github.com/JFusco/qa-operations/blob/main/wiki/topics/partial-workflow-reuse-optimization.md) holds full provenance, receipt audit, author usage, prior failed/negative attempts and reproduction.

Both lanes use advancement, so common lifecycle savings are not all attributed to reuse. Partial reuse still needs an author call for new steps. The experiment is one short read-only workflow with known typed requirements on the real connected local app; it excludes initial discovery, historical acquisition, interactive Lead effort, Operations import/review and billing. Five pairs are descriptive, not a universal performance promise. Prior slower iterations are retained.

The small partial case does not establish total-time savings: it was 0.130 s slower by median, and three of five pairs were slower despite fewer author tokens. The single cold exact host timeout is preserved and tracked in [JFusco/qa-team#71](https://github.com/JFusco/qa-team/issues/71). No speed-dependent rerun was used to replace it. The production learning feature remains opt-in; record usefulness, current product correctness, infrastructure completion and measured effort remain separate.

Published evidence contains measurements, outcomes and verification hashes. Internal project identifiers, absolute local paths and detailed diagnostic/browser observations remain in the local evidence archive; each redacted artifact records the SHA-256 of its full locally audited source.

## Safe continuation and capture evidence

[JFusco/qa-team#74](https://github.com/JFusco/qa-team/issues/74) repairs Lead fallback after an interrupted compiled action marked read-only, repeat-safe and non-mutating. The specialist must be revoked, and the Lead must obtain a fresh binding, claim, attachment lease and successful readiness result before retrying the exact action once. A pure queue projection retains the successful specialist prefix and the Lead replacement and tail, with one effective result per planned action. Original receipts retain their actual executor identities. Failed retries remain unresolved; mutating or uncertain operations do not gain an automatic retry path.

A Lead handoff's whole-run state digest records its original snapshot. Completing a dependent assignment may change that global state without changing the accepted handoff. Admission therefore verifies the current run, Lead, terminal segment, claim, lease generation, handoff/cleanup identities and exact execution proof rather than requiring global snapshot equality. Accepted handoffs and peer-reference digests are not regenerated after unrelated lane progress.

Capture evidence uses `browser-qa-capture/v2` while the run schema remains `browser-qa/v13`. Every successful index entry and sidecar records the exact checkpoint locator. Initial and retest handoffs compare the index locator with the plan; file validation also compares the sidecar with the index. Changing a meaningful text locator to `body` cannot satisfy the original checkpoint, even when its visibility assertion and artifact digests are otherwise valid. Older capture artifacts require recapture rather than inferred locator backfills.

Storage-state shape and an authenticated observing tab do not establish authentication in an isolated capture context. Use the existing assertion action to verify an application-specific session marker after protected navigation. Preserve semantic checkpoints when diagnosing a failed capture. Normal outcomes, handoffs and finalization still determine learning eligibility; restored browser access alone does not prove product success or useful learning. The separate intermittent provider-navigation investigation remains [JFusco/qa-team#71](https://github.com/JFusco/qa-team/issues/71).

## Bounded recall retains a usable recipe

A connected QA Operations pilot produced two eligible records for one workflow: a larger reviewed browser-derived record and a smaller requirement-derived record. Together they exceeded the mapper's 24 KiB result cap, and the previous lowest-rank eviction could remove the smaller record before discovering that the remaining larger record could not fit by itself. The valid catalog then yielded an empty pre-planning recipe index.

Byte-cap enforcement now checks whether a record can fit as the sole match. An individually oversized record is omitted before records that fit; when every selected record fits alone, ordinary relevance order still wins and the lowest-ranked record is omitted as before. The cap, native seals, scope, freshness, current-evidence requirement and omission diagnostics are unchanged. The connected reproduction retains one usable workflow and reports the other as omitted.

## Compare full and compact handoff drafts

Five synthetic fixtures reconstructed exactly through specialist receipts, Lead acceptance, ledger and finalization. Draft bytes decreased. Fake tokens tied and live savings remain unknown. Keep full production handoffs. [Decision and verification](../journal/2026-12-30-compact-handoff-comparison.md).

## Compare functional reasoning effort offline

The read-only effort simulation keeps full drafts in both arms and varies the requested Luna effort. Twelve synthetic pairs tied on tokens. Keep Luna High in production. [Decision and verification](../journal/2026-12-30-functional-effort-trial.md).

## Compact functional handoffs

[Issue 171](https://github.com/JFusco/qa-team/issues/171) limits compact authoring to a single functional case assigned to one Luna High specialist. The [handoff decision](../journal/2026-12-31-compact-functional-handoffs.md) records the referral boundary. Only recorded action rows are reconstructed. Judgment, references, cleanup and findings remain the specialist’s responsibility. Normal validation and receipt issuance follow expansion.

## Lead intake decisions

The [intake benchmark](../journal/2027-01-02-lead-intake-benchmark.md) evaluates questions and safe continuation separately from efficiency. Use `pnpm evolution:prepare` to validate a proposed dataset offline. The Lead may withhold a dependent verdict while independent work continues. Only reviewed, owner-approved labels can become a frozen comparison. An offline score cannot demonstrate a change in browser quality.
