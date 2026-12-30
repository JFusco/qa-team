---
status: "implemented"
executed: true
evidence: ["Offline comparison, paired scoring tests and loopback Chromium assertion controls"]
source_tool: "codex"
source: "JFusco/qa-team#167"
topics: ["workflow-reuse-and-effort"]
digest: "26ea3663cae34539b60d3a0a386dfe43b499b51667b0b47203b0f36e73ec1f61"
---

# Compare compact handoffs against full handoffs

Suggested title `feat(qa): trial smaller handoff drafts`

Enter only after PRs 1 and 2 meet their correctness gates.

### Isolated reconstruction

- [ ] Build an opt-in local experiment under `scripts/benchmarks`. Keep the production CLI, v17 handoff contract and full authoring path unchanged. Use private disposable scratch outside canonical run authority. The experiment cannot write tickets or alter real QA results.
- [ ] Freeze corrected synthetic cases, their evidence, expectations and released orchestration state. Give both authoring arms identical case context and canonical result information. Keep the scoring oracle private. Both authors supply findings, reasoning, dispositions, evidence references, blockers, cleanup and referrals.
- [ ] Require the full arm to supply the repeated checkpoint `action_results` rows. Validate them exactly against the frozen proof. In the versioned compact draft omit only those rows and reject attempts to supply them. Both arms reject model-authored proof references, execution authority overrides and worker-owned seals. Retain the action and result digests required inside full-arm result rows.
- [ ] Have the trusted wrapper bind run, plan, assignment, packet, executor, lineage, terminal segment and execution queue. Attach one proof reference to the compact draft outside author output. Use `orchestration/lineage.py` to derive the proof from current released state and `execution/handoff_execution.py` to index canonical results by case and checkpoint. Restore rows in queue order, preserving readiness exclusion, legitimate takeover and supported read-only interruption behavior.
- [ ] Recheck physical packets, current state and proof at acceptance. Use existing handoff validation, specialist receipt, Lead acceptance and ledger paths in scratch. Verify cleanup records against evidence. Reject stale, missing, wrong-case, mixed-run or changed authority. Never repair a draft by replaying browser work.

### Independent correctness and evaluation

- [ ] Recreate repository-owned success, seeded product failure, missing finding, blocked/not-run, duplicate and cross-case referral, tampered evidence, cleanup failure, interruption, stale authority and takeover fixtures. Include multi-action and multi-case examples. Reuse existing handoff fixtures and real-browser helpers without deriving the independent oracle from simulated expected observations.
- [ ] Run deterministic full-to-compact-to-reconstructed replay with identical frozen inputs. Require identical canonical handoffs, receipts, effective Lead tips, ledger, findings, cleanup and eligible final results. Negative cases must fail at their specified stage. Keep replay equality separate from independent model-author comparisons.
- [ ] Give both arms the same small, predefined vocabulary of possible `failure_code` values and their meanings. Use the existing finding identity convention in which `action_id` identifies the workflow step referenced by the checkpoint. Keep expected case-to-code assignments, seeded defect IDs and expected outcomes outside author prompts. Leave production finding identity unchanged.
- [ ] Define hidden expected defect records using case IDs, workflow/step identity, failure code, required evidence relationships and acceptable severity. Match validated submitted findings one-to-one before ledger grouping. Author-chosen candidate IDs carry no credit by themselves. Count missing, duplicate, extra and misattributed findings. Score case/checkpoint disposition, coverage, severity, cleanup and authority separately. Independently verify the resulting consolidated ledger.
- [ ] Include controls where equivalent structurally valid answers miss a required defect, different candidate IDs identify the same correct defect, an incorrect failure type cites the right checkpoint, and duplicate submissions would otherwise merge. Require the scorer to distinguish each outcome.
- [ ] Add a deterministic fake runtime and optional bounded real-author mode. Hold model and effort fixed at Luna High for the paired author comparison. Record independently observed request/event information, available actual settings, turns, repairs, usage, draft bytes, reconstruction costs and monotonic elapsed time. Reuse suitable supervision and effort-summary patterns without adopting the network-enabled evaluator defaults, raw event retention, inferred turn counts or fabricated usage from existing benchmarks.

### Verification and merge gate

- [ ] Enroll deterministic reconstruction, scorer, failure handling, fake-runtime accounting and off-switch checks in standard CI. Require exact replay, independent fixture correctness, correct failure stages and preservation of normal handoffs when the experiment fails or is disabled.
- [ ] Deliver the isolated evaluator, controlled results and instructions. Label byte measurements as local fixture evidence. Report negative results and unknowns. Live savings remain unmeasured until a separately approved trial satisfies the shared rules.

**Rollback.** Stop the evaluator and remove only disposable experiment files. Preserve approved evidence. Full handoffs remain authoritative.

## Shared trial rules for PRs 3 and 4

### Authority and supervision

- [ ] After the relevant PR merges, the Lead may run its explicit local trial command only after Joe approves a written experiment budget covering synthetic inputs, model and effort, maximum calls including warm-ups and repairs, wall time, output bytes, tokens and spend. Record approval, runner revision, dataset digest, provider/client version and requested configuration. Never send private browser evidence.
- [ ] Before dispatch, verify enforceable call and repair counters, per-call and overall deadlines, process-tree termination, bounded streamed output, tool denial and agreed token and spend limits. Reserve budget before every call. Unavailable required enforcement blocks live dispatch. A post-run event check cannot substitute for a pre-dispatch restriction. Do not assume CLI 0.180.0 provides reliable token caps, complete usage, tool isolation or independent effort reporting. No alternate API adapter is included.
- [ ] Inspect process events and final answers separately. Reject unexpected tool activity, malformed or incomplete events and unauthorized effects. Retain only sanitized metrics and evidence of the decision. Keep requested settings distinct from reported actual settings. Never derive usage from draft bytes, CLI invocation counts or requested effort.

### Matched design and scoring

- [ ] Pre-register fixed cases, pair counts, budgets, failure rules and root seed before dispatch. Alternate arm order. Exclude one designated warm-up pair per cohort from estimates and retain at least ten measured matched pairs per cohort. Count warm-ups against budget. PR 3 evaluates single-role and multi-role evidence cohorts separately. PR 4 evaluates the eligible functional cohort. Use independent author calls against identical frozen inputs within each pair.
- [ ] Capture cumulative usage across every actual turn and repair using verified event semantics. Total tokens equal input tokens plus output tokens, counting each once. Report cached input and reasoning tokens as subcounts only after confirming their inclusion in the parent counters. If inclusion, completeness or comparability cannot be established, classify the efficiency comparison as inconclusive. Include proof reconstruction in elapsed time.
- [ ] Keep all scheduled pair identities, failed calls, timeouts and missing observations in the report. Never replace a failed pair or impute zero usage. A candidate timeout or completion failure fails its quality gate. A baseline timeout makes that comparison inconclusive. Exclude incomplete pairs from numerical deltas and disclose their count. Incomplete required measurements preclude a positive recommendation.
- [ ] Stop on a missed required defect, new false pass, fabricated evidence, cleanup or authority loss or unauthorized effect. A candidate correctness failure disqualifies the candidate. A baseline correctness failure makes the comparison inconclusive and requires investigation of the baseline. Record both outcomes if both arms fail. Report remaining scheduled work as unrun. Require all expected results, no additional incorrect positives and no increase in completion failures.
- [ ] Reuse `_derived_seed`, `_paired_metric`, `_p90` and the regression calculation in `scripts/qa_harness_lib/benchmark.py` for experiment metrics. Use the preregistered root seed with cohort ID and metric name, 10,000 paired percentile-bootstrap draws and a 95% interval for the median candidate-minus-baseline delta. Report arm medians and nearest-rank p90, matched counts, completion rates and missing data. Keep the full telemetry report contract separate because it requires a different cohort and span inventory.
- [ ] Require each cohort independently to satisfy correctness, comparable identity and usage, an upper token-delta confidence bound below zero, and no more than 10% regression in either median or p90 elapsed time. A zero baseline permits no positive regression. Do not pool away a failing cohort. Treat small pilots as directional evidence and require separate approval for any later production change.
- [ ] Test the statistics with fixed pairs where adding cached or reasoning subcounts twice reverses the token conclusion, where separate arm medians disagree with the paired median, and where a timeout or missing observation prevents promotion. Verify deterministic seeds and per-cohort decisions.
- [ ] Offline evidence cohorts establish no browser concurrency. Any future parallel speedup claim requires the existing matched telemetry gates, linked spans, delegation waits and measured overlap. Parallel speedup is outside these four PRs.
