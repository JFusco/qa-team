# Graph Report - qa-team  (2026-09-15)

## Corpus Check
- 313 files · ~296,126 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4116 nodes · 19032 edges · 139 communities (117 shown, 22 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 539 edges (avg confidence: 0.64)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `832210d7`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- lifecycle.py
- materialize_completed_run
- test_jira_attachments.py
- run_next.py
- write_json
- refresh_plan_intake
- verify_artifact_seal
- plan_fixture
- SetupScriptTests
- validation.py
- render_ticket
- cli/__init__.py
- has_secret
- feedback_comparison.py
- on-merge-sync.cjs
- ModelRoutingContractTests
- WorkerTurnController
- audit-plan-candidates.cjs
- playwright_capture.mjs
- validate_orchestration_state
- seal_artifact
- browser_bindings.py
- finalization_learning.py
- single_run_next_action
- expect_list
- plans.cjs
- wiki-graph.cjs
- test_performance_telemetry.py
- test_orchestration_contract.py
- archive-plan.cjs
- viewer.js
- routing.cjs
- MemoryStore
- build_run_next_action
- common.cjs
- run_next_remediation.py
- scripts
- performance.py
- fail
- check.cjs
- github_attachments.py
- test_harness_architecture.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- expect_object
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- read_json
- JiraApi
- feedback.py
- build_parser
- run_finalization.py
- RetestCaptureBindingTests
- finalization.py
- setup.sh
- package.json
- JiraUploadRecoveryTests
- benchmark.py
- validate_browser_resources
- test_memory_review_cli_v2.py
- DeliveryGateTests
- test_orchestration_knowledge_gate.py
- routing.js
- validate_skill.py
- learning_loop_e2e_fixtures.py
- playwright_host.mjs
- load_mapper_packet_authority
- HarnessContractFinalizationTests
- memory_commands.py
- execution/__init__.py
- IntakeContractTests
- configuration.py
- ._authority
- manifest_build.py
- observations.py
- document_digest
- memory_run_finalization_fixtures.py
- intake.py
- test_run_next_delivery_tail.py
- claims.py
- canonical_json
- doctor_retention.py
- ActionSelectionRemediationTests
- test_worker_turn.py
- dates.cjs
- .initialize_run
- doctor.py
- MemorySanitizationCacheTests
- .initialize
- BrowserCapabilityCache
- HarnessTicketProviderTests
- load_finalization_recall
- expect_keys
- HarnessError
- mapper_execution.py
- orchestration/__init__.py
- test_peer_learning_v2.py
- run_cli
- semantic-release
- @semantic-release/npm
- build_result_handoff
- materialize_cli_peer_run
- test_performance_benchmark.py
- performance_commands.py
- RunNextAdvanceTests
- test_execution_simplification_e2e.py
- build_run_next_batch
- compile_reuse_input
- RunNextTailContractTests
- @playwright/test
- candidates.py
- jira.py
- orchestration/workflow.py
- GitHubScreenshotsTests
- SecretScanCacheTests
- validate_browser_call_sidecars
- cms_plan_fixture
- operations.py
- run_next_delivery.py
- build_agent_identity
- browser.py
- action_review.py
- manifest.py
- _validate_test_state
- validate_orchestration_summary
- review_transaction.py
- read_regular
- BrowserBindingStore
- peer_classification.py
- CaptureLocatorBindingTests
- expect_int
- run_next_bootstrap.py
- PlanKnowledgeWaveTests
- FixtureHandler
- husky
- Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?

## God Nodes (most connected - your core abstractions)
1. `fail()` - 615 edges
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

## Communities (139 total, 22 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.10
Nodes (52): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _certify_cms(), _cms_catalog_check(), _decision_queue(), _developer_action_review(), _github_action_file(), _github_publish() (+44 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.17
Nodes (33): _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session(), _persist_immutable() (+25 more)

### Community 2 - "materialize_completed_run"
Cohesion: 0.12
Nodes (22): derive_candidates(), init_memory(), materialize_completed_run(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation., Use the candidate artifact's sealed decision time explicitly. (+14 more)

### Community 3 - "test_jira_attachments.py"
Cohesion: 0.09
Nodes (31): Ticket targets, validation, rendering, and tracking internals., Any, Path, Bind opt-in Jira screenshots to reviewed QA evidence and delivery receipts., stage_action_screenshots(), validate_action_bundle(), verify_action_screenshots(), Any (+23 more)

### Community 4 - "run_next.py"
Cohesion: 0.17
Nodes (27): load_console_authorities(), Path, Load exact run-local console pairs, returning the first missing source., _advance_referrals(), _all_handoff_authority(), _console_annotation_action(), command_argv(), _feedback_action() (+19 more)

### Community 5 - "write_json"
Cohesion: 0.09
Nodes (30): MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), materialize_canonical_learning_run(), MemoryBindingTests, Any, Path, Complete one stable run after automatic plan recall and packet projection. (+22 more)

### Community 6 - "refresh_plan_intake"
Cohesion: 0.07
Nodes (7): _bind_workflow_sources(), Bind workflow source descriptors into the sealed intake authority., Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), HarnessContractTests, LeadTakeoverHandoffTests, Execute the exact queue in one Lead-first degraded lineage.

### Community 7 - "verify_artifact_seal"
Cohesion: 0.06
Nodes (122): expect_digest(), verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., Validate exactly one canonical public memory artifact kind., Bind a process-local validation result to sealed bytes and exact context., _remember_validated_artifact(), _validate_candidates() (+114 more)

### Community 8 - "plan_fixture"
Cohesion: 0.04
Nodes (39): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, cms_publish_trace_fixture(), plan_fixture(), Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), remediation_plan_fixture() (+31 more)

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "validation.py"
Cohesion: 0.13
Nodes (43): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+35 more)

### Community 11 - "render_ticket"
Cohesion: 0.19
Nodes (21): descendants(), JiraFormattingTests, Any, _blocks(), document(), heading(), _inline(), items() (+13 more)

### Community 12 - "cli/__init__.py"
Cohesion: 0.21
Nodes (16): advance_run(), _local_arguments(), Any, Path, Amortize CLI startup across canonical, local Lead bookkeeping commands. Every…, Allow only native-emitted local commands, with all paths in this run., dispatch(), main() (+8 more)

### Community 13 - "has_secret"
Cohesion: 0.16
Nodes (31): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+23 more)

### Community 14 - "feedback_comparison.py"
Cohesion: 0.19
Nodes (25): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+17 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "ModelRoutingContractTests"
Cohesion: 0.22
Nodes (3): capability_block(), escalate_first_assignment(), ModelRoutingContractTests

### Community 17 - "WorkerTurnController"
Cohesion: 0.17
Nodes (11): Any, Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., One durable browser binding used by an assignment-local action loop., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local., WorkerLoopResult (+3 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "validate_orchestration_state"
Cohesion: 0.17
Nodes (26): Bind successful attach/create proof to setup coordinates and roster authority., Validate and rederive a sealed bootstrap decision., Rebind a persisted decision to its observation and orchestration setup., validate_browser_bootstrap_authority(), validate_browser_bootstrap_bindings(), validate_browser_bootstrap_decision(), _deferred_recovery_assignment_ids(), Any (+18 more)

### Community 21 - "seal_artifact"
Cohesion: 0.12
Nodes (34): Stable schema, status, routing, and safety constants., seal_artifact(), complete_browser_call(), Any, Close packet-compiled browser calls with fenced executor proof., Close the current call and bind the result to its fenced executor., _seal_state(), assignment_lane_authority_projection() (+26 more)

### Community 22 - "browser_bindings.py"
Cohesion: 0.21
Nodes (19): append_browser_binding_attestation(), append_browser_binding_revocation(), Any, datetime, Browser-binding attestations, revocations, and immutable receipt storage., Append one exact open/resume attestation to durable binding history., Close one exact active binding with a confirmed provider revocation., seal_browser_binding_attestation() (+11 more)

### Community 23 - "finalization_learning.py"
Cohesion: 0.17
Nodes (25): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+17 more)

### Community 24 - "single_run_next_action"
Cohesion: 0.26
Nodes (11): Return the sole independently sealed action from a validated batch., single_run_next_action(), enable_learning_workspace(), initialize_run_for_plan(), _agent_packets(), _mapper_required_intake(), MemoryMapperGateTests, _performed_discovery() (+3 more)

### Community 25 - "expect_list"
Cohesion: 0.10
Nodes (45): expect_bool(), expect_list(), Validate one canonical expected or observed browser predicate/value., validate_action_observation(), Any, Structured QA, product, environment, and provider blockers., Validate blocker domains without conflating product and harness failures., validate_blockers() (+37 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.14
Nodes (24): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+16 more)

### Community 28 - "test_performance_telemetry.py"
Cohesion: 0.17
Nodes (17): build_performance_span(), load_performance_spans(), measure_performance_span(), performance_span_path(), _prepare_spans_dir(), Path, Build a completed span whose duration comes only from a monotonic clock., Return the fixed non-authoritative path for one immutable span. (+9 more)

### Community 29 - "test_orchestration_contract.py"
Cohesion: 0.13
Nodes (6): Enforce one assignment, handoff tip, and cleanup identity per lineage., validate_attempt_lineages(), ClaimAndCallTests, OrchestrationFixtures, RecoveryAndReducerTests, ResourceAndStorageTests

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

### Community 34 - "build_run_next_action"
Cohesion: 0.18
Nodes (23): authority_row(), build_run_next_action(), Any, Path, blocked_learning_action(), Any, Path, Terminal learning-failure projection for the canonical run reducer. (+15 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "run_next_remediation.py"
Cohesion: 0.38
Nodes (19): input_action(), _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target() (+11 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+18 more)

### Community 38 - "performance.py"
Cohesion: 0.20
Nodes (26): _assignment_concurrency(), _coordination_rates(), _critical_path(), _delegation_wait(), _distribution(), _execution_mode(), _expect_number(), _expect_rfc3339() (+18 more)

### Community 39 - "fail"
Cohesion: 0.06
Nodes (92): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), validate_cms_case(), expect_id_list(), expect_stable_id(), fail() (+84 more)

### Community 40 - "check.cjs"
Cohesion: 0.15
Nodes (20): fromArgs(), fs, { key: githubRefKey }, { loadPolicy, policyProblems }, main(), path, { repoRoot, walk, slash, digest, hasSymlinkComponent }, { spawnSync } (+12 more)

### Community 41 - "github_attachments.py"
Cohesion: 0.20
Nodes (22): append_screenshots(), image_receipts(), image_reference(), marker(), Any, Path, Exact GitHub screenshot references, staging, and saved-body receipts., saved_assets() (+14 more)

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

### Community 46 - "expect_object"
Cohesion: 0.11
Nodes (34): expect_object(), Require an exact, unambiguous logical identity from the fixed roster., Require an exact fixed-roster identity and deterministic task slot label., validate_agent_identity(), validate_assignment_identity(), bind_browser_session_alias(), Any, Canonical executor-local browser alias binding. (+26 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.32
Nodes (4): node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "read_json"
Cohesion: 0.11
Nodes (50): _merge(), _validate(), _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable() (+42 more)

### Community 50 - "JiraApi"
Cohesion: 0.11
Nodes (22): FakeJira, JiraApiTransportTests, ResponseOpener, issue_destination(), JiraApi, JiraApiError, NoRedirect, numeric_id() (+14 more)

### Community 51 - "feedback.py"
Cohesion: 0.08
Nodes (48): memory_delivery_bindings(), memory_delivery_receipts_digest(), packet_rows(), project_memory_delivery(), Any, Deterministic specialist memory delivery projection and validation., Project one assignment's compact, binding-aware memory envelope., Normalize the persisted specialist packet set without inventing rows. (+40 more)

### Community 52 - "build_parser"
Cohesion: 0.32
Nodes (17): ArgumentParser, _add_action_authority_arguments(), _add_action_parsers(), add_common_input(), _add_finalization_authority_arguments(), add_github_parsers(), add_jira_parsers(), _add_ledger_arguments() (+9 more)

### Community 53 - "run_finalization.py"
Cohesion: 0.11
Nodes (38): _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition., _review_candidate_ids(), build_console_annotations() (+30 more)

### Community 55 - "finalization.py"
Cohesion: 0.15
Nodes (25): _derive_outcome(), finalize_run(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting., _summarize_coverage(), _summarize_remediation(), _summarize_tickets_findings_cleanup() (+17 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 59 - "benchmark.py"
Cohesion: 0.29
Nodes (17): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+9 more)

### Community 60 - "validate_browser_resources"
Cohesion: 0.15
Nodes (17): derive_assignment_lock_keys(), Any, Validate stable resource IDs and exact browser/tab coordinates., Return canonical lock keys for one validated assignment binding., Recompute the knowledge DAG without coupling it to resource-lock waves., Reject concurrent assignments that share tab, auth, record, or namespace state., validate_browser_resources(), _validate_knowledge_waves() (+9 more)

### Community 61 - "test_memory_review_cli_v2.py"
Cohesion: 0.25
Nodes (10): MemoryDoctorAuthorityV2Tests, _approval(), _invoke(), MemoryReviewCliV2Tests, Any, Path, _read(), _review_mutation_bytes() (+2 more)

### Community 62 - "DeliveryGateTests"
Cohesion: 0.16
Nodes (8): collect(), layer(), main(), Path, Partition one stable flat suite without overlap or omission., shard(), DeliveryGateTests, TestSuite

### Community 63 - "test_orchestration_knowledge_gate.py"
Cohesion: 0.06
Nodes (50): advance_browser_claim(), Advance one explicit claim/release handshake transition., attachment_lease_observation(), attest_fixture_browser_binding(), bootstrap_decision(), bootstrap_decision_for_setup(), browser_binding_attestation(), browser_binding_revocation() (+42 more)

### Community 66 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.18
Nodes (25): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+17 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.24
Nodes (12): allowedOrigins, attach(), { chromium }, consoleEvents, execute(), identity(), inScope(), lines (+4 more)

### Community 68 - "load_mapper_packet_authority"
Cohesion: 0.20
Nodes (18): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), build_mapper_validation_receipt() (+10 more)

### Community 70 - "memory_commands.py"
Cohesion: 0.22
Nodes (25): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor() (+17 more)

### Community 72 - "IntakeContractTests"
Cohesion: 0.26
Nodes (4): affected_targets(), install_open_intake(), intake_question(), IntakeContractTests

### Community 74 - "configuration.py"
Cohesion: 0.19
Nodes (26): build_learning_session(), build_memory_configuration(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration(), memory_configuration_path() (+18 more)

### Community 76 - "manifest_build.py"
Cohesion: 0.30
Nodes (16): cms_legacy_finding_identity(), required_provider_fields(), tracking_key(), finding_screenshots(), render_jira_fields(), build_manifest(), _build_manifest_entry(), _draft_match_gate() (+8 more)

### Community 77 - "observations.py"
Cohesion: 0.13
Nodes (30): _record_observation(), append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Run-wide, privacy-safe network anomaly capture and Lead reconciliation. The…, Return the correlation-safe fingerprint shared by repeated occurrences. (+22 more)

### Community 78 - "document_digest"
Cohesion: 0.07
Nodes (62): Stable CMS contract and execution entry points., derive_disposition(), document_digest(), evidence_dimension(), finding_key(), summarize_checkpoints(), unique_sorted(), AcceptedHandoffs (+54 more)

### Community 79 - "memory_run_finalization_fixtures.py"
Cohesion: 0.05
Nodes (46): build_memory_feedback(), Derive every feedback field from persisted delivery and run authority., build_learning_trace(), build_persisted_learning_trace(), _fixed_target(), load_persisted_mapper_validation(), project_target_agents(), Any (+38 more)

### Community 80 - "intake.py"
Cohesion: 0.11
Nodes (29): _bind_intake(), _mapper_packet(), build_assignment_identity(), Project a unique task identity for one fixed-roster assignment slot., _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization. (+21 more)

### Community 81 - "test_run_next_delivery_tail.py"
Cohesion: 0.41
Nodes (8): _failed_handoff(), _fixed_handoff(), _ledger(), Path, _run_directory(), RunNextDeliveryTailTests, _selection(), _ticket_results()

### Community 82 - "claims.py"
Cohesion: 0.17
Nodes (20): _normalized_origin(), Any, Single-owner browser-tab claims with explicit fencing and access proof., Validate the global claim chain and return historical/current claim state., Validate read-only proof that the exact claimed tab is accessible., _require_binding(), _transition_claim(), validate_accessibility_snapshot() (+12 more)

### Community 83 - "canonical_json"
Cohesion: 0.10
Nodes (42): agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run() (+34 more)

### Community 84 - "doctor_retention.py"
Cohesion: 0.43
Nodes (16): _check(), _console_authority(), diagnose_retention(), _exists(), _output_state(), Any, Path, Artifact-derived retention and review state for ``memory-doctor``. (+8 more)

### Community 86 - "test_worker_turn.py"
Cohesion: 0.21
Nodes (11): Barrier, _assignment(), _controller(), FailingOpenAdapter, FailingResumeAdapter, FakeAdapter, _resource(), _state() (+3 more)

### Community 87 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 88 - ".initialize_run"
Cohesion: 0.29
Nodes (6): allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe()

### Community 89 - "doctor.py"
Cohesion: 0.45
Nodes (13): _canonical_read(), diagnose_memory(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state(), _presence(), Any (+5 more)

### Community 92 - "BrowserCapabilityCache"
Cohesion: 0.14
Nodes (10): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+2 more)

### Community 94 - "load_finalization_recall"
Cohesion: 0.34
Nodes (15): _artifact_path(), _encoded_json(), load_finalization_delivery(), load_finalization_recall(), persist_finalization_artifacts(), Any, Path, Validate immutable run inputs before any catalog mutation. (+7 more)

### Community 95 - "expect_keys"
Cohesion: 0.06
Nodes (115): canonical_text(), canonical_ticket_target(), derive_checkpoint_disposition(), expect_enum(), expect_keys(), expect_shell_safe_argument(), expect_string(), expect_string_list() (+107 more)

### Community 96 - "HarnessError"
Cohesion: 0.07
Nodes (56): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+48 more)

### Community 97 - "mapper_execution.py"
Cohesion: 0.14
Nodes (25): build_mapper_memory_probe_result(), build_mapper_memory_projection(), _compile_record_probes(), _delivery(), _memory_status(), _packet_probes(), project_mapper_memory_receipts(), Any (+17 more)

### Community 98 - "orchestration/__init__.py"
Cohesion: 0.22
Nodes (12): Deterministic browser ownership, recovery, and run orchestration contracts., _allocation_map(), derive_assignment_execution_modes(), derive_specialist_capacity(), Any, Global-CAS scheduling for deterministic, conflict-free assignment lanes., Reserve one deterministic maximal independent set in a snapshot copy. The…, Derive a mode independently for every pending assignment. A retained bootstrap… (+4 more)

### Community 99 - "test_peer_learning_v2.py"
Cohesion: 0.26
Nodes (7): ConsoleLearningV2Tests, observations(), selection(), learning_plan(), learning_session(), peer_authority(), PeerLearningV2Tests

### Community 100 - "run_cli"
Cohesion: 0.06
Nodes (31): bootstrap_observation(), Path, Any, Path, Shared batch-aware run-next CLI assertions for split test modules., Validate the one JSON-line envelope emitted by the run-next CLI., RunNextCliTestCase, validate_cli_run_next_batch() (+23 more)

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
Cohesion: 0.43
Nodes (7): _benchmark(), Any, Emit, CLI handlers for explicitly non-authoritative performance telemetry., _record_span(), _reuse_summary(), _summary()

### Community 108 - "test_execution_simplification_e2e.py"
Cohesion: 0.05
Nodes (43): RuntimeError, author(), main(), Path, _load_skill_version(), Read the installable skill version from its single package authority., Path, reuse_summary() (+35 more)

### Community 109 - "build_run_next_batch"
Cohesion: 0.27
Nodes (8): _action_order(), build_run_next_batch(), Any, Wrap independently sealed actions in one deterministic public envelope., _snapshot_digest(), action(), assignment(), RunNextBatchTests

### Community 110 - "compile_reuse_input"
Cohesion: 0.19
Nodes (7): compile_reuse_input(), prepare_reuse_plan(), Path, Called before plan compilation; receipt is persisted only after all gates., Resolve whole workflows or individual steps; leave all coverage untouched., validated_reuse_receipt(), WorkflowReuseTests

### Community 113 - "candidates.py"
Cohesion: 0.16
Nodes (32): _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates(), _finding_is_promotable() (+24 more)

### Community 114 - "jira.py"
Cohesion: 0.13
Nodes (25): field_format(), jira_issue_identity(), jira_readback_fields(), jira_required_fields(), jira_site(), jira_summary_query(), metadata_index(), _numeric_id() (+17 more)

### Community 115 - "orchestration/workflow.py"
Cohesion: 0.13
Nodes (32): append_browser_attachment_lease(), _assignment_map(), attachment_lease_input_path(), attachment_lease_status(), _build_lease(), _current_context(), _expected_executor(), next_attachment_lease_sequence() (+24 more)

### Community 116 - "GitHubScreenshotsTests"
Cohesion: 0.15
Nodes (4): FakeGitHub, GitHubScreenshotsTests, Path, A saved remote model: writes replace local refs exactly as gh does.

### Community 118 - "validate_browser_call_sidecars"
Cohesion: 0.10
Nodes (22): Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_sidecars(), derive_handoff_execution_proof(), Any, Return the exact latest completed fenced segment authorized to hand off., Derive exact queue/action/result authority for one released handoff tip., Enforce one same-worker access probe, then freshly claimed Lead takeover. The…, _requires_lead_fallback() (+14 more)

### Community 119 - "cms_plan_fixture"
Cohesion: 0.17
Nodes (4): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, profile_plan()

### Community 120 - "operations.py"
Cohesion: 0.21
Nodes (16): _approval_map(), forget_memory(), inspect_memory(), _merged_record(), plan_memory_promotion(), promote_memory(), prune_memory(), Any (+8 more)

### Community 121 - "run_next_delivery.py"
Cohesion: 0.35
Nodes (16): command_action(), ledger_flags(), _load_review_selection(), Any, Authority, Path, Deterministic ticket preparation and delivery stages for ``run-next``., Require an exact, complete tracker scan before an auto manifest. (+8 more)

### Community 122 - "build_agent_identity"
Cohesion: 0.25
Nodes (27): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., input_schema(), active_assignment_action(), _assignment_lane(), assignment_projection() (+19 more)

### Community 123 - "browser.py"
Cohesion: 0.19
Nodes (19): Any, Validate exact after/before binding and state-specific proof., validate_browser_call_after(), assess_authorized_intermediate(), _call_timestamp(), _claim_for_call(), _intermediate_mismatch_reason(), _origin() (+11 more)

### Community 124 - "action_review.py"
Cohesion: 0.08
Nodes (55): _action_selection(), build_action_selection_from_input(), build_developer_action_review(), build_intake_action_selection(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections. (+47 more)

### Community 125 - "manifest.py"
Cohesion: 0.18
Nodes (21): jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract., Ticket gates, rendering, manifests, recording, and summaries., Provider-independent draft readiness; delivery never controls QA results., display_json_value(), _fix_source() (+13 more)

### Community 126 - "_validate_test_state"
Cohesion: 0.38
Nodes (7): Event, Queue, _assignments(), _initial_state(), _mutate_worker(), OrchestrationStateStoreTests, _validate_test_state()

### Community 127 - "validate_orchestration_summary"
Cohesion: 0.23
Nodes (12): derive_independent_verdicts(), Any, Independent product, QA-orchestration, and completion verdict projection., Add one deterministic finalization blocker without weakening validation., Add deterministic finalization blockers without collapsing their domains., Project canonical ledger rows into the orchestration verdict reducer., with_orchestration_blocker(), with_orchestration_blockers() (+4 more)

### Community 128 - "review_transaction.py"
Cohesion: 0.29
Nodes (13): build_memory_review_queue(), Bind review-required held outcomes to exact post-promotion authority., _approved_candidates(), _authority_digests(), build_review_transaction(), _promotion_approval(), Any, Path (+5 more)

### Community 129 - "read_regular"
Cohesion: 0.38
Nodes (13): bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer(), handoffs_by_assignment(), load_network_authority(), load_packets(), Any, Path (+5 more)

### Community 130 - "BrowserBindingStore"
Cohesion: 0.40
Nodes (4): BrowserBindingStore, Path, PathLike, Immutable, non-secret materialization of provider binding receipts.

### Community 131 - "peer_classification.py"
Cohesion: 0.36
Nodes (11): _checkpoint_action(), _classified_event(), _console_events(), _execution_evidence(), _network_events(), Any, Machine-classified console and network inputs for peer-wave learning., Emit only machine-classified unresolved observations from a handoff. (+3 more)

### Community 133 - "expect_int"
Cohesion: 0.18
Nodes (25): expect_int(), Exact browser-result projections consumed by specialist handoffs., Validate one lossless projection of a persisted compiled-action result., Require a checkpoint to equal its ordered persisted browser results., validate_action_result_projection(), validate_checkpoint_execution_projection(), aggregate_memory_payload(), project_memory_record_for_delivery() (+17 more)

### Community 134 - "run_next_bootstrap.py"
Cohesion: 0.42
Nodes (8): orchestration_start_action(), _preflight_command(), _present(), Any, Path, Deterministic pre-orchestration bootstrap actions for ``run-next``., Return the one exact setup, preflight, or initialization action., _setup_input_action()

### Community 138 - "Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?, Source Nodes

## Knowledge Gaps
- **137 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+132 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **22 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `read_regular`, `peer_classification.py`, `run_next.py`, `expect_int`, `test_jira_attachments.py`, `verify_artifact_seal`, `validation.py`, `cli/__init__.py`, `has_secret`, `feedback_comparison.py`, `validate_orchestration_state`, `seal_artifact`, `browser_bindings.py`, `expect_list`, `test_performance_telemetry.py`, `test_orchestration_contract.py`, `build_run_next_action`, `run_next_remediation.py`, `performance.py`, `github_attachments.py`, `expect_object`, `read_json`, `feedback.py`, `finalization.py`, `benchmark.py`, `validate_browser_resources`, `test_orchestration_knowledge_gate.py`, `load_mapper_packet_authority`, `manifest_build.py`, `observations.py`, `document_digest`, `intake.py`, `claims.py`, `canonical_json`, `doctor.py`, `expect_keys`, `HarnessError`, `mapper_execution.py`, `orchestration/__init__.py`, `build_result_handoff`, `build_run_next_batch`, `compile_reuse_input`, `candidates.py`, `jira.py`, `orchestration/workflow.py`, `validate_browser_call_sidecars`, `run_next_delivery.py`, `build_agent_identity`, `browser.py`, `action_review.py`, `manifest.py`, `validate_orchestration_summary`?**
  _High betweenness centrality (0.147) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `review_transaction.py`, `lifecycle.py`, `BrowserBindingStore`, `read_regular`, `write_json`, `test_jira_attachments.py`, `verify_artifact_seal`, `validation.py`, `cli/__init__.py`, `WorkerTurnController`, `seal_artifact`, `browser_bindings.py`, `finalization_learning.py`, `test_performance_telemetry.py`, `test_orchestration_contract.py`, `MemoryStore`, `fail`, `github_attachments.py`, `expect_object`, `read_json`, `JiraApi`, `feedback.py`, `run_finalization.py`, `finalization.py`, `JiraUploadRecoveryTests`, `test_memory_review_cli_v2.py`, `test_orchestration_knowledge_gate.py`, `load_mapper_packet_authority`, `memory_commands.py`, `configuration.py`, `observations.py`, `document_digest`, `memory_run_finalization_fixtures.py`, `intake.py`, `canonical_json`, `doctor_retention.py`, `.initialize_run`, `doctor.py`, `MemorySanitizationCacheTests`, `.initialize`, `BrowserCapabilityCache`, `load_finalization_recall`, `expect_keys`, `mapper_execution.py`, `run_cli`, `build_result_handoff`, `test_performance_benchmark.py`, `test_execution_simplification_e2e.py`, `build_run_next_batch`, `validate_browser_call_sidecars`, `operations.py`, `action_review.py`, `_validate_test_state`?**
  _High betweenness centrality (0.114) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `lifecycle.py`, `materialize_completed_run`, `CaptureLocatorBindingTests`, `write_json`, `refresh_plan_intake`, `PlanKnowledgeWaveTests`, `feedback_comparison.py`, `ModelRoutingContractTests`, `single_run_next_action`, `PlaywrightCaptureTests`, `test_orchestration_knowledge_gate.py`, `IntakeContractTests`, `._authority`, `document_digest`, `memory_run_finalization_fixtures.py`, `test_run_next_delivery_tail.py`, `canonical_json`, `.initialize_run`, `.initialize`, `test_peer_learning_v2.py`, `run_cli`, `test_execution_simplification_e2e.py`, `compile_reuse_input`, `jira.py`, `GitHubScreenshotsTests`, `cms_plan_fixture`?**
  _High betweenness centrality (0.069) - this node is a cross-community bridge._
- **Are the 36 inferred relationships involving `HarnessError` (e.g. with `AssignmentCompilerTests` and `BrowserBindingContractTests`) actually correct?**
  _`HarnessError` has 36 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _137 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10168350168350168 - nodes in this community are weakly interconnected._
- **Should `materialize_completed_run` be split into smaller, more focused modules?**
  _Cohesion score 0.11836734693877551 - nodes in this community are weakly interconnected._