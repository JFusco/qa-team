# Graph Report - qa-team-faster-release  (2026-09-13)

## Corpus Check
- 299 files · ~288,436 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3971 nodes · 18529 edges · 126 communities (111 shown, 15 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 526 edges (avg confidence: 0.64)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2c877593`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- lifecycle.py
- materialize_completed_run
- jira_attachments.py
- run_cli
- learning_summary.py
- manifest_build.py
- expect_keys
- HarnessTicketProviderTests
- SetupScriptTests
- expect_string
- timestamp_value
- cli/__init__.py
- catalog.py
- feedback_comparison.py
- on-merge-sync.cjs
- refresh_plan_intake
- WorkerTurnController
- audit-plan-candidates.cjs
- playwright_capture.mjs
- validate_plan
- orchestration/__init__.py
- browser_bindings.py
- learning_commands.py
- write_json
- expect_int
- plans.cjs
- wiki-graph.cjs
- attachment_lease.py
- test_orchestration_contract.py
- archive-plan.cjs
- viewer.js
- routing.cjs
- MemoryStore
- @commitlint/cli
- common.cjs
- expect_stable_id
- scripts
- performance.py
- fail
- check.cjs
- github_attachments.py
- test_harness_architecture.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- build_run_next_action
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- peer.py
- JiraApi
- ._prepared
- run_next_authority.py
- run_finalization.py
- RetestCaptureBindingTests
- reducer.py
- setup.sh
- package.json
- JiraUploadRecoveryTests
- GitHubScreenshotsTests
- finalization.py
- doctor.py
- DeliveryGateTests
- test_memory_cli.py
- routing.js
- validate_skill.py
- learning_loop_e2e_fixtures.py
- playwright_host.mjs
- merge_run_fixture
- test_memory_mapper_gate.py
- memory_commands.py
- execution/__init__.py
- JiraScreenshotFilesTests
- configuration.py
- ._authority
- plan_fixture
- test_observations_action_handoff.py
- canonical_json
- mapper_execution.py
- document_digest
- test_jira_formatting.py
- jira_fixture
- orchestration_commands.py
- retrieval.py
- cms_plan_fixture
- browser_state_commands.py
- dates.cjs
- build_agent_identity
- expect_object
- ActionSelectionRemediationTests
- HarnessError
- storage.py
- run_next_delivery.py
- feedback.py
- expect_enum
- OrchestrationStore
- seal_artifact
- scripts/jira_upload.py
- run_next_remediation.py
- .initialize
- semantic-release
- @semantic-release/npm
- build_result_handoff
- test_learning_trace_roles.py
- mapper_receipts.py
- learning_identity.py
- report_context.py
- peer_classification.py
- build_run_next_batch
- BrowserCapabilityCache
- workflow_promotion_basis
- @playwright/test
- candidates.py
- jira.py
- Any
- rendering.py
- expect_id_list
- render_ticket
- CmsTraceAndCertificationTests
- blocked_learning_action
- _completed_authority
- run_next.py
- action_review.py
- host_executor.py
- intake.py

## God Nodes (most connected - your core abstractions)
1. `fail()` - 605 edges
2. `expect_object()` - 392 edges
3. `expect_keys()` - 293 edges
4. `expect_stable_id()` - 291 edges
5. `HarnessError` - 277 edges
6. `document_digest()` - 226 edges
7. `expect_string()` - 210 edges
8. `expect_enum()` - 209 edges
9. `canonical_json()` - 207 edges
10. `seal_artifact()` - 206 edges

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

## Communities (126 total, 15 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.14
Nodes (53): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _decision_queue(), _developer_action_review() (+45 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.17
Nodes (33): Deterministic, namespace-scoped QA learning-loop primitives. The JSON catalog…, _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session() (+25 more)

### Community 2 - "materialize_completed_run"
Cohesion: 0.13
Nodes (23): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation. (+15 more)

### Community 3 - "jira_attachments.py"
Cohesion: 0.14
Nodes (24): attachment_name(), evidence_description(), main(), No match permits an initial upload; an uncertain upload always requires a new…, Append deterministic filename/caption bullets without changing other rich nodes., Stage only explicitly listed, reviewed images; bind exact bytes before upload., reconcile(), screenshot_bytes() (+16 more)

### Community 4 - "run_cli"
Cohesion: 0.08
Nodes (22): seal_browser_binding_revocation(), Path, Shared batch-aware run-next CLI assertions for split test modules., RunNextCliTestCase, _attestation(), BrowserBindingCliTests, Path, _reserved_specialist() (+14 more)

### Community 5 - "learning_summary.py"
Cohesion: 0.17
Nodes (17): _counts(), disabled_memory_learning_summary(), finalize_memory_learning_summary(), _fixed_target(), _guarded_review_reason_codes(), _mapper_required(), Any, Deterministic cross-role projections for the final learning summary. (+9 more)

### Community 6 - "manifest_build.py"
Cohesion: 0.21
Nodes (22): cms_legacy_finding_identity(), finding_key(), required_provider_fields(), tracking_key(), build_scan_plan(), Any, Deterministic tracker duplicate-scan planning., finding_screenshots() (+14 more)

### Community 7 - "expect_keys"
Cohesion: 0.12
Nodes (64): canonical_text(), expect_digest(), expect_keys(), verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., _validate_candidates(), validate_case_selector() (+56 more)

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "expect_string"
Cohesion: 0.09
Nodes (62): expect_bool(), expect_string(), expect_url(), has_secret(), validate_top(), canonical_http_origin(), CaptureTargetBinding, Any (+54 more)

### Community 11 - "timestamp_value"
Cohesion: 0.15
Nodes (28): _approval_map(), forget_memory(), _merged_record(), plan_memory_promotion(), promote_memory(), prune_memory(), Any, Catalog promotion, inspection, revocation, and expiry operations. (+20 more)

### Community 12 - "cli/__init__.py"
Cohesion: 0.23
Nodes (21): ArgumentParser, main(), print_json(), Any, Stable command-line entry points., _add_action_authority_arguments(), _add_action_parsers(), add_common_input() (+13 more)

### Community 13 - "catalog.py"
Cohesion: 0.14
Nodes (34): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+26 more)

### Community 14 - "feedback_comparison.py"
Cohesion: 0.19
Nodes (25): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+17 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "refresh_plan_intake"
Cohesion: 0.04
Nodes (12): fixture_plan(), Real Lead CDP fallback: compiled intent through executed browser proof and…, _bind_workflow_sources(), Bind workflow source descriptors into the sealed intake authority., Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), Compiled assignments preserve expertise/independence without risk-based waits., HarnessContractFinalizationTests (+4 more)

### Community 17 - "WorkerTurnController"
Cohesion: 0.09
Nodes (24): Barrier, RuntimeError, _load_skill_version(), Read the installable skill version from its single package authority., Any, Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume. (+16 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "validate_plan"
Cohesion: 0.10
Nodes (55): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+47 more)

### Community 21 - "orchestration/__init__.py"
Cohesion: 0.08
Nodes (48): Deterministic browser ownership, recovery, and run orchestration contracts., assignment_lane_authority_digest(), assignment_lane_authority_projection(), _assignment_rows(), build_assignment_lanes(), _optional_digest(), _optional_stable_id(), Any (+40 more)

### Community 22 - "browser_bindings.py"
Cohesion: 0.13
Nodes (23): Stable schema, status, routing, and safety constants., append_browser_binding_attestation(), append_browser_binding_revocation(), BrowserBindingStore, Any, datetime, Path, PathLike (+15 more)

### Community 23 - "learning_commands.py"
Cohesion: 0.11
Nodes (45): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+37 more)

### Community 24 - "write_json"
Cohesion: 0.14
Nodes (21): MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), materialize_canonical_learning_run(), MemoryBindingTests, Any, Path, Complete one stable run after automatic plan recall and packet projection. (+13 more)

### Community 25 - "expect_int"
Cohesion: 0.10
Nodes (41): expect_int(), Validate one canonical expected or observed browser predicate/value., validate_action_observation(), _prepare_handoff(), Any, Validation of canonical ledger source and takeover attribution., Validate packet assignment separately from the actual handoff executor., validate_ledger_sources() (+33 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.14
Nodes (24): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+16 more)

### Community 28 - "attachment_lease.py"
Cohesion: 0.13
Nodes (31): append_browser_attachment_lease(), _assignment_map(), attachment_lease_input_path(), attachment_lease_status(), _build_lease(), _current_context(), _expected_executor(), next_attachment_lease_sequence() (+23 more)

### Community 29 - "test_orchestration_contract.py"
Cohesion: 0.08
Nodes (22): Validate the pre-call sidecar and reject unfenced operational calls., Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_before(), validate_browser_call_sidecars(), Validate the global claim chain and return historical/current claim state., validate_claim_history(), browser_call_sidecar_path(), _call_pair() (+14 more)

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
Cohesion: 0.16
Nodes (12): init_memory_store(), MemoryStore, Any, Path, PathLike, One JSON catalog authority with CAS-safe writes and promotion history., Persist every distinct receipt as immutable source-keyed history., Read catalog and immutable promotion history under one lock. (+4 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "expect_stable_id"
Cohesion: 0.08
Nodes (51): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), expect_stable_id(), validate_expectation_source(), _claim_requested_event(), _completed_dependency_release_sequence() (+43 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+18 more)

### Community 38 - "performance.py"
Cohesion: 0.06
Nodes (72): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+64 more)

### Community 39 - "fail"
Cohesion: 0.14
Nodes (34): fail(), Any, State-specific validation for immutable browser after-sidecars., Validate exact after/before binding and state-specific proof., validate_browser_call_after(), assess_authorized_intermediate(), _call_timestamp(), _claim_for_call() (+26 more)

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
Nodes (19): dotenv, husky, devDependencies, dotenv, husky, @semantic-release/changelog, @semantic-release/commit-analyzer, @semantic-release/git (+11 more)

### Community 46 - "build_run_next_action"
Cohesion: 0.14
Nodes (30): orchestration_start_action(), _preflight_command(), _present(), Any, Path, Deterministic pre-orchestration bootstrap actions for ``run-next``., Return the one exact setup, preflight, or initialization action., _setup_input_action() (+22 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.19
Nodes (6): BaseHTTPRequestHandler, FixtureHandler, node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "peer.py"
Cohesion: 0.16
Nodes (24): _active_session(), build_peer_insights(), _checkpoint_action(), Validate the exact classifier digests embedded in a peer artifact., validate_peer_classification_projection(), _declared_handoff_assignment_id(), _derive_peer_insights(), _event() (+16 more)

### Community 50 - "JiraApi"
Cohesion: 0.13
Nodes (12): FakeJira, JiraApiTransportTests, QaApiUploadAuthorizationTests, ResponseOpener, JiraApi, JiraApiError, NoRedirect, numeric_id() (+4 more)

### Community 51 - "._prepared"
Cohesion: 0.14
Nodes (8): ExecutionProofPromotionTests, MemoryPersistedRecallGateTests, Path, _read(), MemoryPromotionLifecycleTests, Any, Path, MemoryRunFinalizationV2Tests

### Community 52 - "run_next_authority.py"
Cohesion: 0.17
Nodes (26): attachment_lease_receipt_path(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer(), handoffs_by_assignment(), load_network_authority(), load_packet_map() (+18 more)

### Community 53 - "run_finalization.py"
Cohesion: 0.11
Nodes (39): _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition., _review_candidate_ids() (+31 more)

### Community 55 - "reducer.py"
Cohesion: 0.18
Nodes (23): Any, Structured QA, product, environment, and provider blockers., Validate blocker domains without conflating product and harness failures., validate_blockers(), _action(), build_orchestration_summary(), derive_orchestration_verdicts(), Any (+15 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 59 - "GitHubScreenshotsTests"
Cohesion: 0.15
Nodes (4): FakeGitHub, GitHubScreenshotsTests, Path, A saved remote model: writes replace local refs exactly as gh does.

### Community 60 - "finalization.py"
Cohesion: 0.10
Nodes (29): _derive_outcome(), finalize_run(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting., _summarize_coverage(), _summarize_tickets_findings_cleanup(), derive_independent_verdicts() (+21 more)

### Community 61 - "doctor.py"
Cohesion: 0.08
Nodes (49): load_console_authorities(), Path, Load exact run-local console pairs, returning the first missing source., _canonical_read(), diagnose_memory(), _doctor_check(), _encoded_json(), _feedback_state() (+41 more)

### Community 62 - "DeliveryGateTests"
Cohesion: 0.16
Nodes (8): collect(), layer(), main(), Path, Partition one stable flat suite without overlap or omission., shard(), DeliveryGateTests, TestSuite

### Community 63 - "test_memory_cli.py"
Cohesion: 0.06
Nodes (65): advance_browser_claim(), Advance one explicit claim/release handshake transition., Append the next immutable plan-compiled browser action. The caller supplies…, start_browser_call(), attachment_lease_observation(), attest_fixture_browser_binding(), bootstrap_decision(), bootstrap_decision_for_setup() (+57 more)

### Community 66 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.16
Nodes (27): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+19 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.24
Nodes (12): allowedOrigins, attach(), { chromium }, consoleEvents, execute(), identity(), inScope(), lines (+4 more)

### Community 68 - "merge_run_fixture"
Cohesion: 0.04
Nodes (56): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, cms_publish_trace_fixture(), Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), remediation_plan_fixture(), AuthorityHandoffs (+48 more)

### Community 69 - "test_memory_mapper_gate.py"
Cohesion: 0.19
Nodes (14): cli_json_bytes(), enable_learning_workspace(), initialize_run_for_plan(), MemoryCliSurfaceTests, Any, Path, read_physical_packets(), _agent_packets() (+6 more)

### Community 70 - "memory_commands.py"
Cohesion: 0.13
Nodes (42): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor() (+34 more)

### Community 72 - "JiraScreenshotFilesTests"
Cohesion: 0.21
Nodes (4): issue_attachments(), JiraScreenshotDeliveryTests, JiraScreenshotFilesTests, Path

### Community 74 - "configuration.py"
Cohesion: 0.19
Nodes (26): build_learning_session(), build_memory_configuration(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration(), memory_configuration_path() (+18 more)

### Community 76 - "plan_fixture"
Cohesion: 0.11
Nodes (10): plan_fixture(), affected_targets(), install_open_intake(), intake_question(), IntakeContractTests, capability_block(), escalate_first_assignment(), ModelRoutingContractTests (+2 more)

### Community 77 - "test_observations_action_handoff.py"
Cohesion: 0.22
Nodes (15): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_log() (+7 more)

### Community 78 - "canonical_json"
Cohesion: 0.10
Nodes (40): canonical_json(), digest(), evidence_dimension(), unique_sorted(), _merge_coverage(), _merge_findings(), _merge_handoff_content(), merge_run() (+32 more)

### Community 79 - "mapper_execution.py"
Cohesion: 0.19
Nodes (25): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), build_mapper_result() (+17 more)

### Community 80 - "document_digest"
Cohesion: 0.14
Nodes (31): document_digest(), Validate exactly one canonical public memory artifact kind., validate_memory_artifact(), _active_session(), _annotation(), build_console_annotations(), _candidate_records(), console_authority_digest() (+23 more)

### Community 81 - "test_jira_formatting.py"
Cohesion: 0.21
Nodes (8): jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract., display_json_value(), descendants(), JiraFormattingTests, Verify deterministic rich-text structure, fact preservation and shared delivery.

### Community 82 - "jira_fixture"
Cohesion: 0.23
Nodes (3): jira_fixture(), jira_metadata(), JiraTicketTests

### Community 83 - "orchestration_commands.py"
Cohesion: 0.23
Nodes (23): agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run() (+15 more)

### Community 84 - "retrieval.py"
Cohesion: 0.15
Nodes (25): project_memory_record_for_delivery(), Seal a bounded current-state projection without changing catalog authority., build_memory_query(), build_plan_memory_query(), _candidate_match(), _case_selector(), _case_variant_compatible(), _overlap() (+17 more)

### Community 85 - "cms_plan_fixture"
Cohesion: 0.29
Nodes (3): cms_plan_fixture(), CmsCatalogAndPlanTests, profile_plan()

### Community 86 - "browser_state_commands.py"
Cohesion: 0.32
Nodes (21): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+13 more)

### Community 87 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 88 - "build_agent_identity"
Cohesion: 0.27
Nodes (8): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe()

### Community 89 - "expect_object"
Cohesion: 0.10
Nodes (45): canonical_ticket_target(), derive_checkpoint_disposition(), derive_disposition(), expect_object(), Any, Shared constants, deterministic serialization, and validation primitives., Require an exact, unambiguous logical identity from the fixed roster., Require an exact fixed-roster identity and deterministic task slot label. (+37 more)

### Community 91 - "HarnessError"
Cohesion: 0.09
Nodes (52): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+44 more)

### Community 92 - "storage.py"
Cohesion: 0.20
Nodes (19): build_reference_set_paths(), build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path, Version-neutral on-disk layout for QA run artifacts. (+11 more)

### Community 93 - "run_next_delivery.py"
Cohesion: 0.30
Nodes (19): command_action(), input_action(), ledger_flags(), _load_review_selection(), Any, Authority, Path, Deterministic ticket preparation and delivery stages for ``run-next``. (+11 more)

### Community 94 - "feedback.py"
Cohesion: 0.12
Nodes (28): memory_delivery_bindings(), memory_delivery_receipts_digest(), packet_rows(), Any, Deterministic specialist memory delivery projection and validation., Normalize the persisted specialist packet set without inventing rows., Validate one specialist's normalized, byte-bounded memory envelope., Return the exact structured bindings physically carried by packet bytes. (+20 more)

### Community 95 - "expect_enum"
Cohesion: 0.16
Nodes (40): expect_enum(), expect_list(), expect_shell_safe_argument(), expect_string_list(), Reject strings that execute or escape when a downstream CLI uses double quotes., validate_capture_contract(), Any, Validation phases for the Lead-owned run contract. (+32 more)

### Community 96 - "OrchestrationStore"
Cohesion: 0.13
Nodes (17): Event, Queue, OrchestrationStore, Any, Path, PathLike, Create generation-zero state exactly once under the mutation lock., Apply a global transition if the complete inspected snapshot is current. (+9 more)

### Community 97 - "seal_artifact"
Cohesion: 0.09
Nodes (47): seal_artifact(), build_browser_bootstrap_decision(), _derive_capability(), Any, Bind successful attach/create proof to setup coordinates and roster authority., Build a sealed pre-orchestration decision from bounded capability evidence., Validate and rederive a sealed bootstrap decision., Rebind a persisted decision to its observation and orchestration setup. (+39 more)

### Community 98 - "scripts/jira_upload.py"
Cohesion: 0.41
Nodes (11): issue_destination(), artifact_paths(), binding(), main(), Any, Namespace, Path, upload() (+3 more)

### Community 99 - "run_next_remediation.py"
Cohesion: 0.16
Nodes (34): _summarize_remediation(), _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target() (+26 more)

### Community 103 - "build_result_handoff"
Cohesion: 0.19
Nodes (13): build_result_handoff(), _coverage(), FindingDisposition, Any, Deterministic, complete human handoff projected from accepted run artifacts., Require a one-to-one disposition for every accepted finding. Readiness is…, render_result_handoff(), _screenshot_delivery() (+5 more)

### Community 104 - "test_learning_trace_roles.py"
Cohesion: 0.36
Nodes (7): CrossRoleLearningProjectionTests, _discovery(), _mapper_intake(), MapperMemoryReceiptTests, _packet_with_records(), Path, _result()

### Community 105 - "mapper_receipts.py"
Cohesion: 0.24
Nodes (14): build_mapper_memory_probe_result(), build_mapper_memory_projection(), _compile_record_probes(), _delivery(), _memory_status(), _packet_probes(), project_mapper_memory_receipts(), Any (+6 more)

### Community 106 - "learning_identity.py"
Cohesion: 0.26
Nodes (14): build_learning_trace(), build_persisted_learning_trace(), _fixed_target(), load_persisted_mapper_validation(), project_target_agents(), Any, Roster-bound target identity projections for observable learning., Build cross-role source-to-evidence rows from persisted receipts. (+6 more)

### Community 107 - "report_context.py"
Cohesion: 0.29
Nodes (13): _action_item(), append_runtime_observation_action_board(), _observation_blocker(), Any, Final-report projection for runtime network observations., Place unresolved network work beside, but outside, FILE/FIX authority., Keep the exact, sanitized state needed to reproduce a network symptom., Require occurrence evidence plus exact finding identity/reproduction proof. (+5 more)

### Community 108 - "peer_classification.py"
Cohesion: 0.36
Nodes (11): _checkpoint_action(), _classified_event(), _console_events(), _execution_evidence(), _network_events(), prepare_peer_classification_authority(), Any, Machine-classified console and network inputs for peer-wave learning. (+3 more)

### Community 109 - "build_run_next_batch"
Cohesion: 0.36
Nodes (5): build_run_next_batch(), Wrap independently sealed actions in one deterministic public envelope., action(), assignment(), RunNextBatchTests

### Community 110 - "BrowserCapabilityCache"
Cohesion: 0.17
Nodes (9): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+1 more)

### Community 111 - "workflow_promotion_basis"
Cohesion: 0.38
Nodes (6): Any, Deterministic guarded-hybrid candidate promotion classifications., Return every workflow fact source as one canonical, duplicate-free set., Classify workflow authority from exact sealed-intake source membership., workflow_promotion_basis(), workflow_source_descriptors()

### Community 113 - "candidates.py"
Cohesion: 0.24
Nodes (24): _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates(), _finding_is_promotable() (+16 more)

### Community 114 - "jira.py"
Cohesion: 0.23
Nodes (19): field_format(), jira_issue_identity(), jira_readback_fields(), jira_required_fields(), jira_site(), metadata_index(), _numeric_id(), parse_jira_url() (+11 more)

### Community 115 - "Any"
Cohesion: 0.52
Nodes (7): _draft_next_action(), _next_action(), Any, _summarize_finding(), summarize_ticket_handoff(), _target_label(), _terminal_delivery_failure_action()

### Community 116 - "rendering.py"
Cohesion: 0.25
Nodes (15): Provider-independent draft readiness; delivery never controls QA results., _fix_source(), md_bullets(), md_escape(), md_numbered(), Any, Provider-safe Markdown ticket rendering., Render the deterministic action board and its exact ticket drafts. (+7 more)

### Community 117 - "expect_id_list"
Cohesion: 0.12
Nodes (33): expect_id_list(), execution_proof_index(), Any, Exact browser-result projections consumed by specialist handoffs., Validate one lossless projection of a persisted compiled-action result., Index one validated proof by planned checkpoint and executable case., Require a checkpoint to equal its ordered persisted browser results., Require one handoff execution for every case represented by the queue. (+25 more)

### Community 118 - "render_ticket"
Cohesion: 0.30
Nodes (19): _blocks(), document(), heading(), _inline(), items(), labeled_items(), main(), markdown() (+11 more)

### Community 120 - "blocked_learning_action"
Cohesion: 0.33
Nodes (5): blocked_learning_action(), Any, Path, Terminal learning-failure projection for the canonical run reducer., Settle a product-complete run with the exact current learning diagnosis.

### Community 121 - "_completed_authority"
Cohesion: 0.19
Nodes (10): build_memory_feedback(), Derive every feedback field from persisted delivery and run authority., _lead_only_authority(), _completed_authority(), _match(), MemoryPacketDeliveryV2Tests, _plan(), Any (+2 more)

### Community 122 - "run_next.py"
Cohesion: 0.18
Nodes (40): AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., _advance_referrals(), _all_handoff_authority(), _console_annotation_action(), command_argv() (+32 more)

### Community 124 - "action_review.py"
Cohesion: 0.13
Nodes (32): build_action_selection_from_input(), build_developer_action_review(), build_intake_action_selection(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build a digest-bound board whose typed selections cannot drift. (+24 more)

### Community 129 - "host_executor.py"
Cohesion: 0.10
Nodes (15): execute_browser_queue(), HostFailure, _now(), PlaywrightHost, Any, Execute canonical browser work through the shipped exact-tab Playwright host., A host failure never authorizes replay of an already-started operation., One concrete JSON-lines process; credentials remain in process memory. (+7 more)

### Community 136 - "intake.py"
Cohesion: 0.06
Nodes (49): build_assignment_identity(), Project a unique task identity for one fixed-roster assignment slot., _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents() (+41 more)

## Knowledge Gaps
- **134 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+129 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **15 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `lifecycle.py`, `host_executor.py`, `jira_attachments.py`, `learning_summary.py`, `manifest_build.py`, `expect_keys`, `intake.py`, `expect_string`, `catalog.py`, `feedback_comparison.py`, `validate_plan`, `orchestration/__init__.py`, `browser_bindings.py`, `learning_commands.py`, `expect_int`, `attachment_lease.py`, `test_orchestration_contract.py`, `expect_stable_id`, `performance.py`, `github_attachments.py`, `build_run_next_action`, `peer.py`, `run_next_authority.py`, `reducer.py`, `finalization.py`, `doctor.py`, `test_memory_cli.py`, `test_observations_action_handoff.py`, `canonical_json`, `mapper_execution.py`, `document_digest`, `orchestration_commands.py`, `retrieval.py`, `browser_state_commands.py`, `expect_object`, `HarnessError`, `storage.py`, `run_next_delivery.py`, `feedback.py`, `expect_enum`, `seal_artifact`, `run_next_remediation.py`, `build_result_handoff`, `mapper_receipts.py`, `report_context.py`, `peer_classification.py`, `build_run_next_batch`, `candidates.py`, `jira.py`, `expect_id_list`, `run_next.py`, `action_review.py`?**
  _High betweenness centrality (0.148) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `lifecycle.py`, `jira_attachments.py`, `run_cli`, `learning_summary.py`, `manifest_build.py`, `expect_keys`, `intake.py`, `expect_string`, `timestamp_value`, `cli/__init__.py`, `refresh_plan_intake`, `WorkerTurnController`, `validate_plan`, `orchestration/__init__.py`, `browser_bindings.py`, `learning_commands.py`, `write_json`, `test_orchestration_contract.py`, `MemoryStore`, `performance.py`, `fail`, `github_attachments.py`, `JiraApi`, `._prepared`, `run_next_authority.py`, `run_finalization.py`, `reducer.py`, `JiraUploadRecoveryTests`, `doctor.py`, `test_memory_cli.py`, `merge_run_fixture`, `memory_commands.py`, `configuration.py`, `test_observations_action_handoff.py`, `canonical_json`, `mapper_execution.py`, `orchestration_commands.py`, `build_agent_identity`, `expect_object`, `OrchestrationStore`, `seal_artifact`, `run_next_remediation.py`, `.initialize`, `build_result_handoff`, `learning_identity.py`, `build_run_next_batch`, `BrowserCapabilityCache`, `action_review.py`?**
  _High betweenness centrality (0.103) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `commands.py`, `lifecycle.py`, `materialize_completed_run`, `run_cli`, `feedback_comparison.py`, `refresh_plan_intake`, `write_json`, `._prepared`, `GitHubScreenshotsTests`, `doctor.py`, `test_memory_cli.py`, `learning_loop_e2e_fixtures.py`, `merge_run_fixture`, `test_memory_mapper_gate.py`, `._authority`, `canonical_json`, `jira_fixture`, `cms_plan_fixture`, `build_agent_identity`, `.initialize`, `test_learning_trace_roles.py`, `jira.py`, `_completed_authority`?**
  _High betweenness centrality (0.057) - this node is a cross-community bridge._
- **Are the 35 inferred relationships involving `HarnessError` (e.g. with `AssignmentCompilerTests` and `BrowserBindingContractTests`) actually correct?**
  _`HarnessError` has 35 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _134 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1357142857142857 - nodes in this community are weakly interconnected._
- **Should `materialize_completed_run` be split into smaller, more focused modules?**
  _Cohesion score 0.12560386473429952 - nodes in this community are weakly interconnected._