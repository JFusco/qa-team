# Graph Report - qa-team-memory-catalog  (2026-09-13)

## Corpus Check
- 299 files · ~288,641 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3978 nodes · 18544 edges · 129 communities (111 shown, 18 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 526 edges (avg confidence: 0.64)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `92fae1cb`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- lifecycle.py
- materialize_completed_run
- test_jira_attachments.py
- run_cli
- persistence.py
- manifest_build.py
- document_digest
- HarnessTicketProviderTests
- SetupScriptTests
- has_secret
- canonical_json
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
- core.py
- plans.cjs
- wiki-graph.cjs
- orchestration/workflow.py
- test_orchestration_contract.py
- archive-plan.cjs
- viewer.js
- routing.cjs
- MemoryStore
- @commitlint/cli
- common.cjs
- fail
- scripts
- performance.py
- browser.py
- check.cjs
- github_attachments.py
- test_harness_architecture.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- run_next_preplan.py
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- peer.py
- JiraApi
- ._prepared
- run_next_authority.py
- run_finalization.py
- RetestCaptureBindingTests
- expect_bool
- setup.sh
- package.json
- JiraUploadRecoveryTests
- GitHubScreenshotsTests
- test_referral_report.py
- seal_artifact
- DeliveryGateTests
- test_orchestration_cli.py
- routing.js
- validate_skill.py
- learning_loop_e2e_fixtures.py
- playwright_host.mjs
- plan_fixture
- test_browser_binding_cli.py
- memory_commands.py
- execution/__init__.py
- learning_plan
- configuration.py
- ._authority
- ModelRoutingContractTests
- test_observations_action_handoff.py
- storage.py
- mapper_execution.py
- run_finalization_artifacts.py
- render_ticket
- finalization.py
- orchestration_commands.py
- doctor_retention.py
- cms_plan_fixture
- browser_state_commands.py
- dates.cjs
- build_agent_identity
- expect_keys
- ActionSelectionRemediationTests
- HarnessError
- ticket_action.py
- run_next_delivery.py
- learning_summary.py
- expect_object
- OrchestrationStore
- validate_orchestration_state
- doctor.py
- run_next_remediation.py
- .initialize
- semantic-release
- @semantic-release/npm
- build_result_handoff
- record_binding.py
- mapper_receipts.py
- PlaywrightHostTests
- report_context.py
- BrowserFixture
- build_run_next_batch
- BrowserCapabilityCache
- RunNextTailContractTests
- @playwright/test
- timestamp_value
- jira.py
- summary.py
- rendering.py
- compile_plan_assignments
- agent_summary.py
- CmsTraceAndCertificationTests
- run_next.py
- _completed_authority
- build_run_next_action
- orchestration_start_action
- action_review.py
- PlanKnowledgeWaveTests
- validate_intake_lineage
- host_executor.py
- intake.py

## God Nodes (most connected - your core abstractions)
1. `fail()` - 605 edges
2. `expect_object()` - 392 edges
3. `expect_keys()` - 293 edges
4. `expect_stable_id()` - 291 edges
5. `HarnessError` - 277 edges
6. `document_digest()` - 227 edges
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

## Communities (129 total, 18 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.11
Nodes (63): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _decision_queue(), _developer_action_review() (+55 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.17
Nodes (32): _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session(), _persist_immutable() (+24 more)

### Community 2 - "materialize_completed_run"
Cohesion: 0.12
Nodes (23): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation. (+15 more)

### Community 3 - "test_jira_attachments.py"
Cohesion: 0.10
Nodes (29): attachment_name(), evidence_description(), main(), No match permits an initial upload; an uncertain upload always requires a new…, Append deterministic filename/caption bullets without changing other rich nodes., Stage only explicitly listed, reviewed images; bind exact bytes before upload., reconcile(), screenshot_bytes() (+21 more)

### Community 4 - "run_cli"
Cohesion: 0.06
Nodes (34): Any, Path, Shared batch-aware run-next CLI assertions for split test modules., Validate the one JSON-line envelope emitted by the run-next CLI., Return the sole independently sealed action from a validated batch., RunNextCliTestCase, single_run_next_action(), validate_cli_run_next_batch() (+26 more)

### Community 5 - "persistence.py"
Cohesion: 0.14
Nodes (22): browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path, Immutable persistence boundary for browser-call before/after sidecars., Return the canonical, lineage-scoped path for one call sidecar. (+14 more)

### Community 6 - "manifest_build.py"
Cohesion: 0.16
Nodes (25): cms_legacy_finding_identity(), finding_key(), required_provider_fields(), tracking_key(), build_scan_plan(), Any, Deterministic tracker duplicate-scan planning., build_result_template() (+17 more)

### Community 7 - "document_digest"
Cohesion: 0.07
Nodes (96): canonical_text(), document_digest(), expect_digest(), verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., Bind a process-local validation result to sealed bytes and exact context., _validate_candidates() (+88 more)

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "has_secret"
Cohesion: 0.13
Nodes (27): has_secret(), validate_top(), Stable remediation workflow and retest entry points., build_pr_manifest(), pr_url_matches_source(), Any, Pull-request manifest, result, and repository-template contracts., record_pr_result() (+19 more)

### Community 11 - "canonical_json"
Cohesion: 0.13
Nodes (47): _initial_review_lineage(), _memory_review(), canonical_json(), Validate exactly one canonical public memory artifact kind., _remember_validated_artifact(), validate_memory_artifact(), validate_memory_catalog(), build_memory_review_queue() (+39 more)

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
Nodes (9): fixture_plan(), _bind_workflow_sources(), Bind workflow source descriptors into the sealed intake authority., Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), HarnessContractFinalizationTests, HarnessContractTests, LeadTakeoverHandoffTests (+1 more)

### Community 17 - "WorkerTurnController"
Cohesion: 0.09
Nodes (23): Barrier, RuntimeError, _load_skill_version(), Read the installable skill version from its single package authority., Any, Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume. (+15 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "validate_plan"
Cohesion: 0.14
Nodes (42): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+34 more)

### Community 21 - "lanes.py"
Cohesion: 0.12
Nodes (29): assignment_lane_authority_projection(), _assignment_rows(), build_assignment_lanes(), _optional_digest(), _optional_stable_id(), Any, Per-assignment orchestration lanes and deterministic ready-set scheduling., Create one pristine, digest-addressed lane per assignment. (+21 more)

### Community 22 - "orchestration/__init__.py"
Cohesion: 0.12
Nodes (28): append_browser_binding_attestation(), append_browser_binding_revocation(), BrowserBindingStore, Any, datetime, Path, PathLike, Browser-binding attestations, revocations, and immutable receipt storage. (+20 more)

### Community 23 - "learning_commands.py"
Cohesion: 0.13
Nodes (39): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+31 more)

### Community 24 - "write_json"
Cohesion: 0.14
Nodes (19): Real Lead CDP fallback: compiled intent through executed browser proof and…, Compiled assignments preserve expertise/independence without risk-based waits., MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), MemoryBindingTests, Any, Path (+11 more)

### Community 25 - "core.py"
Cohesion: 0.06
Nodes (67): canonical_ticket_target(), derive_checkpoint_disposition(), expect_int(), expect_list(), Shared constants, deterministic serialization, and validation primitives., summarize_checkpoints(), unique_sorted(), execution_proof_index() (+59 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.14
Nodes (24): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+16 more)

### Community 28 - "orchestration/workflow.py"
Cohesion: 0.07
Nodes (65): Stable schema, status, routing, and safety constants., Require an exact, unambiguous logical identity from the fixed roster., validate_agent_identity(), bind_browser_session_alias(), Any, Canonical executor-local browser alias binding., Append one proven executor-local alias to a stable browser identity., append_browser_attachment_lease() (+57 more)

### Community 29 - "test_orchestration_contract.py"
Cohesion: 0.08
Nodes (19): Validate the pre-call sidecar and reject unfenced operational calls., Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_before(), validate_browser_call_sidecars(), Any, Validate the global claim chain and return historical/current claim state., _require_binding(), _transition_claim() (+11 more)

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

### Community 36 - "fail"
Cohesion: 0.09
Nodes (60): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), expect_id_list(), expect_stable_id(), fail(), validate_expectation_source() (+52 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+18 more)

### Community 38 - "performance.py"
Cohesion: 0.06
Nodes (72): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+64 more)

### Community 39 - "browser.py"
Cohesion: 0.15
Nodes (26): Any, State-specific validation for immutable browser after-sidecars., Validate exact after/before binding and state-specific proof., validate_browser_call_after(), assess_authorized_intermediate(), _call_timestamp(), _claim_for_call(), _intermediate_mismatch_reason() (+18 more)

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

### Community 46 - "run_next_preplan.py"
Cohesion: 0.41
Nodes (13): _intake_required(), _load_mapper_packet(), _load_mapper_recall(), _mapper_generation_required(), _mapper_result_required(), _mapper_validation_argv(), _mapper_validation_required(), _plan_required() (+5 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.19
Nodes (6): BaseHTTPRequestHandler, FixtureHandler, node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "peer.py"
Cohesion: 0.12
Nodes (35): _active_session(), build_peer_insights(), _checkpoint_action(), _checkpoint_action(), _classified_event(), _console_events(), _execution_evidence(), _network_events() (+27 more)

### Community 50 - "JiraApi"
Cohesion: 0.10
Nodes (24): FakeJira, JiraApiTransportTests, QaApiUploadAuthorizationTests, REST multipart transport, durable upload recovery, and current QA authorization., ResponseOpener, issue_destination(), JiraApi, JiraApiError (+16 more)

### Community 51 - "._prepared"
Cohesion: 0.13
Nodes (8): ExecutionProofPromotionTests, MemoryPersistedRecallGateTests, Path, _read(), MemoryPromotionLifecycleTests, Any, Path, MemoryRunFinalizationV2Tests

### Community 52 - "run_next_authority.py"
Cohesion: 0.21
Nodes (23): attachment_lease_receipt_path(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer(), handoffs_by_assignment(), load_network_authority(), load_packet_map() (+15 more)

### Community 53 - "run_finalization.py"
Cohesion: 0.09
Nodes (46): _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition., _review_candidate_ids() (+38 more)

### Community 55 - "expect_bool"
Cohesion: 0.13
Nodes (28): expect_bool(), Any, Structured QA, product, environment, and provider blockers., Validate blocker domains without conflating product and harness failures., validate_blockers(), _validate_coordination(), _action(), build_orchestration_summary() (+20 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 59 - "GitHubScreenshotsTests"
Cohesion: 0.15
Nodes (4): FakeGitHub, GitHubScreenshotsTests, Path, A saved remote model: writes replace local refs exactly as gh does.

### Community 60 - "test_referral_report.py"
Cohesion: 0.22
Nodes (10): append_referral_coverage(), merge_referral_outcomes(), Any, Project accepted referral completion without hiding child coverage or cleanup., Parent findings already include child candidates through canonical merge., A required child's unresolved or noncritical result cannot become a pass., referral_gaps(), completed_child() (+2 more)

### Community 61 - "seal_artifact"
Cohesion: 0.25
Nodes (13): seal_artifact(), diagnose_memory(), Produce sealed, actionable health for project and optional run memory., MemoryDoctorAuthorityV2Tests, _approval(), _invoke(), MemoryReviewCliV2Tests, Any (+5 more)

### Community 62 - "DeliveryGateTests"
Cohesion: 0.16
Nodes (8): collect(), layer(), main(), Path, Partition one stable flat suite without overlap or omission., shard(), DeliveryGateTests, TestSuite

### Community 63 - "test_orchestration_cli.py"
Cohesion: 0.06
Nodes (60): complete_browser_call(), Close the current call and bind the result to its fenced executor., advance_browser_claim(), Any, Advance one explicit claim/release handshake transition., Append the next immutable plan-compiled browser action. The caller supplies…, _seal_state(), start_browser_call() (+52 more)

### Community 66 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.18
Nodes (26): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+18 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.24
Nodes (12): allowedOrigins, attach(), { chromium }, consoleEvents, execute(), identity(), inScope(), lines (+4 more)

### Community 68 - "plan_fixture"
Cohesion: 0.04
Nodes (46): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, cms_publish_trace_fixture(), plan_fixture(), Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), remediation_plan_fixture() (+38 more)

### Community 69 - "test_browser_binding_cli.py"
Cohesion: 0.19
Nodes (12): _attestation(), BrowserBindingCliTests, _complete_assignment(), Path, _reserved_specialist(), _schedule(), browser_setup(), CanonicalRunNextTests (+4 more)

### Community 70 - "memory_commands.py"
Cohesion: 0.11
Nodes (39): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _load_observations(), _memory_candidates(), _memory_doctor(), _memory_enable(), _memory_forget() (+31 more)

### Community 72 - "learning_plan"
Cohesion: 0.26
Nodes (7): ConsoleLearningV2Tests, observations(), selection(), learning_plan(), learning_session(), peer_authority(), PeerLearningV2Tests

### Community 74 - "configuration.py"
Cohesion: 0.19
Nodes (26): build_learning_session(), build_memory_configuration(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration(), memory_configuration_path() (+18 more)

### Community 76 - "ModelRoutingContractTests"
Cohesion: 0.21
Nodes (3): capability_block(), escalate_first_assignment(), ModelRoutingContractTests

### Community 77 - "test_observations_action_handoff.py"
Cohesion: 0.22
Nodes (15): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_log() (+7 more)

### Community 78 - "storage.py"
Cohesion: 0.08
Nodes (48): evidence_dimension(), AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., _merge_coverage(), _merge_findings(), _merge_handoff_content(), merge_run(), _probable_duplicates() (+40 more)

### Community 79 - "mapper_execution.py"
Cohesion: 0.19
Nodes (25): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), build_mapper_result() (+17 more)

### Community 80 - "run_finalization_artifacts.py"
Cohesion: 0.27
Nodes (20): build_memory_plan_impact(), Project one plan selection into a compact deterministic lineage artifact., _artifact_path(), _encoded_json(), _fresh_evidence(), load_finalization_delivery(), load_finalization_recall(), persist_finalization_artifacts() (+12 more)

### Community 81 - "render_ticket"
Cohesion: 0.19
Nodes (21): _blocks(), document(), heading(), _inline(), items(), labeled_items(), main(), markdown() (+13 more)

### Community 82 - "finalization.py"
Cohesion: 0.22
Nodes (16): _derive_outcome(), finalize_run(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting., _summarize_coverage(), _summarize_remediation(), _summarize_tickets_findings_cleanup() (+8 more)

### Community 83 - "orchestration_commands.py"
Cohesion: 0.23
Nodes (23): agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run() (+15 more)

### Community 84 - "doctor_retention.py"
Cohesion: 0.43
Nodes (16): _check(), _console_authority(), diagnose_retention(), _exists(), _output_state(), Any, Path, Artifact-derived retention and review state for ``memory-doctor``. (+8 more)

### Community 85 - "cms_plan_fixture"
Cohesion: 0.14
Nodes (7): cms_plan_fixture(), CmsCatalogAndPlanTests, profile_plan(), affected_targets(), install_open_intake(), intake_question(), IntakeContractTests

### Community 86 - "browser_state_commands.py"
Cohesion: 0.32
Nodes (21): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+13 more)

### Community 87 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 88 - "build_agent_identity"
Cohesion: 0.27
Nodes (8): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe()

### Community 89 - "expect_keys"
Cohesion: 0.10
Nodes (43): digest(), expect_keys(), Validate one canonical expected or observed browser predicate/value., Require an exact fixed-roster identity and deterministic task slot label., validate_action_observation(), validate_assignment_identity(), browser_capability_cache_key(), Runtime capability probing contract and disposable monotonic cache. (+35 more)

### Community 91 - "HarnessError"
Cohesion: 0.15
Nodes (30): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+22 more)

### Community 92 - "ticket_action.py"
Cohesion: 0.27
Nodes (12): build_ticket_action(), _effective_provider_operation(), _provider_payload(), Any, Canonical per-finding authority emitted immediately before provider work., Build deterministic current-authority proof before a provider call., Rederive one preflight and reject skipped, stale, or substituted bytes., Return the only ticket-action digest valid for each selected key. (+4 more)

### Community 93 - "run_next_delivery.py"
Cohesion: 0.35
Nodes (17): command_action(), input_action(), ledger_flags(), _load_review_selection(), Any, Authority, Path, Deterministic ticket preparation and delivery stages for ``run-next``. (+9 more)

### Community 94 - "learning_summary.py"
Cohesion: 0.08
Nodes (45): memory_delivery_bindings(), memory_delivery_receipts_digest(), packet_rows(), project_memory_delivery(), Any, Deterministic specialist memory delivery projection and validation., Project one assignment's compact, binding-aware memory envelope., Normalize the persisted specialist packet set without inventing rows. (+37 more)

### Community 95 - "expect_object"
Cohesion: 0.10
Nodes (81): derive_disposition(), expect_enum(), expect_object(), expect_shell_safe_argument(), expect_string(), expect_string_list(), expect_url(), Any (+73 more)

### Community 96 - "OrchestrationStore"
Cohesion: 0.13
Nodes (19): Event, Queue, assignment_lane_authority_digest(), OrchestrationStore, Any, Path, PathLike, Create generation-zero state exactly once under the mutation lock. (+11 more)

### Community 97 - "validate_orchestration_state"
Cohesion: 0.23
Nodes (20): Any, _seal_state(), _deferred_recovery_assignment_ids(), Any, Private cross-artifact checks used by the orchestration state contract., Return assignments whose lane proves recovery/fallback is in flight., _validate_binding_lane_authority(), _validate_call_executor_bindings() (+12 more)

### Community 98 - "doctor.py"
Cohesion: 0.52
Nodes (11): _canonical_read(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state(), _presence(), Any, Path (+3 more)

### Community 99 - "run_next_remediation.py"
Cohesion: 0.22
Nodes (27): _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target(), _pr_manifest_gate() (+19 more)

### Community 103 - "build_result_handoff"
Cohesion: 0.19
Nodes (13): build_result_handoff(), _coverage(), FindingDisposition, Any, Deterministic, complete human handoff projected from accepted run artifacts., Require a one-to-one disposition for every accepted finding. Readiness is…, render_result_handoff(), _screenshot_delivery() (+5 more)

### Community 104 - "record_binding.py"
Cohesion: 0.38
Nodes (11): _binding_case_selectors(), _binding_console_safe(), _binding_overlap(), _binding_payload(), _binding_project_match(), _binding_score(), _binding_variant_compatible(), project_memory_selection() (+3 more)

### Community 105 - "mapper_receipts.py"
Cohesion: 0.25
Nodes (14): build_mapper_memory_projection(), _compile_record_probes(), _delivery(), _memory_status(), _packet_probes(), project_mapper_memory_receipts(), Any, Deterministic Mapper-memory delivery, probe, and receipt projections. Mapper… (+6 more)

### Community 107 - "report_context.py"
Cohesion: 0.29
Nodes (13): _action_item(), append_runtime_observation_action_board(), _observation_blocker(), Any, Final-report projection for runtime network observations., Place unresolved network work beside, but outside, FILE/FIX authority., Keep the exact, sanitized state needed to reproduce a network symptom., Require occurrence evidence plus exact finding identity/reproduction proof. (+5 more)

### Community 108 - "BrowserFixture"
Cohesion: 0.33
Nodes (4): now(), RealExecutionSimplificationTests, BrowserFixture, A live HTTP + Chromium fixture with actual endpoint, target, version, and…

### Community 109 - "build_run_next_batch"
Cohesion: 0.27
Nodes (8): _action_order(), build_run_next_batch(), Any, Wrap independently sealed actions in one deterministic public envelope., _snapshot_digest(), action(), assignment(), RunNextBatchTests

### Community 110 - "BrowserCapabilityCache"
Cohesion: 0.17
Nodes (9): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+1 more)

### Community 113 - "timestamp_value"
Cohesion: 0.16
Nodes (33): _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates(), _finding_is_promotable() (+25 more)

### Community 114 - "jira.py"
Cohesion: 0.13
Nodes (23): field_format(), jira_issue_identity(), jira_readback_fields(), jira_required_fields(), jira_site(), metadata_index(), _numeric_id(), parse_jira_url() (+15 more)

### Community 115 - "summary.py"
Cohesion: 0.38
Nodes (10): _draft_next_action(), _next_action(), Any, Ticket publication result recording and Lead handoff summary., Return deterministic ticket counts and only selected incomplete work., _summarize_finding(), summarize_ticket_completion(), summarize_ticket_handoff() (+2 more)

### Community 116 - "rendering.py"
Cohesion: 0.18
Nodes (20): jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract., Provider-independent draft readiness; delivery never controls QA results., display_json_value(), _fix_source(), md_bullets() (+12 more)

### Community 117 - "compile_plan_assignments"
Cohesion: 0.43
Nodes (4): compile_plan_assignments(), Any, Fill derived routing for intent-only plans; retain explicit historical inputs.…, AssignmentCompilerTests

### Community 118 - "agent_summary.py"
Cohesion: 0.48
Nodes (6): _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents()

### Community 120 - "run_next.py"
Cohesion: 0.18
Nodes (23): _advance_referrals(), _all_handoff_authority(), _console_annotation_action(), command_argv(), _feedback_action(), _finalization_argv(), blocked_learning_action(), Any (+15 more)

### Community 121 - "_completed_authority"
Cohesion: 0.08
Nodes (35): build_memory_feedback(), Derive every feedback field from persisted delivery and run authority., build_learning_trace(), build_persisted_learning_trace(), _fixed_target(), load_persisted_mapper_validation(), project_target_agents(), Any (+27 more)

### Community 122 - "build_run_next_action"
Cohesion: 0.17
Nodes (33): attachment_lease_input_path(), Path, Project the canonical append-only input path for the next live-tab probe., is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., authority_row(), build_run_next_action(), input_schema() (+25 more)

### Community 123 - "orchestration_start_action"
Cohesion: 0.48
Nodes (7): orchestration_start_action(), _preflight_command(), _present(), Any, Path, Return the one exact setup, preflight, or initialization action., _setup_input_action()

### Community 124 - "action_review.py"
Cohesion: 0.13
Nodes (31): build_action_selection_from_input(), build_developer_action_review(), build_intake_action_selection(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build a digest-bound board whose typed selections cannot drift. (+23 more)

### Community 126 - "validate_intake_lineage"
Cohesion: 0.67
Nodes (3): Any, Bind one revision to its exact predecessor and preserve prior decisions., validate_intake_lineage()

### Community 129 - "host_executor.py"
Cohesion: 0.16
Nodes (14): host_worker_digest(), lead_host_input(), Any, Path, execute_browser_queue(), HostFailure, _now(), PlaywrightHost (+6 more)

### Community 136 - "intake.py"
Cohesion: 0.11
Nodes (28): build_assignment_identity(), Project a unique task identity for one fixed-roster assignment slot., build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document., blocking_intake_questions(), build_intake_template() (+20 more)

## Knowledge Gaps
- **134 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+129 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `host_executor.py`, `lifecycle.py`, `test_jira_attachments.py`, `persistence.py`, `manifest_build.py`, `document_digest`, `intake.py`, `has_secret`, `canonical_json`, `catalog.py`, `feedback_comparison.py`, `validate_plan`, `lanes.py`, `orchestration/__init__.py`, `learning_commands.py`, `core.py`, `orchestration/workflow.py`, `test_orchestration_contract.py`, `performance.py`, `browser.py`, `github_attachments.py`, `run_next_preplan.py`, `peer.py`, `run_next_authority.py`, `expect_bool`, `test_orchestration_cli.py`, `memory_commands.py`, `test_observations_action_handoff.py`, `storage.py`, `mapper_execution.py`, `finalization.py`, `orchestration_commands.py`, `browser_state_commands.py`, `expect_keys`, `HarnessError`, `ticket_action.py`, `run_next_delivery.py`, `learning_summary.py`, `expect_object`, `validate_orchestration_state`, `doctor.py`, `run_next_remediation.py`, `build_result_handoff`, `mapper_receipts.py`, `report_context.py`, `build_run_next_batch`, `timestamp_value`, `jira.py`, `compile_plan_assignments`, `run_next.py`, `build_run_next_action`, `action_review.py`, `validate_intake_lineage`?**
  _High betweenness centrality (0.163) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `host_executor.py`, `lifecycle.py`, `run_cli`, `manifest_build.py`, `document_digest`, `intake.py`, `has_secret`, `canonical_json`, `cli/__init__.py`, `WorkerTurnController`, `validate_plan`, `lanes.py`, `orchestration/__init__.py`, `learning_commands.py`, `write_json`, `core.py`, `test_orchestration_contract.py`, `MemoryStore`, `fail`, `performance.py`, `github_attachments.py`, `JiraApi`, `._prepared`, `run_next_authority.py`, `run_finalization.py`, `JiraUploadRecoveryTests`, `seal_artifact`, `test_orchestration_cli.py`, `memory_commands.py`, `configuration.py`, `test_observations_action_handoff.py`, `storage.py`, `mapper_execution.py`, `run_finalization_artifacts.py`, `orchestration_commands.py`, `doctor_retention.py`, `build_agent_identity`, `expect_keys`, `learning_summary.py`, `expect_object`, `OrchestrationStore`, `doctor.py`, `run_next_remediation.py`, `.initialize`, `build_result_handoff`, `build_run_next_batch`, `BrowserCapabilityCache`, `summary.py`, `compile_plan_assignments`, `_completed_authority`, `action_review.py`?**
  _High betweenness centrality (0.110) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `lifecycle.py`, `materialize_completed_run`, `run_cli`, `feedback_comparison.py`, `refresh_plan_intake`, `write_json`, `github_attachments.py`, `._prepared`, `GitHubScreenshotsTests`, `test_orchestration_cli.py`, `learning_loop_e2e_fixtures.py`, `learning_plan`, `._authority`, `ModelRoutingContractTests`, `storage.py`, `cms_plan_fixture`, `build_agent_identity`, `.initialize`, `jira.py`, `compile_plan_assignments`, `_completed_authority`, `PlanKnowledgeWaveTests`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Are the 35 inferred relationships involving `HarnessError` (e.g. with `AssignmentCompilerTests` and `BrowserBindingContractTests`) actually correct?**
  _`HarnessError` has 35 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _134 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10865384615384616 - nodes in this community are weakly interconnected._
- **Should `materialize_completed_run` be split into smaller, more focused modules?**
  _Cohesion score 0.12323232323232323 - nodes in this community are weakly interconnected._