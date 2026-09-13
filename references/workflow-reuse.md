# Workflow reuse and effort

Workflow reuse is opt-in, independent of learning read/write mode. Enable it with the existing `memory-enable` command plus `--workflow-reuse`; omitting that flag disables reuse for future sessions. Never enable learning or reuse without the user's request. Sessions pin their configuration; finish active runs before changing it.

Before discovery, enabled recall writes `learning/reuse-catalog.json`: at most the bounded recalled workflow records, prerequisites, IDs, and digests. Inspect those recipes before mapping a familiar path. Match prerequisites against current requirements and current browser state; discover only unresolved steps. Required Mapper execution and validation are still mandatory. A remembered route is not current evidence.

When authoring the current `plan-input.json`, keep the full current contract and coverage. Replace an exact workflow with:

```json
{"reuse":{"memory_id":"qaw-example","record_digest":"sha256:record-digest","source":{"kind":"requirement","reference":"current-requirement-reference"}}}
```

For a shared segment on a related path, keep the current workflow topology and replace only a matching step with the same `reuse` object plus `step_id`. Optional `route_bindings: [{"from":"/products/a","to":"/products/b"}]` binds exact typed URL paths. It cannot rewrite selectors, mutation effects, or non-URL expectations. Every binding must match a typed URL target. Keep and check prerequisites and the connection to newly authored steps. No cross-project/persona/browser reuse is supported.

The source must be an explicit current requirement or user instruction in the intake. This confirms the intended expectation; the old observation never becomes fresh proof. The compiler resolves only sealed recalled records with exact digests and compatible scope, retains coverage, and emits a receipt binding the original input and compiled plan. An incompatible reference requires targeted discovery; an optional freshly authored `fallback` workflow/step allows unaffected references to compile. Do not recursively reuse a fallback or replay an uncertain mutation.

Use the normal emitted `agent-packets` argv. Do not manually expand whole remembered workflows or issue a model call per supported browser action. The existing `execute-browser-queue` host performs guarded operations, records actual evidence, stops on mismatches, and leaves uncertain operations for reconciliation. A product regression remains a failed current check, independent of whether the procedure was useful.

Use `run-next --run-dir RUN --evaluated-at TIME --advance` for Lead lifecycle work. It executes at most 32 native local bookkeeping commands in one process, reducing again from current artifacts after each transition. It stops for all required inputs (even when a file already exists), browser ownership/execution, provider operations, and review decisions. It never runs a shell or accepts an externally supplied action batch. Ordinary `run-next` remains inspection-only; `--advance` cannot be assignment-scoped. A repeated action is returned without replay, and the bound returns a fresh batch for the next invocation. Local outputs and authorities must remain inside the current run. Current seals, configuration, scope, freshness and browser guards are still checked; only successful context-free sanitization of identical JSON bytes/subtrees and secret scans under identical regex rules are memoized in bounded process-local digest caches.

Advancement records each internal reducer/command duration once, without an overlapping outer span. The summary's `harnessCommands` counts recorded logical commands; it is not a subprocess or model-tool-call count. Benchmark drivers must count their actual invocations separately and retain full elapsed time, including process startup and recall overhead.

After a run, `workflow-reuse-summary --run-dir RUN` shows validated compilation receipts, planning fallbacks, observed command costs, and actual browser-call counts. These are separate from QA outcomes. Missing model counters and full-run timing remain null. QA Operations can attach provider counters and elapsed time, then compare only matching baseline runs. Include recall/validation/fallback overhead. Never translate recall or compiled-step counts into seconds/tokens saved; show negative differences and unavailable measurements honestly. Local fixture benchmarks must be labeled as such.

A current request may also use `{ "workflow_id": "place-order", "source": {"kind":"requirement","reference":"current-requirement-reference"} }`, or a `step_id` plus source within the current workflow. The compiler selects only one exact recalled procedure; ambiguity requires discovery. This allows a caller with resolved coverage and requirements to compile without a model authoring turn.
