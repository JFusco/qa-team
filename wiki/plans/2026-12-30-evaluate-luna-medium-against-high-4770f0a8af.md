---
status: "implemented"
executed: true
evidence: ["Offline effort simulation and targeted scoring, identity, coverage and unchanged-policy checks"]
source_tool: "codex"
source: "JFusco/qa-team#169"
topics: ["workflow-reuse-and-effort"]
digest: "4770f0a8af48bc2788fd97a816ebfba6e5258f9ba2483187a30efab61332b049"
---

# Evaluate Luna Medium against High

Suggested title `test(qa): compare functional reasoning effort`

- [ ] Reuse the PR 3 runner, corrected frozen dataset, shared failure vocabulary and independent scorer. Select low-risk, read-only functional judgment only. Keep full handoff authoring fixed in both arms regardless of the compact trial outcome. Hold the model ID, prompts, evidence, budgets, tool restrictions and scoring constant. Change only requested `gpt-6-luna` effort from High to Medium.
- [ ] Keep experimental answers and request metadata outside production policies, seals, retry routes and QA runs. Score Medium as experiment data without relabelling its effort or changing native acceptance. Include seeded defects, clean cases, adjacent edge cases, insufficient evidence and product-decision outcomes.
- [ ] Exercise fabricated or missing evidence, severity and coverage drift, false positives, silent misses, timeout, unavailable effort, provider rejection and conflicting identity. No provider or model substitutions. Missing independently observed effort prohibits effort attribution and adoption.
- [ ] Deliver a reproducible sanitized report format and clearly labelled fake-runtime example containing dataset and harness revision, fixed inputs, arm counts, paired token and time differences, p90, errors, unknowns and disposition. Mark live results unmeasured until separately authorized observations exist.

### Verification and merge gate

- [ ] Require deterministic CI checks for dry runs, scorer failures, missing controls, provider unavailability and unchanged production model defaults. CI must make no provider calls or incur charges.
- [ ] Retain High in production. Apply the shared trial rules before any efficiency recommendation. A favorable experiment does not change routing in these four PRs.

**Rollback.** Disable or revert the isolated benchmark and documentation. Production routing remains unchanged.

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
