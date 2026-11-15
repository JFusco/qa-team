# Graph Report - qa-team-cec154-safe-error-proposal  (2026-11-14)

## Corpus Check
- 365 files · ~339,861 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4730 nodes · 21052 edges · 152 communities (128 shown, 24 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 554 edges (avg confidence: 0.63)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0343c2a1`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- plan_fixture
- test_memory_cli.py
- write_json
- mapper_discovery.py
- refresh_plan_intake
- learning_summary.py
- run_cli
- planning/templates.py
- expect_digest
- playwright_host.mjs
- expect_object
- diagnose_memory
- verify_artifact_seal
- lanes.py
- expect_list
- expect_keys
- MemoryStore
- materialize_completed_run
- authority.py
- lifecycle.py
- initialize_run_for_plan
- ModelRoutingContractTests
- validate_package
- commands.py
- jira.py
- test_jira_attachments.py
- SetupScriptTests
- run_next_execution.py
- test_jira_api_upload.py
- core.py
- seal_artifact
- validate_orchestration_state
- fail
- archive-plan.cjs
- storage.py
- persistence.py
- HarnessError
- host_executor.py
- action_review.py
- on-merge-sync.cjs
- has_secret
- learning_commands.py
- rendering.py
- can_start_unbound_lead_claim
- test_browser_bootstrap.py
- manifest_build.py
- orchestration_commands.py
- feedback_comparison.py
- audit-plan-candidates.cjs
- performance.py
- playwright_capture.mjs
- digest
- run_skill_evals.py
- finalization_learning.py
- OrchestrationFixtures
- memory_commands.py
- BrowserFixture
- learning_loop_e2e_fixtures.py
- plans.cjs
- expect_stable_id
- build_result_handoff
- WorkerTurnController
- test_worker_turn.py
- test_observations_action_handoff.py
- github_attachments.py
- SkillEvaluationTests
- wiki-graph.cjs
- scripts
- browser_state_commands.py
- orchestration/__init__.py
- reduce_remediation_delivery
- GitHubIssueAssetsTests
- viewer.js
- routing.cjs
- build_run_next_action
- run_next_preplan.py
- OrchestrationStore
- start_browser_call
- attachment_lease.py
- run_next.py
- jira_format.py
- common.cjs
- refresh-issue-state.cjs
- BrowserCapabilityCache
- run_process
- PlaywrightHostTests
- test_skill_evals.py
- cms_plan_fixture
- ticket_action.py
- cli/__init__.py
- devDependencies
- peer.py
- .test_confirmed_run_cancellation_revokes_binding_and_terminally_blocks_lane
- test_performance_telemetry.py
- GitHubScreenshotsTests
- benchmark.py
- _completed_authority
- build_parser
- ActionSelectionRemediationTests
- .initialize
- .make_repo
- check-release-commit.selftest.cjs
- run_next_authority.py
- run_next_delivery.py
- model_policy.py
- reconcile-merges.cjs
- browser.py
- assert_session_cleanup
- DeliveryGateTests
- ._authority
- build_run_next_batch
- run_finalization_artifacts.py
- finalization.py
- HarnessTicketProviderTests
- document_digest
- RemediationRetryLifecycleTests
- CompanionIntegrityTests
- materialize_cli_peer_run
- CompanionHostTests
- RetestCaptureBindingTests
- run_host_version_preflight
- assignment_lane_authority_digest
- test_performance_benchmark.py
- run_trial
- JiraUploadRecoveryTests
- MemorySanitizationCacheTests
- PlaywrightCaptureTests
- FixtureHandler
- compile_reuse_input
- project_companions
- chrome-devtools-mcp
- @commitlint/config-conventional
- performance_commands.py
- CaptureLocatorBindingTests
- CompanionHostContractsTests
- setup.sh
- package.json
- ArchivalVersionTests
- RunNextAdvanceTests
- SecretScanCacheTests
- validate_pr_body.cjs
- semantic-release-notes.cjs
- run_next_bootstrap.py
- PullRequestBodyTests
- browser_fixture.mjs
- ReleaseNotesTests
- routing.js
- execution/__init__.py
- authenticated-session.sh
- capture-workflow.sh
- form-automation.sh

## God Nodes (most connected - your core abstractions)
1. `fail()` - 652 edges
2. `expect_object()` - 408 edges
3. `expect_keys()` - 310 edges
4. `HarnessError` - 296 edges
5. `expect_stable_id()` - 294 edges
6. `document_digest()` - 251 edges
7. `expect_string()` - 222 edges
8. `seal_artifact()` - 220 edges
9. `expect_enum()` - 217 edges
10. `expect_list()` - 213 edges

## Surprising Connections (you probably didn't know these)
- `prepare()` --calls--> `now()`  [INFERRED]
  evals/companions/fixture.py → scripts/qa_harness_lib/orchestration/mapper_discovery_executor.py
- `main()` --calls--> `upload()`  [INFERRED]
  skills/github-issue-creator/scripts/assets.py → scripts/qa_harness_lib/tickets/jira_attachment_transport.py
- `gh()` --calls--> `text()`  [INFERRED]
  skills/github-issue-creator/scripts/assets.py → scripts/qa_harness_lib/tickets/jira_format.py
- `grade()` --calls--> `case_operations()`  [EXTRACTED]
  scripts/run_skill_evals.py → evals/companions/fixture.py
- `prepare()` --calls--> `atomic_write_json()`  [EXTRACTED]
  evals/companions/fixture.py → scripts/qa_harness_lib/core.py

## Import Cycles
- None detected.

## Communities (152 total, 24 thin omitted)

### Community 0 - "plan_fixture"
Cohesion: 0.04
Nodes (56): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, deployment_identity(), Explicit synthetic deployment observations for native contract tests., _bind_workflow_sources(), cms_publish_trace_fixture(), plan_fixture() (+48 more)

### Community 1 - "test_memory_cli.py"
Cohesion: 0.05
Nodes (62): advance_browser_claim(), Any, Advance one explicit claim/release handshake transition., _seal_state(), attachment_lease_observation(), attest_fixture_browser_binding(), bootstrap_decision(), bootstrap_decision_for_setup() (+54 more)

### Community 2 - "write_json"
Cohesion: 0.10
Nodes (27): console_observations_fixture(), ConsoleObservationContractTests, KnownConsoleNoiseLifecycleTests, Path, MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), materialize_canonical_learning_run() (+19 more)

### Community 3 - "mapper_discovery.py"
Cohesion: 0.08
Nodes (60): Any, Emit, Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), apply_mapper_draft(), Any, Native resource sealing and deterministic application of worker Mapper drafts., validate_discovery_resource_command() (+52 more)

### Community 4 - "refresh_plan_intake"
Cohesion: 0.04
Nodes (9): Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), passing_handoff(), Compiled assignments preserve expertise/independence without risk-based waits., HarnessContractFinalizationTests, HarnessContractTests, LeadTakeoverHandoffTests, Execute the exact queue in one Lead-first degraded lineage. (+1 more)

### Community 5 - "learning_summary.py"
Cohesion: 0.07
Nodes (54): build_learning_trace(), build_persisted_learning_trace(), _fixed_target(), load_persisted_mapper_validation(), project_target_agents(), Any, Roster-bound target identity projections for observable learning., Build cross-role source-to-evidence rows from persisted receipts. (+46 more)

### Community 6 - "run_cli"
Cohesion: 0.07
Nodes (19): lead_context(), materialize_lead_run(), Path, Path, Shared batch-aware run-next CLI assertions for split test modules., RunNextCliTestCase, claimed_context(), LeadCuaExecutionTests (+11 more)

### Community 7 - "planning/templates.py"
Cohesion: 0.13
Nodes (24): case_operations(), operation(), prepare(), Synthetic inputs for live trials; only the shipped harness produces receipts., Bootstrap real reducer authority up to the first browser assignment., unverified_template(), build_handoff_template(), _capture_index_template() (+16 more)

### Community 8 - "expect_digest"
Cohesion: 0.08
Nodes (51): expect_digest(), expect_int(), Validate one canonical expected or observed browser predicate/value., validate_action_observation(), Deterministic handoff validation receipts and Lead acceptance., Verify specialist proof against the exact handoff and current authority., validate_handoff_validation_receipt(), Any (+43 more)

### Community 9 - "playwright_host.mjs"
Cohesion: 0.06
Nodes (53): AgentBrowserDriver, exec, executable, packagePath, require, actions, CREDENTIAL_FIELD_REFERENCE, CREDENTIAL_NAME (+45 more)

### Community 10 - "expect_object"
Cohesion: 0.13
Nodes (31): expect_id_list(), expect_object(), Run-wide, privacy-safe network anomaly capture and Lead reconciliation. The…, Bind a defect disposition to the exact occurrence and later ledger proof., _validate_finding_binding(), validate_network_occurrence(), _validate_observation_decision(), _validate_route() (+23 more)

### Community 11 - "diagnose_memory"
Cohesion: 0.05
Nodes (58): build_learning_session(), build_memory_configuration(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration(), memory_configuration_path() (+50 more)

### Community 12 - "verify_artifact_seal"
Cohesion: 0.09
Nodes (58): verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., Bind a process-local validation result to sealed bytes and exact context., _validate_candidates(), validate_case_selector(), validate_console_observations(), validate_memory_candidate() (+50 more)

### Community 13 - "lanes.py"
Cohesion: 0.09
Nodes (34): _load_skill_version(), Stable schema, status, routing, and safety constants., Read the installable skill version from its single package authority., assignment_lane_authority_projection(), _assignment_rows(), build_assignment_lanes(), _optional_digest(), _optional_stable_id() (+26 more)

### Community 14 - "expect_list"
Cohesion: 0.11
Nodes (48): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), expect_bool(), expect_list(), expect_string_list(), validate_top() (+40 more)

### Community 15 - "expect_keys"
Cohesion: 0.09
Nodes (75): expect_enum(), expect_keys(), expect_shell_safe_argument(), expect_string(), expect_url(), Reject strings that execute or escape when a downstream CLI uses double quotes., deployment_git_sha(), Any (+67 more)

### Community 16 - "MemoryStore"
Cohesion: 0.17
Nodes (11): init_memory_store(), MemoryStore, Any, Path, PathLike, Persist every distinct receipt as immutable source-keyed history., Read catalog and immutable promotion history under one lock., Create an empty generation-zero catalog, or verify an exact existing one. (+3 more)

### Community 17 - "materialize_completed_run"
Cohesion: 0.15
Nodes (22): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation. (+14 more)

### Community 18 - "authority.py"
Cohesion: 0.12
Nodes (48): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+40 more)

### Community 19 - "lifecycle.py"
Cohesion: 0.07
Nodes (70): Deterministic, namespace-scoped QA learning-loop primitives. The JSON catalog…, _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session() (+62 more)

### Community 20 - "initialize_run_for_plan"
Cohesion: 0.14
Nodes (17): materialize_mapper_discovery(), disabled_run(), MapperMemoryReceiptTests, cli_json_bytes(), enable_learning_workspace(), initialize_run_for_plan(), MemoryCliSurfaceTests, Any (+9 more)

### Community 21 - "ModelRoutingContractTests"
Cohesion: 0.21
Nodes (3): capability_block(), escalate_first_assignment(), ModelRoutingContractTests

### Community 22 - "validate_package"
Cohesion: 0.08
Nodes (29): AST, AsyncFunctionDef, FunctionDef, ImportFrom, main(), Path, Validate the standalone formatter's vendored source and provenance., verify_formatter() (+21 more)

### Community 23 - "commands.py"
Cohesion: 0.11
Nodes (55): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), _execute_browser_queue() (+47 more)

### Community 24 - "jira.py"
Cohesion: 0.11
Nodes (25): field_format(), jira_issue_identity(), jira_readback_fields(), jira_required_fields(), jira_site(), jira_summary_query(), _numeric_id(), parse_jira_url() (+17 more)

### Community 25 - "test_jira_attachments.py"
Cohesion: 0.10
Nodes (28): Ticket targets, validation, rendering, and tracking internals., attachment_name(), evidence_description(), main(), Any, Path, No match permits an initial upload; an uncertain upload always requires a new…, Append deterministic filename/caption bullets without changing other rich nodes. (+20 more)

### Community 26 - "SetupScriptTests"
Cohesion: 0.13
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 27 - "run_next_execution.py"
Cohesion: 0.16
Nodes (36): is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., is_repeat_safe_interruption(), project_execution_queue(), Any, QueueProgress, Pure canonical queue progress across one fenced Lead takeover., Only interrupted nonmutating, repeat-safe reads qualify for this retry. (+28 more)

### Community 28 - "test_jira_api_upload.py"
Cohesion: 0.11
Nodes (24): issue_destination(), JiraApi, JiraApiError, NoRedirect, numeric_id(), Any, Exception, QA-owned Jira Cloud attachment client; credentials stay in environment and… (+16 more)

### Community 29 - "core.py"
Cohesion: 0.07
Nodes (53): validate_cms_cleanup(), canonical_text(), canonical_ticket_target(), derive_checkpoint_disposition(), derive_disposition(), evidence_dimension(), finding_key(), Any (+45 more)

### Community 30 - "seal_artifact"
Cohesion: 0.10
Nodes (41): seal_artifact(), _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition. (+33 more)

### Community 31 - "validate_orchestration_state"
Cohesion: 0.06
Nodes (74): Require an exact, unambiguous logical identity from the fixed roster., validate_agent_identity(), bind_browser_session_alias(), Any, Canonical executor-local browser alias binding., Append one proven executor-local alias to a stable browser identity., build_browser_bootstrap_decision(), _derive_capability() (+66 more)

### Community 32 - "fail"
Cohesion: 0.08
Nodes (59): validate_cms_case(), build_assignment_identity(), fail(), Project a unique task identity for one fixed-roster assignment slot., Require an exact fixed-roster identity and deterministic task slot label., validate_assignment_identity(), validate_expectation_source(), _claim_requested_event() (+51 more)

### Community 33 - "archive-plan.cjs"
Cohesion: 0.09
Nodes (38): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+30 more)

### Community 34 - "storage.py"
Cohesion: 0.09
Nodes (44): AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., _merge_findings(), _merge_handoff_content(), merge_run(), _probable_duplicates(), Any, merge_referral_candidates() (+36 more)

### Community 35 - "persistence.py"
Cohesion: 0.35
Nodes (11): browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path, Immutable persistence boundary for browser-call before/after sidecars., Return the canonical, lineage-scoped path for one call sidecar. (+3 more)

### Community 36 - "HarnessError"
Cohesion: 0.12
Nodes (48): HarnessError, Exception, Expected command failure with a stable machine-readable code., Validate exactly one canonical public memory artifact kind., _remember_validated_artifact(), validate_memory_artifact(), build_memory_review_queue(), Project configuration and run-local authority for QA learning memory. (+40 more)

### Community 37 - "host_executor.py"
Cohesion: 0.12
Nodes (25): host_worker_digest(), lead_host_input(), Any, Path, Lead-only CDP authority is derived from real host observations and process…, AgentBrowserHost, BrowserHost, execute_browser_queue() (+17 more)

### Community 38 - "action_review.py"
Cohesion: 0.11
Nodes (38): build_action_selection_from_input(), build_developer_action_review(), build_intake_action_selection(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build a digest-bound board whose typed selections cannot drift. (+30 more)

### Community 39 - "on-merge-sync.cjs"
Cohesion: 0.11
Nodes (36): fs, { key: githubRefKey }, { loadPolicy, policyProblems }, main(), path, {
  repoRoot,
  walk,
  slash,
  digest,
  hasSymlinkComponent,
}, { spawnSync }, {
  splitFrontmatter,
  scalar,
  list,
  frontmatterProblems,
} (+28 more)

### Community 40 - "has_secret"
Cohesion: 0.15
Nodes (33): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+25 more)

### Community 41 - "learning_commands.py"
Cohesion: 0.13
Nodes (40): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+32 more)

### Community 42 - "rendering.py"
Cohesion: 0.18
Nodes (20): jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract., Provider-independent draft readiness; delivery never controls QA results., display_json_value(), _fix_source(), md_bullets() (+12 more)

### Community 43 - "can_start_unbound_lead_claim"
Cohesion: 0.38
Nodes (6): can_start_unbound_lead_claim(), is_unbound_lead_execution(), Any, Eligibility for serialized Lead execution using attachment leases only., Exclude durable bindings and any specialist execution or takeover history., Only a fresh reserved assignment may enter the lease-only path.

### Community 44 - "test_browser_bootstrap.py"
Cohesion: 0.29
Nodes (6): allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe()

### Community 45 - "manifest_build.py"
Cohesion: 0.24
Nodes (19): cms_legacy_finding_identity(), required_provider_fields(), tracking_key(), build_scan_plan(), Any, Deterministic tracker duplicate-scan planning., finding_screenshots(), render_jira_fields() (+11 more)

### Community 46 - "orchestration_commands.py"
Cohesion: 0.16
Nodes (27): agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run() (+19 more)

### Community 47 - "feedback_comparison.py"
Cohesion: 0.20
Nodes (22): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+14 more)

### Community 48 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 49 - "performance.py"
Cohesion: 0.24
Nodes (21): _assignment_concurrency(), _coordination_rates(), _critical_path(), _delegation_wait(), _distribution(), _execution_mode(), _expect_number(), _observed_envelope() (+13 more)

### Community 50 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (30): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+22 more)

### Community 51 - "digest"
Cohesion: 0.28
Nodes (23): digest(), _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates() (+15 more)

### Community 52 - "run_skill_evals.py"
Cohesion: 0.20
Nodes (25): cleanup_fingerprinted_processes(), _darwin_libproc(), _darwin_sandbox(), _fingerprint_decisions(), _fingerprinted_processes(), _freeze_fingerprint(), _ProcBSDInfo, _process_record() (+17 more)

### Community 53 - "finalization_learning.py"
Cohesion: 0.15
Nodes (30): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+22 more)

### Community 54 - "OrchestrationFixtures"
Cohesion: 0.10
Nodes (19): Validate the pre-call sidecar and reject unfenced operational calls., validate_browser_call_before(), ClaimAndCallTests, OrchestrationFixtures, RecoveryAndReducerTests, ResourceAndStorageTests, asset_urls(), digest() (+11 more)

### Community 55 - "memory_commands.py"
Cohesion: 0.11
Nodes (47): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor() (+39 more)

### Community 56 - "BrowserFixture"
Cohesion: 0.18
Nodes (14): author(), main(), Path, Path, reuse_summary(), fixture_plan(), now(), Real Lead CDP fallback: compiled intent through executed browser proof and… (+6 more)

### Community 57 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.18
Nodes (26): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+18 more)

### Community 58 - "plans.cjs"
Cohesion: 0.12
Nodes (28): fromArgs(), { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, digest() (+20 more)

### Community 59 - "expect_stable_id"
Cohesion: 0.13
Nodes (26): expect_stable_id(), Any, Structured QA, product, environment, and provider blockers., Validate blocker domains without conflating product and harness failures., validate_blockers(), _action(), build_orchestration_summary(), derive_orchestration_verdicts() (+18 more)

### Community 60 - "build_result_handoff"
Cohesion: 0.10
Nodes (24): append_referral_coverage(), merge_referral_outcomes(), Any, Project accepted referral completion without hiding child coverage or cleanup., Parent findings already include child candidates through canonical merge., A required child's unresolved or noncritical result cannot become a pass., referral_gaps(), build_result_handoff() (+16 more)

### Community 61 - "WorkerTurnController"
Cohesion: 0.21
Nodes (7): Any, Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local., WorkerRecoveryResult, WorkerTurnController

### Community 62 - "test_worker_turn.py"
Cohesion: 0.18
Nodes (13): Barrier, One durable browser binding used by an assignment-local action loop., WorkerTurn, _assignment(), _controller(), FailingOpenAdapter, FailingResumeAdapter, FakeAdapter (+5 more)

### Community 63 - "test_observations_action_handoff.py"
Cohesion: 0.10
Nodes (39): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_log() (+31 more)

### Community 64 - "github_attachments.py"
Cohesion: 0.19
Nodes (23): append_screenshots(), image_receipts(), image_reference(), marker(), Any, Path, Exact GitHub screenshot references, staging, and saved-body receipts., saved_assets() (+15 more)

### Community 65 - "SkillEvaluationTests"
Cohesion: 0.09
Nodes (6): affected_skills(), aggregate(), load_cases(), main(), Small explicit mapping; shared authority/execution changes select all., SkillEvaluationTests

### Community 66 - "wiki-graph.cjs"
Cohesion: 0.13
Nodes (25): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, atomicWrite(), slash() (+17 more)

### Community 67 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, lint:commit, lint:commits:last, lint:pr (+18 more)

### Community 68 - "browser_state_commands.py"
Cohesion: 0.19
Nodes (31): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+23 more)

### Community 69 - "orchestration/__init__.py"
Cohesion: 0.15
Nodes (25): append_browser_binding_attestation(), append_browser_binding_revocation(), BrowserBindingStore, Any, datetime, Path, PathLike, Browser-binding attestations, revocations, and immutable receipt storage. (+17 more)

### Community 70 - "reduce_remediation_delivery"
Cohesion: 0.38
Nodes (17): _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target(), _pr_manifest_gate() (+9 more)

### Community 71 - "GitHubIssueAssetsTests"
Cohesion: 0.14
Nodes (3): FakeGitHub, GitHubIssueAssetsTests, Native CLI contract fixture; never runs gh or any remote request.

### Community 72 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 73 - "routing.cjs"
Cohesion: 0.15
Nodes (25): adjacency(), edgeCost(), edgeKey(), edgeType(), EVIDENCE_TYPE_PRIORITY, formatBytes(), formatGithubRef(), formatRoute() (+17 more)

### Community 74 - "build_run_next_action"
Cohesion: 0.15
Nodes (18): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents() (+10 more)

### Community 75 - "run_next_preplan.py"
Cohesion: 0.23
Nodes (19): load_mapper_packet_authority(), Load the exact packet/source lineage in enabled and disabled learning modes., _intake_required(), _load_mapper_packet(), _load_mapper_recall(), _mapper_generation_required(), _mapper_validation_argv(), _mapper_validation_required() (+11 more)

### Community 76 - "OrchestrationStore"
Cohesion: 0.19
Nodes (10): OrchestrationStore, Any, Path, PathLike, Create generation-zero state exactly once under the mutation lock., Apply a global transition if the complete inspected snapshot is current., Remove one lane's mutable rows so a lane CAS cannot edit peers/global authority., Merge one lane transition while accepting unrelated lane progress. (+2 more)

### Community 77 - "start_browser_call"
Cohesion: 0.14
Nodes (13): complete_browser_call(), Any, Close the current call and bind the result to its fenced executor., _seal_state(), Append the next immutable plan-compiled browser action. The caller supplies…, start_browser_call(), ExecutionQueueAdversarialTests, _finish_queue() (+5 more)

### Community 78 - "attachment_lease.py"
Cohesion: 0.17
Nodes (27): append_browser_attachment_lease(), _assignment_map(), attachment_lease_covers_call(), attachment_lease_input_path(), attachment_lease_status(), _build_lease(), _current_context(), _expected_executor() (+19 more)

### Community 79 - "run_next.py"
Cohesion: 0.27
Nodes (18): _advance_referrals(), _all_handoff_authority(), _console_annotation_action(), command_argv(), _feedback_action(), _finalization_argv(), _observation_input_action(), Any (+10 more)

### Community 80 - "jira_format.py"
Cohesion: 0.30
Nodes (19): _blocks(), document(), heading(), _inline(), items(), labeled_items(), main(), markdown() (+11 more)

### Community 81 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 82 - "refresh-issue-state.cjs"
Cohesion: 0.18
Nodes (21): advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery(), normalizeRepository(), parseGithubQuery(), ref() (+13 more)

### Community 83 - "BrowserCapabilityCache"
Cohesion: 0.14
Nodes (10): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+2 more)

### Community 84 - "run_process"
Cohesion: 0.15
Nodes (14): _cleanup_tracked_processes(), cleanup_trial_processes(), confirm_trial_cleanup(), launch_tracked_process(), Popen, Fast-path ancestry tracker; Seatbelt fingerprinting is authoritative., Arm trusted descendant tracking before any evaluated code can run., Portable fallback for unit probes that do not run under Seatbelt. (+6 more)

### Community 85 - "PlaywrightHostTests"
Cohesion: 0.14
Nodes (3): PlaywrightHost, Default pinned Playwright executor., PlaywrightHostTests

### Community 86 - "test_skill_evals.py"
Cohesion: 0.14
Nodes (23): _bounded_pid_list(), _create_git_object_probe(), create_sandbox_fingerprint(), _direct_child_pids(), git_isolation_layout(), _git_output(), host_command(), isolation_prefix() (+15 more)

### Community 87 - "cms_plan_fixture"
Cohesion: 0.10
Nodes (8): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, profile_plan(), affected_targets(), install_open_intake(), intake_question(), IntakeContractTests

### Community 88 - "ticket_action.py"
Cohesion: 0.27
Nodes (12): build_ticket_action(), _effective_provider_operation(), _provider_payload(), Any, Canonical per-finding authority emitted immediately before provider work., Build deterministic current-authority proof before a provider call., Rederive one preflight and reject skipped, stale, or substituted bytes., Return the only ticket-action digest valid for each selected key. (+4 more)

### Community 89 - "cli/__init__.py"
Cohesion: 0.18
Nodes (18): Explicit process-scoped historical validation; never an execution adapter.…, require_current_execution(), advance_run(), _local_arguments(), Any, Path, Amortize CLI startup across canonical, local Lead bookkeeping commands. Every…, Allow only native-emitted local commands, with all paths in this run. (+10 more)

### Community 90 - "devDependencies"
Cohesion: 0.10
Nodes (21): agent-browser, @commitlint/cli, husky, devDependencies, agent-browser, @commitlint/cli, husky, @playwright/test (+13 more)

### Community 91 - "peer.py"
Cohesion: 0.25
Nodes (16): _active_session(), _checkpoint_action(), _declared_handoff_assignment_id(), _derive_peer_insights(), _event(), _handoff_items(), predecessor_authority_row(), Any (+8 more)

### Community 92 - ".test_confirmed_run_cancellation_revokes_binding_and_terminally_blocks_lane"
Cohesion: 0.47
Nodes (6): _attestation(), BrowserBindingCliTests, _complete_assignment(), Path, _reserved_specialist(), _schedule()

### Community 93 - "test_performance_telemetry.py"
Cohesion: 0.18
Nodes (16): build_performance_span(), load_performance_spans(), measure_performance_span(), performance_span_path(), _prepare_spans_dir(), Path, Build a completed span whose duration comes only from a monotonic clock., Return the fixed non-authoritative path for one immutable span. (+8 more)

### Community 94 - "GitHubScreenshotsTests"
Cohesion: 0.15
Nodes (4): FakeGitHub, GitHubScreenshotsTests, Path, A saved remote model: writes replace local refs exactly as gh does.

### Community 95 - "benchmark.py"
Cohesion: 0.29
Nodes (17): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+9 more)

### Community 96 - "_completed_authority"
Cohesion: 0.22
Nodes (7): _completed_authority(), _match(), MemoryPacketDeliveryV2Tests, _plan(), Any, _selection(), _two_case_functional_assignment()

### Community 97 - "build_parser"
Cohesion: 0.31
Nodes (18): ArgumentParser, _add_action_authority_arguments(), _add_action_parsers(), add_common_input(), _add_finalization_authority_arguments(), add_github_parsers(), add_jira_parsers(), _add_ledger_arguments() (+10 more)

### Community 100 - ".make_repo"
Cohesion: 0.30
Nodes (6): clean_git_environment(), HuskyHookParityTests, make_executable(), PrePushHookTests, CompletedProcess, Path

### Community 101 - "check-release-commit.selftest.cjs"
Cohesion: 0.17
Nodes (14): { releaseRules }, git(), releaseCommits(), { analyzeCommits }, analyzedRelease(), assert, { classifyCommit, releaseRules }, main() (+6 more)

### Community 102 - "run_next_authority.py"
Cohesion: 0.21
Nodes (23): attachment_lease_receipt_path(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer(), handoffs_by_assignment(), load_network_authority(), load_packet_map() (+15 more)

### Community 103 - "run_next_delivery.py"
Cohesion: 0.35
Nodes (17): command_action(), input_action(), ledger_flags(), _load_review_selection(), Any, Authority, Path, Deterministic ticket preparation and delivery stages for ``run-next``. (+9 more)

### Community 104 - "model_policy.py"
Cohesion: 0.25
Nodes (12): build_model_policy(), build_model_retry(), model_for_role(), Any, Current model routing and bounded runtime-attempt contracts. These records…, Do not convert a requested model or desktop declaration into observation., Bind one retry to a stopped routine attempt and an explicit scoped grant., validate_model_runtime() (+4 more)

### Community 105 - "reconcile-merges.cjs"
Cohesion: 0.18
Nodes (17): remoteSlug(), collectPulls(), copyWikiForDryRun(), { execFileSync }, flattenPages(), fs, githubRequest(), isWikiBotPull() (+9 more)

### Community 106 - "browser.py"
Cohesion: 0.15
Nodes (21): assess_authorized_intermediate(), _call_timestamp(), _claim_for_call(), _intermediate_mismatch_reason(), _origin(), Any, Browser-call sidecars, authorized intermediate states, and live claim gates., Validate sealed consequential-action authorizations by stable ID. (+13 more)

### Community 107 - "assert_session_cleanup"
Cohesion: 0.17
Nodes (7): assert_session_cleanup(), Path, Authentication recovery state must be gone before a run is finalized., Map the canonical validator to the evaluator's zero-tolerance gate., session_cleanup_errors(), Encrypt real recovery artifacts and reject mismatched scopes or unsafe paths., SessionRecoveryTests

### Community 108 - "DeliveryGateTests"
Cohesion: 0.16
Nodes (8): collect(), layer(), main(), Path, Partition one stable flat suite without overlap or omission., shard(), DeliveryGateTests, TestSuite

### Community 110 - "build_run_next_batch"
Cohesion: 0.36
Nodes (5): build_run_next_batch(), Wrap independently sealed actions in one deterministic public envelope., action(), assignment(), RunNextBatchTests

### Community 111 - "run_finalization_artifacts.py"
Cohesion: 0.13
Nodes (36): validate_learning_session(), Actionable health diagnostics for configured QA learning memory., _assignment_for_case(), derive_memory_effects(), _execution_queue(), memory_effect_for_binding(), Any, Canonical structural effects for specialist memory bindings. (+28 more)

### Community 112 - "finalization.py"
Cohesion: 0.09
Nodes (42): _derive_outcome(), finalize_run(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting., _summarize_coverage(), _summarize_remediation(), _summarize_tickets_findings_cleanup() (+34 more)

### Community 114 - "document_digest"
Cohesion: 0.06
Nodes (72): canonical_json(), document_digest(), Namespaced specialist findings retain source evidence and join ordinary Lead…, console_authority_digest(), Bind the complete validated console source/annotation pair set., memory_delivery_bindings(), memory_delivery_receipts_digest(), packet_rows() (+64 more)

### Community 116 - "CompanionIntegrityTests"
Cohesion: 0.22
Nodes (3): CompanionIntegrityTests, CompletedProcess, Behavioral checks for companion integrity validation without launching browsers.

### Community 117 - "materialize_cli_peer_run"
Cohesion: 0.51
Nodes (4): learning_session(), materialize_cli_peer_run(), OrchestrationKnowledgeGateCliTests, Path

### Community 120 - "run_host_version_preflight"
Cohesion: 0.20
Nodes (8): child_environment(), FingerprintCleanupError, CompletedProcess, Keep host authentication; local fixture runs do not need tracker secrets., The runner could not prove teardown of a fingerprinted launch., Run a fingerprinted host probe and always prove descendant teardown., redact_text(), run_host_version_preflight()

### Community 121 - "assignment_lane_authority_digest"
Cohesion: 0.27
Nodes (10): Event, Queue, assignment_lane_authority_digest(), Locked compare-and-swap storage for the authoritative orchestration snapshot., _assignments(), _initial_state(), _mutate_worker(), OrchestrationStateStoreTests (+2 more)

### Community 122 - "test_performance_benchmark.py"
Cohesion: 0.36
Nodes (7): benchmark_plan(), benchmark_spans(), multi_role_spans(), pair_fixture(), PerformanceBenchmarkTests, single_role_spans(), span_fixture()

### Community 123 - "run_trial"
Cohesion: 0.21
Nodes (7): BrowserFixture, grade(), Grade already-validated native state against independently observed effects., run_trial(), runtime_blocker(), EvaluationFixtureTests, The evaluation oracle records real input and derives its browser source.

### Community 126 - "PlaywrightCaptureTests"
Cohesion: 0.36
Nodes (3): PlaywrightCaptureTests, CompletedProcess, Path

### Community 128 - "compile_reuse_input"
Cohesion: 0.31
Nodes (3): compile_reuse_input(), Resolve whole workflows or individual steps; leave all coverage untouched., WorkflowReuseTests

### Community 129 - "project_companions"
Cohesion: 0.24
Nodes (4): project_companions(), Any, Include explicit scoped expertise and tools needed by selected operations., CompanionContractTests

### Community 132 - "performance_commands.py"
Cohesion: 0.26
Nodes (9): _benchmark(), Any, Emit, CLI handlers for explicitly non-authoritative performance telemetry., _record_span(), _reuse_summary(), _summary(), Derive benchmark metrics without influencing run authority. (+1 more)

### Community 135 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 136 - "package.json"
Cohesion: 0.17
Nodes (11): description, engines, node, name, packageManager, pnpm, ignoredBuiltDependencies, private (+3 more)

### Community 140 - "validate_pr_body.cjs"
Cohesion: 0.39
Nodes (8): fs, main(), readableText(), REQUIRED_CHECKS, REQUIRED_SECTIONS, sections(), validatePullRequestBody(), withoutComments()

### Community 142 - "semantic-release-notes.cjs"
Cohesion: 0.46
Nodes (7): classify(), clean(), compareText(), generateNotes(), GROUPS, plural(), renderEntry()

### Community 143 - "run_next_bootstrap.py"
Cohesion: 0.42
Nodes (8): orchestration_start_action(), _preflight_command(), _present(), Any, Path, Deterministic pre-orchestration bootstrap actions for ``run-next``., Return the one exact setup, preflight, or initialization action., _setup_input_action()

### Community 145 - "browser_fixture.mjs"
Cohesion: 0.40
Nodes (4): interactions, lines, requests, server

## Knowledge Gaps
- **157 isolated node(s):** `{ releaseRules }`, `lines`, `interactions`, `requests`, `server` (+152 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **24 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `compile_reuse_input`, `test_memory_cli.py`, `mapper_discovery.py`, `performance_commands.py`, `learning_summary.py`, `expect_digest`, `expect_object`, `diagnose_memory`, `verify_artifact_seal`, `lanes.py`, `expect_list`, `expect_keys`, `authority.py`, `lifecycle.py`, `commands.py`, `jira.py`, `test_jira_attachments.py`, `run_next_execution.py`, `core.py`, `validate_orchestration_state`, `storage.py`, `persistence.py`, `HarnessError`, `host_executor.py`, `action_review.py`, `has_secret`, `learning_commands.py`, `manifest_build.py`, `orchestration_commands.py`, `feedback_comparison.py`, `performance.py`, `digest`, `OrchestrationFixtures`, `expect_stable_id`, `build_result_handoff`, `test_observations_action_handoff.py`, `github_attachments.py`, `browser_state_commands.py`, `orchestration/__init__.py`, `reduce_remediation_delivery`, `build_run_next_action`, `run_next_preplan.py`, `start_browser_call`, `attachment_lease.py`, `run_next.py`, `ticket_action.py`, `cli/__init__.py`, `peer.py`, `test_performance_telemetry.py`, `benchmark.py`, `run_next_authority.py`, `run_next_delivery.py`, `model_policy.py`, `browser.py`, `assert_session_cleanup`, `build_run_next_batch`, `run_finalization_artifacts.py`, `finalization.py`, `document_digest`?**
  _High betweenness centrality (0.158) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `project_companions`, `test_memory_cli.py`, `mapper_discovery.py`, `refresh_plan_intake`, `learning_summary.py`, `CompanionHostContractsTests`, `planning/templates.py`, `expect_digest`, `write_json`, `run_cli`, `diagnose_memory`, `verify_artifact_seal`, `expect_list`, `expect_keys`, `MemoryStore`, `authority.py`, `lifecycle.py`, `commands.py`, `test_jira_api_upload.py`, `core.py`, `seal_artifact`, `validate_orchestration_state`, `fail`, `storage.py`, `host_executor.py`, `action_review.py`, `learning_commands.py`, `test_browser_bootstrap.py`, `manifest_build.py`, `orchestration_commands.py`, `run_skill_evals.py`, `finalization_learning.py`, `OrchestrationFixtures`, `memory_commands.py`, `expect_stable_id`, `build_result_handoff`, `WorkerTurnController`, `test_observations_action_handoff.py`, `github_attachments.py`, `orchestration/__init__.py`, `OrchestrationStore`, `BrowserCapabilityCache`, `run_process`, `cli/__init__.py`, `test_performance_telemetry.py`, `.initialize`, `run_next_authority.py`, `model_policy.py`, `browser.py`, `assert_session_cleanup`, `build_run_next_batch`, `run_finalization_artifacts.py`, `finalization.py`, `document_digest`, `run_host_version_preflight`, `assignment_lane_authority_digest`, `test_performance_benchmark.py`, `run_trial`, `JiraUploadRecoveryTests`, `MemorySanitizationCacheTests`?**
  _High betweenness centrality (0.090) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `test_memory_cli.py`, `write_json`, `mapper_discovery.py`, `refresh_plan_intake`, `CaptureLocatorBindingTests`, `run_cli`, `learning_summary.py`, `expect_digest`, `diagnose_memory`, `materialize_completed_run`, `lifecycle.py`, `initialize_run_for_plan`, `ModelRoutingContractTests`, `commands.py`, `jira.py`, `storage.py`, `test_browser_bootstrap.py`, `orchestration_commands.py`, `feedback_comparison.py`, `BrowserFixture`, `learning_loop_e2e_fixtures.py`, `github_attachments.py`, `start_browser_call`, `cms_plan_fixture`, `GitHubScreenshotsTests`, `_completed_authority`, `.initialize`, `._authority`, `document_digest`, `PlaywrightCaptureTests`?**
  _High betweenness centrality (0.060) - this node is a cross-community bridge._
- **Are the 47 inferred relationships involving `HarnessError` (e.g. with `BrowserFixture` and `FingerprintCleanupError`) actually correct?**
  _`HarnessError` has 47 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `lines`, `interactions` to the rest of the system?**
  _157 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `plan_fixture` be split into smaller, more focused modules?**
  _Cohesion score 0.03664825046040516 - nodes in this community are weakly interconnected._
- **Should `test_memory_cli.py` be split into smaller, more focused modules?**
  _Cohesion score 0.052556615866685655 - nodes in this community are weakly interconnected._