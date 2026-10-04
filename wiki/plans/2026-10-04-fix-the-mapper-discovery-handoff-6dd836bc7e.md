---
status: "partial"
executed: true
evidence: ["JFusco/qa-team#125; scripts/tests/unit/test_mapper_discovery.py; scripts/tests/browser/test_playwright_host.py"]
source_tool: "repository"
source: "/Users/joe.fusco/.codex/review-inputs/mapper-discovery-20261004T173527Z/candidate-plan.md"
topics: ["mapper-discovery"]
digest: "6dd836bc7e2042100413905293b543f6815f462c1d320ff77fc71ff3df1f3a79"
---

# Fix the Mapper discovery handoff

## Summary

Replace the current Mapper path with one required discovery flow across QA Team and QA Operations. Whenever Mapper is required, the worker-owned browser host collects native evidence before authoring starts.

There will be no opt-in flag, compatibility adapter, legacy execution path, or historical migration. Existing failed-run artifacts remain diagnostic evidence and are not resumed or rewritten.

Success means a fresh current-contract local fixture with zero observations reaches validated Mapper acceptance, planning, and dispatch of the two requested read-only cases. Preserve each supplied `externalId`, or test `id` when absent, as its native `case_id`.

## Native discovery contract

Advance the native protocol to `browser-qa/v16`; update its reducer, schemas, validators, host support, documentation, and current fixtures together. Keep the memory schema unchanged. Discovery uses its own small operation contract because no plan, assignment lane, binding, or attachment lease exists yet. Reuse browser adapters and native storage/validation primitives rather than creating Mapper orchestration lanes.

### Resource and scope

The worker supplies `mapper-discovery/resource-input.json` from trusted runtime configuration. Include the run identity, validated loopback endpoint, `BrowserHostConfig.endpointId` and `targetId`, the selected registered backend, packet browser-profile/persona identifiers, and permitted discovery effects. Use the existing Playwright backend for this Operations path. Allowed origins are the intersection of the worker profile, current project policy, and intake boundary. Preserve forbidden actions and cleanup requirements.

Add the worker bridge operation `discovery-scope`. Before writing the resource input, it validates the current native action and intake/packet lineage against the active worker job, configuration, and policy. It requires the canonical intake and packet source target to match the Operations request's normalized full environment URL, including its path. An allowed origin alone is insufficient. Reject unresolved Mapper gates, identity differences, unavailable registered capability, or a target outside the intersection before attachment or model authoring. Recheck current policy and worker activity for each round.

Native validation seals the resource as `mapper-discovery/resource.json`, binding the intake, packet, browser/profile/persona, endpoint/tab, allowed effects, and origins. The transport endpoint must pass the existing credential-free loopback rules. An existing resource cannot be replaced with different authority. Subsequent worker calls compare their configuration with this sealed resource; keep `verifyBrowserEndpoint` before and after discovery execution.

Later orchestration setup must use the same endpoint/tab identity, browser profile, and persona, and must not widen discovery's authorized scope. Enforce this in native setup acceptance and the worker setup preparation path. Leave post-plan ownership establishment to its existing mechanism.

### Reducer and execution interface

Add these action reasons:

- `mapper-discovery-resource-required`: worker-supplied resource input, accepted through `validate --kind mapper-discovery-resource --run-dir RUN --input INPUT --receipt-out RESOURCE`.
- `mapper-discovery-required`: execute one sealed round through `execute-mapper-discovery --run-dir RUN --round N --cdp-endpoint ENDPOINT --max-actions 4`.
- `mapper-draft-required`: accept the worker-saved structured draft through `apply-mapper-draft --run-dir RUN --round N --input DRAFT`.

Retain `mapper-result-validation-required` and `plan-required` after native result construction. Use `mapper-discovery-blocked`, `mapper-discovery-limit-reached`, and `mapper-discovery-reconciliation-required` as native stop reasons, not executable actions. Persist a sanitized stop record under `mapper-discovery/` when execution has been admitted; expose its validated status to the worker's existing decision handling. A blocked reducer batch carries no executable actions.

Route discovery before generic command and input handling. Resource input comes from the worker, never an author turn. Exclude browser discovery from `run-next --advance` local bookkeeping and generic `HarnessBridge.execute`; it must pass through the dedicated worker scope checks.

Store each round under `mapper-discovery/rounds/NNNN/`: `actions.json`, durable start records under `starts/`, sanitized observations under `observations/`, `receipt.json`, and worker-submitted `draft.json`. Keep final paths `mapper-result.json` and `orchestration/mapper-validation.json`. Do not create discovery state at post-plan setup, bootstrap, or state paths. Require physical run-local paths, safe parents, canonical encoding, and immutable writes. Identical retries reuse artifacts; conflicting bytes fail.

The new executor revalidates current authority and round state before attachment. It uses `make_browser_host`, host `attach`/`preflight`/`execute`, exact target checks, `has_secret`, `_has_unredacted_credential_field`, and `close()` teardown confirmation. Record the executor as the worker host acting for Mapper; retain Mapper model attribution separately. Return one final command status after teardown handling.

### Operations and bounds

The seed round navigates to the sealed discovery target and inspects it. Allow three probe rounds total, including the seed, with at most four operations per round and existing operation timeouts. A round must finish and have confirmed host cleanup before its authoring turn begins.

Support only typed `navigate` and `inspect-page` discovery operations. `inspect-page` is a document observation returning the actual current location, accessibility snapshot, and link destinations; it does not require an invented expected-value assertion or assignment identity. Add this read-only observation to the host interface without expanding ordinary execution permissions. Reject other actions, mutations, credential entry, and caller-supplied executable scripts.

Capture same-origin, in-policy link destinations as normalized paths, without query strings or fragments. Bind each destination to its originating observation and origin. Mark links whose query or fragment was removed; do not automatically navigate their stripped paths unless independently observed as query-free destinations. If such navigation is necessary, report the limitation. Apply URL sanitization to snapshot URL fields as well, so discarded query values do not survive elsewhere in the observation. Residual secret-like or credential-bearing evidence still fails closed.

Navigation must target the sealed starting URL or a destination actually recorded by an earlier inspection and still allowed by policy. Page content supplies candidate destinations, never permission. Preserve existing redirect, popup, and target-identity fences. Do not bypass authentication or workflow prerequisites to make a probe succeed.

After round three, the author may return only completion or blocking. A further probe request stops with the limit reason; it does not obtain another round or automatic repair turn. Existing sealed evidence does not convert that stop into accepted discovery. Missing configuration, failed attachment, invalid scope, redaction failure, or uncertain cleanup blocks progression without synthetic discovery evidence.

## Native result construction and acceptance

`apply-mapper-draft` validates the draft against its exact round authority. A valid `probe` produces the next sealed action list. A valid `complete` invokes the native result builder after workflow validation. A `blocked` draft preserves its reasons and unknowns and stops discovery, including when a successfully sealed seed receipt exists; it does not require fabricated workflows or create an accepted Mapper result. A seed failure likewise cannot manufacture a result to satisfy nonempty-evidence validation.

Make that stop policy explicit in v16: an accepted required-Mapper result has `discovery.status: performed` and matching `attestation.execution_status`. Remove `blocked` from the v16 discovery-status enum and Mapper-result/plan discovery validators, and update the corresponding intake mapping and fixtures. Retain `not-required` and `intake-blocked` for their existing non-executed discovery cases, and retain unrelated blocked case, worker, and cleanup statuses. A blocked draft or discovery-limit stop leaves QA not-run through the existing worker status/decision path, with the requested case identities, actual evidence, usage, reasons, and cleanup state preserved. It produces no accepted Mapper result or validation receipt and does not advance to planning, dispatch, or a final native QA report.

Validate complete workflows before result construction with the v16 `validate_workflows` and `validate_step_execution` contracts. Workflow execution is distinct from discovery probes: for this managed read-only path, permit `navigate`, `assert-visible`, `assert-hidden`, `assert-enabled`, `assert-text`, `assert-value`, and `assert-url`, plus narrowly scoped `click` activation of observed navigation links, all with `mutation: none`. Keep their existing typed targets, parameters, expected observations, and bounded timeouts. A click must use an exact link-role/name target with a destination grounded in a sealed inspection. Before activation, the host must confirm the target is an actual anchor and that its current href matches that observed, authorized destination. Reject changed destinations, ambiguous targets, button or generic clicks, and off-origin links before activation. Reject `fill`, `select`, `press`, and other unsupported verbs even when labeled `mutation: none`. The compiler still adds its existing accessibility-readiness action; `inspect-page` remains a discovery operation. Apply the same workflow restrictions during Mapper-result acceptance so another construction entry point cannot bypass them.

Preserve the two saved case contracts: assert the visible Open project or Review policies link, activate that exact observed anchor through the existing post-plan browser executor, assert the resulting URL, and assert the requested learning authority. Discovery itself still uses navigation and inspection only. Direct navigation to a captured href must never substitute for link activation when executing either case or support a claim that activation passed.

Apply the sealed-target/observed-destination navigation rule to workflow navigation as well. Preserve the native expectation-source distinctions for workflow steps, prerequisites, and transitions. Browser-observation references must resolve to the sealed discovery evidence; reject unknown references before building a result. User-instruction and requirement sources remain valid independent sources of expected behavior and must identify the supplied instruction or requirement. Their expected values may differ from the observed page. Preserve that difference for case execution; never rewrite an explicit expected value to match the actual observation. Keep unresolved expectations explicit in unknowns instead of inventing values.

The native builder derives authority fields, timestamps, cleanup, `discovery.evidence`, and `attestation.browser_evidence_ids` from validated round receipts. The model may select supplied observation references for workflow source annotations but cannot create evidence IDs, paths, digests, observations, or cleanup claims.

Make `run_dir` a required keyword argument to `validate_mapper_result`, `build_mapper_validation_receipt`, and `validate_mapper_validation_receipt`; update the builder and all CLI/reducer/authority callers accordingly. Validation must load the sealed resource, ordered round receipts, and actual observation files. Require the seed navigation and inspection, contiguous authorized rounds within the limits, and confirmed teardown for every contributing round. Reject any unresolved started operation.

Each round receipt binds canonical evidence descriptors and the digests of their corresponding observation files. Validate both: a result evidence row must equal its native descriptor, and the observation file must match the receipt's observation digest. A descriptor digest is not interchangeable with a file digest. Reject missing receipts, substituted observations, unknown evidence IDs, stale packet/resource lineage, unsafe paths, or unconfirmed cleanup.

Set Mapper receipt `validation_scope` to `native-host-discovery-provenance` and bind the contributing round-receipt digests. Update `require_mapper_execution_authority` to enforce this same run-backed validation. This establishes provenance through the enrolled host; it does not claim independent proof of the browser observation.

Delete the author-written `mapper-result.json` input path and `prepare-mapper-result` bridge operation. Unsupported saved contracts fail before execution and remain unchanged.

At `plan-required`, expose a native-prefilled `plan-input-template.json` containing the accepted discovery and workflows. Keep this separate from the author-completed `plan-input.json`, because template existence must not trigger `inputReady`. The Lead completes its existing remaining planning responsibilities and preserves those accepted sections exactly. Retain native exact-match validation and Operations run/build/case-ID checks.

## Worker authoring and recall

Add the focused Mapper authoring path in `mapper-author.ts`. Load its schema from `scripts/schemas/mapper-draft.v16.json` in the verified pinned harness; that location is covered by the pin manifest. The schema has an object root, a `probe`/`complete`/`blocked` disposition, and closed typed fields for operations, workflows, reasons, and unknowns. Define probe operations separately from the nested workflow execution and expectation-source schemas, using the contracts and read-only restrictions above. Enforce disposition-specific content and round limits natively. After the final round, narrow the permitted disposition to completion or blocking.

Use `constrainedAuthoring: true`, `sandboxMode: 'read-only'`, `writableRoots: []`, `skills: []`, and a non-null `outputSchema`. Use a worker-private cwd and state home outside the native run directory, source checkouts, and global skill locations. Skip `skills/list` on this constrained path. Keep shell and web tools disabled and reject tool or approval requests. Do not fall back to writable, unconstrained authoring if the schema or session configuration is rejected.

Preload only pinned Mapper instructions, the current native context, requirements, requested cases, permitted advisory recall, and sanitized observations. Cap preloaded observation content at 64 KiB of UTF-8 per author turn. Preserve observation identifiers and provenance metadata; truncate snapshot text deterministically and include explicit truncation and omitted-byte metadata. Keep the full safe native evidence intact. Missing context remains an unknown rather than an invitation to inspect source or global skills.

Parse only the completed turn's final agent message as the draft, with a 2,000,000-byte UTF-8 cap. Reject malformed or oversized output without another automatic turn. During implementation, verify the full nested schema, including workflow execution and expectation sources, against the pinned Codex 0.153.4 protocol and structured-output restrictions, and exercise the worker request with a local protocol fixture. No paid schema experiment is part of this work.

Keep session attribution `mapper:workflow-mapper`, role `mapper`, and `assignmentId: null`. Each round has a separate request identity while retaining cumulative session accounting.

Keep recalled workflows advisory in this change. Do not execute packet memory probes during discovery. The builder supplies `memory_probe_results: []` and `attestation.memory_probe_action_ids: []`. Preserve native receipt statuses: disabled or empty when appropriate, and delivered recall with per-record `use: not-exercised`, `validation: not-evaluated`, and no claimed impact. Do not manufacture completed probe rows or change learning authority.

Preserve current model routing, run/day spend limits, token limits, and configurable per-turn ceilings. Add no total phase deadline. Record browser durations, model durations, total discovery phase duration, and round counts for later tuning; retain unavailable measurements as unknown.

## Recovery and cleanup

Use the existing worker checkpoint and native artifact storage. Key Mapper draft progress by run, round, and a digest of the authoritative resource, packet/intake lineage, observations, and authoring request. Do not use the time-varying batch action ID as the sole recovery key. Persist the draft before applying it natively.

| Durable boundary | Recovery behavior |
| --- | --- |
| Actions issued, no execution start | Revalidate current scope and authority, then execute once. |
| Round or call start recorded, no sealed round receipt | Stop with `mapper-discovery-reconciliation-required`; never automatically repeat the probe, even though it is read-only. Preserve observations already saved and cleanup uncertainty. |
| Observation saved, teardown or receipt incomplete | Do not infer a completed round from the observation. Use the same reconciliation stop. |
| Round receipt sealed with cleanup confirmed | Reuse it without attaching or executing that round again. |
| Authoring required, no turn requested | Persist the request identity and start intent before `turn/start`. |
| Turn request or acknowledgement uncertain | Read the worker-owned thread and reconcile against the saved intent and previously known turn IDs. Adopt only an unambiguous matching turn; otherwise stop for reconciliation. Never send a replacement turn merely because acknowledgement was lost. |
| Completed model turn, draft not checkpointed | Use `thread/read` to recover the final message for `modelCompletedTurnId`, or reconcile the saved `modelTurnId` if completion checkpointing was interrupted. Require actual completed status. Do not call `turn/start`. |
| Draft checkpointed | Reuse only for the matching request authority. Reject stale drafts; a different round is a different request. |
| Native apply/build/validation interrupted | Inspect canonical outputs and finish only missing deterministic bookkeeping. Reuse identical result and receipt bytes, including their recorded timestamps; reject conflicts without rerunning browser or model work. |

Choose operator reconciliation for interrupted browser attempts. Use the existing decision surface to report the exact stopped attempt and cleanup status. An answer alone cannot supply an observation, confirm teardown, or authorize replay. When a complete native receipt cannot be established, stop that run; any fresh run requires its own authorization.

On cancellation or lease loss, stop further work and attempt teardown of the owned adapter and child processes. A missing teardown acknowledgement remains pending cleanup and prevents acceptance. Preserve the operator's browser, preexisting tab, and dev server. Do not create post-plan bindings to represent discovery cleanup.

Recovery must retain recorded usage, timing, and conservative spend without double counting the recovered turn or resetting consumed budget. Reconcile completed output before considering another paid turn. Missing counters remain unavailable, and subsequent turns still pass current shared budget admission.

## Tests and acceptance

All checks below are future implementation verification, using controlled drafts and explicitly labeled local fixtures.

- Native contract tests cover the seed, additional probes, completion, blocking, round exhaustion, unsupported actions, and rejection of obsolete contracts. Verify discovery does not depend on orchestration state or assignment artifacts.
- A blocked draft after a sealed seed round stops with preserved evidence and QA not-run, without a Mapper result, validation receipt, plan, or final QA report. Reject an otherwise valid v16 result and plan that claim discovery status `blocked`, even when genuine round evidence exists. A seed failure also yields no accepted result. Round exhaustion follows the same stop policy without another probe or authoring turn.
- Worker scope tests reject mismatched endpoint/tab configuration, origins outside the intersection, and a validly sealed intake targeting a different path on an allowed origin. These denials occur before attachment, model authoring, or run-artifact changes. Also cover policy narrowing between rounds and later setup identity mismatch.
- Provenance tests reject altered evidence descriptors or observation digests, evidence IDs without round receipts, missing seed evidence, stale authority, unsafe paths, open calls, and unconfirmed teardown. Preserve existing immutable-evidence and cancellation coverage under v16.
- Observation tests show that a token-like query in a link does not block otherwise safe inspection or leak into persisted/model context, that query-dependent navigation is not silently rewritten, and that an unobserved in-origin destination is rejected.
- Workflow draft tests reject explicit mutations, `fill` mislabeled as `mutation: none`, unsupported verbs, generic/button clicks, and unknown browser-observation source references before result construction or receipt creation. Verify that result acceptance enforces the same restrictions. Host tests reject changed, ambiguous, or unauthorized anchor destinations before activation. A controlled mismatch fixture accepts an independently requirement-sourced expectation and preserves that expected value in the compiled assertion even when discovery observed a different actual value.
- Both requested case queues must contain an observed link visibility assertion, actual link activation, the resulting URL assertion, and the learning-authority assertion. A real-browser fixture with a valid href but broken click activation must not pass either link-following check and must not recover by navigating directly to the href.
- Worker protocol tests assert constrained read-only settings, empty skills, no skill discovery, and the actual non-null nested output schema. An oversized observation reaches the author with an explicit truncation marker; malformed or oversized drafts cause no automatic extra turn.
- Recall fixtures cover learning off, empty recall, and nonempty read-only recall. Accepted results have empty probe results and native receipts truthfully report delivered knowledge as not exercised.
- Inject interruption at each recovery boundary. Assert no duplicate started/completed browser operation, no second `turn/start` for the same completed request, stale-draft rejection, preserved accounting, and pending cleanup when teardown is unproven. Distinct authorized rounds still produce distinct turns.
- Extend the real Chromium fixture to begin with Mapper required and zero observations. Follow the portfolio-to-project and Review policies link sequence, observe the read-write authority without editing it, accept the native Mapper result, expose the prefilled planning template, compile both exact case IDs, and reach their dispatch through the existing ownership path. Assert both queues are read-only and include non-navigation assertions of the requested authority on their respective surfaces. Assert template discovery/workflows equal the accepted result and that the template alone is not treated as completed input.
- Remove obsolete positive fixtures for author-written Mapper acceptance. Retain rejection tests for unsupported contracts and meaningful authorization, redaction, immutable-lineage, recovery, and cleanup boundaries.
- Run affected suites and `pnpm run verify:ci` in both repositories. Run QA Team `release:preflight` and `release:preflight:selftest`, and changed timing-sensitive Operations browser cases five times without retries.

Keep paid calibration separate. A later authorized run may measure the corrected path before timeout adjustments. Local fixtures establish no provider timing claim and do not complete the cancelled live run.

## Delivery and defaults

Create linked issues and coordinated PRs under each repository's delivery rules: native QA Team support first, then an Operations draft pinned to the exact committed source candidate. Preserve unrelated operational wiki edits while preparing clean branches or worktrees from updated main.

Before adopting the candidate, review the committed changes from the consumer's 4.0.1 pin through intermediate releases 4.0.2–4.0.6 and the candidate. Record consumer-relevant changes, affected bridge imports and fixtures, and any accepted unrelated behavior changes in the consumer PR's verification and risk sections. Include internal imports such as `_encoded_json`, `_pending_report`, `command_argv`, `validate_run_next_batch`, and `_initial_review_lineage` in this compatibility-of-the-new-pin check; do not add support for old execution contracts.

Regenerate the runtime pin manifest and vendored fixture archive together from that same exact commit using the existing Git-object tools. Verify the candidate's schema, new authoring schema coverage, archive, and manifest agree. Do not copy working-tree bytes or use the global skill installation as the consumer runtime.

Declare the protocol change as breaking through Conventional Commits. Let the upstream release workflow determine the package version after user-authorized merge; do not manually version or publish. After the upstream release is available, verify its immutable revision and regenerate both consumer artifacts from the exact release commit, recording the candidate-to-release difference and rerunning affected gates. Stop at verified PR delivery; do not merge automatically.

Archive the executed implementation plan and substantive decisions/evidence in both wikis. Limit this work to Mapper discovery through the existing read-only managed host. No database migration, new product UI, learning-policy change, model substitution, historical replay, automatic paid retry, or changes to BA Cockpit.
## Review status

The independent review run ended unresolved at its recorded two-refinement limit. All ten accepted findings passed the final recheck; FIND-010 was rejected because it would have made observed behavior its own expectation. The final reviewer added FIND-012 about the meaning of link-following when clicks were excluded.

This candidate preserves the saved cases by allowing observed-anchor activation during post-plan case execution, while leaving discovery navigation-only. That final amendment is a source-grounded proposal and has not received independent recheck. It is not a cleared implementation handoff. Preserve the existing review run unchanged; any further provider review requires a fresh authorized review invocation.
