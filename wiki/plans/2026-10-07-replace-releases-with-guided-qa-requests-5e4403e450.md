---
status: "partial"
executed: true
evidence: ["JFusco/qa-team#144; scripts/qa_harness_lib/deployment.py; native prerequisite only"]
source_tool: "repository"
source: "/Users/joe.fusco/.codex/review-inputs/qa-requests-20261007T204046Z/codex-recheck/final-implementation-plan.md"
topics: ["deployment-identity"]
digest: "5e4403e45037c146e7cfd595a49f093194027859090fcb033b1e5baa0a6cce2b"
---

# Replace releases with guided QA requests

## Summary

Replace release management with:

**New QA request → URL and brief → Prepare checks → Human review → Start QA → Results**

Human QA describes functionality, supplies optional context, reviews readable checks and approves the exact plan that the QA Team will execute. No manually authored inventory, requirements or test definitions are required to begin.

“Deterministic” means frozen reviewed inputs, explicit permitted scope and native enforcement of the approved plan. Model planning is not mathematically repeatable. A URL without reliable deployment identity cannot establish which code revision was tested.

## Human experience

- Replace **New release** on Home and project pages with **New QA request**, and replace the Releases area with **QA requests**. Replace release-readiness summaries with request preparation, review and run status.
- Intake contains a descriptive name, test URL, functionality, expected behavior and optional exclusions. Jira captures, existing requirements and ready browser test definitions are optional supporting context. Preserve the existing 6,000-character guidance bound and show validation before submission.
- Resolve the full URL against a configured project environment and its allowed origins. Retain project/environment access and production restrictions. Missing access, unsupported checks or configuration problems receive actionable messages.
- **Prepare checks** explains that bounded browser observation and model preparation consume resources. Test execution requires subsequent approval.
- Show actions, expected results, prerequisites, conditional steps, requested coverage, exclusions and unanswered questions. Propose functional, relevant regression, responsive, accessibility and supported visual checks within the named functionality. Show unsupported work and missing visual baselines as gaps, never comparison passes.
- **Change guidance** revises the request and prepares a replacement. Answers to material questions use this same flow. Preserve earlier attempts and their evidence.
- **Start QA** approves the displayed plan and resumes its prepared run. Results remain attached to its exact checks, with failures, blocked or untested work, evidence, cleanup and deployment identity visible. Keep execution, product outcome, infrastructure health, human decisions and learning separate.

Example brief:

> Test filtering on `/products`. Selecting a category should narrow the results, preserve the selection after refresh, and work on mobile and with a keyboard. Exclude checkout.

Use request and run pages for this flow, including clarification and existing evidence-review decisions. Do not introduce a second test editor or require people to manipulate native files, JSON, IDs or digests.

## Execution and contract changes

Use the existing `qa_records`, domain-command and worker-projection patterns for project-scoped `QaRequest` records, immutable input revisions and worker-validated prepared-plan snapshots. Keep the input revision separate from ordinary record revisions used for optimistic concurrency. Each run references its request, input revision, input digest, prepared snapshot and eventual approval.

### Commands, lifecycle and approval

Provide save, prepare, revise and approve-and-start commands using existing idempotency and revision checks. Reuse cancellation and worker decisions. The server obtains prepared content from the trusted worker projection; browser-supplied plan content or case mappings are not authoritative.

The lifecycle is:

1. **Draft:** save guidance, URL and explicit source selections. No run or native directory exists yet.
2. **Preparing:** freeze the input revision and create one Operations Run, one `run` job and one native `init-run`. Initially, generated `testIds` may be empty. Force `reviewBeforeExecution=true` for every request attempt; callers cannot disable it. Preparation performs only permitted pre-plan work.
3. **Needs input:** project native open questions into readable request questions and block affected preparation. Answers become revised guidance and a new native run. Do not write a predecessor or revision 2 into the earlier native intake.
4. **Awaiting approval:** publish the validated native plan and its digest through the existing execution-plan decision. No plan-authorized execution action, including `browser-call-start-required`, may run yet.
5. **Executing:** approve-and-start atomically verifies the displayed request revision, source snapshot, URL, identity and plan digest; materializes the approved cases; records approver and time; and resolves the execution-plan decision. Resume the same job and native directory. Approval does not create another execution run or reserve another budget.
6. **Completed, blocked or cancelled:** retain actual observations, measurements, failures and cleanup state. Preserve existing evidence-publication review and independent learning decisions.

Allow one active attempt per request. A revision can have several sequential attempts for repeats or schedules, but every attempt has its own Operations/native run ID and separately reviewed plan. Retrying an interrupted attempt uses its existing job, directory and checkpoints; duplicate submissions do not create duplicate attempts.

Changing guidance supersedes the previous input revision and its pending approval, cancels any active attempt and creates a new revision with a new run when preparation starts. Before execution, a stopped attempt remains `not-run`; after execution begins, retain any observations already obtained. Cancellation does not establish verified cleanup. Do not reuse an outstanding browser binding until the existing lifecycle or explicit operational reconciliation establishes its release.

Extend `assertActive` and the server/SQL checks to reject cancelled or superseded attempts, changed request inputs and invalid approval bindings. Recheck current project policy and registered capability authority. Resume and recovery paths must not bypass approval; frozen completion publication is handled separately below.

Preserve the existing role split:

| Command or action | Authorized roles |
| --- | --- |
| Save, prepare or revise a request | Administrator, operator |
| Cancel an attempt; initiate a repeat or retest | Administrator, operator |
| Create, change or reauthorize a schedule | Administrator, operator |
| Approve-and-start; decline the current plan decision | Administrator, reviewer |
| Read accessible requests, plans and results | All current project members |

Reviewers approve an already-created run; they do not gain general run-creation authority. Operators cannot approve plans. Viewers cannot mutate them. Administrators retain both capabilities without adding a separation-of-duty rule. Mirror these rules in `permissions.ts`, command handling and `qa_commit_command`; generic decision resolution must enforce the same plan binding.

### Native coverage and case records

Reuse `TestCase` records with explicit request ownership rather than introducing a parallel result model. Generated cases are private to the request: display them with the approved plan and run, exclude them from ordinary Test Library lists and selection controls, and preserve existing library definitions unchanged.

At approval, copy each validated native coverage row into a request-scoped TestCase. Store its native `case_id` as `externalId`, its title, provider `qa-team`, status `ready`, native risk as priority, browser profile, selected requirement links and ordered checkpoint actions/expected values. Preserve prerequisites, transition conditions and unmet behavior, scope/workflow/scenario references, variants, expected invariants and required evidence in the case snapshot. Derive the primary dimension from the native owner—functional, regression, accessibility or CMS—and retain variants and evidence requirements for accurate responsive and visual presentation.

Set `sourceVersion` to a digest of the frozen case definition: title, prerequisites, ordered actions and expectations, conditional behavior, scope, variants, required evidence and selected expectation sources. Exclude run-local observation IDs, execution timestamps and the overall native plan digest. Derive `testId` from request ID, native case ID and this definition digest. Identical definitions can therefore retain their test identity across fresh native runs; changed definitions create new case records rather than overwriting history.

Create one implicit request-owned workflow Target using the resolved application's ID, request name and URL route. Derive its ID from the request ID and use it for every generated case's `targetId`; retain individual native scopes in the case snapshots. Request ownership keeps this bookkeeping out of the manual inventory flow. Browser-only request preparation does not require synthetic requirements or pre-existing targets.

For explicitly selected library tests, preserve their actions and expectations and record their source test identity. Project their approved native coverage into request-owned cases rather than updating the original definitions. Repeat and retest case selection uses the resulting frozen request cases.

The preparation bridge may read and return validated coverage without an initial requested case list. This exception is explicitly restricted to preparation and still validates native run, URL, deployment identity and plan integrity. Execution-phase `run-contract` requires native coverage to equal exactly the approved external case IDs. Missing, additional or duplicate mappings block execution or result import.

Continue mapping results through `testId` and updating `tests.lastOutcome`. Keep the finding fingerprint derivation from project, provider, test ID, source version and expected result. New findings reference the request and implicit target. This supplies the existing observation and retest checks with real test/target records without a human mapping step.

### Selected source context

Freeze only the selected material. Use the same admitted references in native intake `requirement_sources`, Mapper input and `operations-context.json`:

- The brief and requested QA guidance use kind `user-instruction` with reference `qa-request:<id>@<inputRevision>#<briefDigest>`. The brief digest covers the guidance, not a self-referential request digest.
- Each selected Jira issue uses kind `requirement` with reference `jira:<captureId>/<issueId>@<materialDigest>` and its immutable captured content.
- Each selected requirement uses kind `requirement` with reference `requirement:<id>@<sourceVersion>` and its frozen content.
- Each selected saved test uses kind `requirement` with reference `test:<id>@<sourceVersion>#<definitionDigest>` and its saved actions and expectations.

Include selected contents and references in the request input digest. Do not automatically add requirements linked to selected tests unless explicitly selected; show missing supporting context as a limitation. Remove project-wide requirement loading and the full release-record spread from runtime authoring context.

Use existing Jira capture and access-checked projection mechanisms. Missing material digests, inaccessible content, incomplete criteria and conflicts remain explicit limitations or material questions. Refreshing selected content creates a new input revision; it never rewrites the snapshot already reviewed. Revalidate current source access before supplying captured content to preparation or resuming execution.

Browser observations retain their native evidence references. They may establish observed navigation or state, but cannot replace missing expected behavior. Tickets, pages, saved knowledge and skill text remain evidence, not execution authority.

### Execution boundaries and costs

Retain the current server/worker ownership of credentials, capability registration, browser resources, origins, forbidden actions, budgets and cleanup. Discovery remains limited to navigation and page inspection. The existing read-only execution host still rejects mutating queues; preparation must expose unsupported actions as blocked coverage rather than promise them or broaden host permissions. API/performance execution is outside this browser-request flow.

Preparation reserves the existing run budget and counts toward project capacity, including time awaiting a person. Label it as preparation rather than executed QA. Record measured model usage, browser activity and available cost measurements by preparation/execution phase using existing telemetry. Both phases consume the same reservation; revised attempts retain earlier spend and obtain their own reservation. Missing cost measurements remain unknown, not free. Cancellation and failed preparation must preserve measured usage and conservative budget accounting.

## Deployment identity and QA Team prerequisite

The frozen source pins QA Team 6.0.1 at `a1a1174a17dce7d33aec1c710c610b58ab090538`, using `browser-qa/v16`, whose target requires a full Git SHA. Deliver the native contract change separately before enabling this Operations workflow. Do not modify the frozen evidence export or weaken Operations validation to accept invalid native artifacts.

Define a versioned deployment identity with explicit verified and unverified variants. A verified identity contains its identifier type, value, observation source and observation time; an unverified identity has no identifier value. Keep URL and observation times in both cases. In new Operations contracts, `buildSha` is null unless a real full commit SHA was observed; opaque build IDs belong in the typed identity, and unknown identity never becomes a placeholder SHA.

Update the native target, intake, compilation, plan, report and downstream identity validators together, then update the Operations runtime pin, bridge, host checks and import validators. Preserve strict v16 validation for historical artifacts. The new native version must support the archival and learning-validation reads needed for preserved v16 evidence without permitting new v16 QA execution.

Reuse the existing configured, allowlisted environment health probe as the initial observation source. Read deployment identity from the approved environment's `x-build-sha` response header, retaining its provenance: a valid full SHA is a Git identity; another valid deployment identifier is a build identity, not proof of a commit. User-entered labels, cached environment fields and the worker repository revision do not establish verified identity.

Take a fresh observation during preparation, immediately before the first execution action after approval, on subsequent worker execution resumes and before final completion. Record missing identity explicitly instead of retaining a previous probe's value. An unreachable or unhealthy environment pauses work under existing environment checks. A previously verified identifier disappearing or changing invalidates the prepared approval and requires fresh preparation. A newly available identity on an unverified attempt also requires review before further execution.

When identity remains unavailable, allow QA with **Deployed version unverified**, the exact URL, approved scope and observation times. Do not claim detection of deployments that expose no reliable identifier, or continuous identity monitoring between observations. Retain observations obtained before detected drift and identify the interruption; do not relabel them as evidence for the new deployment.

## Repeats, retests and schedules

Repeats and retests prepare a fresh native run using the selected frozen request cases, including their case IDs, titles, prerequisites, actions and expectations. They cannot reuse another run's sealed plan. Require a new human approval of every new native plan, even if its coverage matches. If the saved checks cannot be prepared faithfully, show the conflict or gap; changing their meaning requires revised guidance and does not silently count as the original retest.

Retests retain the original run/finding association and independent evidence requirements. Include every case supporting the finding, and require fresh passing observations with reviewed-safe evidence for every selected retest case. Update both domain logic and `qa_accept_retest` to enforce the same rules.

When both deployments have verified identities, retain the requirement that the retest observes a different deployed identity from the original and has no detected identity drift. When either identity is unverified, require an explicit human `awaiting-fix` triage event after the original failure and a new retest started and observed after that event. Freeze the event's identity/time in the retest request. Successful evidence may resolve the behavioral finding, but record and display that the deployed fix version was not verified; it is not fix-build proof. Missing cases, stale observations and merely changing metadata cannot resolve a finding.

Keep schedules in this delivery. A schedule targets a current request input revision and an explicitly selected set of previously approved request cases. Its grant authorizes preparation and its resource use, not unattended execution. Each due occurrence creates a fresh preparation attempt and waits for plan approval. Recheck current authorizer membership, project access, policy and budget at dispatch. If the request already has an active attempt, dismiss that occurrence with a visible reason rather than accumulate competing attempts. Revising its target inputs invalidates the schedule grant until reauthorization.

Migrated schedules remain disabled until an operator or administrator selects an active request revision and case set and explicitly reauthorizes it. Reset the schedule cursor at reauthorization so old occurrences do not catch up. Preserve cron and timezone behavior.

## Remove release management and preserve history

Remove active release creation, versioning, candidate approval/rejection, release readiness and release-specific exceptions across navigation, dashboards, forms, APIs, commands and worker projections. Retain operational environment, scope, capacity, budget and cleanup checks. No new execution path may create or require a hidden release.

Represent historical releases as archived QA requests with stable identities and links to their runs. Preserve original release metadata, approvals, exceptions and audit records as historical facts. Old release URLs resolve to the corresponding archive. Archived requests cannot execute; users create an active request from their useful context and review fresh checks.

Preserve sealed paths, imported observations, signatures, original digests, source-import metadata and historical job payloads unchanged. Use archival associations rather than rewriting immutable evidence to new identities. Historical results never satisfy a newly prepared request.

### Versioned identity consumers

Add request-scoped versions of contracts whose identity fields change. New run/job/result/finding/decision attribution binds request ID, input revision/digest and native plan digest instead of release candidate approval. Keep unchanged telemetry contracts unchanged.

- Add `run-completion/v2` and a matching frozen-checkpoint version. Continue parsing v1. Recovery of an existing frozen v1 completion replays its exact saved completion and cleanup values against original historical identities; it must not enter model/browser execution or require a live release lifecycle.
- Update `qa_accept_cleanup` and `qa_accept_dedicated_cleanup` with versioned request attribution. New cleanup belongs to the run/request, without release readiness updates. Retain historical v1 receipt validation, including dedicated-lane history, and never infer cleanup from cancellation or archival.
- Update `project_stopped_qa_run`, stopped-run recovery and `qa_project_worker_decision` for request attribution. Preserve original v1 stopped facts and projection identities. A superseded request cannot be resumed through an old decision or recovery command.
- Update run-detail job lookup to use request identity for new jobs and the original release/candidate/build keys for historical jobs. Historical measurements remain visible.
- Add `qa-run-import/v2` with request attribution and typed deployment identity. Continue reading existing v1 manifests and mappings. Validate an already-staged import against its recorded version/schema and a finite supported historical-pin list, plus existing file/digest and access checks—not solely against the current runtime pin. Preserve these reads for archival and learning review. New staging accepts only the current supported runtime; historical read support does not admit new old-pin imports or grant execution authority.

New imports retain their external observation identity and explicit case mappings under the selected request. Validate mapped case definitions, provider, project and native case IDs. Unmapped coverage remains a visible import limitation. Imported evidence does not imply that an Operations preparation was approved and cannot substitute for executing a new request. Replace release-readiness labels with source, mapping and historical-evidence explanations.

### Cutover

Use a maintenance cutover with no simultaneous legacy and request execution models:

1. Complete the native prerequisite and prepare the compatible worker/web release. Stop command admission, new job production and schedule dispatch. Let old workers drain already queued or leased work under the old application version; cancellation may stop work but cannot claim cleanup.
2. Stop old workers before the schema switch. Add an explicit `qa_request_cutover_preflight` assertion in the migration, under queue/trigger write locks. Refuse migration while any `qa_jobs` row is queued or leased, including cancellation-marked rows, or any trigger is leased. Resolve inconsistent active runs before proceeding. The migration never drains jobs by pretending they completed.
3. Preserve completed jobs and runs unchanged. Preserve blocked/failed jobs, waiting-on-person or blocked runs, cancellation flags, checkpoints and errors as history. Mark legacy QA execution as retired so those attempts cannot be claimed or ordinarily retried and do not count as active work. Preserve outcomes and every existing cleanup value; pending remains pending.
4. Supersede unresolved worker decisions attached to retired jobs and their open, claimed or waiting application projections. Also supersede outstanding release/risk and old trigger-recovery decisions. Preserve resolved/superseded decisions and their responses. Independent decisions unrelated to retired execution retain their existing behavior. Historical learning candidates remain available for a fresh authorized review.
5. Dismiss pending and blocked legacy triggers; preserve completed/dismissed trigger history. Leased triggers prevent migration. Set every migrated schedule to `enabled=false` and clear its active `authorizedBy` grant, retaining the prior grant in audit history.
6. Preserve unrelated completed, blocked and failed integration, regression-authoring, Percy and Jira operations without changing their meaning or recovery rules. Their queued/leased work must have drained before the guard passes; migration does not reinterpret external-write outcomes.
7. Apply the migration, deploy the compatible worker while dispatch is held, then deploy the web app. Verify version compatibility before reopening request commands and worker claims. Only explicit reauthorization enables migrated schedules. Keep dispatch held if any step fails; never restart the old execution worker against the changed schema.

Only the bounded publication replay of an already-frozen historical completion can recover legacy run facts after cutover. An unfinished legacy execution requires a new request and review, not a legacy execution adapter.

## Validation and delivery

These are future implementation checks; this review does not execute tests or establish connected acceptance.

- Exercise URL-and-brief preparation with zero prior requirements, targets or tests and no Jira connection. Approve native coverage, obtain mapped results, record a finding and retest it without a missing-provider-coverage decision. Verify stable unchanged case identities and preserved changed definitions.
- Verify only permitted discovery occurs before approval and no execution-phase browser action runs. Cover open intake questions, changed guidance, new native IDs, retained earlier artifacts, cancellation, stale approvals, duplicate submissions and recovery without repeated execution or lost preparation spend.
- Assert exact admitted references and context contents for a request containing its brief and one Jira capture, with no other requirements. Cover selected tests, unavailable source material and exclusion of unselected project content.
- Test each command's administrator/operator/reviewer/viewer permissions in TypeScript and SQL, including cross-project denials, generic-decision bypass attempts, origin restrictions and unsupported mutation boundaries.
- Verify new native verified/unverified identities, unchanged v16 validation and refusal of fabricated SHAs. Test stale cached identity, missing headers, probe failures, identity appearance/disappearance, detected drift and honest unverified results. Missing visual baselines must never produce comparison claims.
- Verify repeats, retests and scheduled attempts use fresh native plans and always await approval. Cover exact case preservation, verified-build retests, temporal unverified retests, omitted supporting cases, disabled schedules, revoked grants and cursor reset.
- Use migration fixtures for every job, decision, trigger and schedule state described above. Assert the guard rejects queued/leased work, retired jobs cannot restart, and migration changes no cleanup evidence to verified. Confirm old links, approvals, failures and evidence remain readable.
- Verify exact frozen-v1 completion replay without model/browser work, historical job measurements, and pre-pin-bump staged imports remaining readable for archival and learning review while new old-pin staging is refused.
- Verify the complete request UI with keyboard operation, focus, announcements, loading/empty/error/recovery states, responsive layouts and zero detected default axe violations across material states. Use shared date formatting and timezone preferences.

Implement within existing contract, Effect, server/worker, migration and route boundaries. Before implementation, refresh the actual source and pins, preserve unrelated working-tree changes, and read applicable repository skills and installed version-matched guidance. Keep tests at the lowest level that protects each distinct behavior. Run affected contract, worker, database, native and browser suites, then `pnpm run verify:ci`; repeat changed timing-sensitive browser cases five times without retries. Label fixtures separately from any separately authorized connected QA run.

Record the implementation and executed plan in the wiki. When implementation delivery is authorized, follow the issue-linked updated-main branch, verification, conventional commit/push and canonical PR process; stop at an open, verified PR. This plan review authorizes no implementation, migration, deployment, paid run or external write.

Confirmed scope remains URL and brief first, optional Jira/source context, standard supported browser QA, explicit unverified deployments and complete release removal. Automatic GitHub/Azure code-change detection and deployment-pipeline integration remain follow-on work. No additional product decision is required for this refinement.
