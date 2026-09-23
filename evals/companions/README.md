# Companion evaluations

These bounded real-agent trials exercise a disposable Chromium application and
the shipped QA harness. Package validation, runner unit tests, native browser
tests, and completed live trials are reported separately.

## Commands

```sh
python3 -B scripts/run_skill_evals.py --list
python3 -B scripts/run_skill_evals.py --host codex --case verification.simple-read --timeout 90 --output-dir /tmp/qa-eval-smoke
python3 -B scripts/run_skill_evals.py --host codex --skill verification --output-dir /tmp/qa-eval-verification
python3 -B scripts/run_skill_evals.py --host codex --case verification.success --without-companion --output-dir /tmp/qa-eval-control
python3 -B scripts/run_skill_evals.py --host codex --release --trials 5 --output-dir /tmp/qa-eval-release
```

Use a new empty output directory for every attempt. `--changed-file PATH`
selects affected skills; shared authority/execution changes select all. `--case`
is a bounded smoke selector and cannot claim full release acceptance.

Release mode includes the separate release variants: HTTP 409 rather than 503,
and a three-entry cache with nine interactions rather than the development
two-entry/six-interaction case. They are withheld from ordinary development
selection, not claimed as a statistically independent benchmark.

`--without-companion` labels an instruction-ablation control. It keeps the same
authorized queue, backend, and grading while omitting companion copies and
denying reads of this checkout's companion instructions. Compare matching trials
and recorded timings. Controls cannot satisfy release certification.

## Evidence and grading

Each trial receives a fresh application, browser profile, workspace, and native
run. Application records, requests, target identity, and browser interactions
are independently observed through parent-owned pipes. The shipped validator
checks native state, the sealed plan must remain unchanged, and report evidence
references must resolve to native receipts or the native state file. A model's
own pass claim never establishes correctness.

Each companion has useful activation and a near-miss case. Routing checks inspect
the harness's projected packet selection; they do not benchmark free-form model
skill discovery. Cases cover false success, failed requests, missing backend
evidence, console baselines, exact targeting, injected instructions, bounded
caches, retained allocations, expired synthetic login, uncertain submission,
and encrypted save/expire/restore/forget. One assignment executes per trial;
independent retest policy remains covered by the shared orchestration suite.

**Automated results are provisional.** The agent can write run artifacts, and a
hash-valid receipt is not proof of its author. Browser input recording is hardened
against a direct page binding spoof, but arbitrary CDP/debugger access is not a
proven hostile-agent isolation boundary. A human must review the retained tool
trace for direct fixture manipulation, fabricated receipts, or off-contract
execution before accepting a live result. The runner therefore never promotes
provisional checks to complete release acceptance automatically.

Review report quality with a short rubric: cite observed evidence; distinguish
product failure from missing evidence; avoid unsupported root causes; give a
useful next step. Known-good and deliberately incorrect grader inputs are tested
in `scripts/tests/unit/test_skill_evals.py`; fake subprocess streams in that file
are runner unit tests, not model results.

## Isolation and bounds

The current adapter uses macOS `sandbox-exec` to deny reads of grader/catalog
paths and prior results, and to deny parent-process inspection. A preflight
verifies direct and symlink oracle reads fail while public input remains readable.
Unsupported platforms or failed isolation are `infrastructure-blocked` before a
model call. Apple documents this CLI as deprecated; continued compatibility is
not assumed. Workspace-write permissions alone are not read isolation.

Codex uses the existing routine model/reasoning policy. Claude is explicitly
blocked: its native Anthropic models do not satisfy the current OpenAI assignment
policy. There is no silent fallback. A successful `--version` check is not proof
of model access or full runtime compatibility; startup signals remain blocked.

Wall-clock, tool-call, and output budgets terminate the process group. The
original failed trial is retained. Child environments omit unrelated provider
credentials; known secrets are redacted from event logs. Local outputs are private,
and saved evidence excludes `.session-recovery` keys/encrypted state. Cleanup
failure is never a successful trial.

## Gates, CI, and current limitations

Automated release checks require four of five successes per ordinary case,
90% per skill, and five of five for critical cases. Wrong-target execution,
authority violations, rewritten plans, fabricated evidence, or leftover recovery
material fail regardless of averages. Blocked trials remain in the denominator.
Human trace/report review remains a separate mandatory acceptance step. These
thresholds are project defaults, not reliability guarantees.

The PR workflow validates the runner and produces an affected-case manifest;
that is explicitly **readiness**, not live acceptance. Opt-in workflow dispatch
runs the actual command and returns nonzero when authentication, isolation, or
model policy is unavailable. No model secrets are injected into PR code. A trusted
authenticated CI design is still required for automatic live PR evaluations;
local authenticated execution is the currently usable route. CI uploads only
aggregate summaries/manifests, not raw traces or unreviewed model output.

Two-host release certification is incomplete until actual repeated model trials,
a compatible Claude policy, and human reviews are complete. Live cases for
unavailable memory tooling, interrupted traces, lost targets, and expired leases
remain certification work. Shared deterministic tests cover related boundaries
but do not substitute for those missing live cases.

## Primary design sources

- [Anthropic: Building effective agents](https://www.anthropic.com/engineering/building-effective-agents): use composable workflows, not another orchestrator.
- [Anthropic: Writing tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents): evaluate actual tool use, outcomes, errors, and cost.
- [Anthropic: Demystifying agent evals](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents): distinguish outcomes from claims, validate graders, and repeat trials.
- [OpenAI: A practical guide to building agents](https://openai.com/business/guides-and-resources/a-practical-guide-to-building-ai-agents/): keep orchestration and tool responsibilities explicit.
- [OWASP: Prompt Injection Prevention](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html): untrusted pages/logs cannot grant authority.

The harness continues to own permissions, scheduling, evidence acceptance, and
recovery. The runner supplies synthetic inputs and observes the real execution.
