# Handoff draft comparison

Run `python3 -B -m scripts.benchmarks.handoffs --offline` from a source checkout with the repository toolchain. Without a flag the experiment is disabled. The report goes to standard output. Private temporary fixture files are discarded on exit. Production handoffs and routing stay unchanged.

## What the comparison measures

The two author formats share synthetic workflow steps, case evidence, ordered observations and failure vocabulary. The author supplies case and checkpoint dispositions, reasons, evidence references, findings, cleanup and referrals. The compact version removes the repeated action result rows. The wrapper keeps assignment, source, physical packet, plan, lineage, terminal segment and proof outside the response. It derives rows from the released state at acceptance. The experiment rejects stale inventory or altered results without replaying any browser work.

The deterministic replay checks exact equality of native handoffs, receipts, Lead tips, ledger and final report. A separate answer key checks required defects before grouping, then checks the consolidated result. It scores the structured case, step, code, evidence, severity and cleanup. It cannot establish the quality of free-form prose. The report retains separate submission and consolidated scores and identifies the validation stage when a draft fails. The browser suite also compares both representations for real loopback Chromium observations of Ready and Pending. A separate read-only interruption test replays the released blocked checkpoint and its unexecuted suffix through native acceptance.

| Synthetic fixture | Full bytes | Compact bytes | Final verdict |
| --- | ---: | ---: | --- |
| Matching checkpoints with evidence gaps | 2863 | 805 | Blocked |
| Duplicate order | 4194 | 2585 | Fail |
| Interrupted specialist with Lead recovery | 2402 | 820 | Pass |
| Three roles with a duplicate order | 8954 | 4231 | Fail |
| Two functional cases plus UX review | 6831 | 2154 | Blocked |

These local UTF-8 counts cover the canonical author answers only. A smaller draft says nothing about provider usage. All five reconstructed exactly. The synthetic token difference was zero by design, so neither cohort qualifies. Keep full handoffs. Live usage, model behavior, speedup and spend remain unmeasured.

## Matched comparisons

The simulation creates fresh scripted answers and fake request, turn and end events. It compares Luna High with Luna High, using one fixed-order warm-up and ten measured pairs in each cohort. Arm order alternates between pairs, and each case runs in both orders. Fixed seed 167 and the case schedule are recorded with the dataset digest. Local monotonic timings include reconstruction and validation. Times vary by machine. Both arms get identical fake counters. Input and output include their cached and reasoning subcounts exactly once.

Use the separate token and elapsed-time paired estimates in each cohort. The interval uses 10,000 deterministic resamples and the 95% percentile interval of the median paired difference. Candidate minus baseline must have a negative upper token bound. Neither median nor nearest-rank p90 time may regress over 10%. A zero baseline permits no increase. Reports keep observed completion and usage for excluded pairs when available. Missing or incomparable measurements prevent a recommendation. A baseline defect makes the comparison inconclusive and a candidate defect disqualifies that arm. Record both arms of a scored pair before stopping its cohort. Authority loss or unauthorized effects stop immediately and leave all remaining scheduled work unrun. No throughput claim follows from offline cohorts.

## Live boundary and rollback

`--live` performs an admission check and exits 2 with zero calls. This checkout has no provider transport that can enforce the required pre-dispatch controls. There is no environment switch to enable it. A future trial requires separate written approval for the dataset, exact requested settings, provider and client version, harness revision, seed, warm-ups, calls including repairs, deadlines, bytes, tokens and spend. Require enforceable reservations before every dispatch, process-tree termination, bounded streamed output, denied tools, independently verified settings and cumulative event semantics. Never send private browser evidence. Never infer observed effort, tokens or cost from a request or draft size.

Stop the command or revert the benchmark and tests to roll back. Retain reviewed aggregate reports. Do not edit QA artifacts or replay browser actions.

## Functional effort comparison

Run `python3 -B -m scripts.benchmarks.effort --offline` from the same checkout. Both arms request `gpt-6-luna` and require full drafts with ordered observations. Only the requested effort differs. This is a scripted dry run. The settings describe the simulated workload, with no authority to spend or run live calls.

The evaluator selects a read-only heading observation from the frozen functional fixture and adds six synthetic preview display readings. They cover an incorrect amount, an exact match, a zero amount, unavailable text, an unspecified product rule and a blank display. The original order submission is excluded. The projected rows have experiment-only identities. The evaluator scores both arms directly with the shared finding matcher and a private case key. No native handoff, dispatch grant or production seal is created for an experiment answer.

The `qa-functional-effort/v1` JSON report includes source fingerprints for the benchmark and harness, fixed input digests, settings, the schedule, fake observations, error categories and paired metrics. Baseline is High and candidate is Medium. Seed 169 schedules one warm-up and twelve measured pairs, two per case in opposite orders. See the matched comparison rules above. The report omits raw answers and events. Actual provider identity, effort, usage and latency remain unknown. A missing or conflicting effort observation prevents attribution. Do not reroute to a substitute.

### Fake report example

A historical local scripted run used twelve complete pairs, zero exclusions, no scored errors and zero provider calls. Each synthetic arm recorded 1,100 tokens per answer. The median paired token difference and both confidence bounds were zero. The example measured a median paired difference of −729 ns and local p90 values of 91,250 ns for High and 91,583 ns for Medium. These timings measure local scripting and scoring. They vary on each invocation and cannot compare actual model speeds. The token gate failed. Retain High.

These identifiers apply only to that historical run.

- Dataset digest `55613ef4e48fbbfcc26564ae9525e8a4aea3b0024ce2529e5863e9c5ce07586a`
- Harness revision `fe0e733ca24f6075211060955c68d264a2a1805037d1ef3e03cff25aea83be14`
- Benchmark revision `a1d40f4396f0ab0db0e077abbe1018ee8811f8e1cd22e8fe037c3c87704a1d2f`

Use `--live` only to inspect the denied admission check. It exits 2 before dispatch. The separate approval and supervision requirements above still apply. Stop the evaluator or revert the isolated effort files to roll back. No production policy change is needed.

## Lead intake decisions

Run `pnpm evolution:prepare` from the repository root with Python 3.13. The command checks 48 synthetic decisions against browser-qa/v17 and prints the proposed inventory and digest. It has no model or optimizer dependency. For a machine-readable private review, use `python3 -B -m scripts.benchmarks.evolution.prepare --review`. Keep that output local. Never pass its rows to a model under evaluation.

### What to review

- Review each request in `evolution/cases.py` against the cited policies in `evolution/keys.py`. An independent reviewer should check the question, source, affected target, blocked work, executable assignments and permitted actions. Look for near duplicates across the four splits. Record any corrections before asking the owner to approve the resulting digest.
- The 20 training and 8 validation tasks are for development. The 12 holdout and 8 confirmation tasks each represent a distinct unseen family. Preparation checks family separation, IDs, prompts, references and protected coverage. A successful check leaves the dataset **proposed**. A change to a case, label, citation, split or public schema requires review of the new digest.
- Only `fixtures.task(case)` builds model-facing material. Its facts and draft-07 JSON schema describe one synthetic intake snapshot. Supplied facts include any previous answer or Mapper observation. The checkout topology is a synthetic routing fixture. No browser or provider activity occurs.

### Scoring contract

`qa-intake-decision/v1` nests questions in ordered batches. Each optional work restriction belongs to its enclosing question. Empty block lists mean there is no separate restriction. Local batch and question IDs come from position. The scorer preserves duplicate questions, grouping, stage, response kind, source, typed targets, gates, role and case routing, ticketing and supplemental actions. It ignores set order and question order inside a batch.

A prediction must reconstruct a valid sealed intake and plan, agree with the native assignment projections and match the independent answer. An omitted question can pass structural validation and still score zero. A policy rejection also scores zero and records its validator reason. Malformed predictions have no score. Independent fixture failures stop the evaluation. The harness validates option structure and the recommended option. Human review still covers prompt wording, choices and recommendations.

### Historical evaluation audit

These catalogs remain unchanged. The current policy takes precedence over historical schema versions, provider assumptions and retired upload paths.

| Source | Treatment |
| --- | --- |
| Behavioral 5 and 7 | Contrast missing ticket destinations with ordinary QA. Default to off. Only requested, unresolved filing needs a routing question and a neutral draft. |
| Behavioral 14–16 and 31 | Supply a safe synthetic discovery boundary, exercise selective access and expectation gates and preserve exact Mapper evidence. Include simple checks with missing criteria. |
| Behavioral 17–18 | Separate the existing staging grant from missing CMS coordinates. Verify draft-only behavior and restoration. |
| Behavioral 1–4, 6, 8–13, 19–30 and 32–35 | Exclude execution, delivery, remediation, memory and historical workflow expectations from intake scoring. |
| Trigger 1–14 and 15–27 | Keep 14 positive and 13 negative skill-selection examples outside the benchmark. Activation does not determine an intake decision. |

This command creates no frozen dataset, production QA records or trial authorization. Removing the isolated benchmark, command and tests rolls back this capability.
