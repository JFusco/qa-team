# Graph Report - qa-team-iab-repair  (2026-10-11)

## Corpus Check
- 363 files · ~336,889 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4680 nodes · 20920 edges · 152 communities (128 shown, 24 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 547 edges (avg confidence: 0.62)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `9a024c25`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- lifecycle.py
- seal_artifact
- stage_screenshots
- expect_object
- qa_harness.py
- write_json
- verify_artifact_seal
- MidQueueFixture
- SetupScriptTests
- execution/handoff.py
- jira_format.py
- cli/__init__.py
- catalog.py
- run_cli
- on-merge-sync.cjs
- jira.py
- read_native
- audit-plan-candidates.cjs
- playwright_capture.mjs
- run_skill_evals.py
- mapper_execution.py
- expect_digest
- expect_stable_id
- initialize_run_for_plan
- expect_bool
- plans.cjs
- wiki-graph.cjs
- mapper_discovery.py
- validate_claim_history
- archive-plan.cjs
- viewer.js
- routing.cjs
- expect_list
- OrchestrationStore
- common.cjs
- candidates.py
- scripts
- PlaywrightHostTests
- _completed_authority
- orchestration_commands.py
- github_attachments.py
- test_performance_telemetry.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- storage.py
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- worker_turn.py
- test_jira_api_upload.py
- run_next.py
- browser.py
- run_finalization_artifacts.py
- RetestCaptureBindingTests
- schedule_ready_assignments
- setup.sh
- package.json
- referrals.py
- run_next_remediation.py
- build_run_next_action
- finalization_learning.py
- DeliveryGateTests
- test_memory_cli.py
- routing.js
- validate_package
- learning_loop_e2e_fixtures.py
- playwright_host.mjs
- doctor.py
- feedback.py
- HarnessError
- execution/__init__.py
- action_review.py
- diagnose_memory
- ._authority
- JiraUploadRecoveryTests
- scan_fixture
- core.py
- feedback_comparison.py
- BrowserCapabilityCache
- run_next_contract.py
- benchmark.py
- browser_bootstrap_preflight
- doctor_retention.py
- ActionSelectionRemediationTests
- fail
- @commitlint/config-conventional
- materialize_completed_run
- document_digest
- MemorySanitizationCacheTests
- start_browser_call
- FixtureHandler
- RunNextTailContractTests
- SkillEvaluationTests
- CompanionHostTests
- finalization.py
- manifest_build.py
- reconcile-merges.cjs
- orchestration/__init__.py
- run_next_authority.py
- test_skill_evals.py
- _process_record
- build_result_handoff
- run_next_preplan.py
- host_executor.py
- performance.py
- persistence.py
- BrowserFixture
- planning/templates.py
- cms_plan_fixture
- TrialProcessTracker
- rendering.py
- compile_plan_assignments
- ArchivalVersionTests
- project_companions
- GitHubScreenshotsTests
- SecretScanCacheTests
- run_next_delivery.py
- assert_session_cleanup
- refresh-issue-state.cjs
- BrowserFixture
- ReleaseNotesTests
- compile_reuse_input
- learning_commands.py
- CompanionHostContractsTests
- test_observations_action_handoff.py
- .initialize
- record_binding.py
- CompanionIntegrityTests
- materialize_cli_peer_run
- build_agent_identity
- CaptureLocatorBindingTests
- test_performance_benchmark.py
- performance_commands.py
- RunNextAdvanceTests
- ticket_action.py
- validate_plan
- run_process
- can_start_unbound_lead_claim
- session_cleanup.py
- browser_fixture.mjs
- plan_fixture
- authenticated-session.sh
- capture-workflow.sh
- form-automation.sh
- build_parser
- validate_pr_body.cjs
- semantic-release-notes.cjs
- PullRequestBodyTests
- WorkerTurnController
- chrome-devtools-mcp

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
- `prepare()` --calls--> `atomic_write_json()`  [EXTRACTED]
  evals/companions/fixture.py → scripts/qa_harness_lib/core.py
- `prepare()` --calls--> `read_json()`  [EXTRACTED]
  evals/companions/fixture.py → scripts/qa_harness_lib/core.py
- `prepare()` --calls--> `seal_artifact()`  [EXTRACTED]
  evals/companions/fixture.py → scripts/qa_harness_lib/core.py
- `prepare()` --calls--> `build_intake_template()`  [EXTRACTED]
  evals/companions/fixture.py → scripts/qa_harness_lib/planning/intake.py

## Import Cycles
- None detected.

## Communities (152 total, 24 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.14
Nodes (49): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), _execute_browser_queue() (+41 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.10
Nodes (51): agent_packets(), Write only isolated specialist packets into a validated stable run., _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall() (+43 more)

### Community 2 - "seal_artifact"
Cohesion: 0.18
Nodes (30): seal_artifact(), build_learning_session(), build_memory_configuration(), build_memory_review_queue(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git() (+22 more)

### Community 3 - "stage_screenshots"
Cohesion: 0.10
Nodes (27): Ticket targets, validation, rendering, and tracking internals., attachment_name(), evidence_description(), main(), Any, Path, No match permits an initial upload; an uncertain upload always requires a new…, Append deterministic filename/caption bullets without changing other rich nodes. (+19 more)

### Community 4 - "expect_object"
Cohesion: 0.08
Nodes (112): _validate_cohort(), _validate_pair(), expect_enum(), expect_keys(), expect_object(), expect_shell_safe_argument(), expect_string(), expect_string_list() (+104 more)

### Community 5 - "qa_harness.py"
Cohesion: 0.05
Nodes (47): deployment_identity(), Explicit synthetic deployment observations for native contract tests., cms_publish_trace_fixture(), Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), remediation_plan_fixture(), AuthorityHandoffs, bind_handoffs_to_packets_fixture() (+39 more)

### Community 6 - "write_json"
Cohesion: 0.10
Nodes (27): Real Lead CDP fallback: compiled intent through executed browser proof and…, console_observations_fixture(), ConsoleObservationContractTests, KnownConsoleNoiseLifecycleTests, Path, MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake() (+19 more)

### Community 7 - "verify_artifact_seal"
Cohesion: 0.08
Nodes (69): verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., Validate exactly one canonical public memory artifact kind., Bind a process-local validation result to sealed bytes and exact context., _remember_validated_artifact(), _validate_candidates(), validate_case_selector() (+61 more)

### Community 8 - "MidQueueFixture"
Cohesion: 0.21
Nodes (3): MidQueueFixture, Path, LeadMidQueueFallbackTests

### Community 9 - "SetupScriptTests"
Cohesion: 0.13
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "execution/handoff.py"
Cohesion: 0.07
Nodes (51): execution_proof_index(), Any, Index one validated proof by planned checkpoint and executable case., Require one handoff execution for every case represented by the queue., Validate one execution's evidence and exact capture-index coverage., validate_execution_case_projection(), validate_execution_evidence(), _prepare_handoff() (+43 more)

### Community 11 - "jira_format.py"
Cohesion: 0.16
Nodes (26): jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract., _blocks(), document(), heading(), _inline() (+18 more)

### Community 12 - "cli/__init__.py"
Cohesion: 0.18
Nodes (18): Explicit process-scoped historical validation; never an execution adapter.…, require_current_execution(), advance_run(), _local_arguments(), Any, Path, Amortize CLI startup across canonical, local Lead bookkeeping commands. Every…, Allow only native-emitted local commands, with all paths in this run. (+10 more)

### Community 13 - "catalog.py"
Cohesion: 0.13
Nodes (37): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+29 more)

### Community 14 - "run_cli"
Cohesion: 0.09
Nodes (14): allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe(), Run the public Python CLI boundary and decode its JSON-line output., run_cli() (+6 more)

### Community 15 - "on-merge-sync.cjs"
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

### Community 16 - "jira.py"
Cohesion: 0.13
Nodes (23): field_format(), jira_issue_identity(), jira_readback_fields(), jira_required_fields(), jira_site(), jira_summary_query(), metadata_index(), _numeric_id() (+15 more)

### Community 17 - "read_native"
Cohesion: 0.16
Nodes (14): discovery_projection(), load_stop(), packet_context(), Any, Path, read_native(), round_path(), validate_resource() (+6 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (30): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+22 more)

### Community 20 - "run_skill_evals.py"
Cohesion: 0.16
Nodes (15): case_operations(), operation(), prepare(), Synthetic inputs for live trials; only the shipped harness produces receipts., Bootstrap real reducer authority up to the first browser assignment., affected_skills(), _darwin_sandbox(), grade() (+7 more)

### Community 21 - "mapper_execution.py"
Cohesion: 0.20
Nodes (25): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), build_mapper_result() (+17 more)

### Community 22 - "expect_digest"
Cohesion: 0.12
Nodes (33): expect_digest(), _validate_outcome(), validate_feedback_comparison(), _active_session(), build_peer_insights(), _checkpoint_action(), Validate the exact classifier digests embedded in a peer artifact., validate_peer_classification_projection() (+25 more)

### Community 23 - "expect_stable_id"
Cohesion: 0.07
Nodes (70): Validate a benchmark design without granting it QA authority., validate_performance_benchmark_plan(), canonical_text(), digest(), expect_int(), expect_stable_id(), Validate one canonical expected or observed browser predicate/value., validate_action_observation() (+62 more)

### Community 24 - "initialize_run_for_plan"
Cohesion: 0.09
Nodes (25): disabled_run(), MapperMemoryReceiptTests, cli_json_bytes(), enable_learning_workspace(), initialize_run_for_plan(), MemoryCliSurfaceTests, Any, Path (+17 more)

### Community 25 - "expect_bool"
Cohesion: 0.14
Nodes (25): expect_bool(), Any, Structured QA, product, environment, and provider blockers., Validate blocker domains without conflating product and harness failures., validate_blockers(), _action(), build_orchestration_summary(), derive_orchestration_verdicts() (+17 more)

### Community 26 - "plans.cjs"
Cohesion: 0.12
Nodes (28): fromArgs(), { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, digest() (+20 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.13
Nodes (25): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, atomicWrite(), slash() (+17 more)

### Community 28 - "mapper_discovery.py"
Cohesion: 0.19
Nodes (29): apply_mapper_draft(), Any, Native resource sealing and deterministic application of worker Mapper drafts., validate_discovery_resource_command(), _has_unredacted_credential_field(), Reject residual credential-bearing structures at the persistence boundary., allowed_destinations(), build_actions() (+21 more)

### Community 29 - "validate_claim_history"
Cohesion: 0.13
Nodes (6): Validate the global claim chain and return historical/current claim state., validate_claim_history(), ClaimAndCallTests, OrchestrationFixtures, RecoveryAndReducerTests, ResourceAndStorageTests

### Community 30 - "archive-plan.cjs"
Cohesion: 0.09
Nodes (38): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+30 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.15
Nodes (25): adjacency(), edgeCost(), edgeKey(), edgeType(), EVIDENCE_TYPE_PRIORITY, formatBytes(), formatGithubRef(), formatRoute() (+17 more)

### Community 33 - "expect_list"
Cohesion: 0.07
Nodes (54): expect_id_list(), expect_list(), validate_expectation_source(), _validate_annotation_shape(), Validate explicit probe execution against packet actions and fresh evidence., validate_mapper_memory_probe_results(), _claim_requested_event(), _completed_dependency_release_sequence() (+46 more)

### Community 34 - "OrchestrationStore"
Cohesion: 0.13
Nodes (17): Event, Queue, OrchestrationStore, Any, Path, PathLike, Create generation-zero state exactly once under the mutation lock., Apply a global transition if the complete inspected snapshot is current. (+9 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "candidates.py"
Cohesion: 0.17
Nodes (30): _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates(), _finding_is_promotable() (+22 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, lint:commit, lint:commits:last, lint:pr (+18 more)

### Community 38 - "PlaywrightHostTests"
Cohesion: 0.14
Nodes (5): PlaywrightHost, Default pinned Playwright executor., prepare_browser_run(), PlaywrightHostTests, Real Chromium/CDP behavior of the shipped browser host; no synthetic…

### Community 39 - "_completed_authority"
Cohesion: 0.22
Nodes (7): _completed_authority(), _match(), MemoryPacketDeliveryV2Tests, _plan(), Any, _selection(), _two_case_functional_assignment()

### Community 40 - "orchestration_commands.py"
Cohesion: 0.31
Nodes (22): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+14 more)

### Community 41 - "github_attachments.py"
Cohesion: 0.21
Nodes (20): append_screenshots(), image_receipts(), image_reference(), marker(), Any, Path, Exact GitHub screenshot references, staging, and saved-body receipts., saved_assets() (+12 more)

### Community 42 - "test_performance_telemetry.py"
Cohesion: 0.19
Nodes (14): build_performance_span(), measure_performance_span(), performance_span_path(), _prepare_spans_dir(), Path, Build a completed span whose duration comes only from a monotonic clock., Return the fixed non-authoritative path for one immutable span., Create one span exactly once without changing canonical run artifacts. (+6 more)

### Community 43 - ".make_repo"
Cohesion: 0.30
Nodes (6): clean_git_environment(), HuskyHookParityTests, make_executable(), PrePushHookTests, CompletedProcess, Path

### Community 44 - "check-release-commit.selftest.cjs"
Cohesion: 0.17
Nodes (14): { releaseRules }, git(), releaseCommits(), { analyzeCommits }, analyzedRelease(), assert, { classifyCommit, releaseRules }, main() (+6 more)

### Community 45 - "devDependencies"
Cohesion: 0.10
Nodes (21): agent-browser, @commitlint/cli, husky, devDependencies, agent-browser, @commitlint/cli, husky, @playwright/test (+13 more)

### Community 46 - "storage.py"
Cohesion: 0.21
Nodes (19): build_reference_set_paths(), build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path, Version-neutral on-disk layout for QA run artifacts. (+11 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.32
Nodes (4): node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "worker_turn.py"
Cohesion: 0.08
Nodes (31): Barrier, append_browser_binding_attestation(), append_browser_binding_revocation(), BrowserBindingStore, Any, Path, PathLike, Append one exact open/resume attestation to durable binding history. (+23 more)

### Community 50 - "test_jira_api_upload.py"
Cohesion: 0.11
Nodes (24): issue_destination(), JiraApi, JiraApiError, NoRedirect, numeric_id(), Any, Exception, QA-owned Jira Cloud attachment client; credentials stay in environment and… (+16 more)

### Community 51 - "run_next.py"
Cohesion: 0.16
Nodes (26): _advance_referrals(), _all_handoff_authority(), _console_annotation_action(), command_argv(), _feedback_action(), _finalization_argv(), blocked_learning_action(), Any (+18 more)

### Community 52 - "browser.py"
Cohesion: 0.10
Nodes (34): Any, Validate exact after/before binding and state-specific proof., validate_browser_call_after(), assess_authorized_intermediate(), _call_timestamp(), _claim_for_call(), _intermediate_mismatch_reason(), _origin() (+26 more)

### Community 53 - "run_finalization_artifacts.py"
Cohesion: 0.09
Nodes (56): _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition., _review_candidate_ids(), build_console_annotations() (+48 more)

### Community 55 - "schedule_ready_assignments"
Cohesion: 0.21
Nodes (13): _allocation_map(), derive_assignment_execution_modes(), derive_specialist_capacity(), Any, Global-CAS scheduling for deterministic, conflict-free assignment lanes., Reserve one deterministic maximal independent set in a snapshot copy. The…, Derive a mode independently for every pending assignment. A retained bootstrap…, Return the sealed effective specialist capacity for this bootstrap. The current… (+5 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.17
Nodes (11): description, engines, node, name, packageManager, pnpm, ignoredBuiltDependencies, private (+3 more)

### Community 58 - "referrals.py"
Cohesion: 0.13
Nodes (28): AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., _merge_findings(), _merge_handoff_content(), merge_run(), _probable_duplicates(), Any, merge_referral_candidates() (+20 more)

### Community 59 - "run_next_remediation.py"
Cohesion: 0.27
Nodes (24): _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target(), _pr_manifest_gate() (+16 more)

### Community 60 - "build_run_next_action"
Cohesion: 0.25
Nodes (29): is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., authority_row(), build_run_next_action(), input_schema(), Any, Path, active_assignment_action() (+21 more)

### Community 61 - "finalization_learning.py"
Cohesion: 0.15
Nodes (30): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+22 more)

### Community 62 - "DeliveryGateTests"
Cohesion: 0.16
Nodes (8): collect(), layer(), main(), Path, Partition one stable flat suite without overlap or omission., shard(), DeliveryGateTests, TestSuite

### Community 63 - "test_memory_cli.py"
Cohesion: 0.05
Nodes (71): advance_browser_claim(), Advance one explicit claim/release handshake transition., attachment_lease_observation(), attest_fixture_browser_binding(), bootstrap_decision(), bootstrap_decision_for_setup(), bootstrap_observation(), browser_binding_attestation() (+63 more)

### Community 65 - "validate_package"
Cohesion: 0.08
Nodes (29): AST, AsyncFunctionDef, FunctionDef, ImportFrom, main(), Path, Validate the standalone formatter's vendored source and provenance., verify_formatter() (+21 more)

### Community 66 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.13
Nodes (31): _action_order(), build_run_next_batch(), Any, Sealed batch envelope for one or more canonical ``run-next`` actions., Validate one exact run-next batch and every nested action., Wrap independently sealed actions in one deterministic public envelope., _snapshot_digest(), validate_run_next_batch() (+23 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.06
Nodes (53): AgentBrowserDriver, exec, executable, packagePath, require, actions, CREDENTIAL_FIELD_REFERENCE, CREDENTIAL_NAME (+45 more)

### Community 68 - "doctor.py"
Cohesion: 0.52
Nodes (11): _canonical_read(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state(), _presence(), Any, Path (+3 more)

### Community 69 - "feedback.py"
Cohesion: 0.08
Nodes (51): console_authority_digest(), Bind the complete validated console source/annotation pair set., memory_delivery_bindings(), memory_delivery_receipts_digest(), packet_rows(), Any, Normalize the persisted specialist packet set without inventing rows., Return the exact structured bindings physically carried by packet bytes. (+43 more)

### Community 70 - "HarnessError"
Cohesion: 0.07
Nodes (59): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_candidates(), _memory_doctor(), _memory_enable() (+51 more)

### Community 72 - "action_review.py"
Cohesion: 0.13
Nodes (30): build_action_selection_from_input(), build_developer_action_review(), build_intake_action_selection(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build a digest-bound board whose typed selections cannot drift. (+22 more)

### Community 74 - "diagnose_memory"
Cohesion: 0.11
Nodes (17): diagnose_memory(), Produce sealed, actionable health for project and optional run memory., ExecutionProofPromotionTests, MemoryDoctorAuthorityV2Tests, MemoryPersistedRecallGateTests, Path, _read(), _approval() (+9 more)

### Community 77 - "scan_fixture"
Cohesion: 0.05
Nodes (8): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, scan_fixture(), HarnessContractFinalizationTests, HarnessMergeTicketingTests, HarnessTicketProviderTests, TicketReadinessTests

### Community 78 - "core.py"
Cohesion: 0.08
Nodes (39): canonical_ticket_target(), derive_checkpoint_disposition(), derive_disposition(), evidence_dimension(), has_secret(), Any, Shared constants, deterministic serialization, and validation primitives., summarize_checkpoints() (+31 more)

### Community 79 - "feedback_comparison.py"
Cohesion: 0.19
Nodes (25): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+17 more)

### Community 80 - "BrowserCapabilityCache"
Cohesion: 0.14
Nodes (10): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+2 more)

### Community 81 - "run_next_contract.py"
Cohesion: 0.17
Nodes (18): build_browser_bootstrap_decision(), _derive_capability(), Any, Build a sealed pre-orchestration decision from bounded capability evidence., Validate and rederive a sealed bootstrap decision., Rebind a persisted decision to its observation and orchestration setup., validate_browser_bootstrap_authority(), validate_browser_bootstrap_decision() (+10 more)

### Community 82 - "benchmark.py"
Cohesion: 0.29
Nodes (17): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+9 more)

### Community 83 - "browser_bootstrap_preflight"
Cohesion: 0.22
Nodes (20): _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run(), _load_packets() (+12 more)

### Community 84 - "doctor_retention.py"
Cohesion: 0.13
Nodes (43): _check(), _console_authority(), diagnose_retention(), _exists(), _output_state(), Any, Path, Artifact-derived retention and review state for ``memory-doctor``. (+35 more)

### Community 86 - "fail"
Cohesion: 0.06
Nodes (100): build_assignment_identity(), fail(), Require an exact, unambiguous logical identity from the fixed roster., Project a unique task identity for one fixed-roster assignment slot., Require an exact fixed-roster identity and deterministic task slot label., validate_agent_identity(), validate_assignment_identity(), bind_browser_session_alias() (+92 more)

### Community 88 - "materialize_completed_run"
Cohesion: 0.15
Nodes (22): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation. (+14 more)

### Community 89 - "document_digest"
Cohesion: 0.08
Nodes (44): canonical_json(), document_digest(), project_memory_delivery(), Project one assignment's compact, binding-aware memory envelope., derive_memory_effects(), build_mapper_memory_probe_result(), build_mapper_memory_projection(), _compile_record_probes() (+36 more)

### Community 91 - "start_browser_call"
Cohesion: 0.14
Nodes (11): Any, Append the next immutable plan-compiled browser action. The caller supplies…, _seal_state(), start_browser_call(), ExecutionQueueAdversarialTests, _finish_queue(), _finish_readiness(), _plan_packet_state() (+3 more)

### Community 94 - "SkillEvaluationTests"
Cohesion: 0.12
Nodes (3): aggregate(), load_cases(), SkillEvaluationTests

### Community 95 - "CompanionHostTests"
Cohesion: 0.36
Nodes (3): CompanionHostTests, operation(), Real alternate execution, exact diagnostic targeting, and run-local recovery.

### Community 96 - "finalization.py"
Cohesion: 0.13
Nodes (30): _derive_outcome(), finalize_run(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting., _summarize_coverage(), _summarize_remediation(), _summarize_tickets_findings_cleanup() (+22 more)

### Community 97 - "manifest_build.py"
Cohesion: 0.23
Nodes (20): cms_legacy_finding_identity(), finding_key(), required_provider_fields(), tracking_key(), build_scan_plan(), Any, Deterministic tracker duplicate-scan planning., finding_screenshots() (+12 more)

### Community 98 - "reconcile-merges.cjs"
Cohesion: 0.18
Nodes (17): remoteSlug(), collectPulls(), copyWikiForDryRun(), { execFileSync }, flattenPages(), fs, githubRequest(), isWikiBotPull() (+9 more)

### Community 99 - "orchestration/__init__.py"
Cohesion: 0.11
Nodes (35): _load_skill_version(), Stable schema, status, routing, and safety constants., Read the installable skill version from its single package authority., Transfer a closed specialist interruption after revocation and Lead attach., transition_to_lead_fallback(), Deterministic browser ownership, recovery, and run orchestration contracts., assignment_lane_authority_digest(), assignment_lane_authority_projection() (+27 more)

### Community 100 - "run_next_authority.py"
Cohesion: 0.27
Nodes (19): attachment_lease_receipt_path(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer(), handoffs_by_assignment(), load_network_authority(), load_packet_map() (+11 more)

### Community 101 - "test_skill_evals.py"
Cohesion: 0.16
Nodes (25): cleanup_fingerprinted_processes(), _fingerprint_decisions(), FingerprintCleanupError, _fingerprinted_processes(), _freeze_fingerprint(), ProcessIdentity, ProcessRecord, CompletedProcess (+17 more)

### Community 102 - "_process_record"
Cohesion: 0.14
Nodes (23): _bounded_pid_list(), _create_git_object_probe(), create_sandbox_fingerprint(), _darwin_libproc(), _direct_child_pids(), git_isolation_layout(), _git_output(), isolation_prefix() (+15 more)

### Community 103 - "build_result_handoff"
Cohesion: 0.10
Nodes (27): append_referral_coverage(), merge_referral_outcomes(), Any, Project accepted referral completion without hiding child coverage or cleanup., Parent findings already include child candidates through canonical merge., A required child's unresolved or noncritical result cannot become a pass., referral_gaps(), build_result_handoff() (+19 more)

### Community 104 - "run_next_preplan.py"
Cohesion: 0.22
Nodes (19): _intake_required(), _load_mapper_packet(), _load_mapper_recall(), _mapper_generation_required(), _mapper_validation_argv(), _mapper_validation_required(), _plan_required(), Any (+11 more)

### Community 105 - "host_executor.py"
Cohesion: 0.11
Nodes (25): host_worker_digest(), lead_host_input(), Any, Path, Lead-only CDP authority is derived from real host observations and process…, AgentBrowserHost, BrowserHost, execute_browser_queue() (+17 more)

### Community 106 - "performance.py"
Cohesion: 0.19
Nodes (27): _assignment_concurrency(), _coordination_rates(), _critical_path(), _delegation_wait(), _distribution(), _execution_mode(), _expect_number(), _expect_rfc3339() (+19 more)

### Community 107 - "persistence.py"
Cohesion: 0.35
Nodes (11): browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path, Immutable persistence boundary for browser-call before/after sidecars., Return the canonical, lineage-scoped path for one call sidecar. (+3 more)

### Community 108 - "BrowserFixture"
Cohesion: 0.19
Nodes (12): author(), main(), Path, Path, reuse_summary(), fixture_plan(), now(), RealExecutionSimplificationTests (+4 more)

### Community 109 - "planning/templates.py"
Cohesion: 0.13
Nodes (22): unverified_template(), build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document., build_intake_template(), Return a sealed, author-editable intake starting shape., build_plan_input_template() (+14 more)

### Community 110 - "cms_plan_fixture"
Cohesion: 0.17
Nodes (4): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, profile_plan()

### Community 111 - "TrialProcessTracker"
Cohesion: 0.18
Nodes (11): _cleanup_tracked_processes(), cleanup_trial_processes(), confirm_trial_cleanup(), Popen, Fast-path ancestry tracker; Seatbelt fingerprinting is authoritative., Portable fallback for unit probes that do not run under Seatbelt., Use inherited kernel policy as production cleanup ownership., Allow bounded kernel convergence while repeating the exact teardown proof. (+3 more)

### Community 112 - "rendering.py"
Cohesion: 0.28
Nodes (15): display_json_value(), _fix_source(), md_bullets(), md_escape(), md_numbered(), Any, Provider-safe Markdown ticket rendering., Render the deterministic action board and its exact ticket drafts. (+7 more)

### Community 113 - "compile_plan_assignments"
Cohesion: 0.43
Nodes (4): compile_plan_assignments(), Any, Fill derived routing for intent-only plans; retain explicit historical inputs.…, AssignmentCompilerTests

### Community 115 - "project_companions"
Cohesion: 0.22
Nodes (4): project_companions(), Any, Include explicit scoped expertise and tools needed by selected operations., CompanionContractTests

### Community 116 - "GitHubScreenshotsTests"
Cohesion: 0.15
Nodes (4): FakeGitHub, GitHubScreenshotsTests, Path, A saved remote model: writes replace local refs exactly as gh does.

### Community 118 - "run_next_delivery.py"
Cohesion: 0.35
Nodes (17): command_action(), input_action(), ledger_flags(), _load_review_selection(), Any, Authority, Path, Deterministic ticket preparation and delivery stages for ``run-next``. (+9 more)

### Community 119 - "assert_session_cleanup"
Cohesion: 0.22
Nodes (5): assert_session_cleanup(), Path, Map the canonical validator to the evaluator's zero-tolerance gate., session_cleanup_errors(), SessionRecoveryTests

### Community 120 - "refresh-issue-state.cjs"
Cohesion: 0.18
Nodes (21): advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery(), normalizeRepository(), parseGithubQuery(), ref() (+13 more)

### Community 121 - "BrowserFixture"
Cohesion: 0.39
Nodes (3): BrowserFixture, EvaluationFixtureTests, The evaluation oracle records real input and derives its browser source.

### Community 123 - "compile_reuse_input"
Cohesion: 0.22
Nodes (5): compile_reuse_input(), Bind exact path parameters; never rewrite selectors, assertions or effects., Resolve whole workflows or individual steps; leave all coverage untouched., _route_bind(), WorkflowReuseTests

### Community 124 - "learning_commands.py"
Cohesion: 0.13
Nodes (38): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+30 more)

### Community 126 - "test_observations_action_handoff.py"
Cohesion: 0.07
Nodes (46): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_log() (+38 more)

### Community 128 - "record_binding.py"
Cohesion: 0.31
Nodes (13): _binding_case_selectors(), _binding_console_safe(), _binding_overlap(), _binding_payload(), _binding_project_match(), _binding_score(), _binding_variant_compatible(), project_memory_selection() (+5 more)

### Community 129 - "CompanionIntegrityTests"
Cohesion: 0.22
Nodes (3): CompanionIntegrityTests, CompletedProcess, Behavioral checks for companion integrity validation without launching browsers.

### Community 130 - "materialize_cli_peer_run"
Cohesion: 0.51
Nodes (4): learning_session(), materialize_cli_peer_run(), OrchestrationKnowledgeGateCliTests, Path

### Community 131 - "build_agent_identity"
Cohesion: 0.24
Nodes (11): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents() (+3 more)

### Community 133 - "test_performance_benchmark.py"
Cohesion: 0.36
Nodes (6): benchmark_plan(), benchmark_spans(), multi_role_spans(), pair_fixture(), PerformanceBenchmarkTests, single_role_spans()

### Community 134 - "performance_commands.py"
Cohesion: 0.36
Nodes (9): _benchmark(), Any, Emit, CLI handlers for explicitly non-authoritative performance telemetry., _record_span(), _reuse_summary(), _summary(), load_performance_spans() (+1 more)

### Community 136 - "ticket_action.py"
Cohesion: 0.27
Nodes (12): build_ticket_action(), _effective_provider_operation(), _provider_payload(), Any, Canonical per-finding authority emitted immediately before provider work., Build deterministic current-authority proof before a provider call., Rederive one preflight and reject skipped, stale, or substituted bytes., Return the only ticket-action digest valid for each selected key. (+4 more)

### Community 137 - "validate_plan"
Cohesion: 0.12
Nodes (52): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+44 more)

### Community 138 - "run_process"
Cohesion: 0.19
Nodes (8): child_environment(), launch_tracked_process(), Keep host authentication; local fixture runs do not need tracker secrets., Arm trusted descendant tracking before any evaluated code can run., Count started calls once; completed events do not count a second time., redact_text(), run_process(), tool_id()

### Community 139 - "can_start_unbound_lead_claim"
Cohesion: 0.38
Nodes (6): can_start_unbound_lead_claim(), is_unbound_lead_execution(), Any, Eligibility for serialized Lead execution using attachment leases only., Exclude durable bindings and any specialist execution or takeover history., Only a fresh reserved assignment may enter the lease-only path.

### Community 144 - "browser_fixture.mjs"
Cohesion: 0.40
Nodes (4): interactions, lines, requests, server

### Community 147 - "plan_fixture"
Cohesion: 0.05
Nodes (20): _bind_workflow_sources(), plan_fixture(), Bind workflow source descriptors into the sealed intake authority., Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), Author a fresh synthetic handoff against a changed fixture target., rebind_capture_identity(), Compiled assignments preserve expertise/independence without risk-based waits. (+12 more)

### Community 161 - "build_parser"
Cohesion: 0.31
Nodes (18): ArgumentParser, _add_action_authority_arguments(), _add_action_parsers(), add_common_input(), _add_finalization_authority_arguments(), add_github_parsers(), add_jira_parsers(), _add_ledger_arguments() (+10 more)

### Community 162 - "validate_pr_body.cjs"
Cohesion: 0.39
Nodes (8): fs, main(), readableText(), REQUIRED_CHECKS, REQUIRED_SECTIONS, sections(), validatePullRequestBody(), withoutComments()

### Community 166 - "semantic-release-notes.cjs"
Cohesion: 0.46
Nodes (7): classify(), clean(), compareText(), generateNotes(), GROUPS, plural(), renderEntry()

### Community 169 - "WorkerTurnController"
Cohesion: 0.25
Nodes (6): Any, Fence the one recovery attempt before run-next requests a resume., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local., WorkerRecoveryResult, WorkerTurnController

## Knowledge Gaps
- **157 isolated node(s):** `{ releaseRules }`, `lines`, `interactions`, `requests`, `server` (+152 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **24 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `lifecycle.py`, `build_agent_identity`, `expect_object`, `stage_screenshots`, `performance_commands.py`, `verify_artifact_seal`, `ticket_action.py`, `validate_plan`, `execution/handoff.py`, `cli/__init__.py`, `catalog.py`, `session_cleanup.py`, `jira.py`, `read_native`, `mapper_execution.py`, `expect_digest`, `expect_stable_id`, `expect_bool`, `mapper_discovery.py`, `validate_claim_history`, `expect_list`, `candidates.py`, `orchestration_commands.py`, `github_attachments.py`, `test_performance_telemetry.py`, `storage.py`, `worker_turn.py`, `run_next.py`, `browser.py`, `schedule_ready_assignments`, `referrals.py`, `run_next_remediation.py`, `build_run_next_action`, `test_memory_cli.py`, `learning_loop_e2e_fixtures.py`, `doctor.py`, `feedback.py`, `HarnessError`, `action_review.py`, `core.py`, `feedback_comparison.py`, `run_next_contract.py`, `benchmark.py`, `browser_bootstrap_preflight`, `doctor_retention.py`, `document_digest`, `start_browser_call`, `finalization.py`, `manifest_build.py`, `orchestration/__init__.py`, `run_next_authority.py`, `build_result_handoff`, `run_next_preplan.py`, `host_executor.py`, `performance.py`, `persistence.py`, `compile_plan_assignments`, `run_next_delivery.py`, `assert_session_cleanup`, `compile_reuse_input`, `learning_commands.py`, `test_observations_action_handoff.py`?**
  _High betweenness centrality (0.169) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `lifecycle.py`, `seal_artifact`, `expect_object`, `test_performance_benchmark.py`, `write_json`, `verify_artifact_seal`, `validate_plan`, `execution/handoff.py`, `cli/__init__.py`, `session_cleanup.py`, `run_cli`, `plan_fixture`, `run_skill_evals.py`, `mapper_execution.py`, `expect_digest`, `expect_stable_id`, `expect_bool`, `mapper_discovery.py`, `validate_claim_history`, `OrchestrationStore`, `orchestration_commands.py`, `WorkerTurnController`, `github_attachments.py`, `test_performance_telemetry.py`, `worker_turn.py`, `test_jira_api_upload.py`, `browser.py`, `run_finalization_artifacts.py`, `referrals.py`, `run_next_remediation.py`, `finalization_learning.py`, `test_memory_cli.py`, `learning_loop_e2e_fixtures.py`, `doctor.py`, `feedback.py`, `action_review.py`, `diagnose_memory`, `JiraUploadRecoveryTests`, `core.py`, `BrowserCapabilityCache`, `browser_bootstrap_preflight`, `doctor_retention.py`, `fail`, `document_digest`, `MemorySanitizationCacheTests`, `finalization.py`, `manifest_build.py`, `orchestration/__init__.py`, `run_next_authority.py`, `test_skill_evals.py`, `_process_record`, `build_result_handoff`, `host_executor.py`, `planning/templates.py`, `TrialProcessTracker`, `compile_plan_assignments`, `project_companions`, `assert_session_cleanup`, `BrowserFixture`, `learning_commands.py`, `CompanionHostContractsTests`, `test_observations_action_handoff.py`, `.initialize`?**
  _High betweenness centrality (0.083) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `lifecycle.py`, `CaptureLocatorBindingTests`, `qa_harness.py`, `write_json`, `run_cli`, `jira.py`, `read_native`, `expect_stable_id`, `initialize_run_for_plan`, `mapper_discovery.py`, `_completed_authority`, `PlaywrightCaptureTests`, `referrals.py`, `test_memory_cli.py`, `feedback.py`, `._authority`, `scan_fixture`, `feedback_comparison.py`, `materialize_completed_run`, `start_browser_call`, `BrowserFixture`, `cms_plan_fixture`, `compile_plan_assignments`, `project_companions`, `GitHubScreenshotsTests`, `compile_reuse_input`, `test_observations_action_handoff.py`, `.initialize`?**
  _High betweenness centrality (0.050) - this node is a cross-community bridge._
- **Are the 47 inferred relationships involving `HarnessError` (e.g. with `BrowserFixture` and `FingerprintCleanupError`) actually correct?**
  _`HarnessError` has 47 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `lines`, `interactions` to the rest of the system?**
  _157 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14368650217706821 - nodes in this community are weakly interconnected._
- **Should `lifecycle.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09836065573770492 - nodes in this community are weakly interconnected._