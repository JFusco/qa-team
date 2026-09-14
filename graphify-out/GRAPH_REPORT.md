# Graph Report - qa-team  (2026-09-14)

## Corpus Check
- 309 files · ~293,719 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4071 nodes · 18861 edges · 139 communities (120 shown, 19 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 535 edges (avg confidence: 0.64)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `fdc842e7`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- lifecycle.py
- materialize_completed_run
- test_jira_attachments.py
- RunNextCliTestCase
- write_json
- HarnessContractTests
- document_digest
- merge_run_fixture
- SetupScriptTests
- HarnessError
- render_ticket
- cli/__init__.py
- expect_list
- feedback_comparison.py
- on-merge-sync.cjs
- plan_fixture
- WorkerTurnController
- audit-plan-candidates.cjs
- playwright_capture.mjs
- validate_orchestration_state
- orchestration/__init__.py
- browser_bindings.py
- finalization_learning.py
- single_run_next_action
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
- reducer.py
- scripts
- performance.py
- expect_stable_id
- check.cjs
- github_attachments.py
- test_harness_architecture.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- orchestration/workflow.py
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- learning_commands.py
- JiraApi
- routing.py
- build_parser
- run_finalization.py
- RetestCaptureBindingTests
- finalization.py
- setup.sh
- package.json
- JiraUploadRecoveryTests
- benchmark.py
- seal_artifact
- test_memory_review_cli_v2.py
- DeliveryGateTests
- test_orchestration_cli.py
- routing.js
- validate_skill.py
- learning_loop_e2e_fixtures.py
- playwright_host.mjs
- handoff_fixture
- ticket_action.py
- memory_commands.py
- execution/__init__.py
- HarnessSecurityFinalizationTests
- enable_memory
- ._authority
- manifest_build.py
- observations.py
- storage.py
- learning_identity.py
- core.py
- test_run_next_delivery_tail.py
- claims.py
- orchestration_commands.py
- doctor_retention.py
- ActionSelectionRemediationTests
- test_worker_turn.py
- dates.cjs
- test_browser_bootstrap.py
- doctor.py
- MemorySanitizationCacheTests
- .initialize
- BrowserCapabilityCache
- HarnessTicketProviderTests
- load_finalization_recall
- fail
- validate_plan
- mapper_receipts.py
- action_selection_fixture
- test_peer_learning_v2.py
- run_cli
- semantic-release
- @semantic-release/npm
- build_result_handoff
- materialize_cli_peer_run
- test_performance_benchmark.py
- performance_commands.py
- RunNextAdvanceTests
- compile_plan_assignments
- build_run_next_batch
- compile_reuse_input
- RunNextTailContractTests
- @playwright/test
- candidates.py
- jira_fixture
- attachment_lease.py
- GitHubScreenshotsTests
- SecretScanCacheTests
- test_orchestration_contract.py
- cms_plan_fixture
- test_referral_report.py
- memory_run_finalization_fixtures.py
- run_next.py
- browser.py
- action_review.py
- rendering.py
- test_orchestration_state_store.py
- report_context.py
- console_observations_fixture
- build_finding_readiness
- BrowserBindingStore
- build_developer_action_review
- summary.py
- Any
- agent_summary.py
- plan_contradiction_quarantine
- planning/templates.py
- ._write_immutable
- Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?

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
- `upload()` --calls--> `screenshot_bytes()`  [EXTRACTED]
  skills/jira-ticket-creator/scripts/jira_upload.py → scripts/qa_harness_lib/tickets/jira_attachment_files.py
- `artifact_paths()` --calls--> `verify_staged()`  [EXTRACTED]
  skills/jira-ticket-creator/scripts/jira_upload.py → scripts/qa_harness_lib/tickets/jira_attachment_files.py

## Import Cycles
- None detected.

## Communities (139 total, 19 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.11
Nodes (58): _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), _execute_browser_queue(), _github_action_file(), _github_publish() (+50 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.16
Nodes (34): resolve_workspace_from_run_dir(), _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session() (+26 more)

### Community 2 - "materialize_completed_run"
Cohesion: 0.15
Nodes (22): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation. (+14 more)

### Community 3 - "test_jira_attachments.py"
Cohesion: 0.10
Nodes (30): Ticket targets, validation, rendering, and tracking internals., Any, Path, Bind opt-in Jira screenshots to reviewed QA evidence and delivery receipts., stage_action_screenshots(), validate_action_bundle(), verify_action_screenshots(), Any (+22 more)

### Community 4 - "RunNextCliTestCase"
Cohesion: 0.26
Nodes (6): finish_ux_assignment(), Path, Shared batch-aware run-next CLI assertions for split test modules., RunNextCliTestCase, CanonicalRunNextCoordinationTests, materialize_peer_run()

### Community 5 - "write_json"
Cohesion: 0.13
Nodes (21): Real Lead CDP fallback: compiled intent through executed browser proof and…, Compiled assignments preserve expertise/independence without risk-based waits., MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), MemoryBindingTests, Any, Path (+13 more)

### Community 7 - "document_digest"
Cohesion: 0.05
Nodes (153): _jira_verify(), canonical_json(), canonical_text(), document_digest(), expect_digest(), verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation. (+145 more)

### Community 8 - "merge_run_fixture"
Cohesion: 0.06
Nodes (6): merge_run_fixture(), validation_receipts_fixture(), provider_field_validation_fixture(), scan_fixture(), HarnessContractFinalizationTests, HarnessMergeTicketingTests

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "HarnessError"
Cohesion: 0.07
Nodes (74): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+66 more)

### Community 11 - "render_ticket"
Cohesion: 0.15
Nodes (27): jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract., display_json_value(), descendants(), JiraFormattingTests, Verify deterministic rich-text structure, fact preservation and shared delivery. (+19 more)

### Community 12 - "cli/__init__.py"
Cohesion: 0.21
Nodes (16): advance_run(), _local_arguments(), Any, Path, Amortize CLI startup across canonical, local Lead bookkeeping commands. Every…, Allow only native-emitted local commands, with all paths in this run., dispatch(), main() (+8 more)

### Community 13 - "expect_list"
Cohesion: 0.09
Nodes (57): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+49 more)

### Community 14 - "feedback_comparison.py"
Cohesion: 0.19
Nodes (25): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+17 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "plan_fixture"
Cohesion: 0.07
Nodes (18): _bind_workflow_sources(), plan_fixture(), Bind workflow source descriptors into the sealed intake authority., Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), ExecutionQueueAdversarialTests, affected_targets(), install_open_intake() (+10 more)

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
Cohesion: 0.16
Nodes (24): bind_browser_session_alias(), Any, Canonical executor-local browser alias binding., Append one proven executor-local alias to a stable browser identity., _deferred_recovery_assignment_ids(), Any, Private cross-artifact checks used by the orchestration state contract., Return assignments whose lane proves recovery/fallback is in flight. (+16 more)

### Community 21 - "orchestration/__init__.py"
Cohesion: 0.11
Nodes (35): Deterministic browser ownership, recovery, and run orchestration contracts., assignment_lane_authority_digest(), assignment_lane_authority_projection(), _assignment_rows(), build_assignment_lanes(), _optional_digest(), _optional_stable_id(), Any (+27 more)

### Community 22 - "browser_bindings.py"
Cohesion: 0.16
Nodes (25): append_browser_binding_attestation(), append_browser_binding_revocation(), Any, datetime, Browser-binding attestations, revocations, and immutable receipt storage., Append one exact open/resume attestation to durable binding history., Close one exact active binding with a confirmed provider revocation., seal_browser_binding_attestation() (+17 more)

### Community 23 - "finalization_learning.py"
Cohesion: 0.16
Nodes (27): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+19 more)

### Community 24 - "single_run_next_action"
Cohesion: 0.11
Nodes (22): Return the sole independently sealed action from a validated batch., single_run_next_action(), materialize_canonical_learning_run(), Complete one stable run after automatic plan recall and packet projection., cli_json_bytes(), enable_learning_workspace(), initialize_run_for_plan(), MemoryCliSurfaceTests (+14 more)

### Community 25 - "expect_int"
Cohesion: 0.08
Nodes (47): expect_int(), Require an exact fixed-roster identity and deterministic task slot label., validate_assignment_identity(), Deterministic handoff validation receipts and Lead acceptance., Verify specialist proof against the exact handoff and current authority., validate_handoff_validation_receipt(), Any, Validation of canonical ledger source and takeover attribution. (+39 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.14
Nodes (24): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+16 more)

### Community 28 - "test_performance_telemetry.py"
Cohesion: 0.18
Nodes (15): build_performance_span(), measure_performance_span(), performance_span_path(), _prepare_spans_dir(), Path, Build a completed span whose duration comes only from a monotonic clock., Return the fixed non-authoritative path for one immutable span., Create one span exactly once without changing canonical run artifacts. (+7 more)

### Community 29 - "OrchestrationFixtures"
Cohesion: 0.14
Nodes (6): Validate the pre-call sidecar and reject unfenced operational calls., validate_browser_call_before(), ClaimAndCallTests, OrchestrationFixtures, RecoveryAndReducerTests, ResourceAndStorageTests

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
Cohesion: 0.22
Nodes (8): init_memory_store(), MemoryStore, Any, PathLike, Read catalog and immutable promotion history under one lock., Create an empty generation-zero catalog, or verify an exact existing one., One explicitly selected namespace beneath an absolute memory root., MemoryStorageSecurityTests

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "reducer.py"
Cohesion: 0.26
Nodes (16): Any, Validate blocker domains without conflating product and harness failures., validate_blockers(), _action(), derive_orchestration_verdicts(), Any, Structured blockers, deterministic next actions, and independent verdict axes., Derive product, QA-orchestration, and completion outcomes independently. (+8 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+18 more)

### Community 38 - "performance.py"
Cohesion: 0.20
Nodes (26): _assignment_concurrency(), _coordination_rates(), _critical_path(), _delegation_wait(), _distribution(), _execution_mode(), _expect_number(), _expect_rfc3339() (+18 more)

### Community 39 - "expect_stable_id"
Cohesion: 0.10
Nodes (45): expect_stable_id(), _active_session(), _checkpoint_action(), _checkpoint_action(), _classified_event(), _console_events(), _execution_evidence(), _network_events() (+37 more)

### Community 40 - "check.cjs"
Cohesion: 0.15
Nodes (20): fromArgs(), fs, { key: githubRefKey }, { loadPolicy, policyProblems }, main(), path, { repoRoot, walk, slash, digest, hasSymlinkComponent }, { spawnSync } (+12 more)

### Community 41 - "github_attachments.py"
Cohesion: 0.19
Nodes (23): append_screenshots(), image_receipts(), image_reference(), marker(), Any, Path, Exact GitHub screenshot references, staging, and saved-body receipts., saved_assets() (+15 more)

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

### Community 46 - "orchestration/workflow.py"
Cohesion: 0.12
Nodes (33): Stable schema, status, routing, and safety constants., Require an exact, unambiguous logical identity from the fixed roster., validate_agent_identity(), build_browser_bootstrap_decision(), _derive_capability(), Any, Bounded browser-allocation preflight and deterministic execution-mode policy., Bind successful attach/create proof to setup coordinates and roster authority. (+25 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.19
Nodes (6): BaseHTTPRequestHandler, FixtureHandler, node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "learning_commands.py"
Cohesion: 0.11
Nodes (45): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+37 more)

### Community 50 - "JiraApi"
Cohesion: 0.11
Nodes (23): FakeJira, JiraApiTransportTests, QaApiUploadAuthorizationTests, ResponseOpener, issue_destination(), JiraApi, JiraApiError, NoRedirect (+15 more)

### Community 51 - "routing.py"
Cohesion: 0.12
Nodes (30): memory_delivery_bindings(), memory_delivery_receipts_digest(), packet_rows(), project_memory_delivery(), Any, Deterministic specialist memory delivery projection and validation., Project one assignment's compact, binding-aware memory envelope., Normalize the persisted specialist packet set without inventing rows. (+22 more)

### Community 52 - "build_parser"
Cohesion: 0.32
Nodes (17): ArgumentParser, _add_action_authority_arguments(), _add_action_parsers(), add_common_input(), _add_finalization_authority_arguments(), add_github_parsers(), add_jira_parsers(), _add_ledger_arguments() (+9 more)

### Community 53 - "run_finalization.py"
Cohesion: 0.14
Nodes (31): build_console_annotations(), build_peer_insights(), Load the peer-wave reducer lazily to avoid planning import cycles., Load the console reducer lazily to avoid planning import cycles., Load the console validator lazily to avoid planning import cycles., validate_console_annotations(), _build_transaction(), _candidate_authority() (+23 more)

### Community 55 - "finalization.py"
Cohesion: 0.19
Nodes (18): _derive_outcome(), finalize_run(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting., _summarize_coverage(), _summarize_remediation(), _summarize_tickets_findings_cleanup() (+10 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 59 - "benchmark.py"
Cohesion: 0.24
Nodes (21): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+13 more)

### Community 60 - "seal_artifact"
Cohesion: 0.12
Nodes (26): seal_artifact(), append_browser_attachment_lease(), Seal a state update after a fresh exact live-tab attachment probe., complete_browser_call(), Any, Close packet-compiled browser calls with fenced executor proof., Close the current call and bind the result to its fenced executor., _seal_state() (+18 more)

### Community 61 - "test_memory_review_cli_v2.py"
Cohesion: 0.25
Nodes (10): MemoryDoctorAuthorityV2Tests, _approval(), _invoke(), MemoryReviewCliV2Tests, Any, Path, _read(), _review_mutation_bytes() (+2 more)

### Community 62 - "DeliveryGateTests"
Cohesion: 0.16
Nodes (8): collect(), layer(), main(), Path, Partition one stable flat suite without overlap or omission., shard(), DeliveryGateTests, TestSuite

### Community 63 - "test_orchestration_cli.py"
Cohesion: 0.08
Nodes (48): attachment_lease_observation(), attest_fixture_browser_binding(), bootstrap_decision(), bootstrap_decision_for_setup(), bootstrap_observation(), browser_binding_attestation(), browser_binding_revocation(), lead_attachment_lease_observation() (+40 more)

### Community 66 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.18
Nodes (26): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+18 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.24
Nodes (12): allowedOrigins, attach(), { chromium }, consoleEvents, execute(), identity(), inScope(), lines (+4 more)

### Community 68 - "handoff_fixture"
Cohesion: 0.13
Nodes (17): cms_publish_trace_fixture(), remediation_plan_fixture(), bind_handoffs_to_packets_fixture(), capture_index_fixture(), _handoff_binding(), handoff_fixture(), materialize_capture_index_files(), materialize_handoff_authority_fixture() (+9 more)

### Community 69 - "ticket_action.py"
Cohesion: 0.39
Nodes (8): build_ticket_action(), _effective_provider_operation(), _provider_payload(), Any, Canonical per-finding authority emitted immediately before provider work., Build deterministic current-authority proof before a provider call., Rederive one preflight and reject skipped, stale, or substituted bytes., validate_ticket_action()

### Community 70 - "memory_commands.py"
Cohesion: 0.13
Nodes (38): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor() (+30 more)

### Community 72 - "HarnessSecurityFinalizationTests"
Cohesion: 0.13
Nodes (5): Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), checkpoint_result_fixture(), Build one typed no-orchestration checkpoint projection for unit fixtures., HarnessSecurityFinalizationTests

### Community 74 - "enable_memory"
Cohesion: 0.19
Nodes (24): build_learning_session(), build_memory_configuration(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration(), memory_configuration_path() (+16 more)

### Community 76 - "manifest_build.py"
Cohesion: 0.21
Nodes (21): cms_legacy_finding_identity(), required_provider_fields(), tracking_key(), build_scan_plan(), Any, Deterministic tracker duplicate-scan planning., finding_screenshots(), jira_summary_query() (+13 more)

### Community 77 - "observations.py"
Cohesion: 0.20
Nodes (19): _record_observation(), append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Run-wide, privacy-safe network anomaly capture and Lead reconciliation. The…, Return the correlation-safe fingerprint shared by repeated occurrences. (+11 more)

### Community 78 - "storage.py"
Cohesion: 0.08
Nodes (48): Path, CLI persistence boundary for the structured Workflow Mapper result., _validated_run_dir(), AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., _merge_findings(), _merge_handoff_content(), merge_run() (+40 more)

### Community 79 - "learning_identity.py"
Cohesion: 0.10
Nodes (33): build_learning_trace(), build_persisted_learning_trace(), _fixed_target(), load_persisted_mapper_validation(), project_target_agents(), Any, Roster-bound target identity projections for observable learning., Build cross-role source-to-evidence rows from persisted receipts. (+25 more)

### Community 80 - "core.py"
Cohesion: 0.06
Nodes (50): build_assignment_identity(), canonical_ticket_target(), derive_disposition(), digest(), evidence_dimension(), finding_key(), Shared constants, deterministic serialization, and validation primitives., Project a unique task identity for one fixed-roster assignment slot. (+42 more)

### Community 81 - "test_run_next_delivery_tail.py"
Cohesion: 0.41
Nodes (8): _failed_handoff(), _fixed_handoff(), _ledger(), Path, _run_directory(), RunNextDeliveryTailTests, _selection(), _ticket_results()

### Community 82 - "claims.py"
Cohesion: 0.19
Nodes (15): _normalized_origin(), Any, Single-owner browser-tab claims with explicit fencing and access proof., Validate the global claim chain and return historical/current claim state., Validate read-only proof that the exact claimed tab is accessible., _require_binding(), _transition_claim(), validate_accessibility_snapshot() (+7 more)

### Community 83 - "orchestration_commands.py"
Cohesion: 0.13
Nodes (38): Any, Emit, Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight() (+30 more)

### Community 84 - "doctor_retention.py"
Cohesion: 0.43
Nodes (16): _check(), _console_authority(), diagnose_retention(), _exists(), _output_state(), Any, Path, Artifact-derived retention and review state for ``memory-doctor``. (+8 more)

### Community 86 - "test_worker_turn.py"
Cohesion: 0.21
Nodes (11): Barrier, _assignment(), _controller(), FailingOpenAdapter, FailingResumeAdapter, FakeAdapter, _resource(), _state() (+3 more)

### Community 87 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 88 - "test_browser_bootstrap.py"
Cohesion: 0.29
Nodes (6): allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe()

### Community 89 - "doctor.py"
Cohesion: 0.37
Nodes (14): _canonical_read(), diagnose_memory(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state(), _presence(), Any (+6 more)

### Community 92 - "BrowserCapabilityCache"
Cohesion: 0.13
Nodes (12): Protocol, browser_capability_cache_key(), BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority. (+4 more)

### Community 94 - "load_finalization_recall"
Cohesion: 0.34
Nodes (15): _artifact_path(), _encoded_json(), load_finalization_delivery(), load_finalization_recall(), persist_finalization_artifacts(), Any, Path, Validate immutable run inputs before any catalog mutation. (+7 more)

### Community 95 - "fail"
Cohesion: 0.06
Nodes (162): _validate_exact_coordinates(), _cross_validate_coordinates(), project_cms_contract(), Any, CMS authoring contract and specialist-packet projection., _validate_actors(), validate_cms_case(), validate_cms_contract() (+154 more)

### Community 96 - "validate_plan"
Cohesion: 0.11
Nodes (40): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+32 more)

### Community 97 - "mapper_receipts.py"
Cohesion: 0.13
Nodes (29): build_mapper_memory_probe_result(), build_mapper_memory_projection(), _compile_record_probes(), _delivery(), _memory_status(), _packet_probes(), project_mapper_memory_receipts(), Any (+21 more)

### Community 98 - "action_selection_fixture"
Cohesion: 0.24
Nodes (3): action_selection_fixture(), Build a digest-bound selection from the public typed input contract., TicketActionPreflightTests

### Community 99 - "test_peer_learning_v2.py"
Cohesion: 0.26
Nodes (7): ConsoleLearningV2Tests, observations(), selection(), learning_plan(), learning_session(), peer_authority(), PeerLearningV2Tests

### Community 100 - "run_cli"
Cohesion: 0.09
Nodes (19): attachment_lease_input_path(), Path, Project the canonical append-only input path for the next live-tab probe., _attestation(), BrowserBindingCliTests, _complete_assignment(), Path, _reserved_specialist() (+11 more)

### Community 103 - "build_result_handoff"
Cohesion: 0.20
Nodes (12): build_result_handoff(), _coverage(), FindingDisposition, Any, Deterministic, complete human handoff projected from accepted run artifacts., Require a one-to-one disposition for every accepted finding. Readiness is…, render_result_handoff(), _screenshot_delivery() (+4 more)

### Community 104 - "materialize_cli_peer_run"
Cohesion: 0.51
Nodes (4): learning_session(), materialize_cli_peer_run(), OrchestrationKnowledgeGateCliTests, Path

### Community 105 - "test_performance_benchmark.py"
Cohesion: 0.38
Nodes (6): benchmark_plan(), benchmark_spans(), multi_role_spans(), pair_fixture(), PerformanceBenchmarkTests, single_role_spans()

### Community 106 - "performance_commands.py"
Cohesion: 0.36
Nodes (9): _benchmark(), Any, Emit, CLI handlers for explicitly non-authoritative performance telemetry., _record_span(), _reuse_summary(), _summary(), load_performance_spans() (+1 more)

### Community 108 - "compile_plan_assignments"
Cohesion: 0.07
Nodes (23): RuntimeError, author(), main(), Path, _load_skill_version(), Read the installable skill version from its single package authority., Path, reuse_summary() (+15 more)

### Community 109 - "build_run_next_batch"
Cohesion: 0.27
Nodes (8): _action_order(), build_run_next_batch(), Any, Wrap independently sealed actions in one deterministic public envelope., _snapshot_digest(), action(), assignment(), RunNextBatchTests

### Community 110 - "compile_reuse_input"
Cohesion: 0.21
Nodes (7): compile_reuse_input(), prepare_reuse_plan(), Path, Called before plan compilation; receipt is persisted only after all gates., Resolve whole workflows or individual steps; leave all coverage untouched., validated_reuse_receipt(), WorkflowReuseTests

### Community 113 - "candidates.py"
Cohesion: 0.08
Nodes (37): _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates(), _finding_is_promotable() (+29 more)

### Community 114 - "jira_fixture"
Cohesion: 0.15
Nodes (10): jira_readback_fields(), parse_jira_url(), Resolve exported, complete connector metadata without making network calls., Project expanded Jira identity/option objects onto the written value shape., Extract only explicit URL coordinates; metadata resolves their authority., resolve_jira_target(), jira_fixture(), jira_metadata() (+2 more)

### Community 115 - "attachment_lease.py"
Cohesion: 0.24
Nodes (20): _assignment_map(), attachment_lease_status(), _build_lease(), _current_context(), _expected_executor(), next_attachment_lease_sequence(), Any, Short-lived adapter attestations for exact browser-tab attachment. (+12 more)

### Community 116 - "GitHubScreenshotsTests"
Cohesion: 0.15
Nodes (4): FakeGitHub, GitHubScreenshotsTests, Path, A saved remote model: writes replace local refs exactly as gh does.

### Community 118 - "test_orchestration_contract.py"
Cohesion: 0.14
Nodes (14): Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_sidecars(), Enforce one assignment, handoff tip, and cleanup identity per lineage., Enforce one same-worker access probe, then freshly claimed Lead takeover. The…, validate_attempt_lineages(), validate_recovery_policy(), build_orchestration_summary(), Reduce current run state to exactly one ordered, executable next action. (+6 more)

### Community 119 - "cms_plan_fixture"
Cohesion: 0.18
Nodes (5): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, passing_cms_handoff(), profile_plan()

### Community 120 - "test_referral_report.py"
Cohesion: 0.22
Nodes (10): append_referral_coverage(), merge_referral_outcomes(), Any, Project accepted referral completion without hiding child coverage or cleanup., Parent findings already include child candidates through canonical merge., A required child's unresolved or noncritical result cannot become a pass., referral_gaps(), completed_child() (+2 more)

### Community 121 - "memory_run_finalization_fixtures.py"
Cohesion: 0.13
Nodes (21): build_memory_feedback(), Any, Derive every feedback field from persisted delivery and run authority., AuthorityHandoffs, orchestration_state_fixture(), Reduce bound fixture handoffs through canonical risk-derived waves., canonical_delivery_authority(), finalize_prepared_run() (+13 more)

### Community 122 - "run_next.py"
Cohesion: 0.05
Nodes (140): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., _advance_referrals(), _all_handoff_authority(), attachment_lease_receipt_path(), bind_persisted_attachment_lease_authority() (+132 more)

### Community 123 - "browser.py"
Cohesion: 0.26
Nodes (16): assess_authorized_intermediate(), _call_timestamp(), _claim_for_call(), _intermediate_mismatch_reason(), _origin(), Any, Browser-call sidecars, authorized intermediate states, and live claim gates., Validate sealed consequential-action authorizations by stable ID. (+8 more)

### Community 124 - "action_review.py"
Cohesion: 0.16
Nodes (27): build_action_selection_from_input(), build_intake_action_selection(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build one selection from an exact typed choice artifact., Project an explicit run-wide filing grant onto the current validated findings. (+19 more)

### Community 125 - "rendering.py"
Cohesion: 0.25
Nodes (15): Provider-independent draft readiness; delivery never controls QA results., _fix_source(), md_bullets(), md_escape(), md_numbered(), Any, Provider-safe Markdown ticket rendering., Render the deterministic action board and its exact ticket drafts. (+7 more)

### Community 126 - "test_orchestration_state_store.py"
Cohesion: 0.36
Nodes (7): Event, Queue, _assignments(), _initial_state(), _mutate_worker(), OrchestrationStateStoreTests, _validate_test_state()

### Community 127 - "report_context.py"
Cohesion: 0.29
Nodes (13): _action_item(), append_runtime_observation_action_board(), _observation_blocker(), Any, Final-report projection for runtime network observations., Place unresolved network work beside, but outside, FILE/FIX authority., Keep the exact, sanitized state needed to reproduce a network symptom., Require occurrence evidence plus exact finding identity/reproduction proof. (+5 more)

### Community 128 - "console_observations_fixture"
Cohesion: 0.36
Nodes (4): console_observations_fixture(), ConsoleObservationContractTests, KnownConsoleNoiseLifecycleTests, Path

### Community 129 - "build_finding_readiness"
Cohesion: 0.33
Nodes (4): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, TicketReadinessTests

### Community 130 - "BrowserBindingStore"
Cohesion: 0.40
Nodes (4): BrowserBindingStore, Path, PathLike, Immutable, non-secret materialization of provider binding receipts.

### Community 131 - "build_developer_action_review"
Cohesion: 0.38
Nodes (4): build_developer_action_review(), Build a digest-bound board whose typed selections cannot drift., DeveloperActionTests, minimal_review_inputs()

### Community 132 - "summary.py"
Cohesion: 0.38
Nodes (10): _draft_next_action(), _next_action(), Any, Ticket publication result recording and Lead handoff summary., Return deterministic ticket counts and only selected incomplete work., _summarize_finding(), summarize_ticket_completion(), summarize_ticket_handoff() (+2 more)

### Community 133 - "Any"
Cohesion: 0.47
Nodes (9): Any, _validate_case_variants(), _validate_edge(), _validate_finding(), _validate_flake(), _validate_identity(), validate_memory_payload(), _validate_source() (+1 more)

### Community 134 - "agent_summary.py"
Cohesion: 0.48
Nodes (6): _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents()

### Community 135 - "plan_contradiction_quarantine"
Cohesion: 0.43
Nodes (7): _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition., _review_candidate_ids()

### Community 136 - "planning/templates.py"
Cohesion: 0.16
Nodes (19): build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document., build_intake_template(), Return a sealed, author-editable intake starting shape., build_plan_input_template(), build_plan_template() (+11 more)

### Community 137 - "._write_immutable"
Cohesion: 0.53
Nodes (3): Path, Persist every distinct receipt as immutable source-keyed history., Reject symlinks anywhere below the selected namespace boundary.

### Community 138 - "Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?, Source Nodes

## Knowledge Gaps
- **137 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+132 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `test_jira_attachments.py`, `Any`, `document_digest`, `HarnessError`, `cli/__init__.py`, `expect_list`, `feedback_comparison.py`, `validate_orchestration_state`, `orchestration/__init__.py`, `browser_bindings.py`, `expect_int`, `test_performance_telemetry.py`, `OrchestrationFixtures`, `reducer.py`, `performance.py`, `expect_stable_id`, `github_attachments.py`, `orchestration/workflow.py`, `learning_commands.py`, `routing.py`, `finalization.py`, `benchmark.py`, `seal_artifact`, `ticket_action.py`, `manifest_build.py`, `observations.py`, `storage.py`, `learning_identity.py`, `core.py`, `claims.py`, `orchestration_commands.py`, `doctor.py`, `validate_plan`, `mapper_receipts.py`, `build_result_handoff`, `performance_commands.py`, `compile_plan_assignments`, `build_run_next_batch`, `compile_reuse_input`, `candidates.py`, `jira_fixture`, `attachment_lease.py`, `test_orchestration_contract.py`, `run_next.py`, `browser.py`, `action_review.py`, `report_context.py`?**
  _High betweenness centrality (0.148) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `lifecycle.py`, `BrowserBindingStore`, `test_jira_attachments.py`, `summary.py`, `write_json`, `build_developer_action_review`, `document_digest`, `plan_contradiction_quarantine`, `._write_immutable`, `planning/templates.py`, `cli/__init__.py`, `WorkerTurnController`, `validate_orchestration_state`, `browser_bindings.py`, `finalization_learning.py`, `single_run_next_action`, `expect_int`, `test_performance_telemetry.py`, `OrchestrationFixtures`, `MemoryStore`, `github_attachments.py`, `learning_commands.py`, `JiraApi`, `routing.py`, `run_finalization.py`, `JiraUploadRecoveryTests`, `test_memory_review_cli_v2.py`, `test_orchestration_cli.py`, `memory_commands.py`, `enable_memory`, `manifest_build.py`, `observations.py`, `storage.py`, `learning_identity.py`, `core.py`, `orchestration_commands.py`, `doctor_retention.py`, `test_browser_bootstrap.py`, `doctor.py`, `MemorySanitizationCacheTests`, `.initialize`, `BrowserCapabilityCache`, `load_finalization_recall`, `fail`, `validate_plan`, `run_cli`, `build_result_handoff`, `test_performance_benchmark.py`, `compile_plan_assignments`, `build_run_next_batch`, `candidates.py`, `test_orchestration_contract.py`, `memory_run_finalization_fixtures.py`, `run_next.py`, `test_orchestration_state_store.py`?**
  _High betweenness centrality (0.100) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `console_observations_fixture`, `lifecycle.py`, `materialize_completed_run`, `build_finding_readiness`, `write_json`, `HarnessContractTests`, `merge_run_fixture`, `feedback_comparison.py`, `single_run_next_action`, `github_attachments.py`, `test_orchestration_cli.py`, `learning_loop_e2e_fixtures.py`, `handoff_fixture`, `HarnessSecurityFinalizationTests`, `._authority`, `storage.py`, `learning_identity.py`, `test_run_next_delivery_tail.py`, `test_browser_bootstrap.py`, `.initialize`, `action_selection_fixture`, `test_peer_learning_v2.py`, `run_cli`, `compile_plan_assignments`, `jira_fixture`, `GitHubScreenshotsTests`, `cms_plan_fixture`, `memory_run_finalization_fixtures.py`?**
  _High betweenness centrality (0.076) - this node is a cross-community bridge._
- **Are the 36 inferred relationships involving `HarnessError` (e.g. with `AssignmentCompilerTests` and `BrowserBindingContractTests`) actually correct?**
  _`HarnessError` has 36 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _137 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10855094726062468 - nodes in this community are weakly interconnected._
- **Should `materialize_completed_run` be split into smaller, more focused modules?**
  _Cohesion score 0.1461794019933555 - nodes in this community are weakly interconnected._