# Graph Report - qa-team-partial-reuse  (2026-09-13)

## Corpus Check
- 308 files · ~293,612 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4066 nodes · 18857 edges · 125 communities (107 shown, 18 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 535 edges (avg confidence: 0.64)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b2172485`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- lifecycle.py
- materialize_completed_run
- test_jira_attachments.py
- RunNextCliTestCase
- write_json
- refresh_plan_intake
- expect_keys
- merge_run_fixture
- SetupScriptTests
- validation.py
- render_ticket
- cli/__init__.py
- catalog.py
- derive_feedback_evaluation
- on-merge-sync.cjs
- plan_fixture
- BrowserBindingStore
- audit-plan-candidates.cjs
- playwright_capture.mjs
- fail
- core.py
- browser_bindings.py
- HarnessError
- test_memory_cli.py
- expect_int
- plans.cjs
- wiki-graph.cjs
- test_performance_telemetry.py
- OrchestrationFixtures
- archive-plan.cjs
- viewer.js
- routing.cjs
- MemoryStore
- @commitlint/cli
- common.cjs
- expect_bool
- scripts
- performance.py
- test_learning_trace_roles.py
- check.cjs
- github_attachments.py
- test_harness_architecture.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- execution/handoff.py
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- learning_commands.py
- JiraApi
- LeadTakeoverHandoffTests
- build_parser
- canonical_json
- RetestCaptureBindingTests
- finalization.py
- setup.sh
- package.json
- JiraUploadRecoveryTests
- benchmark.py
- validate_reference_set_layout
- seal_artifact
- DeliveryGateTests
- test_orchestration_cli.py
- routing.js
- validate_skill.py
- learning_loop_e2e_fixtures.py
- playwright_host.mjs
- qa_harness.py
- ticket_action.py
- memory_commands.py
- execution/__init__.py
- HarnessSecurityFinalizationTests
- configuration.py
- ._authority
- document_digest
- observations.py
- storage.py
- mapper_execution.py
- intake.py
- test_run_next_delivery_tail.py
- persist_browser_call_before
- orchestration_commands.py
- validate_memory_artifact
- ActionSelectionRemediationTests
- browser_state_commands.py
- dates.cjs
- build_agent_identity
- doctor.py
- MemorySanitizationCacheTests
- .initialize
- run_next_contract.py
- HarnessTicketProviderTests
- run_finalization_artifacts.py
- expect_object
- OrchestrationStore
- timestamp_value
- action_selection_fixture
- retest.py
- run_cli
- semantic-release
- @semantic-release/npm
- build_result_handoff
- materialize_cli_peer_run
- test_performance_benchmark.py
- performance_commands.py
- RunNextAdvanceTests
- host_executor.py
- ._prepared
- compile_reuse_input
- RunNextTailContractTests
- @playwright/test
- candidates.py
- jira.py
- compile_plan_assignments
- jira_ticket_content
- SecretScanCacheTests
- AggregateAndFallbackTests
- cms_plan_fixture
- memory_run_finalization_fixtures.py
- run_next.py
- browser.py
- action_review.py
- planning/templates.py

## God Nodes (most connected - your core abstractions)
1. `fail()` - 613 edges
2. `expect_object()` - 394 edges
3. `expect_keys()` - 296 edges
4. `expect_stable_id()` - 291 edges
5. `HarnessError` - 279 edges
6. `document_digest()` - 234 edges
7. `expect_string()` - 212 edges
8. `canonical_json()` - 211 edges
9. `seal_artifact()` - 210 edges
10. `expect_enum()` - 209 edges

## Surprising Connections (you probably didn't know these)
- `JiraUploadRecoveryTests` --uses--> `JiraApi`  [INFERRED]
  scripts/tests/unit/test_jira_api_upload.py → skills/jira-ticket-creator/scripts/jira_api.py
- `JiraUploadRecoveryTests` --uses--> `JiraApiError`  [INFERRED]
  scripts/tests/unit/test_jira_api_upload.py → skills/jira-ticket-creator/scripts/jira_api.py
- `JiraUploadRecoveryTests` --uses--> `NoRedirect`  [INFERRED]
  scripts/tests/unit/test_jira_api_upload.py → skills/jira-ticket-creator/scripts/jira_api.py
- `QaApiUploadAuthorizationTests` --uses--> `JiraApi`  [INFERRED]
  scripts/tests/unit/test_jira_api_upload.py → skills/jira-ticket-creator/scripts/jira_api.py
- `QaApiUploadAuthorizationTests` --uses--> `JiraApiError`  [INFERRED]
  scripts/tests/unit/test_jira_api_upload.py → skills/jira-ticket-creator/scripts/jira_api.py

## Import Cycles
- None detected.

## Communities (125 total, 18 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.14
Nodes (52): _effective_retest_artifacts_root(), load_ticket_action_authority(), parse_verified_field_arguments(), Path, Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., Resolve required current-authority approval for one provider write., _read_retry_retests(), _action_selection() (+44 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.16
Nodes (34): _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session(), _persist_immutable() (+26 more)

### Community 2 - "materialize_completed_run"
Cohesion: 0.15
Nodes (22): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation. (+14 more)

### Community 3 - "test_jira_attachments.py"
Cohesion: 0.09
Nodes (30): attachment_name(), evidence_description(), main(), No match permits an initial upload; an uncertain upload always requires a new…, Append deterministic filename/caption bullets without changing other rich nodes., Stage only explicitly listed, reviewed images; bind exact bytes before upload., reconcile(), screenshot_bytes() (+22 more)

### Community 4 - "RunNextCliTestCase"
Cohesion: 0.26
Nodes (6): finish_ux_assignment(), Path, Shared batch-aware run-next CLI assertions for split test modules., RunNextCliTestCase, CanonicalRunNextCoordinationTests, materialize_peer_run()

### Community 5 - "write_json"
Cohesion: 0.13
Nodes (22): console_observations_fixture(), ConsoleObservationContractTests, KnownConsoleNoiseLifecycleTests, Path, MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), MemoryBindingTests (+14 more)

### Community 6 - "refresh_plan_intake"
Cohesion: 0.05
Nodes (7): _bind_workflow_sources(), Bind workflow source descriptors into the sealed intake authority., Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), AssignmentCompilerTests, Compiled assignments preserve expertise/independence without risk-based waits., HarnessContractTests

### Community 7 - "expect_keys"
Cohesion: 0.05
Nodes (131): canonical_text(), expect_digest(), expect_keys(), verify_artifact_seal(), Deterministic handoff validation receipts and Lead acceptance., Verify specialist proof against the exact handoff and current authority., validate_handoff_validation_receipt(), Any (+123 more)

### Community 8 - "merge_run_fixture"
Cohesion: 0.07
Nodes (5): merge_run_fixture(), validation_receipts_fixture(), scan_fixture(), HarnessContractFinalizationTests, HarnessMergeTicketingTests

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "validation.py"
Cohesion: 0.09
Nodes (57): load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_remediation_authority(), _load_run_learning_authority(), Any, Namespace, Canonical authority loading and retest-path resolution for the CLI. (+49 more)

### Community 11 - "render_ticket"
Cohesion: 0.20
Nodes (21): _blocks(), document(), heading(), _inline(), items(), labeled_items(), main(), markdown() (+13 more)

### Community 12 - "cli/__init__.py"
Cohesion: 0.21
Nodes (16): advance_run(), _local_arguments(), Any, Path, Amortize CLI startup across canonical, local Lead bookkeeping commands. Every…, Allow only native-emitted local commands, with all paths in this run., dispatch(), main() (+8 more)

### Community 13 - "catalog.py"
Cohesion: 0.16
Nodes (31): cms_profile_digest(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path, CMS adapter catalog, identity resolution, and certification validation. (+23 more)

### Community 14 - "derive_feedback_evaluation"
Cohesion: 0.21
Nodes (22): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+14 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "plan_fixture"
Cohesion: 0.11
Nodes (10): plan_fixture(), affected_targets(), install_open_intake(), intake_question(), IntakeContractTests, capability_block(), escalate_first_assignment(), ModelRoutingContractTests (+2 more)

### Community 17 - "BrowserBindingStore"
Cohesion: 0.05
Nodes (41): Barrier, Protocol, BrowserBindingStore, Any, Path, PathLike, Immutable, non-secret materialization of provider binding receipts., seal_browser_binding_attestation() (+33 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "fail"
Cohesion: 0.10
Nodes (55): fail(), bind_browser_session_alias(), Any, Canonical executor-local browser alias binding., Append one proven executor-local alias to a stable browser identity., append_browser_attachment_lease(), _assignment_map(), attachment_lease_status() (+47 more)

### Community 21 - "core.py"
Cohesion: 0.05
Nodes (101): Stable schema, status, routing, and safety constants., build_assignment_identity(), Shared constants, deterministic serialization, and validation primitives., Require an exact, unambiguous logical identity from the fixed roster., Project a unique task identity for one fixed-roster assignment slot., Require an exact fixed-roster identity and deterministic task slot label., validate_agent_identity(), validate_assignment_identity() (+93 more)

### Community 22 - "browser_bindings.py"
Cohesion: 0.19
Nodes (19): append_browser_binding_attestation(), append_browser_binding_revocation(), datetime, Browser-binding attestations, revocations, and immutable receipt storage., Append one exact open/resume attestation to durable binding history., Close one exact active binding with a confirmed provider revocation., _timestamp_instant(), validate_browser_binding_attestation() (+11 more)

### Community 23 - "HarnessError"
Cohesion: 0.14
Nodes (32): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+24 more)

### Community 24 - "test_memory_cli.py"
Cohesion: 0.11
Nodes (23): Return the sole independently sealed action from a validated batch., single_run_next_action(), materialize_canonical_learning_run(), Complete one stable run after automatic plan recall and packet projection., cli_json_bytes(), enable_learning_workspace(), initialize_run_for_plan(), MemoryCliSurfaceTests (+15 more)

### Community 25 - "expect_int"
Cohesion: 0.11
Nodes (39): expect_int(), Validate one canonical expected or observed browser predicate/value., validate_action_observation(), _prepare_handoff(), Any, Validation of canonical ledger source and takeover attribution., Validate packet assignment separately from the actual handoff executor., validate_ledger_sources() (+31 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.14
Nodes (24): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+16 more)

### Community 28 - "test_performance_telemetry.py"
Cohesion: 0.16
Nodes (15): build_performance_span(), measure_performance_span(), performance_span_path(), _prepare_spans_dir(), Path, Build a completed span whose duration comes only from a monotonic clock., Return the fixed non-authoritative path for one immutable span., Create one span exactly once without changing canonical run artifacts. (+7 more)

### Community 29 - "OrchestrationFixtures"
Cohesion: 0.15
Nodes (4): ClaimAndCallTests, OrchestrationFixtures, RecoveryAndReducerTests, ResourceAndStorageTests

### Community 30 - "archive-plan.cjs"
Cohesion: 0.13
Nodes (24): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+16 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.15
Nodes (24): adjacency(), edgeCost(), edgeKey(), edgeType(), EVIDENCE_TYPE_PRIORITY, formatBytes(), formatGithubRef(), formatRoute() (+16 more)

### Community 33 - "MemoryStore"
Cohesion: 0.18
Nodes (11): init_memory_store(), MemoryStore, Any, Path, PathLike, Persist every distinct receipt as immutable source-keyed history., Read catalog and immutable promotion history under one lock., Create an empty generation-zero catalog, or verify an exact existing one. (+3 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "expect_bool"
Cohesion: 0.21
Nodes (23): expect_bool(), Any, Validate blocker domains without conflating product and harness failures., validate_blockers(), _action(), build_orchestration_summary(), derive_orchestration_verdicts(), Any (+15 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+18 more)

### Community 38 - "performance.py"
Cohesion: 0.20
Nodes (26): _assignment_concurrency(), _coordination_rates(), _critical_path(), _delegation_wait(), _distribution(), _execution_mode(), _expect_number(), _expect_rfc3339() (+18 more)

### Community 39 - "test_learning_trace_roles.py"
Cohesion: 0.28
Nodes (9): finalize_memory_learning_summary(), Close learning from executable run state, never narrative claims., CrossRoleLearningProjectionTests, _discovery(), _mapper_intake(), MapperMemoryReceiptTests, _packet_with_records(), Path (+1 more)

### Community 40 - "check.cjs"
Cohesion: 0.15
Nodes (20): fromArgs(), fs, { key: githubRefKey }, { loadPolicy, policyProblems }, main(), path, { repoRoot, walk, slash, digest, hasSymlinkComponent }, { spawnSync } (+12 more)

### Community 41 - "github_attachments.py"
Cohesion: 0.07
Nodes (39): append_screenshots(), image_receipts(), image_reference(), marker(), Any, Exact GitHub screenshot references, staging, and saved-body receipts., saved_assets(), validate_action_bundle() (+31 more)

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
Nodes (19): dotenv, husky, devDependencies, dotenv, husky, @semantic-release/changelog, @semantic-release/commit-analyzer, @semantic-release/git (+11 more)

### Community 46 - "execution/handoff.py"
Cohesion: 0.15
Nodes (19): validate_cms_cleanup(), derive_checkpoint_disposition(), execution_proof_index(), Any, Index one validated proof by planned checkpoint and executable case., Require a checkpoint to equal its ordered persisted browser results., Require one handoff execution for every case represented by the queue., Validate one execution's evidence and exact capture-index coverage. (+11 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.19
Nodes (6): BaseHTTPRequestHandler, FixtureHandler, node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "learning_commands.py"
Cohesion: 0.15
Nodes (36): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+28 more)

### Community 50 - "JiraApi"
Cohesion: 0.14
Nodes (11): FakeJira, JiraApiTransportTests, ResponseOpener, JiraApi, JiraApiError, NoRedirect, numeric_id(), Any (+3 more)

### Community 51 - "LeadTakeoverHandoffTests"
Cohesion: 0.25
Nodes (3): LeadTakeoverHandoffTests, Execute the exact queue in one Lead-first degraded lineage., Build one ordinary specialist segment from the compiled queue.

### Community 52 - "build_parser"
Cohesion: 0.32
Nodes (17): ArgumentParser, _add_action_authority_arguments(), _add_action_parsers(), add_common_input(), _add_finalization_authority_arguments(), add_github_parsers(), add_jira_parsers(), _add_ledger_arguments() (+9 more)

### Community 53 - "canonical_json"
Cohesion: 0.08
Nodes (56): canonical_json(), validate_memory_catalog(), build_memory_review_queue(), Bind review-required held outcomes to exact post-promotion authority., _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory() (+48 more)

### Community 55 - "finalization.py"
Cohesion: 0.13
Nodes (29): _derive_outcome(), finalize_run(), Any, Run completion, orchestration, cleanup, and verdict reporting., _summarize_coverage(), _summarize_tickets_findings_cleanup(), derive_independent_verdicts(), Any (+21 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 58 - "JiraUploadRecoveryTests"
Cohesion: 0.18
Nodes (12): JiraUploadRecoveryTests, issue_destination(), artifact_paths(), binding(), main(), Any, Namespace, Path (+4 more)

### Community 59 - "benchmark.py"
Cohesion: 0.29
Nodes (17): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+9 more)

### Community 60 - "validate_reference_set_layout"
Cohesion: 0.50
Nodes (4): build_reference_set_paths(), Validate one sealed reference set under the stable `.qa/references` root., Return the canonical paths for one version-neutral reference set., validate_reference_set_layout()

### Community 61 - "seal_artifact"
Cohesion: 0.25
Nodes (13): seal_artifact(), diagnose_memory(), Produce sealed, actionable health for project and optional run memory., MemoryDoctorAuthorityV2Tests, _approval(), _invoke(), MemoryReviewCliV2Tests, Any (+5 more)

### Community 62 - "DeliveryGateTests"
Cohesion: 0.16
Nodes (8): collect(), layer(), main(), Path, Partition one stable flat suite without overlap or omission., shard(), DeliveryGateTests, TestSuite

### Community 63 - "test_orchestration_cli.py"
Cohesion: 0.06
Nodes (57): advance_browser_claim(), Any, Advance one explicit claim/release handshake transition., Append the next immutable plan-compiled browser action. The caller supplies…, _seal_state(), start_browser_call(), attachment_lease_observation(), attest_fixture_browser_binding() (+49 more)

### Community 66 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.18
Nodes (26): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+18 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.24
Nodes (12): allowedOrigins, attach(), { chromium }, consoleEvents, execute(), identity(), inScope(), lines (+4 more)

### Community 68 - "qa_harness.py"
Cohesion: 0.12
Nodes (23): cms_publish_trace_fixture(), remediation_plan_fixture(), bind_handoffs_to_packets_fixture(), capture_index_fixture(), checkpoint_result_fixture(), _handoff_binding(), handoff_fixture(), materialize_capture_index_files() (+15 more)

### Community 69 - "ticket_action.py"
Cohesion: 0.33
Nodes (10): build_ticket_action(), _effective_provider_operation(), _provider_payload(), Any, Canonical per-finding authority emitted immediately before provider work., Build deterministic current-authority proof before a provider call., Rederive one preflight and reject skipped, stale, or substituted bytes., Return the only ticket-action digest valid for each selected key. (+2 more)

### Community 70 - "memory_commands.py"
Cohesion: 0.15
Nodes (35): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor() (+27 more)

### Community 72 - "HarnessSecurityFinalizationTests"
Cohesion: 0.16
Nodes (3): Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), HarnessSecurityFinalizationTests

### Community 74 - "configuration.py"
Cohesion: 0.19
Nodes (27): build_learning_session(), build_memory_configuration(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration(), memory_configuration_path() (+19 more)

### Community 76 - "document_digest"
Cohesion: 0.11
Nodes (46): cms_legacy_finding_identity(), derive_disposition(), digest(), document_digest(), evidence_dimension(), finding_key(), required_provider_fields(), summarize_checkpoints() (+38 more)

### Community 77 - "observations.py"
Cohesion: 0.07
Nodes (49): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Run-wide, privacy-safe network anomaly capture and Lead reconciliation. The…, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations() (+41 more)

### Community 78 - "storage.py"
Cohesion: 0.09
Nodes (40): canonical_run_finalization_args(), load_ledger_authority(), Resolve the only finalization authority accepted for a stable run. ``run-next``…, _merge(), AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., load_handoffs(), Path (+32 more)

### Community 79 - "mapper_execution.py"
Cohesion: 0.06
Nodes (60): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), build_learning_trace() (+52 more)

### Community 80 - "intake.py"
Cohesion: 0.09
Nodes (32): _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents(), Public API for the browser-QA harness., Lead intake, planning, templates, and specialist routing. (+24 more)

### Community 81 - "test_run_next_delivery_tail.py"
Cohesion: 0.41
Nodes (8): _failed_handoff(), _fixed_handoff(), _ledger(), Path, _run_directory(), RunNextDeliveryTailTests, _selection(), _ticket_results()

### Community 82 - "persist_browser_call_before"
Cohesion: 0.38
Nodes (10): browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path, Return the canonical, lineage-scoped path for one call sidecar., Persist a validated open call immediately before browser execution. (+2 more)

### Community 83 - "orchestration_commands.py"
Cohesion: 0.15
Nodes (33): agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run() (+25 more)

### Community 84 - "validate_memory_artifact"
Cohesion: 0.13
Nodes (45): Validate exactly one canonical public memory artifact kind., _remember_validated_artifact(), validate_memory_artifact(), _check(), _console_authority(), diagnose_retention(), _exists(), _output_state() (+37 more)

### Community 86 - "browser_state_commands.py"
Cohesion: 0.30
Nodes (22): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+14 more)

### Community 87 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 88 - "build_agent_identity"
Cohesion: 0.27
Nodes (8): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe()

### Community 89 - "doctor.py"
Cohesion: 0.29
Nodes (15): load_console_authorities(), Path, Load exact run-local console pairs, returning the first missing source., _canonical_read(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state() (+7 more)

### Community 92 - "run_next_contract.py"
Cohesion: 0.29
Nodes (9): _action_order(), Any, Sealed batch envelope for one or more canonical ``run-next`` actions., Validate one exact run-next batch and every nested action., _snapshot_digest(), validate_run_next_batch(), Sealed public contract for canonical ``run-next`` actions., _validate_learning_diagnosis() (+1 more)

### Community 94 - "run_finalization_artifacts.py"
Cohesion: 0.21
Nodes (23): derive_memory_effects(), build_memory_plan_impact(), _memory_ids(), Any, Project one plan selection into a compact deterministic lineage artifact., _validate_plan_impact_sources(), _artifact_path(), _encoded_json() (+15 more)

### Community 95 - "expect_object"
Cohesion: 0.07
Nodes (121): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), _coordinate_shape(), _validate_catalog_profile(), validate_cms_case(), _validate_corroboration() (+113 more)

### Community 96 - "OrchestrationStore"
Cohesion: 0.13
Nodes (18): Event, Queue, OrchestrationStore, Any, Path, PathLike, Create generation-zero state exactly once under the mutation lock., Apply a global transition if the complete inspected snapshot is current. (+10 more)

### Community 97 - "timestamp_value"
Cohesion: 0.09
Nodes (44): _active_session(), _annotation(), build_console_annotations(), _candidate_records(), console_authority_digest(), _derive_console_annotations(), _exact_known_noise(), _payload() (+36 more)

### Community 98 - "action_selection_fixture"
Cohesion: 0.14
Nodes (7): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, action_selection_fixture(), Build a digest-bound selection from the public typed input contract., TicketActionPreflightTests, TicketReadinessTests

### Community 99 - "retest.py"
Cohesion: 0.17
Nodes (26): canonical_http_origin(), CaptureTargetBinding, Any, Path, Playwright capture, evidence, and finding identity validation., Exact build and origin authority for one capture phase., Return a deterministic http(s) origin or fail closed., _resolve_capture_binding() (+18 more)

### Community 100 - "run_cli"
Cohesion: 0.09
Nodes (20): attachment_lease_input_path(), Path, Project the canonical append-only input path for the next live-tab probe., seal_browser_binding_revocation(), _attestation(), BrowserBindingCliTests, _complete_assignment(), Path (+12 more)

### Community 103 - "build_result_handoff"
Cohesion: 0.11
Nodes (23): append_referral_coverage(), merge_referral_outcomes(), Any, Project accepted referral completion without hiding child coverage or cleanup., Parent findings already include child candidates through canonical merge., A required child's unresolved or noncritical result cannot become a pass., referral_gaps(), build_result_handoff() (+15 more)

### Community 104 - "materialize_cli_peer_run"
Cohesion: 0.51
Nodes (4): learning_session(), materialize_cli_peer_run(), OrchestrationKnowledgeGateCliTests, Path

### Community 105 - "test_performance_benchmark.py"
Cohesion: 0.36
Nodes (6): benchmark_plan(), benchmark_spans(), multi_role_spans(), pair_fixture(), PerformanceBenchmarkTests, single_role_spans()

### Community 106 - "performance_commands.py"
Cohesion: 0.36
Nodes (9): _benchmark(), Any, Emit, CLI handlers for explicitly non-authoritative performance telemetry., _record_span(), _reuse_summary(), _summary(), load_performance_spans() (+1 more)

### Community 108 - "host_executor.py"
Cohesion: 0.07
Nodes (33): RuntimeError, author(), main(), Path, _load_skill_version(), Read the installable skill version from its single package authority., Path, reuse_summary() (+25 more)

### Community 109 - "._prepared"
Cohesion: 0.11
Nodes (10): build_run_next_batch(), Wrap independently sealed actions in one deterministic public envelope., ExecutionProofPromotionTests, MemoryPersistedRecallGateTests, Path, _read(), MemoryRunFinalizationV2Tests, action() (+2 more)

### Community 110 - "compile_reuse_input"
Cohesion: 0.22
Nodes (5): compile_reuse_input(), Bind exact path parameters; never rewrite selectors, assertions or effects., Resolve whole workflows or individual steps; leave all coverage untouched., _route_bind(), WorkflowReuseTests

### Community 113 - "candidates.py"
Cohesion: 0.16
Nodes (32): _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates(), _finding_is_promotable() (+24 more)

### Community 114 - "jira.py"
Cohesion: 0.13
Nodes (25): field_format(), jira_issue_identity(), jira_readback_fields(), jira_required_fields(), jira_site(), jira_summary_query(), metadata_index(), _numeric_id() (+17 more)

### Community 115 - "compile_plan_assignments"
Cohesion: 0.24
Nodes (8): compile_plan_assignments(), Any, Compile deterministic physical assignments from typed coverage intent., Fill derived routing for intent-only plans; retain explicit historical inputs.…, case_dependency_waves(), Any, Explicit execution dependencies, independent of risk scheduling priority., Reject cycles/unknown cases before grouping; dependencies never come from risk.

### Community 116 - "jira_ticket_content"
Cohesion: 0.47
Nodes (4): jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract.

### Community 119 - "cms_plan_fixture"
Cohesion: 0.18
Nodes (4): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, profile_plan()

### Community 121 - "memory_run_finalization_fixtures.py"
Cohesion: 0.13
Nodes (20): build_memory_feedback(), Derive every feedback field from persisted delivery and run authority., AuthorityHandoffs, orchestration_state_fixture(), Reduce bound fixture handoffs through canonical risk-derived waves., canonical_delivery_authority(), finalize_prepared_run(), insert_record() (+12 more)

### Community 122 - "run_next.py"
Cohesion: 0.06
Nodes (129): build_peer_insights(), Build one sealed peer projection for an unstarted later-wave assignment., is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., _advance_referrals(), _all_handoff_authority(), attachment_lease_receipt_path(), bind_persisted_attachment_lease_authority() (+121 more)

### Community 123 - "browser.py"
Cohesion: 0.09
Nodes (39): validate_top(), Any, Validate exact after/before binding and state-specific proof., validate_browser_call_after(), assess_authorized_intermediate(), _call_timestamp(), _claim_for_call(), _intermediate_mismatch_reason() (+31 more)

### Community 124 - "action_review.py"
Cohesion: 0.13
Nodes (30): build_action_selection_from_input(), build_developer_action_review(), build_intake_action_selection(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build a digest-bound board whose typed selections cannot drift. (+22 more)

### Community 136 - "planning/templates.py"
Cohesion: 0.12
Nodes (23): build_memory_template(), placeholder_namespace(), Any, Build a sealed template for exactly one canonical artifact kind., build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document. (+15 more)

## Knowledge Gaps
- **134 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+129 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `lifecycle.py`, `test_jira_attachments.py`, `expect_keys`, `planning/templates.py`, `validation.py`, `cli/__init__.py`, `catalog.py`, `derive_feedback_evaluation`, `BrowserBindingStore`, `core.py`, `browser_bindings.py`, `HarnessError`, `expect_int`, `test_performance_telemetry.py`, `expect_bool`, `performance.py`, `test_learning_trace_roles.py`, `github_attachments.py`, `execution/handoff.py`, `learning_commands.py`, `canonical_json`, `finalization.py`, `benchmark.py`, `validate_reference_set_layout`, `test_orchestration_cli.py`, `ticket_action.py`, `memory_commands.py`, `document_digest`, `observations.py`, `storage.py`, `mapper_execution.py`, `intake.py`, `persist_browser_call_before`, `orchestration_commands.py`, `validate_memory_artifact`, `browser_state_commands.py`, `doctor.py`, `run_next_contract.py`, `run_finalization_artifacts.py`, `expect_object`, `timestamp_value`, `retest.py`, `build_result_handoff`, `performance_commands.py`, `host_executor.py`, `._prepared`, `compile_reuse_input`, `candidates.py`, `jira.py`, `compile_plan_assignments`, `run_next.py`, `browser.py`, `action_review.py`?**
  _High betweenness centrality (0.148) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `lifecycle.py`, `test_jira_attachments.py`, `write_json`, `refresh_plan_intake`, `expect_keys`, `planning/templates.py`, `validation.py`, `cli/__init__.py`, `BrowserBindingStore`, `fail`, `core.py`, `browser_bindings.py`, `test_memory_cli.py`, `test_performance_telemetry.py`, `OrchestrationFixtures`, `MemoryStore`, `github_attachments.py`, `learning_commands.py`, `JiraApi`, `canonical_json`, `finalization.py`, `JiraUploadRecoveryTests`, `seal_artifact`, `test_orchestration_cli.py`, `memory_commands.py`, `configuration.py`, `document_digest`, `observations.py`, `storage.py`, `mapper_execution.py`, `orchestration_commands.py`, `validate_memory_artifact`, `build_agent_identity`, `doctor.py`, `MemorySanitizationCacheTests`, `.initialize`, `run_finalization_artifacts.py`, `expect_object`, `OrchestrationStore`, `retest.py`, `run_cli`, `build_result_handoff`, `test_performance_benchmark.py`, `._prepared`, `AggregateAndFallbackTests`, `memory_run_finalization_fixtures.py`, `run_next.py`, `browser.py`, `action_review.py`?**
  _High betweenness centrality (0.100) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `lifecycle.py`, `materialize_completed_run`, `write_json`, `refresh_plan_intake`, `merge_run_fixture`, `derive_feedback_evaluation`, `test_memory_cli.py`, `test_learning_trace_roles.py`, `github_attachments.py`, `LeadTakeoverHandoffTests`, `test_orchestration_cli.py`, `learning_loop_e2e_fixtures.py`, `qa_harness.py`, `HarnessSecurityFinalizationTests`, `._authority`, `document_digest`, `observations.py`, `storage.py`, `test_run_next_delivery_tail.py`, `build_agent_identity`, `.initialize`, `action_selection_fixture`, `run_cli`, `host_executor.py`, `compile_reuse_input`, `jira.py`, `cms_plan_fixture`, `memory_run_finalization_fixtures.py`?**
  _High betweenness centrality (0.076) - this node is a cross-community bridge._
- **Are the 36 inferred relationships involving `HarnessError` (e.g. with `AssignmentCompilerTests` and `BrowserBindingContractTests`) actually correct?**
  _`HarnessError` has 36 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _134 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1376659678546471 - nodes in this community are weakly interconnected._
- **Should `materialize_completed_run` be split into smaller, more focused modules?**
  _Cohesion score 0.14518002322880372 - nodes in this community are weakly interconnected._