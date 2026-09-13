# Graph Report - qa-team  (2026-09-13)

## Corpus Check
- 299 files · ~287,403 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3961 nodes · 18478 edges · 128 communities (114 shown, 14 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 526 edges (avg confidence: 0.64)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `10cd7d53`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- lifecycle.py
- materialize_completed_run
- test_jira_attachments.py
- run_cli
- document_digest
- manifest_build.py
- verify_artifact_seal
- scan_fixture
- SetupScriptTests
- finalization.py
- retest.py
- cli/__init__.py
- catalog.py
- feedback_comparison.py
- on-merge-sync.cjs
- refresh_plan_intake
- WorkerTurnController
- audit-plan-candidates.cjs
- playwright_capture.mjs
- validate_plan
- lanes.py
- orchestration/__init__.py
- learning_commands.py
- write_json
- storage.py
- plans.cjs
- wiki-graph.cjs
- test_memory_mapper_gate.py
- test_orchestration_contract.py
- archive-plan.cjs
- viewer.js
- routing.cjs
- HarnessError
- @commitlint/cli
- common.cjs
- knowledge.py
- scripts
- performance.py
- timestamp_value
- check.cjs
- github_attachments.py
- test_harness_architecture.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- run_next_authority.py
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- seal_artifact
- JiraApi
- validate_orchestration_state
- test_memory_delivery_v2.py
- canonical_json
- RetestCaptureBindingTests
- expect_stable_id
- setup.sh
- package.json
- JiraUploadRecoveryTests
- GitHubScreenshotsTests
- test_orchestration_state_store.py
- test_memory_review_cli_v2.py
- DeliveryGateTests
- test_orchestration_cli.py
- routing.js
- validate_skill.py
- learning_loop_e2e_fixtures.py
- playwright_host.mjs
- plan_fixture
- test_run_next_delivery_tail.py
- memory_commands.py
- execution/__init__.py
- validate_serialization_locks
- configuration.py
- ._authority
- ModelRoutingContractTests
- test_observations_action_handoff.py
- ledger.py
- persistence.py
- RuntimeError
- load_mapper_packet_authority
- test_worker_turn.py
- orchestration_commands.py
- summary.py
- cms_plan_fixture
- dates.cjs
- .initialize_run
- validate_run_next_batch
- ActionSelectionRemediationTests
- finalization_learning.py
- agent_summary.py
- ticket_action.py
- expect_keys
- OrchestrationStore
- fail
- run_next_remediation.py
- .initialize
- semantic-release
- @semantic-release/npm
- build_result_handoff
- validate_memory_artifact
- orchestration/workflow.py
- compile_plan_assignments
- planning/templates.py
- BrowserCapabilityCache
- host_executor.py
- @playwright/test
- candidates.py
- jira.py
- rendering.py
- expect_list
- render_ticket
- run_next_delivery.py
- learning_summary.py
- run_next.py
- learning_identity.py
- action_review.py
- build_run_next_action
- run_next_preplan.py
- report_context.py
- console.py
- PlaywrightHostTests
- prepare_browser_run
- run_next_bootstrap.py
- RunNextTailContractTests
- execution_templates.py
- expect_object

## God Nodes (most connected - your core abstractions)
1. `fail()` - 605 edges
2. `expect_object()` - 392 edges
3. `expect_keys()` - 293 edges
4. `expect_stable_id()` - 291 edges
5. `HarnessError` - 277 edges
6. `document_digest()` - 225 edges
7. `expect_string()` - 210 edges
8. `expect_enum()` - 209 edges
9. `canonical_json()` - 207 edges
10. `seal_artifact()` - 204 edges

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

## Communities (128 total, 14 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.14
Nodes (52): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), dispatch() (+44 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.11
Nodes (38): build_unconfigured_learning_session(), _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session() (+30 more)

### Community 2 - "materialize_completed_run"
Cohesion: 0.12
Nodes (22): derive_candidates(), init_memory(), materialize_completed_run(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation., Use the candidate artifact's sealed decision time explicitly. (+14 more)

### Community 3 - "test_jira_attachments.py"
Cohesion: 0.09
Nodes (31): attachment_name(), evidence_description(), main(), No match permits an initial upload; an uncertain upload always requires a new…, Append deterministic filename/caption bullets without changing other rich nodes., Stage only explicitly listed, reviewed images; bind exact bytes before upload., reconcile(), screenshot_bytes() (+23 more)

### Community 4 - "run_cli"
Cohesion: 0.11
Nodes (15): _attestation(), BrowserBindingCliTests, Path, _reserved_specialist(), _schedule(), Run the public Python CLI boundary and decode its JSON-line output., run_cli(), MemoryArtifactContractTests (+7 more)

### Community 5 - "document_digest"
Cohesion: 0.05
Nodes (86): digest(), document_digest(), memory_delivery_bindings(), memory_delivery_receipts_digest(), packet_rows(), project_memory_delivery(), Any, Deterministic specialist memory delivery projection and validation. (+78 more)

### Community 6 - "manifest_build.py"
Cohesion: 0.24
Nodes (19): cms_legacy_finding_identity(), required_provider_fields(), tracking_key(), build_scan_plan(), Any, Deterministic tracker duplicate-scan planning., finding_screenshots(), render_jira_fields() (+11 more)

### Community 7 - "verify_artifact_seal"
Cohesion: 0.06
Nodes (102): canonical_text(), expect_digest(), expect_id_list(), finding_key(), verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., _validate_candidates() (+94 more)

### Community 8 - "scan_fixture"
Cohesion: 0.05
Nodes (4): scan_fixture(), HarnessContractTests, HarnessMergeTicketingTests, HarnessTicketProviderTests

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "finalization.py"
Cohesion: 0.16
Nodes (21): _derive_outcome(), finalize_run(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting., _summarize_coverage(), _summarize_remediation(), _summarize_tickets_findings_cleanup() (+13 more)

### Community 11 - "retest.py"
Cohesion: 0.13
Nodes (34): expect_url(), validate_top(), canonical_http_origin(), CaptureTargetBinding, Any, Path, Playwright capture, evidence, and finding identity validation., Exact build and origin authority for one capture phase. (+26 more)

### Community 12 - "cli/__init__.py"
Cohesion: 0.23
Nodes (21): ArgumentParser, main(), print_json(), Any, Stable command-line entry points., _add_action_authority_arguments(), _add_action_parsers(), add_common_input() (+13 more)

### Community 13 - "catalog.py"
Cohesion: 0.15
Nodes (33): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+25 more)

### Community 14 - "feedback_comparison.py"
Cohesion: 0.19
Nodes (25): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+17 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "refresh_plan_intake"
Cohesion: 0.07
Nodes (9): fixture_plan(), Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), HarnessContractFinalizationTests, LeadTakeoverHandoffTests, Execute the exact queue in one Lead-first degraded lineage., Build one ordinary specialist segment from the compiled queue., assignment_dependencies() (+1 more)

### Community 17 - "WorkerTurnController"
Cohesion: 0.19
Nodes (9): assignment_lane_authority_digest(), Any, Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local., WorkerRecoveryResult (+1 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "validate_plan"
Cohesion: 0.12
Nodes (51): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+43 more)

### Community 21 - "lanes.py"
Cohesion: 0.10
Nodes (36): Close packet-compiled browser calls with fenced executor proof., assignment_lane_authority_projection(), _assignment_rows(), build_assignment_lanes(), _optional_digest(), _optional_stable_id(), Any, Per-assignment orchestration lanes and deterministic ready-set scheduling. (+28 more)

### Community 22 - "orchestration/__init__.py"
Cohesion: 0.15
Nodes (25): append_browser_binding_attestation(), append_browser_binding_revocation(), BrowserBindingStore, Any, datetime, Path, PathLike, Browser-binding attestations, revocations, and immutable receipt storage. (+17 more)

### Community 23 - "learning_commands.py"
Cohesion: 0.16
Nodes (32): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+24 more)

### Community 24 - "write_json"
Cohesion: 0.09
Nodes (34): Real Lead CDP fallback: compiled intent through executed browser proof and…, _bind_workflow_sources(), Bind workflow source descriptors into the sealed intake authority., Compiled assignments preserve expertise/independence without risk-based waits., MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), materialize_canonical_learning_run() (+26 more)

### Community 25 - "storage.py"
Cohesion: 0.20
Nodes (18): build_reference_set_paths(), build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path, Version-neutral on-disk layout for QA run artifacts. (+10 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.14
Nodes (24): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+16 more)

### Community 28 - "test_memory_mapper_gate.py"
Cohesion: 0.22
Nodes (11): enable_learning_workspace(), initialize_run_for_plan(), MemoryCliSurfaceTests, Path, _agent_packets(), _mapper_required_intake(), MemoryMapperGateTests, _performed_discovery() (+3 more)

### Community 29 - "test_orchestration_contract.py"
Cohesion: 0.07
Nodes (27): Validate the pre-call sidecar and reject unfenced operational calls., Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_before(), validate_browser_call_sidecars(), Validate the global claim chain and return historical/current claim state., validate_claim_history(), Any, Enforce one assignment, handoff tip, and cleanup identity per lineage. (+19 more)

### Community 30 - "archive-plan.cjs"
Cohesion: 0.13
Nodes (24): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+16 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.15
Nodes (24): adjacency(), edgeCost(), edgeKey(), edgeType(), EVIDENCE_TYPE_PRIORITY, formatBytes(), formatGithubRef(), formatRoute() (+16 more)

### Community 33 - "HarnessError"
Cohesion: 0.11
Nodes (25): HarnessError, Exception, Expected command failure with a stable machine-readable code., validate_memory_catalog(), Public constants for the browser-QA learning-loop v3 contract., _contradicted_rows(), plan_contradiction_quarantine(), Any (+17 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "knowledge.py"
Cohesion: 0.12
Nodes (22): _claim_requested_event(), _completed_dependency_release_sequence(), Any, Deterministic knowledge-wave claim gating and state lineage validation., Bind a fully validated peer projection to the exact pre-claim state., Cross-check plan-derived locks, claim events, and immutable lineage bindings., validate_peer_claim_authority(), _validate_peer_insight_row() (+14 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+18 more)

### Community 38 - "performance.py"
Cohesion: 0.06
Nodes (72): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+64 more)

### Community 39 - "timestamp_value"
Cohesion: 0.15
Nodes (28): _approval_map(), forget_memory(), _merged_record(), plan_memory_promotion(), promote_memory(), prune_memory(), Any, Catalog promotion, inspection, revocation, and expiry operations. (+20 more)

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

### Community 46 - "run_next_authority.py"
Cohesion: 0.20
Nodes (24): attachment_lease_receipt_path(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer(), handoffs_by_assignment(), load_network_authority(), load_packet_map() (+16 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.19
Nodes (6): BaseHTTPRequestHandler, FixtureHandler, node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "seal_artifact"
Cohesion: 0.16
Nodes (6): seal_artifact(), ExecutionProofPromotionTests, MemoryPersistedRecallGateTests, Path, _read(), MemoryRunFinalizationV2Tests

### Community 50 - "JiraApi"
Cohesion: 0.11
Nodes (22): FakeJira, JiraApiTransportTests, ResponseOpener, issue_destination(), JiraApi, JiraApiError, NoRedirect, numeric_id() (+14 more)

### Community 51 - "validate_orchestration_state"
Cohesion: 0.11
Nodes (35): complete_browser_call(), Any, Close the current call and bind the result to its fenced executor., _seal_state(), Validate sealed consequential-action authorizations by stable ID., validate_authorizations(), _deferred_recovery_assignment_ids(), Any (+27 more)

### Community 52 - "test_memory_delivery_v2.py"
Cohesion: 0.14
Nodes (8): Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), HarnessSecurityFinalizationTests, _match(), _plan(), Any, _selection(), _two_case_functional_assignment()

### Community 53 - "canonical_json"
Cohesion: 0.09
Nodes (58): canonical_json(), console_authority_digest(), Bind the complete validated console source/annotation pair set., build_console_annotations(), build_peer_insights(), Load the peer-wave reducer lazily to avoid planning import cycles., Load the console reducer lazily to avoid planning import cycles., Load the console validator lazily to avoid planning import cycles. (+50 more)

### Community 55 - "expect_stable_id"
Cohesion: 0.18
Nodes (24): _validate_pair(), expect_bool(), expect_stable_id(), Any, Structured QA, product, environment, and provider blockers., Validate blocker domains without conflating product and harness failures., validate_blockers(), _action() (+16 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 58 - "JiraUploadRecoveryTests"
Cohesion: 0.17
Nodes (6): collect(), layer(), main(), Path, JiraUploadRecoveryTests, TestSuite

### Community 59 - "GitHubScreenshotsTests"
Cohesion: 0.15
Nodes (4): FakeGitHub, GitHubScreenshotsTests, Path, A saved remote model: writes replace local refs exactly as gh does.

### Community 60 - "test_orchestration_state_store.py"
Cohesion: 0.33
Nodes (8): Event, Queue, _assignments(), _initial_state(), _mutate_worker(), OrchestrationStateStoreTests, _reserve_transform(), _validate_test_state()

### Community 61 - "test_memory_review_cli_v2.py"
Cohesion: 0.28
Nodes (10): MemoryDoctorAuthorityV2Tests, _approval(), _invoke(), MemoryReviewCliV2Tests, Any, Path, _read(), _review_mutation_bytes() (+2 more)

### Community 63 - "test_orchestration_cli.py"
Cohesion: 0.05
Nodes (61): advance_browser_claim(), Advance one explicit claim/release handshake transition., attachment_lease_observation(), attest_fixture_browser_binding(), bootstrap_decision(), bootstrap_decision_for_setup(), bootstrap_observation(), browser_binding_attestation() (+53 more)

### Community 66 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.16
Nodes (27): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+19 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.24
Nodes (12): allowedOrigins, attach(), { chromium }, consoleEvents, execute(), identity(), inScope(), lines (+4 more)

### Community 68 - "plan_fixture"
Cohesion: 0.07
Nodes (31): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, cms_publish_trace_fixture(), plan_fixture(), remediation_plan_fixture(), bind_handoffs_to_packets_fixture(), capture_index_fixture() (+23 more)

### Community 69 - "test_run_next_delivery_tail.py"
Cohesion: 0.41
Nodes (8): _failed_handoff(), _fixed_handoff(), _ledger(), Path, _run_directory(), RunNextDeliveryTailTests, _selection(), _ticket_results()

### Community 70 - "memory_commands.py"
Cohesion: 0.17
Nodes (31): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor() (+23 more)

### Community 72 - "validate_serialization_locks"
Cohesion: 0.38
Nodes (7): derive_assignment_lock_keys(), Any, Return canonical lock keys for one validated assignment binding., Recompute the knowledge DAG without coupling it to resource-lock waves., Reject concurrent assignments that share tab, auth, record, or namespace state., _validate_knowledge_waves(), validate_serialization_locks()

### Community 74 - "configuration.py"
Cohesion: 0.14
Nodes (41): build_learning_session(), build_memory_configuration(), build_memory_review_queue(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration(), memory_configuration_path() (+33 more)

### Community 76 - "ModelRoutingContractTests"
Cohesion: 0.22
Nodes (3): capability_block(), escalate_first_assignment(), ModelRoutingContractTests

### Community 77 - "test_observations_action_handoff.py"
Cohesion: 0.22
Nodes (15): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_log() (+7 more)

### Community 78 - "ledger.py"
Cohesion: 0.09
Nodes (47): _merge(), derive_disposition(), evidence_dimension(), unique_sorted(), AcceptedHandoffs, handoff_assignment_id(), load_handoff_validation_receipts(), Any (+39 more)

### Community 79 - "persistence.py"
Cohesion: 0.35
Nodes (11): browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path, Immutable persistence boundary for browser-call before/after sidecars., Return the canonical, lineage-scoped path for one call sidecar. (+3 more)

### Community 80 - "RuntimeError"
Cohesion: 0.33
Nodes (3): RuntimeError, _load_skill_version(), Read the installable skill version from its single package authority.

### Community 81 - "load_mapper_packet_authority"
Cohesion: 0.11
Nodes (30): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), build_mapper_validation_receipt() (+22 more)

### Community 82 - "test_worker_turn.py"
Cohesion: 0.20
Nodes (13): Barrier, One durable browser binding used by an assignment-local action loop., WorkerTurn, _assignment(), _controller(), FailingOpenAdapter, FailingResumeAdapter, FakeAdapter (+5 more)

### Community 83 - "orchestration_commands.py"
Cohesion: 0.23
Nodes (23): agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run() (+15 more)

### Community 84 - "summary.py"
Cohesion: 0.38
Nodes (10): _draft_next_action(), _next_action(), Any, Ticket publication result recording and Lead handoff summary., Return deterministic ticket counts and only selected incomplete work., _summarize_finding(), summarize_ticket_completion(), summarize_ticket_handoff() (+2 more)

### Community 85 - "cms_plan_fixture"
Cohesion: 0.10
Nodes (8): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, profile_plan(), affected_targets(), install_open_intake(), intake_question(), IntakeContractTests

### Community 87 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 88 - ".initialize_run"
Cohesion: 0.29
Nodes (6): allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe()

### Community 89 - "validate_run_next_batch"
Cohesion: 0.26
Nodes (10): _action_order(), build_run_next_batch(), Any, Validate one exact run-next batch and every nested action., Wrap independently sealed actions in one deterministic public envelope., _snapshot_digest(), validate_run_next_batch(), action() (+2 more)

### Community 91 - "finalization_learning.py"
Cohesion: 0.16
Nodes (27): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+19 more)

### Community 92 - "agent_summary.py"
Cohesion: 0.48
Nodes (6): _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents()

### Community 93 - "ticket_action.py"
Cohesion: 0.33
Nodes (10): build_ticket_action(), _effective_provider_operation(), _provider_payload(), Any, Canonical per-finding authority emitted immediately before provider work., Build deterministic current-authority proof before a provider call., Rederive one preflight and reject skipped, stale, or substituted bytes., Return the only ticket-action digest valid for each selected key. (+2 more)

### Community 95 - "expect_keys"
Cohesion: 0.07
Nodes (87): canonical_ticket_target(), derive_checkpoint_disposition(), expect_enum(), expect_keys(), expect_shell_safe_argument(), expect_string(), expect_string_list(), has_secret() (+79 more)

### Community 96 - "OrchestrationStore"
Cohesion: 0.13
Nodes (31): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+23 more)

### Community 97 - "fail"
Cohesion: 0.07
Nodes (75): validate_cms_case(), build_assignment_identity(), fail(), Require an exact, unambiguous logical identity from the fixed roster., Project a unique task identity for one fixed-roster assignment slot., Require an exact fixed-roster identity and deterministic task slot label., validate_agent_identity(), validate_assignment_identity() (+67 more)

### Community 99 - "run_next_remediation.py"
Cohesion: 0.22
Nodes (27): _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target(), _pr_manifest_gate() (+19 more)

### Community 103 - "build_result_handoff"
Cohesion: 0.13
Nodes (18): merge_referral_outcomes(), A required child's unresolved or noncritical result cannot become a pass., build_result_handoff(), _coverage(), FindingDisposition, Any, Deterministic, complete human handoff projected from accepted run artifacts., Require a one-to-one disposition for every accepted finding. Readiness is… (+10 more)

### Community 104 - "validate_memory_artifact"
Cohesion: 0.14
Nodes (44): Validate exactly one canonical public memory artifact kind., validate_memory_artifact(), _check(), _console_authority(), diagnose_retention(), _exists(), _output_state(), Any (+36 more)

### Community 105 - "orchestration/workflow.py"
Cohesion: 0.12
Nodes (35): Stable schema, status, routing, and safety constants., append_browser_attachment_lease(), _assignment_map(), attachment_lease_input_path(), attachment_lease_status(), _build_lease(), _current_context(), _expected_executor() (+27 more)

### Community 107 - "compile_plan_assignments"
Cohesion: 0.43
Nodes (4): compile_plan_assignments(), Any, Fill derived routing for intent-only plans; retain explicit historical inputs.…, AssignmentCompilerTests

### Community 109 - "planning/templates.py"
Cohesion: 0.18
Nodes (15): build_intake_template(), Return a sealed, author-editable intake starting shape., build_plan_input_template(), build_plan_template(), Any, Declarative intake and plan starter documents., New-run coverage intent: physical workers and waits are compiler outputs., build_result_template() (+7 more)

### Community 110 - "BrowserCapabilityCache"
Cohesion: 0.14
Nodes (10): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+2 more)

### Community 111 - "host_executor.py"
Cohesion: 0.21
Nodes (12): host_worker_digest(), lead_host_input(), Any, Path, Lead-only CDP authority is derived from real host observations and process…, execute_browser_queue(), HostFailure, _now() (+4 more)

### Community 113 - "candidates.py"
Cohesion: 0.28
Nodes (22): _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates(), _finding_is_promotable() (+14 more)

### Community 114 - "jira.py"
Cohesion: 0.13
Nodes (24): field_format(), jira_issue_identity(), jira_readback_fields(), jira_required_fields(), jira_site(), jira_summary_query(), metadata_index(), _numeric_id() (+16 more)

### Community 116 - "rendering.py"
Cohesion: 0.24
Nodes (16): Provider-independent draft readiness; delivery never controls QA results., display_json_value(), _fix_source(), md_bullets(), md_escape(), md_numbered(), Any, Provider-safe Markdown ticket rendering. (+8 more)

### Community 117 - "expect_list"
Cohesion: 0.07
Nodes (55): Validate a benchmark design without granting it QA authority., _validate_cohort(), validate_performance_benchmark_plan(), expect_int(), expect_list(), Validate one canonical expected or observed browser predicate/value., validate_action_observation(), execution_proof_index() (+47 more)

### Community 118 - "render_ticket"
Cohesion: 0.15
Nodes (26): _blocks(), document(), heading(), _inline(), items(), labeled_items(), main(), markdown() (+18 more)

### Community 120 - "run_next_delivery.py"
Cohesion: 0.35
Nodes (17): command_action(), input_action(), ledger_flags(), _load_review_selection(), Any, Authority, Path, Deterministic ticket preparation and delivery stages for ``run-next``. (+9 more)

### Community 121 - "learning_summary.py"
Cohesion: 0.07
Nodes (46): build_memory_feedback(), Derive every feedback field from persisted delivery and run authority., blocked_memory_learning_summary(), _counts(), disabled_memory_learning_summary(), finalize_memory_learning_summary(), _fixed_target(), _guarded_review_reason_codes() (+38 more)

### Community 122 - "run_next.py"
Cohesion: 0.19
Nodes (22): _advance_referrals(), _all_handoff_authority(), _console_annotation_action(), command_argv(), _feedback_action(), _finalization_argv(), blocked_learning_action(), Any (+14 more)

### Community 123 - "learning_identity.py"
Cohesion: 0.26
Nodes (14): build_learning_trace(), build_persisted_learning_trace(), _fixed_target(), load_persisted_mapper_validation(), project_target_agents(), Any, Roster-bound target identity projections for observable learning., Build cross-role source-to-evidence rows from persisted receipts. (+6 more)

### Community 124 - "action_review.py"
Cohesion: 0.13
Nodes (31): build_action_selection_from_input(), build_developer_action_review(), build_intake_action_selection(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build a digest-bound board whose typed selections cannot drift. (+23 more)

### Community 125 - "build_run_next_action"
Cohesion: 0.23
Nodes (31): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., authority_row(), build_run_next_action(), input_schema(), Any (+23 more)

### Community 126 - "run_next_preplan.py"
Cohesion: 0.37
Nodes (14): validate_mapper_plan_result(), _intake_required(), _load_mapper_packet(), _load_mapper_recall(), _mapper_generation_required(), _mapper_result_required(), _mapper_validation_argv(), _mapper_validation_required() (+6 more)

### Community 127 - "report_context.py"
Cohesion: 0.29
Nodes (13): _action_item(), append_runtime_observation_action_board(), _observation_blocker(), Any, Final-report projection for runtime network observations., Place unresolved network work beside, but outside, FILE/FIX authority., Keep the exact, sanitized state needed to reproduce a network symptom., Require occurrence evidence plus exact finding identity/reproduction proof. (+5 more)

### Community 128 - "console.py"
Cohesion: 0.33
Nodes (11): _active_session(), _annotation(), _candidate_records(), _derive_console_annotations(), _exact_known_noise(), load_console_authorities(), _payload(), Any (+3 more)

### Community 129 - "PlaywrightHostTests"
Cohesion: 0.14
Nodes (6): PlaywrightHost, One concrete JSON-lines process; credentials remain in process memory., BrowserFixture, PlaywrightHostTests, Real Chromium/CDP behavior of the shipped browser host; no synthetic…, A live HTTP + Chromium fixture with actual endpoint, target, version, and…

### Community 131 - "prepare_browser_run"
Cohesion: 0.62
Nodes (3): prepare_browser_run(), now(), RealExecutionSimplificationTests

### Community 132 - "run_next_bootstrap.py"
Cohesion: 0.42
Nodes (8): orchestration_start_action(), _preflight_command(), _present(), Any, Path, Deterministic pre-orchestration bootstrap actions for ``run-next``., Return the one exact setup, preflight, or initialization action., _setup_input_action()

### Community 135 - "execution_templates.py"
Cohesion: 0.60
Nodes (4): build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document.

### Community 136 - "expect_object"
Cohesion: 0.15
Nodes (26): expect_object(), bind_browser_session_alias(), Any, Canonical executor-local browser alias binding., Append one proven executor-local alias to a stable browser identity., _validate_report(), Any, Cross-revision integrity checks for sealed Lead-QA intake artifacts. (+18 more)

## Knowledge Gaps
- **134 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+129 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `console.py`, `test_jira_attachments.py`, `document_digest`, `manifest_build.py`, `verify_artifact_seal`, `expect_object`, `finalization.py`, `retest.py`, `catalog.py`, `feedback_comparison.py`, `validate_plan`, `lanes.py`, `orchestration/__init__.py`, `learning_commands.py`, `storage.py`, `test_orchestration_contract.py`, `HarnessError`, `knowledge.py`, `performance.py`, `github_attachments.py`, `run_next_authority.py`, `validate_orchestration_state`, `expect_stable_id`, `test_orchestration_cli.py`, `memory_commands.py`, `validate_serialization_locks`, `configuration.py`, `test_observations_action_handoff.py`, `ledger.py`, `persistence.py`, `load_mapper_packet_authority`, `orchestration_commands.py`, `validate_run_next_batch`, `ticket_action.py`, `expect_keys`, `OrchestrationStore`, `run_next_remediation.py`, `build_result_handoff`, `validate_memory_artifact`, `orchestration/workflow.py`, `compile_plan_assignments`, `host_executor.py`, `candidates.py`, `jira.py`, `expect_list`, `run_next_delivery.py`, `learning_summary.py`, `run_next.py`, `action_review.py`, `build_run_next_action`, `run_next_preplan.py`, `report_context.py`?**
  _High betweenness centrality (0.147) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `lifecycle.py`, `test_jira_attachments.py`, `run_cli`, `manifest_build.py`, `verify_artifact_seal`, `retest.py`, `cli/__init__.py`, `WorkerTurnController`, `validate_plan`, `orchestration/__init__.py`, `write_json`, `test_orchestration_contract.py`, `performance.py`, `timestamp_value`, `github_attachments.py`, `run_next_authority.py`, `seal_artifact`, `JiraApi`, `validate_orchestration_state`, `canonical_json`, `JiraUploadRecoveryTests`, `test_orchestration_state_store.py`, `test_memory_review_cli_v2.py`, `test_orchestration_cli.py`, `memory_commands.py`, `configuration.py`, `test_observations_action_handoff.py`, `ledger.py`, `load_mapper_packet_authority`, `orchestration_commands.py`, `summary.py`, `.initialize_run`, `validate_run_next_batch`, `finalization_learning.py`, `expect_keys`, `OrchestrationStore`, `fail`, `run_next_remediation.py`, `.initialize`, `build_result_handoff`, `validate_memory_artifact`, `compile_plan_assignments`, `planning/templates.py`, `BrowserCapabilityCache`, `host_executor.py`, `expect_list`, `learning_summary.py`, `learning_identity.py`, `action_review.py`?**
  _High betweenness centrality (0.083) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `lifecycle.py`, `materialize_completed_run`, `run_cli`, `scan_fixture`, `feedback_comparison.py`, `refresh_plan_intake`, `write_json`, `test_memory_mapper_gate.py`, `github_attachments.py`, `test_memory_delivery_v2.py`, `GitHubScreenshotsTests`, `test_orchestration_cli.py`, `test_run_next_delivery_tail.py`, `._authority`, `ModelRoutingContractTests`, `ledger.py`, `cms_plan_fixture`, `.initialize_run`, `.initialize`, `compile_plan_assignments`, `jira.py`, `learning_summary.py`?**
  _High betweenness centrality (0.062) - this node is a cross-community bridge._
- **Are the 35 inferred relationships involving `HarnessError` (e.g. with `AssignmentCompilerTests` and `BrowserBindingContractTests`) actually correct?**
  _`HarnessError` has 35 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _134 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13696715583508037 - nodes in this community are weakly interconnected._
- **Should `lifecycle.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10855094726062468 - nodes in this community are weakly interconnected._