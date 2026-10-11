# Graph Report - qa-team-iab-repair  (2026-10-11)

## Corpus Check
- 363 files · ~337,549 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4690 nodes · 20962 edges · 153 communities (127 shown, 26 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 547 edges (avg confidence: 0.62)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `57e381d9`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- lifecycle.py
- test_browser_binding_cli.py
- test_jira_attachments.py
- expect_stable_id
- plan_fixture
- memory_record
- expect_object
- MidQueueFixture
- SetupScriptTests
- core.py
- jira_format.py
- cli/__init__.py
- catalog.py
- test_browser_bootstrap.py
- on-merge-sync.cjs
- jira.py
- mapper_execution.py
- audit-plan-candidates.cjs
- playwright_capture.mjs
- run_skill_evals.py
- HarnessError
- document_digest
- configuration.py
- single_run_next_action
- expect_bool
- plans.cjs
- wiki-graph.cjs
- capture.py
- test_orchestration_contract.py
- archive-plan.cjs
- viewer.js
- routing.cjs
- fail
- OrchestrationStore
- common.cjs
- timestamp_value
- scripts
- PlaywrightHostTests
- memory_run_finalization_fixtures.py
- HarnessContractTests
- github_attachments.py
- test_performance_benchmark.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- MemoryStore
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- FakeAdapter
- test_jira_api_upload.py
- BrowserBindingStore
- test_peer_learning_v2.py
- run_finalization.py
- RetestCaptureBindingTests
- HarnessSecurityFinalizationTests
- setup.sh
- package.json
- canonical_json
- reduce_remediation_delivery
- run_next.py
- finalization_learning.py
- DeliveryGateTests
- test_orchestration_knowledge_gate.py
- routing.js
- validate_package
- learning_loop_e2e_fixtures.py
- playwright_host.mjs
- browser.py
- expect_list
- memory_commands.py
- execution/__init__.py
- action_review.py
- ._prepared
- ._authority
- _validate_test_state
- scan_fixture
- authority.py
- feedback_comparison.py
- BrowserCapabilityCache
- schedule_ready_assignments
- benchmark.py
- write_json
- .test_auto_ticketing_uses_intake_selection_and_respects_explicit_input
- ActionSelectionRemediationTests
- start_browser_call
- @commitlint/config-conventional
- materialize_completed_run
- mapper_receipts.py
- MemorySanitizationCacheTests
- action_selection_fixture
- storage.py
- RunNextTailContractTests
- SkillEvaluationTests
- CompanionHostTests
- with_orchestration_blockers
- manifest_build.py
- reconcile-merges.cjs
- orchestration/__init__.py
- browser_state_commands.py
- SandboxFingerprint
- test_skill_evals.py
- build_result_handoff
- intake.py
- host_executor.py
- performance.py
- model_policy.py
- BrowserFixture
- intake_question
- cms_plan_fixture
- run_process
- rendering.py
- refresh_plan_intake
- ArchivalVersionTests
- CompanionContractTests
- GitHubScreenshotsTests
- SecretScanCacheTests
- doctor.py
- assert_session_cleanup
- refresh-issue-state.cjs
- RuntimeError
- ReleaseNotesTests
- compile_reuse_input
- validate_plan
- expect_id_list
- observations.py
- .initialize
- browser_bindings.py
- CompanionIntegrityTests
- materialize_cli_peer_run
- JiraUploadRecoveryTests
- CaptureLocatorBindingTests
- persistence.py
- record_performance_span
- run_cli
- RunNextCliTestCase
- run_host_version_preflight
- CompanionHostContractsTests
- span_fixture
- FixtureHandler
- session_cleanup.py
- browser_fixture.mjs
- ModelRoutingContractTests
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
- `run_trial()` --calls--> `prepare()`  [EXTRACTED]
  scripts/run_skill_evals.py → evals/companions/fixture.py

## Import Cycles
- None detected.

## Communities (153 total, 26 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.10
Nodes (71): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), _execute_browser_queue() (+63 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.08
Nodes (60): Deterministic, namespace-scoped QA learning-loop primitives. The JSON catalog…, _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session() (+52 more)

### Community 2 - "test_browser_binding_cli.py"
Cohesion: 0.45
Nodes (8): seal_browser_binding_revocation(), _attestation(), BrowserBindingCliTests, _complete_assignment(), Path, _reserved_specialist(), _schedule(), materialize_unstarted_run()

### Community 3 - "test_jira_attachments.py"
Cohesion: 0.10
Nodes (28): Ticket targets, validation, rendering, and tracking internals., attachment_name(), evidence_description(), main(), Any, Path, No match permits an initial upload; an uncertain upload always requires a new…, Append deterministic filename/caption bullets without changing other rich nodes. (+20 more)

### Community 4 - "expect_stable_id"
Cohesion: 0.09
Nodes (73): build_assignment_identity(), expect_enum(), expect_shell_safe_argument(), expect_stable_id(), expect_string(), expect_string_list(), expect_url(), Any (+65 more)

### Community 5 - "plan_fixture"
Cohesion: 0.08
Nodes (27): deployment_identity(), Explicit synthetic deployment observations for native contract tests., cms_publish_trace_fixture(), plan_fixture(), remediation_plan_fixture(), capture_index_fixture(), checkpoint_result_fixture(), _handoff_binding() (+19 more)

### Community 6 - "memory_record"
Cohesion: 0.16
Nodes (17): MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), MemoryBindingTests, Any, Path, initialize_catalog(), make_query() (+9 more)

### Community 7 - "expect_object"
Cohesion: 0.08
Nodes (99): canonical_text(), expect_digest(), expect_keys(), expect_object(), verify_artifact_seal(), Bind a defect disposition to the exact occurrence and later ledger proof., _validate_finding_binding(), _validate_observation_decision() (+91 more)

### Community 8 - "MidQueueFixture"
Cohesion: 0.12
Nodes (10): bind_handoffs_to_packets_fixture(), materialize_handoff_authority_fixture(), _orchestration_authority_fixture(), Path, Provide deterministic unconfigured same-run peer authority., Build matching completed state, setup, and bootstrap observation., _synthetic_learning_session(), MidQueueFixture (+2 more)

### Community 9 - "SetupScriptTests"
Cohesion: 0.13
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "core.py"
Cohesion: 0.09
Nodes (42): canonical_ticket_target(), derive_checkpoint_disposition(), expect_int(), Shared constants, deterministic serialization, and validation primitives., Validate one canonical expected or observed browser predicate/value., validate_action_observation(), validate_evidence_capture_reference(), execution_proof_index() (+34 more)

### Community 11 - "jira_format.py"
Cohesion: 0.25
Nodes (21): _blocks(), document(), heading(), _inline(), items(), labeled_items(), main(), markdown() (+13 more)

### Community 12 - "cli/__init__.py"
Cohesion: 0.12
Nodes (22): Explicit process-scoped historical validation; never an execution adapter.…, require_current_execution(), advance_run(), _local_arguments(), Any, Path, Amortize CLI startup across canonical, local Lead bookkeeping commands. Every…, Allow only native-emitted local commands, with all paths in this run. (+14 more)

### Community 13 - "catalog.py"
Cohesion: 0.14
Nodes (36): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+28 more)

### Community 14 - "test_browser_bootstrap.py"
Cohesion: 0.29
Nodes (6): allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe()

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
Cohesion: 0.12
Nodes (20): field_format(), jira_issue_identity(), jira_readback_fields(), jira_required_fields(), jira_site(), _numeric_id(), parse_jira_url(), Any (+12 more)

### Community 17 - "mapper_execution.py"
Cohesion: 0.07
Nodes (73): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), apply_mapper_draft() (+65 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (30): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+22 more)

### Community 20 - "run_skill_evals.py"
Cohesion: 0.16
Nodes (14): case_operations(), operation(), Synthetic inputs for live trials; only the shipped harness produces receipts., affected_skills(), grade(), host_command(), load_cases(), main() (+6 more)

### Community 21 - "HarnessError"
Cohesion: 0.12
Nodes (50): HarnessError, Exception, Expected command failure with a stable machine-readable code., Validate exactly one canonical public memory artifact kind., _remember_validated_artifact(), validate_memory_artifact(), build_memory_review_queue(), Bind review-required held outcomes to exact post-promotion authority. (+42 more)

### Community 22 - "document_digest"
Cohesion: 0.10
Nodes (38): document_digest(), seal_artifact(), _active_session(), _annotation(), build_console_annotations(), _candidate_records(), console_authority_digest(), _derive_console_annotations() (+30 more)

### Community 23 - "configuration.py"
Cohesion: 0.19
Nodes (27): build_learning_session(), build_memory_configuration(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration(), memory_configuration_path() (+19 more)

### Community 24 - "single_run_next_action"
Cohesion: 0.19
Nodes (13): Return the sole independently sealed action from a validated batch., single_run_next_action(), disabled_run(), MapperMemoryReceiptTests, enable_learning_workspace(), initialize_run_for_plan(), _agent_packets(), _mapper_required_intake() (+5 more)

### Community 25 - "expect_bool"
Cohesion: 0.15
Nodes (28): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), expect_bool(), Any, Structured QA, product, environment, and provider blockers., Validate blocker domains without conflating product and harness failures. (+20 more)

### Community 26 - "plans.cjs"
Cohesion: 0.12
Nodes (28): fromArgs(), { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, digest() (+20 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.13
Nodes (25): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, atomicWrite(), slash() (+17 more)

### Community 28 - "capture.py"
Cohesion: 0.19
Nodes (23): deployment_git_sha(), Any, Deployment observations are attribution, never execution authority., validate_deployment_identity(), validate_target_identity(), canonical_http_origin(), CaptureTargetBinding, Any (+15 more)

### Community 29 - "test_orchestration_contract.py"
Cohesion: 0.08
Nodes (17): Validate the pre-call sidecar and reject unfenced operational calls., Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_before(), validate_browser_call_sidecars(), Any, Enforce one assignment, handoff tip, and cleanup identity per lineage., Enforce one same-worker access probe, then freshly claimed Lead takeover. The…, _requires_lead_fallback() (+9 more)

### Community 30 - "archive-plan.cjs"
Cohesion: 0.09
Nodes (38): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+30 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.15
Nodes (25): adjacency(), edgeCost(), edgeKey(), edgeType(), EVIDENCE_TYPE_PRIORITY, formatBytes(), formatGithubRef(), formatRoute() (+17 more)

### Community 33 - "fail"
Cohesion: 0.05
Nodes (115): fail(), Require an exact, unambiguous logical identity from the fixed roster., validate_agent_identity(), Bind exact path parameters; never rewrite selectors, assertions or effects., _route_bind(), bind_browser_session_alias(), Any, Canonical executor-local browser alias binding. (+107 more)

### Community 34 - "OrchestrationStore"
Cohesion: 0.19
Nodes (10): OrchestrationStore, Any, Path, PathLike, Create generation-zero state exactly once under the mutation lock., Apply a global transition if the complete inspected snapshot is current., Remove one lane's mutable rows so a lane CAS cannot edit peers/global authority., Merge one lane transition while accepting unrelated lane progress. (+2 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "timestamp_value"
Cohesion: 0.06
Nodes (75): _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates(), _finding_is_promotable() (+67 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, lint:commit, lint:commits:last, lint:pr (+18 more)

### Community 38 - "PlaywrightHostTests"
Cohesion: 0.14
Nodes (3): PlaywrightHost, Default pinned Playwright executor., PlaywrightHostTests

### Community 39 - "memory_run_finalization_fixtures.py"
Cohesion: 0.13
Nodes (18): AuthorityHandoffs, orchestration_state_fixture(), Reduce bound fixture handoffs through canonical risk-derived waves., canonical_delivery_authority(), finalize_prepared_run(), insert_record(), prepared_finalization_run(), Any (+10 more)

### Community 41 - "github_attachments.py"
Cohesion: 0.20
Nodes (22): append_screenshots(), image_receipts(), image_reference(), marker(), Any, Path, Exact GitHub screenshot references, staging, and saved-body receipts., saved_assets() (+14 more)

### Community 42 - "test_performance_benchmark.py"
Cohesion: 0.36
Nodes (6): benchmark_plan(), benchmark_spans(), multi_role_spans(), pair_fixture(), PerformanceBenchmarkTests, single_role_spans()

### Community 43 - ".make_repo"
Cohesion: 0.30
Nodes (6): clean_git_environment(), HuskyHookParityTests, make_executable(), PrePushHookTests, CompletedProcess, Path

### Community 44 - "check-release-commit.selftest.cjs"
Cohesion: 0.17
Nodes (14): { releaseRules }, git(), releaseCommits(), { analyzeCommits }, analyzedRelease(), assert, { classifyCommit, releaseRules }, main() (+6 more)

### Community 45 - "devDependencies"
Cohesion: 0.10
Nodes (21): agent-browser, @commitlint/cli, husky, devDependencies, agent-browser, @commitlint/cli, husky, @playwright/test (+13 more)

### Community 46 - "MemoryStore"
Cohesion: 0.11
Nodes (22): validate_memory_catalog(), Public constants for the browser-QA learning-loop v3 contract., _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition. (+14 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.32
Nodes (4): node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "FakeAdapter"
Cohesion: 0.18
Nodes (10): Barrier, _assignment(), _controller(), FailingOpenAdapter, FailingResumeAdapter, FakeAdapter, _resource(), _state() (+2 more)

### Community 50 - "test_jira_api_upload.py"
Cohesion: 0.11
Nodes (24): issue_destination(), JiraApi, JiraApiError, NoRedirect, numeric_id(), Any, Exception, QA-owned Jira Cloud attachment client; credentials stay in environment and… (+16 more)

### Community 51 - "BrowserBindingStore"
Cohesion: 0.16
Nodes (13): append_browser_binding_attestation(), BrowserBindingStore, Any, Path, PathLike, Append one exact open/resume attestation to durable binding history., Immutable, non-secret materialization of provider binding receipts., seal_browser_binding_attestation() (+5 more)

### Community 52 - "test_peer_learning_v2.py"
Cohesion: 0.26
Nodes (7): ConsoleLearningV2Tests, observations(), selection(), learning_plan(), learning_session(), peer_authority(), PeerLearningV2Tests

### Community 53 - "run_finalization.py"
Cohesion: 0.13
Nodes (31): build_console_annotations(), build_peer_insights(), Load the peer-wave reducer lazily to avoid planning import cycles., Load the console reducer lazily to avoid planning import cycles., Load the console validator lazily to avoid planning import cycles., validate_console_annotations(), _build_transaction(), _candidate_authority() (+23 more)

### Community 55 - "HarnessSecurityFinalizationTests"
Cohesion: 0.17
Nodes (3): Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), HarnessSecurityFinalizationTests

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.17
Nodes (11): description, engines, node, name, packageManager, pnpm, ignoredBuiltDependencies, private (+3 more)

### Community 58 - "canonical_json"
Cohesion: 0.11
Nodes (43): canonical_json(), derive_disposition(), digest(), evidence_dimension(), finding_key(), summarize_checkpoints(), unique_sorted(), AcceptedHandoffs (+35 more)

### Community 59 - "reduce_remediation_delivery"
Cohesion: 0.38
Nodes (17): _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target(), _pr_manifest_gate() (+9 more)

### Community 60 - "run_next.py"
Cohesion: 0.05
Nodes (120): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., _advance_referrals(), _all_handoff_authority(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority() (+112 more)

### Community 61 - "finalization_learning.py"
Cohesion: 0.12
Nodes (41): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+33 more)

### Community 62 - "DeliveryGateTests"
Cohesion: 0.16
Nodes (8): collect(), layer(), main(), Path, Partition one stable flat suite without overlap or omission., shard(), DeliveryGateTests, TestSuite

### Community 63 - "test_orchestration_knowledge_gate.py"
Cohesion: 0.07
Nodes (55): can_start_unbound_lead_claim(), is_unbound_lead_execution(), Any, Eligibility for serialized Lead execution using attachment leases only., Exclude durable bindings and any specialist execution or takeover history., Only a fresh reserved assignment may enter the lease-only path., advance_browser_claim(), Advance one explicit claim/release handshake transition. (+47 more)

### Community 65 - "validate_package"
Cohesion: 0.08
Nodes (29): AST, AsyncFunctionDef, FunctionDef, ImportFrom, main(), Path, Validate the standalone formatter's vendored source and provenance., verify_formatter() (+21 more)

### Community 66 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.18
Nodes (26): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+18 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.06
Nodes (53): AgentBrowserDriver, exec, executable, packagePath, require, actions, CREDENTIAL_FIELD_REFERENCE, CREDENTIAL_NAME (+45 more)

### Community 68 - "browser.py"
Cohesion: 0.21
Nodes (22): validate_top(), Any, Validate exact after/before binding and state-specific proof., validate_browser_call_after(), assess_authorized_intermediate(), _call_timestamp(), _claim_for_call(), _intermediate_mismatch_reason() (+14 more)

### Community 69 - "expect_list"
Cohesion: 0.11
Nodes (42): validate_cms_case(), expect_list(), validate_expectation_source(), packet_rows(), Any, Deterministic specialist memory delivery projection and validation., Normalize the persisted specialist packet set without inventing rows., Validate one specialist's normalized, byte-bounded memory envelope. (+34 more)

### Community 70 - "memory_commands.py"
Cohesion: 0.11
Nodes (45): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor() (+37 more)

### Community 72 - "action_review.py"
Cohesion: 0.11
Nodes (37): build_action_selection_from_input(), build_developer_action_review(), build_intake_action_selection(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build a digest-bound board whose typed selections cannot drift. (+29 more)

### Community 74 - "._prepared"
Cohesion: 0.11
Nodes (14): ExecutionProofPromotionTests, MemoryDoctorAuthorityV2Tests, MemoryPersistedRecallGateTests, Path, _read(), _approval(), _invoke(), MemoryReviewCliV2Tests (+6 more)

### Community 76 - "_validate_test_state"
Cohesion: 0.32
Nodes (8): Event, Queue, _assignments(), _initial_state(), _mutate_worker(), OrchestrationStateStoreTests, _reserve_transform(), _validate_test_state()

### Community 77 - "scan_fixture"
Cohesion: 0.06
Nodes (7): Author a fresh synthetic handoff against a changed fixture target., rebind_capture_identity(), provider_field_validation_fixture(), scan_fixture(), HarnessContractFinalizationTests, HarnessMergeTicketingTests, HarnessTicketProviderTests

### Community 78 - "authority.py"
Cohesion: 0.05
Nodes (111): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+103 more)

### Community 79 - "feedback_comparison.py"
Cohesion: 0.19
Nodes (24): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+16 more)

### Community 80 - "BrowserCapabilityCache"
Cohesion: 0.17
Nodes (9): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+1 more)

### Community 81 - "schedule_ready_assignments"
Cohesion: 0.21
Nodes (13): _allocation_map(), derive_assignment_execution_modes(), derive_specialist_capacity(), Any, Global-CAS scheduling for deterministic, conflict-free assignment lanes., Reserve one deterministic maximal independent set in a snapshot copy. The…, Derive a mode independently for every pending assignment. A retained bootstrap…, Return the sealed effective specialist capacity for this bootstrap. The current… (+5 more)

### Community 82 - "benchmark.py"
Cohesion: 0.29
Nodes (17): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+9 more)

### Community 83 - "write_json"
Cohesion: 0.10
Nodes (11): console_observations_fixture(), ConsoleObservationContractTests, KnownConsoleNoiseLifecycleTests, Path, cli_json_bytes(), MemoryCliSurfaceTests, Any, Path (+3 more)

### Community 84 - ".test_auto_ticketing_uses_intake_selection_and_respects_explicit_input"
Cohesion: 0.38
Nodes (8): _failed_handoff(), _fixed_handoff(), _ledger(), Path, _run_directory(), RunNextDeliveryTailTests, _selection(), _ticket_results()

### Community 86 - "start_browser_call"
Cohesion: 0.12
Nodes (15): complete_browser_call(), Any, Close the current call and bind the result to its fenced executor., _seal_state(), Any, Append the next immutable plan-compiled browser action. The caller supplies…, _seal_state(), start_browser_call() (+7 more)

### Community 88 - "materialize_completed_run"
Cohesion: 0.15
Nodes (22): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation. (+14 more)

### Community 89 - "mapper_receipts.py"
Cohesion: 0.33
Nodes (9): _compile_record_probes(), _memory_status(), _packet_probes(), Any, Deterministic Mapper-memory delivery, probe, and receipt projections. Mapper…, Validate explicit probe execution against packet actions and fresh evidence., Compile only read-only typed workflow operations from one record., _record_payload() (+1 more)

### Community 91 - "action_selection_fixture"
Cohesion: 0.15
Nodes (7): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, action_selection_fixture(), Build a digest-bound selection from the public typed input contract., TicketActionPreflightTests, TicketReadinessTests

### Community 92 - "storage.py"
Cohesion: 0.20
Nodes (18): build_reference_set_paths(), build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path, Version-neutral on-disk layout for QA run artifacts. (+10 more)

### Community 95 - "CompanionHostTests"
Cohesion: 0.36
Nodes (3): CompanionHostTests, operation(), Real alternate execution, exact diagnostic targeting, and run-local recovery.

### Community 96 - "with_orchestration_blockers"
Cohesion: 0.31
Nodes (8): derive_independent_verdicts(), Any, Independent product, QA-orchestration, and completion verdict projection., Add one deterministic finalization blocker without weakening validation., Add deterministic finalization blockers without collapsing their domains., Project canonical ledger rows into the orchestration verdict reducer., with_orchestration_blocker(), with_orchestration_blockers()

### Community 97 - "manifest_build.py"
Cohesion: 0.21
Nodes (20): cms_legacy_finding_identity(), required_provider_fields(), tracking_key(), build_scan_plan(), Any, Deterministic tracker duplicate-scan planning., finding_screenshots(), jira_summary_query() (+12 more)

### Community 98 - "reconcile-merges.cjs"
Cohesion: 0.18
Nodes (17): remoteSlug(), collectPulls(), copyWikiForDryRun(), { execFileSync }, flattenPages(), fs, githubRequest(), isWikiBotPull() (+9 more)

### Community 99 - "orchestration/__init__.py"
Cohesion: 0.13
Nodes (30): _load_skill_version(), Stable schema, status, routing, and safety constants., Read the installable skill version from its single package authority., Deterministic browser ownership, recovery, and run orchestration contracts., assignment_lane_authority_digest(), assignment_lane_authority_projection(), _assignment_rows(), build_assignment_lanes() (+22 more)

### Community 100 - "browser_state_commands.py"
Cohesion: 0.20
Nodes (30): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+22 more)

### Community 101 - "SandboxFingerprint"
Cohesion: 0.22
Nodes (21): cleanup_fingerprinted_processes(), _fingerprint_decisions(), _fingerprinted_processes(), _freeze_fingerprint(), _process_record(), ProcessIdentity, ProcessRecord, Return a PID-reuse-safe kernel identity, or None after confirmed exit. (+13 more)

### Community 102 - "test_skill_evals.py"
Cohesion: 0.22
Nodes (13): _create_git_object_probe(), create_sandbox_fingerprint(), git_isolation_layout(), _git_output(), isolation_prefix(), Path, Create a balanced, trial-unique Seatbelt decision vector., Resolve linked-worktree metadata, common metadata, and every known object store. (+5 more)

### Community 103 - "build_result_handoff"
Cohesion: 0.10
Nodes (25): append_referral_coverage(), merge_referral_outcomes(), Any, Project accepted referral completion without hiding child coverage or cleanup., Parent findings already include child candidates through canonical merge., A required child's unresolved or noncritical result cannot become a pass., referral_gaps(), build_result_handoff() (+17 more)

### Community 104 - "intake.py"
Cohesion: 0.05
Nodes (56): prepare(), Bootstrap real reducer authority up to the first browser assignment., unverified_template(), _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors. (+48 more)

### Community 105 - "host_executor.py"
Cohesion: 0.11
Nodes (25): host_worker_digest(), lead_host_input(), Any, Path, Lead-only CDP authority is derived from real host observations and process…, AgentBrowserHost, BrowserHost, execute_browser_queue() (+17 more)

### Community 106 - "performance.py"
Cohesion: 0.21
Nodes (24): _assignment_concurrency(), _coordination_rates(), _critical_path(), _delegation_wait(), _distribution(), _execution_mode(), _expect_number(), _expect_rfc3339() (+16 more)

### Community 107 - "model_policy.py"
Cohesion: 0.25
Nodes (12): build_model_policy(), build_model_retry(), model_for_role(), Any, Current model routing and bounded runtime-attempt contracts. These records…, Do not convert a requested model or desktop declaration into observation., Bind one retry to a stopped routine attempt and an explicit scoped grant., validate_model_runtime() (+4 more)

### Community 108 - "BrowserFixture"
Cohesion: 0.18
Nodes (14): author(), main(), Path, Path, reuse_summary(), fixture_plan(), now(), Real Lead CDP fallback: compiled intent through executed browser proof and… (+6 more)

### Community 109 - "intake_question"
Cohesion: 0.26
Nodes (4): affected_targets(), install_open_intake(), intake_question(), IntakeContractTests

### Community 110 - "cms_plan_fixture"
Cohesion: 0.17
Nodes (4): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, profile_plan()

### Community 111 - "run_process"
Cohesion: 0.14
Nodes (14): _cleanup_tracked_processes(), cleanup_trial_processes(), confirm_trial_cleanup(), launch_tracked_process(), Popen, Fast-path ancestry tracker; Seatbelt fingerprinting is authoritative., Arm trusted descendant tracking before any evaluated code can run., Portable fallback for unit probes that do not run under Seatbelt. (+6 more)

### Community 112 - "rendering.py"
Cohesion: 0.18
Nodes (20): jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract., Provider-independent draft readiness; delivery never controls QA results., display_json_value(), _fix_source(), md_bullets() (+12 more)

### Community 113 - "refresh_plan_intake"
Cohesion: 0.14
Nodes (9): _bind_workflow_sources(), Bind workflow source descriptors into the sealed intake authority., Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), AssignmentCompilerTests, Compiled assignments preserve expertise/independence without risk-based waits., LeadTakeoverHandoffTests, Execute the exact queue in one Lead-first degraded lineage. (+1 more)

### Community 116 - "GitHubScreenshotsTests"
Cohesion: 0.15
Nodes (4): FakeGitHub, GitHubScreenshotsTests, Path, A saved remote model: writes replace local refs exactly as gh does.

### Community 118 - "doctor.py"
Cohesion: 0.45
Nodes (13): _canonical_read(), diagnose_memory(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state(), _presence(), Any (+5 more)

### Community 119 - "assert_session_cleanup"
Cohesion: 0.22
Nodes (5): assert_session_cleanup(), Path, Map the canonical validator to the evaluator's zero-tolerance gate., session_cleanup_errors(), SessionRecoveryTests

### Community 120 - "refresh-issue-state.cjs"
Cohesion: 0.18
Nodes (21): advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery(), normalizeRepository(), parseGithubQuery(), ref() (+13 more)

### Community 121 - "RuntimeError"
Cohesion: 0.14
Nodes (14): _bounded_pid_list(), BrowserFixture, _darwin_libproc(), _darwin_sandbox(), _direct_child_pids(), Any, RuntimeError, Retry racy libproc sizing and fail closed rather than truncate. (+6 more)

### Community 123 - "compile_reuse_input"
Cohesion: 0.27
Nodes (3): compile_reuse_input(), Resolve whole workflows or individual steps; leave all coverage untouched., WorkflowReuseTests

### Community 124 - "validate_plan"
Cohesion: 0.07
Nodes (71): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+63 more)

### Community 125 - "expect_id_list"
Cohesion: 0.08
Nodes (38): expect_id_list(), _claim_requested_event(), _completed_dependency_release_sequence(), Any, Deterministic knowledge-wave claim gating and state lineage validation., Bind a fully validated peer projection to the exact pre-claim state., Match every state lock to the canonical plan-derived knowledge DAG., Cross-check plan-derived locks, claim events, and immutable lineage bindings. (+30 more)

### Community 126 - "observations.py"
Cohesion: 0.10
Nodes (43): _record_observation(), append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Run-wide, privacy-safe network anomaly capture and Lead reconciliation. The…, Return the correlation-safe fingerprint shared by repeated occurrences. (+35 more)

### Community 128 - "browser_bindings.py"
Cohesion: 0.24
Nodes (12): datetime, Browser-binding attestations, revocations, and immutable receipt storage., _timestamp_instant(), validate_browser_binding_attestation(), validate_browser_binding_revocation(), _validate_role_title(), _validate_timestamp(), browser_capability_cache_key() (+4 more)

### Community 129 - "CompanionIntegrityTests"
Cohesion: 0.22
Nodes (3): CompanionIntegrityTests, CompletedProcess, Behavioral checks for companion integrity validation without launching browsers.

### Community 130 - "materialize_cli_peer_run"
Cohesion: 0.51
Nodes (4): learning_session(), materialize_cli_peer_run(), OrchestrationKnowledgeGateCliTests, Path

### Community 133 - "persistence.py"
Cohesion: 0.35
Nodes (11): browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path, Immutable persistence boundary for browser-call before/after sidecars., Return the canonical, lineage-scoped path for one call sidecar. (+3 more)

### Community 134 - "record_performance_span"
Cohesion: 0.17
Nodes (19): _benchmark(), Any, Emit, CLI handlers for explicitly non-authoritative performance telemetry., _record_span(), _reuse_summary(), _summary(), load_performance_spans() (+11 more)

### Community 135 - "run_cli"
Cohesion: 0.09
Nodes (20): materialize_canonical_learning_run(), Complete one stable run after automatic plan recall and packet projection., Run the public Python CLI boundary and decode its JSON-line output., run_cli(), finalize_canonical_run(), MemoryTwoRunEndToEndTests, MemoryFinalityTests, Path (+12 more)

### Community 136 - "RunNextCliTestCase"
Cohesion: 0.30
Nodes (6): Any, Path, Shared batch-aware run-next CLI assertions for split test modules., Validate the one JSON-line envelope emitted by the run-next CLI., RunNextCliTestCase, validate_cli_run_next_batch()

### Community 137 - "run_host_version_preflight"
Cohesion: 0.20
Nodes (8): child_environment(), FingerprintCleanupError, CompletedProcess, Keep host authentication; local fixture runs do not need tracker secrets., The runner could not prove teardown of a fingerprinted launch., Run a fingerprinted host probe and always prove descendant teardown., redact_text(), run_host_version_preflight()

### Community 139 - "span_fixture"
Cohesion: 0.47
Nodes (3): PerformanceTelemetryTests, Path, span_fixture()

### Community 144 - "browser_fixture.mjs"
Cohesion: 0.40
Nodes (4): interactions, lines, requests, server

### Community 147 - "ModelRoutingContractTests"
Cohesion: 0.21
Nodes (3): capability_block(), escalate_first_assignment(), ModelRoutingContractTests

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
Cohesion: 0.17
Nodes (11): Any, Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., One durable browser binding used by an assignment-local action loop., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local., WorkerLoopResult (+3 more)

## Knowledge Gaps
- **157 isolated node(s):** `{ releaseRules }`, `lines`, `interactions`, `requests`, `server` (+152 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **26 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `lifecycle.py`, `browser_bindings.py`, `test_jira_attachments.py`, `expect_stable_id`, `persistence.py`, `record_performance_span`, `expect_object`, `core.py`, `cli/__init__.py`, `catalog.py`, `session_cleanup.py`, `jira.py`, `mapper_execution.py`, `HarnessError`, `document_digest`, `expect_bool`, `capture.py`, `test_orchestration_contract.py`, `timestamp_value`, `github_attachments.py`, `MemoryStore`, `BrowserBindingStore`, `canonical_json`, `reduce_remediation_delivery`, `run_next.py`, `test_orchestration_knowledge_gate.py`, `browser.py`, `expect_list`, `action_review.py`, `authority.py`, `feedback_comparison.py`, `schedule_ready_assignments`, `benchmark.py`, `start_browser_call`, `mapper_receipts.py`, `storage.py`, `manifest_build.py`, `orchestration/__init__.py`, `browser_state_commands.py`, `build_result_handoff`, `intake.py`, `host_executor.py`, `performance.py`, `model_policy.py`, `doctor.py`, `assert_session_cleanup`, `compile_reuse_input`, `validate_plan`, `expect_id_list`, `observations.py`?**
  _High betweenness centrality (0.167) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `lifecycle.py`, `browser_bindings.py`, `JiraUploadRecoveryTests`, `expect_stable_id`, `memory_record`, `expect_object`, `run_cli`, `run_host_version_preflight`, `core.py`, `CompanionHostContractsTests`, `cli/__init__.py`, `span_fixture`, `test_browser_bootstrap.py`, `session_cleanup.py`, `mapper_execution.py`, `run_skill_evals.py`, `document_digest`, `configuration.py`, `test_orchestration_contract.py`, `fail`, `OrchestrationStore`, `timestamp_value`, `WorkerTurnController`, `github_attachments.py`, `test_performance_benchmark.py`, `MemoryStore`, `test_jira_api_upload.py`, `BrowserBindingStore`, `run_finalization.py`, `canonical_json`, `run_next.py`, `finalization_learning.py`, `test_orchestration_knowledge_gate.py`, `memory_commands.py`, `action_review.py`, `._prepared`, `_validate_test_state`, `authority.py`, `BrowserCapabilityCache`, `MemorySanitizationCacheTests`, `manifest_build.py`, `orchestration/__init__.py`, `SandboxFingerprint`, `build_result_handoff`, `intake.py`, `host_executor.py`, `model_policy.py`, `run_process`, `refresh_plan_intake`, `CompanionContractTests`, `doctor.py`, `assert_session_cleanup`, `RuntimeError`, `validate_plan`, `observations.py`, `.initialize`?**
  _High betweenness centrality (0.080) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `lifecycle.py`, `CaptureLocatorBindingTests`, `memory_record`, `run_cli`, `test_browser_bootstrap.py`, `jira.py`, `mapper_execution.py`, `ModelRoutingContractTests`, `single_run_next_action`, `memory_run_finalization_fixtures.py`, `HarnessContractTests`, `PlaywrightCaptureTests`, `test_peer_learning_v2.py`, `HarnessSecurityFinalizationTests`, `canonical_json`, `test_orchestration_knowledge_gate.py`, `learning_loop_e2e_fixtures.py`, `._authority`, `feedback_comparison.py`, `write_json`, `.test_auto_ticketing_uses_intake_selection_and_respects_explicit_input`, `start_browser_call`, `materialize_completed_run`, `action_selection_fixture`, `BrowserFixture`, `intake_question`, `cms_plan_fixture`, `refresh_plan_intake`, `GitHubScreenshotsTests`, `compile_reuse_input`, `validate_plan`, `.initialize`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Are the 47 inferred relationships involving `HarnessError` (e.g. with `BrowserFixture` and `FingerprintCleanupError`) actually correct?**
  _`HarnessError` has 47 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `lines`, `interactions` to the rest of the system?**
  _157 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10035087719298245 - nodes in this community are weakly interconnected._
- **Should `lifecycle.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08289738430583501 - nodes in this community are weakly interconnected._