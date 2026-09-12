# Graph Report - qa-team-execution-simplification  (2026-09-11)

## Corpus Check
- 284 files · ~277,645 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3731 nodes · 17652 edges · 118 communities (103 shown, 15 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 466 edges (avg confidence: 0.64)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `731a635e`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- materialize_completed_run
- load_run_learning_session
- learning_commands.py
- HarnessContractTests
- memory_record
- feedback_comparison.py
- qa_harness.py
- verify_artifact_seal
- test_memory_cli.py
- SetupScriptTests
- referrals.py
- merge_run_fixture
- host_executor.py
- catalog.py
- build_result_handoff
- refresh-issue-state.cjs
- test_worker_turn.py
- plan_fixture
- audit-plan-candidates.cjs
- playwright_capture.mjs
- read_json
- expect_string
- memory_run_finalization_fixtures.py
- WorkerTurnController
- feedback.py
- document_digest
- plans.cjs
- common.cjs
- run_next_remediation.py
- reducer.py
- archive-plan.cjs
- viewer.js
- routing.cjs
- fail
- orchestration_commands.py
- repoRoot
- expect_object
- scripts
- test_orchestration_cli.py
- timestamp_value
- on-merge-sync.cjs
- test_run_next.py
- test_harness_architecture.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- build_run_next_action
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- finalization.py
- action_selection_fixture
- validate_plan
- HarnessSecurityFinalizationTests
- run_finalization_artifacts.py
- RetestCaptureBindingTests
- storage.py
- setup.sh
- package.json
- run_next_authority.py
- run_next_delivery.py
- memory_commands.py
- diagnose_memory
- DeliveryGateTests
- learning_loop_e2e_fixtures.py
- routing.js
- validate_skill.py
- expect_keys
- playwright_host.mjs
- intake.py
- materialize_cli_peer_run
- canonical_json
- execution/__init__.py
- tickets/__init__.py
- seal_artifact
- ._authority
- test_learning_trace_roles.py
- test_observations_action_handoff.py
- OrchestrationFixtures
- ActionSelectionRemediationTests
- expect_stable_id
- mapper_execution.py
- LeadTakeoverHandoffTests
- browser_state_commands.py
- assignment_lane_authority_digest
- cms_plan_fixture
- browser.py
- validate_assignment_lane
- RunNextCliTestCase
- initialize_run_learning
- run_next_contract.py
- HarnessError
- performance.py
- run_cli
- orchestration/__init__.py
- rendering.py
- OrchestrationStore
- run_next_preplan.py
- test_run_next_delivery_tail.py
- collect
- digest
- semantic-release
- @semantic-release/npm
- core.py
- test_browser_bootstrap.py
- .initialize
- peer_classification.py
- validate_screenshot_outcomes
- refresh_plan_intake
- planning/templates.py
- BrowserCapabilityCache
- run_next_bootstrap.py
- browser_capabilities.py
- run_next.py
- husky
- persistence.py
- @playwright/test
- action_review.py

## God Nodes (most connected - your core abstractions)
1. `fail()` - 576 edges
2. `expect_object()` - 383 edges
3. `expect_stable_id()` - 294 edges
4. `expect_keys()` - 289 edges
5. `HarnessError` - 270 edges
6. `document_digest()` - 214 edges
7. `expect_enum()` - 212 edges
8. `canonical_json()` - 205 edges
9. `seal_artifact()` - 204 edges
10. `expect_string()` - 203 edges

## Surprising Connections (you probably didn't know these)
- `attach()` --indirect_call--> `candidate()`  [INFERRED]
  scripts/playwright_host.mjs → scripts/wiki/lib/plans.cjs
- `bind_browser_alias()` --calls--> `bind_browser_session_alias()`  [INFERRED]
  scripts/qa_harness_lib/cli/browser_state_commands.py → scripts/qa_harness_lib/orchestration/aliases.py
- `_execute_browser_queue()` --indirect_call--> `complete_call()`  [INFERRED]
  scripts/qa_harness_lib/cli/commands.py → scripts/qa_harness_lib/cli/browser_state_commands.py
- `_manifest()` --calls--> `build_manifest()`  [INFERRED]
  scripts/qa_harness_lib/cli/commands.py → scripts/qa_harness_lib/tickets/manifest_build.py
- `_initial_review_lineage()` --calls--> `validate_memory_review_queue()`  [INFERRED]
  scripts/qa_harness_lib/cli/memory_commands.py → scripts/qa_harness_lib/memory/review_decisions.py

## Import Cycles
- None detected.

## Communities (118 total, 15 thin omitted)

### Community 0 - "materialize_completed_run"
Cohesion: 0.15
Nodes (22): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v11 run for memory derivation. (+14 more)

### Community 1 - "load_run_learning_session"
Cohesion: 0.26
Nodes (22): _build_mapper_query(), _encoded_json(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session(), _persist_immutable(), _plan_intake_lineage() (+14 more)

### Community 2 - "learning_commands.py"
Cohesion: 0.11
Nodes (44): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+36 more)

### Community 4 - "memory_record"
Cohesion: 0.18
Nodes (16): MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), MemoryBindingTests, Any, Path, initialize_catalog(), make_query() (+8 more)

### Community 5 - "feedback_comparison.py"
Cohesion: 0.19
Nodes (25): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+17 more)

### Community 6 - "qa_harness.py"
Cohesion: 0.14
Nodes (17): cms_publish_trace_fixture(), remediation_plan_fixture(), bind_handoffs_to_packets_fixture(), capture_index_fixture(), _handoff_binding(), handoff_fixture(), materialize_capture_index_files(), materialize_handoff_authority_fixture() (+9 more)

### Community 7 - "verify_artifact_seal"
Cohesion: 0.09
Nodes (70): verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., Validate exactly one canonical public memory artifact kind., _validate_candidates(), validate_case_selector(), validate_console_observations(), validate_memory_artifact() (+62 more)

### Community 8 - "test_memory_cli.py"
Cohesion: 0.11
Nodes (25): materialize_canonical_learning_run(), Complete one stable run after automatic plan recall and packet projection., cli_json_bytes(), enable_learning_workspace(), initialize_run_for_plan(), MemoryCliSurfaceTests, Any, Path (+17 more)

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "referrals.py"
Cohesion: 0.20
Nodes (16): AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., _child_metadata(), _child_plan(), load_referral_summary(), Any, Path, Evidence-bound specialist referrals as bounded, independently runnable child… (+8 more)

### Community 11 - "merge_run_fixture"
Cohesion: 0.08
Nodes (8): merge_run_fixture(), validation_receipts_fixture(), attachment_results(), existing_screenshot_evidence(), provider_field_validation_fixture(), scan_fixture(), HarnessMergeTicketingTests, HarnessTicketProviderTests

### Community 12 - "host_executor.py"
Cohesion: 0.06
Nodes (41): ArgumentParser, main(), print_json(), Any, Stable command-line entry points., _add_action_authority_arguments(), _add_action_parsers(), add_common_input() (+33 more)

### Community 13 - "catalog.py"
Cohesion: 0.17
Nodes (26): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+18 more)

### Community 14 - "build_result_handoff"
Cohesion: 0.11
Nodes (22): append_referral_coverage(), merge_referral_outcomes(), Any, Project accepted referral completion without hiding child coverage or cleanup., Parent findings already include child candidates through canonical merge., A required child's unresolved or noncritical result cannot become a pass., referral_gaps(), build_result_handoff() (+14 more)

### Community 15 - "refresh-issue-state.cjs"
Cohesion: 0.18
Nodes (21): advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery(), normalizeRepository(), parseGithubQuery(), ref() (+13 more)

### Community 16 - "test_worker_turn.py"
Cohesion: 0.17
Nodes (12): Barrier, RuntimeError, _assignment(), _controller(), FailingOpenAdapter, FailingResumeAdapter, FakeAdapter, _resource() (+4 more)

### Community 17 - "plan_fixture"
Cohesion: 0.11
Nodes (10): plan_fixture(), affected_targets(), install_open_intake(), intake_question(), IntakeContractTests, capability_block(), escalate_first_assignment(), ModelRoutingContractTests (+2 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "read_json"
Cohesion: 0.15
Nodes (42): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), dispatch() (+34 more)

### Community 21 - "expect_string"
Cohesion: 0.10
Nodes (48): expect_string(), expect_url(), validate_capture_binding(), validate_evidence(), canonical_http_origin(), CaptureTargetBinding, Any, Path (+40 more)

### Community 22 - "memory_run_finalization_fixtures.py"
Cohesion: 0.15
Nodes (17): AuthorityHandoffs, orchestration_state_fixture(), Reduce bound fixture handoffs through canonical risk-derived waves., canonical_delivery_authority(), finalize_prepared_run(), insert_record(), prepared_finalization_run(), Any (+9 more)

### Community 23 - "WorkerTurnController"
Cohesion: 0.18
Nodes (10): Any, Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., One durable browser binding used by an assignment-local action loop., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local., WorkerRecoveryResult (+2 more)

### Community 24 - "feedback.py"
Cohesion: 0.05
Nodes (78): console_authority_digest(), Bind the complete validated console source/annotation pair set., memory_delivery_bindings(), memory_delivery_receipts_digest(), packet_rows(), project_memory_delivery(), Any, Deterministic specialist memory delivery projection and validation. (+70 more)

### Community 25 - "document_digest"
Cohesion: 0.11
Nodes (34): document_digest(), build_mapper_memory_probe_result(), build_mapper_memory_projection(), _compile_record_probes(), _delivery(), _memory_status(), _packet_probes(), project_mapper_memory_receipts() (+26 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (25): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, atomicWrite(), walk() (+17 more)

### Community 27 - "common.cjs"
Cohesion: 0.14
Nodes (26): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, crypto, ensureInside() (+18 more)

### Community 28 - "run_next_remediation.py"
Cohesion: 0.22
Nodes (27): _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target(), _pr_manifest_gate() (+19 more)

### Community 29 - "reducer.py"
Cohesion: 0.14
Nodes (24): Any, Structured QA, product, environment, and provider blockers., Validate blocker domains without conflating product and harness failures., validate_blockers(), _action(), build_orchestration_summary(), derive_orchestration_verdicts(), Any (+16 more)

### Community 30 - "archive-plan.cjs"
Cohesion: 0.09
Nodes (41): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+33 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.12
Nodes (31): { collect, normalizeWikiRoot }, main(), parseArgs(), { repoRoot }, { route, formatRoute }, usage(), adjacency(), edgeCost() (+23 more)

### Community 33 - "fail"
Cohesion: 0.07
Nodes (88): build_assignment_identity(), fail(), Require an exact, unambiguous logical identity from the fixed roster., Project a unique task identity for one fixed-roster assignment slot., Require an exact fixed-roster identity and deterministic task slot label., validate_agent_identity(), validate_assignment_identity(), bind_browser_session_alias() (+80 more)

### Community 34 - "orchestration_commands.py"
Cohesion: 0.22
Nodes (24): agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run() (+16 more)

### Community 35 - "repoRoot"
Cohesion: 0.14
Nodes (16): repoRoot(), substantive(), { discover }, main(), path, { repoRoot, git, substantive }, { spawnSync }, createServer() (+8 more)

### Community 36 - "expect_object"
Cohesion: 0.11
Nodes (64): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), _cross_validate_coordinates(), Any, CMS authoring contract and specialist-packet projection., _validate_actors() (+56 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+18 more)

### Community 38 - "test_orchestration_cli.py"
Cohesion: 0.06
Nodes (61): complete_browser_call(), Any, Close the current call and bind the result to its fenced executor., _seal_state(), advance_browser_claim(), Any, Advance one explicit claim/release handshake transition., Append the next immutable plan-compiled browser action. The caller supplies… (+53 more)

### Community 39 - "timestamp_value"
Cohesion: 0.15
Nodes (28): _approval_map(), forget_memory(), _merged_record(), plan_memory_promotion(), promote_memory(), prune_memory(), Any, Catalog promotion, inspection, revocation, and expiry operations. (+20 more)

### Community 40 - "on-merge-sync.cjs"
Cohesion: 0.13
Nodes (25): fs, { key: githubRefKey }, { loadPolicy, policyProblems }, main(), path, { repoRoot, walk, slash, digest, hasSymlinkComponent }, { spawnSync }, { splitFrontmatter, scalar, list } (+17 more)

### Community 41 - "test_run_next.py"
Cohesion: 0.19
Nodes (12): _attestation(), BrowserBindingCliTests, Path, _reserved_specialist(), _schedule(), learning_plan(), browser_setup(), CanonicalRunNextTests (+4 more)

### Community 42 - "test_harness_architecture.py"
Cohesion: 0.18
Nodes (11): AST, AsyncFunctionDef, FunctionDef, ImportFrom, HarnessArchitectureTests, _implementation_files(), _is_declarative_builder(), _module_name() (+3 more)

### Community 43 - ".make_repo"
Cohesion: 0.30
Nodes (6): clean_git_environment(), HuskyHookParityTests, make_executable(), PrePushHookTests, CompletedProcess, Path

### Community 44 - "check-release-commit.selftest.cjs"
Cohesion: 0.17
Nodes (14): { releaseRules }, git(), releaseCommits(), { analyzeCommits }, analyzedRelease(), assert, { classifyCommit, releaseRules }, main() (+6 more)

### Community 45 - "devDependencies"
Cohesion: 0.11
Nodes (19): @commitlint/cli, dotenv, devDependencies, @commitlint/cli, dotenv, @semantic-release/changelog, @semantic-release/commit-analyzer, @semantic-release/git (+11 more)

### Community 46 - "build_run_next_action"
Cohesion: 0.20
Nodes (34): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., attachment_lease_input_path(), Path, Project the canonical append-only input path for the next live-tab probe., is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., authority_row() (+26 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.19
Nodes (6): BaseHTTPRequestHandler, FixtureHandler, node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "finalization.py"
Cohesion: 0.12
Nodes (32): _derive_outcome(), finalize_run(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting., _summarize_coverage(), _summarize_remediation(), _summarize_tickets_findings_cleanup() (+24 more)

### Community 50 - "action_selection_fixture"
Cohesion: 0.16
Nodes (7): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, action_selection_fixture(), Build a digest-bound selection from the public typed input contract., TicketActionPreflightTests, TicketReadinessTests

### Community 51 - "validate_plan"
Cohesion: 0.11
Nodes (56): Namespace, canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority() (+48 more)

### Community 52 - "HarnessSecurityFinalizationTests"
Cohesion: 0.13
Nodes (5): Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), checkpoint_result_fixture(), Build one typed no-orchestration checkpoint projection for unit fixtures., HarnessSecurityFinalizationTests

### Community 53 - "run_finalization_artifacts.py"
Cohesion: 0.09
Nodes (58): _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition., _review_candidate_ids() (+50 more)

### Community 55 - "storage.py"
Cohesion: 0.22
Nodes (17): build_reference_set_paths(), build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path, Version-neutral on-disk layout for QA run artifacts. (+9 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 58 - "run_next_authority.py"
Cohesion: 0.28
Nodes (18): attachment_lease_receipt_path(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer(), handoffs_by_assignment(), load_network_authority(), load_packets() (+10 more)

### Community 59 - "run_next_delivery.py"
Cohesion: 0.35
Nodes (17): command_action(), input_action(), ledger_flags(), _load_review_selection(), Any, Authority, Path, Deterministic ticket preparation and delivery stages for ``run-next``. (+9 more)

### Community 60 - "memory_commands.py"
Cohesion: 0.19
Nodes (29): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor() (+21 more)

### Community 61 - "diagnose_memory"
Cohesion: 0.07
Nodes (34): _canonical_read(), diagnose_memory(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state(), _presence(), Any (+26 more)

### Community 63 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.28
Nodes (20): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+12 more)

### Community 66 - "expect_keys"
Cohesion: 0.07
Nodes (73): expect_digest(), expect_int(), expect_keys(), Validate one canonical expected or observed browser predicate/value., validate_action_observation(), _prepare_handoff(), Any, Validation of canonical ledger source and takeover attribution. (+65 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.24
Nodes (12): allowedOrigins, attach(), { chromium }, consoleEvents, execute(), identity(), inScope(), lines (+4 more)

### Community 68 - "intake.py"
Cohesion: 0.13
Nodes (23): _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents(), bind_intake(), blocking_intake_questions() (+15 more)

### Community 69 - "materialize_cli_peer_run"
Cohesion: 0.51
Nodes (4): learning_session(), materialize_cli_peer_run(), OrchestrationKnowledgeGateCliTests, Path

### Community 70 - "canonical_json"
Cohesion: 0.15
Nodes (39): canonical_json(), _check(), _console_authority(), diagnose_retention(), _exists(), _output_state(), Any, Path (+31 more)

### Community 74 - "seal_artifact"
Cohesion: 0.12
Nodes (41): seal_artifact(), build_learning_session(), build_memory_configuration(), build_memory_review_queue(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git() (+33 more)

### Community 76 - "test_learning_trace_roles.py"
Cohesion: 0.33
Nodes (7): CrossRoleLearningProjectionTests, _discovery(), _mapper_intake(), MapperMemoryReceiptTests, _packet_with_records(), Path, _result()

### Community 77 - "test_observations_action_handoff.py"
Cohesion: 0.15
Nodes (28): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Run-wide, privacy-safe network anomaly capture and Lead reconciliation. The…, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations() (+20 more)

### Community 78 - "OrchestrationFixtures"
Cohesion: 0.14
Nodes (4): ClaimAndCallTests, OrchestrationFixtures, RecoveryAndReducerTests, ResourceAndStorageTests

### Community 80 - "expect_stable_id"
Cohesion: 0.09
Nodes (47): expect_id_list(), expect_stable_id(), validate_expectation_source(), validate_match(), _validate_packet_records(), _claim_requested_event(), _completed_dependency_release_sequence(), Any (+39 more)

### Community 81 - "mapper_execution.py"
Cohesion: 0.19
Nodes (25): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), build_mapper_result() (+17 more)

### Community 82 - "LeadTakeoverHandoffTests"
Cohesion: 0.25
Nodes (3): LeadTakeoverHandoffTests, Execute the exact queue in one Lead-first degraded lineage., Build one ordinary specialist segment from the compiled queue.

### Community 83 - "browser_state_commands.py"
Cohesion: 0.21
Nodes (29): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+21 more)

### Community 84 - "assignment_lane_authority_digest"
Cohesion: 0.32
Nodes (9): Event, Queue, assignment_lane_authority_digest(), _assignments(), _initial_state(), _mutate_worker(), OrchestrationStateStoreTests, _reserve_transform() (+1 more)

### Community 85 - "cms_plan_fixture"
Cohesion: 0.18
Nodes (4): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, profile_plan()

### Community 86 - "browser.py"
Cohesion: 0.10
Nodes (36): Any, Validate exact after/before binding and state-specific proof., validate_browser_call_after(), assess_authorized_intermediate(), _call_timestamp(), _claim_for_call(), _intermediate_mismatch_reason(), _origin() (+28 more)

### Community 87 - "validate_assignment_lane"
Cohesion: 0.12
Nodes (28): _assignment_rows(), build_assignment_lanes(), Any, Create one pristine, digest-addressed lane per assignment., Validate exact, sorted one-to-one coverage of assignment locks., Select a deterministic maximal ready set under locks and actor capacity., Reserve every selected lane with deterministic dispatch fences., Fence one specialist lane after confirmed provider-side revocation. (+20 more)

### Community 88 - "RunNextCliTestCase"
Cohesion: 0.26
Nodes (6): finish_ux_assignment(), Path, Shared batch-aware run-next CLI assertions for split test modules., RunNextCliTestCase, CanonicalRunNextCoordinationTests, materialize_peer_run()

### Community 89 - "initialize_run_learning"
Cohesion: 0.41
Nodes (7): initialize_run_learning(), Freeze run authority and execute the one run-start expiry transition., MemoryLifecycleV2Tests, Path, _read(), _run(), _workspace()

### Community 90 - "run_next_contract.py"
Cohesion: 0.19
Nodes (13): Stable schema, status, routing, and safety constants., _action_order(), build_run_next_batch(), Any, Sealed batch envelope for one or more canonical ``run-next`` actions., Validate one exact run-next batch and every nested action., Wrap independently sealed actions in one deterministic public envelope., _snapshot_digest() (+5 more)

### Community 91 - "HarnessError"
Cohesion: 0.08
Nodes (44): Exception, blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at() (+36 more)

### Community 92 - "performance.py"
Cohesion: 0.06
Nodes (72): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+64 more)

### Community 93 - "run_cli"
Cohesion: 0.09
Nodes (15): console_observations_fixture(), ConsoleObservationContractTests, KnownConsoleNoiseLifecycleTests, Path, Run the public Python CLI boundary and decode its JSON-line output., run_cli(), write_json(), MemoryArtifactContractTests (+7 more)

### Community 94 - "orchestration/__init__.py"
Cohesion: 0.15
Nodes (25): append_browser_binding_attestation(), append_browser_binding_revocation(), BrowserBindingStore, Any, datetime, Path, PathLike, Browser-binding attestations, revocations, and immutable receipt storage. (+17 more)

### Community 95 - "rendering.py"
Cohesion: 0.14
Nodes (30): _provider_payload(), Provider-independent draft readiness; delivery never controls QA results., display_json_value(), _fix_source(), html_list(), html_text(), md_bullets(), md_escape() (+22 more)

### Community 96 - "OrchestrationStore"
Cohesion: 0.19
Nodes (10): OrchestrationStore, Any, Path, PathLike, Create generation-zero state exactly once under the mutation lock., Apply a global transition if the complete inspected snapshot is current., Remove one lane's mutable rows so a lane CAS cannot edit peers/global authority., Merge one lane transition while accepting unrelated lane progress. (+2 more)

### Community 97 - "run_next_preplan.py"
Cohesion: 0.41
Nodes (13): _intake_required(), _load_mapper_packet(), _load_mapper_recall(), _mapper_generation_required(), _mapper_result_required(), _mapper_validation_argv(), _mapper_validation_required(), _plan_required() (+5 more)

### Community 98 - "test_run_next_delivery_tail.py"
Cohesion: 0.41
Nodes (8): _failed_handoff(), _fixed_handoff(), _ledger(), Path, _run_directory(), RunNextDeliveryTailTests, _selection(), _ticket_results()

### Community 99 - "collect"
Cohesion: 0.47
Nodes (5): collect(), layer(), main(), Path, TestSuite

### Community 100 - "digest"
Cohesion: 0.17
Nodes (31): digest(), _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates() (+23 more)

### Community 103 - "core.py"
Cohesion: 0.06
Nodes (88): cms_legacy_finding_identity(), canonical_text(), canonical_ticket_target(), derive_checkpoint_disposition(), derive_disposition(), evidence_dimension(), expect_bool(), expect_shell_safe_argument() (+80 more)

### Community 104 - "test_browser_bootstrap.py"
Cohesion: 0.29
Nodes (6): allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe()

### Community 106 - "peer_classification.py"
Cohesion: 0.36
Nodes (11): _checkpoint_action(), _classified_event(), _console_events(), _execution_evidence(), _network_events(), prepare_peer_classification_authority(), Any, Machine-classified console and network inputs for peer-wave learning. (+3 more)

### Community 107 - "validate_screenshot_outcomes"
Cohesion: 0.32
Nodes (4): build_screenshot_outcomes(), screenshot_outcome_map(), validate_screenshot_outcomes(), ScreenshotPolicyTests

### Community 108 - "refresh_plan_intake"
Cohesion: 0.06
Nodes (12): compile_plan_assignments(), Any, Fill derived routing for intent-only plans; retain explicit historical inputs.…, fixture_plan(), Real Lead CDP fallback: compiled intent through executed browser proof and…, _bind_workflow_sources(), Bind workflow source descriptors into the sealed intake authority., Rebind the default no-interview intake after a fixture changes its contract. (+4 more)

### Community 109 - "planning/templates.py"
Cohesion: 0.14
Nodes (19): build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document., Lead intake, planning, templates, and specialist routing., build_intake_template(), Return a sealed, author-editable intake starting shape., build_plan_input_template() (+11 more)

### Community 110 - "BrowserCapabilityCache"
Cohesion: 0.14
Nodes (10): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+2 more)

### Community 111 - "run_next_bootstrap.py"
Cohesion: 0.22
Nodes (16): build_browser_bootstrap_decision(), _derive_capability(), Any, Build a sealed pre-orchestration decision from bounded capability evidence., Validate and rederive a sealed bootstrap decision., Rebind a persisted decision to its observation and orchestration setup., validate_browser_bootstrap_authority(), validate_browser_bootstrap_decision() (+8 more)

### Community 112 - "browser_capabilities.py"
Cohesion: 0.40
Nodes (5): browser_capability_cache_key(), Runtime capability probing contract and disposable monotonic cache., Validate a non-authoritative, monotonic runtime capability cache row., Derive a cache key that cannot survive runtime or adapter replacement., validate_browser_capability_record()

### Community 113 - "run_next.py"
Cohesion: 0.16
Nodes (26): _advance_referrals(), _all_handoff_authority(), _console_annotation_action(), command_argv(), _feedback_action(), _finalization_argv(), blocked_learning_action(), Any (+18 more)

### Community 118 - "persistence.py"
Cohesion: 0.35
Nodes (11): browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path, Immutable persistence boundary for browser-call before/after sidecars., Return the canonical, lineage-scoped path for one call sidecar. (+3 more)

### Community 124 - "action_review.py"
Cohesion: 0.11
Nodes (35): build_action_selection_from_input(), build_developer_action_review(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build a digest-bound board whose typed selections cannot drift., Build one selection from an exact typed choice artifact. (+27 more)

## Knowledge Gaps
- **134 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+129 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **15 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `learning_commands.py`, `feedback_comparison.py`, `verify_artifact_seal`, `referrals.py`, `host_executor.py`, `catalog.py`, `build_result_handoff`, `read_json`, `expect_string`, `feedback.py`, `document_digest`, `run_next_remediation.py`, `reducer.py`, `orchestration_commands.py`, `expect_object`, `test_orchestration_cli.py`, `build_run_next_action`, `finalization.py`, `validate_plan`, `storage.py`, `run_next_authority.py`, `run_next_delivery.py`, `diagnose_memory`, `expect_keys`, `intake.py`, `canonical_json`, `seal_artifact`, `test_observations_action_handoff.py`, `expect_stable_id`, `mapper_execution.py`, `browser_state_commands.py`, `browser.py`, `validate_assignment_lane`, `run_next_contract.py`, `HarnessError`, `performance.py`, `orchestration/__init__.py`, `rendering.py`, `run_next_preplan.py`, `digest`, `core.py`, `peer_classification.py`, `validate_screenshot_outcomes`, `refresh_plan_intake`, `run_next_bootstrap.py`, `browser_capabilities.py`, `run_next.py`, `persistence.py`, `action_review.py`?**
  _High betweenness centrality (0.119) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `load_run_learning_session`, `learning_commands.py`, `verify_artifact_seal`, `test_memory_cli.py`, `referrals.py`, `host_executor.py`, `build_result_handoff`, `read_json`, `expect_string`, `WorkerTurnController`, `feedback.py`, `run_next_remediation.py`, `reducer.py`, `fail`, `orchestration_commands.py`, `expect_object`, `test_orchestration_cli.py`, `timestamp_value`, `finalization.py`, `validate_plan`, `run_finalization_artifacts.py`, `run_next_authority.py`, `memory_commands.py`, `diagnose_memory`, `expect_keys`, `canonical_json`, `seal_artifact`, `test_observations_action_handoff.py`, `OrchestrationFixtures`, `mapper_execution.py`, `assignment_lane_authority_digest`, `browser.py`, `initialize_run_learning`, `run_next_contract.py`, `performance.py`, `run_cli`, `orchestration/__init__.py`, `OrchestrationStore`, `core.py`, `test_browser_bootstrap.py`, `.initialize`, `validate_screenshot_outcomes`, `refresh_plan_intake`, `planning/templates.py`, `BrowserCapabilityCache`, `browser_capabilities.py`, `action_review.py`?**
  _High betweenness centrality (0.084) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `materialize_completed_run`, `memory_record`, `feedback_comparison.py`, `qa_harness.py`, `test_memory_cli.py`, `referrals.py`, `merge_run_fixture`, `memory_run_finalization_fixtures.py`, `test_orchestration_cli.py`, `test_run_next.py`, `action_selection_fixture`, `HarnessSecurityFinalizationTests`, `diagnose_memory`, `._authority`, `test_learning_trace_roles.py`, `LeadTakeoverHandoffTests`, `cms_plan_fixture`, `initialize_run_learning`, `run_cli`, `test_run_next_delivery_tail.py`, `core.py`, `test_browser_bootstrap.py`, `.initialize`, `refresh_plan_intake`?**
  _High betweenness centrality (0.074) - this node is a cross-community bridge._
- **Are the 30 inferred relationships involving `HarnessError` (e.g. with `AssignmentCompilerTests` and `BrowserBindingContractTests`) actually correct?**
  _`HarnessError` has 30 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _134 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `materialize_completed_run` be split into smaller, more focused modules?**
  _Cohesion score 0.14518002322880372 - nodes in this community are weakly interconnected._
- **Should `learning_commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11304347826086956 - nodes in this community are weakly interconnected._