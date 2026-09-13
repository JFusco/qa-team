# Graph Report - qa-team-learning-reuse  (2026-09-13)

## Corpus Check
- 304 files · ~291,783 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4021 nodes · 18746 edges · 127 communities (113 shown, 14 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 531 edges (avg confidence: 0.64)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `72a27136`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- HarnessError
- materialize_completed_run
- test_jira_attachments.py
- run_cli
- retest.py
- canonical_text
- verify_artifact_seal
- scan_fixture
- SetupScriptTests
- core.py
- enable_learning_workspace
- cli/__init__.py
- catalog.py
- derive_feedback_evaluation
- on-merge-sync.cjs
- refresh_plan_intake
- WorkerTurnController
- audit-plan-candidates.cjs
- playwright_capture.mjs
- load_finalization_authority
- lanes.py
- orchestration/__init__.py
- validate_handoff_peer_delivery
- write_json
- expect_stable_id
- plans.cjs
- wiki-graph.cjs
- fail
- test_orchestration_contract.py
- archive-plan.cjs
- viewer.js
- routing.cjs
- MemoryStore
- @commitlint/cli
- common.cjs
- plan.py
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
- document_digest
- JiraApi
- test_worker_turn.py
- run_next_authority.py
- canonical_json
- RetestCaptureBindingTests
- expect_bool
- setup.sh
- package.json
- JiraUploadRecoveryTests
- GitHubScreenshotsTests
- merge_referral_outcomes
- diagnose_memory
- DeliveryGateTests
- test_memory_cli.py
- routing.js
- validate_skill.py
- learning_loop_e2e_fixtures.py
- playwright_host.mjs
- plan_fixture
- effort.py
- memory_commands.py
- execution/__init__.py
- assignment_lane_authority_digest
- configuration.py
- ._authority
- ModelRoutingContractTests
- test_observations_action_handoff.py
- referrals.py
- mapper_execution.py
- benchmark.py
- render_ticket
- finalize_run
- orchestration_commands.py
- doctor_retention.py
- IntakeContractTests
- browser_state_commands.py
- dates.cjs
- build_agent_identity
- storage.py
- ActionSelectionRemediationTests
- finalization_learning.py
- cases.py
- run_next_delivery.py
- plan_impact.py
- expect_object
- OrchestrationStore
- compile_reuse_input
- build_developer_action_review
- run_next_remediation.py
- .initialize
- semantic-release
- @semantic-release/npm
- build_result_handoff
- records.py
- test_performance_benchmark.py
- PlaywrightHostTests
- performance_commands.py
- BrowserFixture
- run_next_batch.py
- BrowserCapabilityCache
- RunNextTailContractTests
- @playwright/test
- digest
- jira.py
- summary.py
- rendering.py
- compile_plan_assignments
- agent_summary.py
- cms_plan_fixture
- run_next.py
- _completed_authority
- run_next_execution.py
- qa_harness_lib/constants.py
- action_review.py
- host_executor.py
- intake.py

## God Nodes (most connected - your core abstractions)
1. `fail()` - 610 edges
2. `expect_object()` - 394 edges
3. `expect_keys()` - 296 edges
4. `expect_stable_id()` - 291 edges
5. `HarnessError` - 277 edges
6. `document_digest()` - 234 edges
7. `expect_string()` - 212 edges
8. `seal_artifact()` - 210 edges
9. `canonical_json()` - 209 edges
10. `expect_enum()` - 209 edges

## Surprising Connections (you probably didn't know these)
- `JiraUploadRecoveryTests` --uses--> `JiraApi`  [INFERRED]
  scripts/tests/unit/test_jira_api_upload.py → skills/jira-ticket-creator/scripts/jira_api.py
- `JiraUploadRecoveryTests` --uses--> `JiraApiError`  [INFERRED]
  scripts/tests/unit/test_jira_api_upload.py → skills/jira-ticket-creator/scripts/jira_api.py
- `JiraUploadRecoveryTests` --uses--> `NoRedirect`  [INFERRED]
  scripts/tests/unit/test_jira_api_upload.py → skills/jira-ticket-creator/scripts/jira_api.py
- `ResponseOpener` --uses--> `JiraApi`  [INFERRED]
  scripts/tests/unit/test_jira_api_upload.py → skills/jira-ticket-creator/scripts/jira_api.py
- `ResponseOpener` --uses--> `JiraApiError`  [INFERRED]
  scripts/tests/unit/test_jira_api_upload.py → skills/jira-ticket-creator/scripts/jira_api.py

## Import Cycles
- None detected.

## Communities (127 total, 14 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.12
Nodes (56): load_ticket_action_authority(), parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., Resolve required current-authority approval for one provider write., _read_retry_retests(), _action_selection(), _bind_intake(), _certify_cms() (+48 more)

### Community 1 - "HarnessError"
Cohesion: 0.12
Nodes (42): HarnessError, Exception, Expected command failure with a stable machine-readable code., _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall() (+34 more)

### Community 2 - "materialize_completed_run"
Cohesion: 0.15
Nodes (22): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation. (+14 more)

### Community 3 - "test_jira_attachments.py"
Cohesion: 0.09
Nodes (37): attachment_name(), evidence_description(), main(), No match permits an initial upload; an uncertain upload always requires a new…, Append deterministic filename/caption bullets without changing other rich nodes., Stage only explicitly listed, reviewed images; bind exact bytes before upload., reconcile(), screenshot_bytes() (+29 more)

### Community 4 - "run_cli"
Cohesion: 0.07
Nodes (25): attachment_lease_input_path(), Path, Project the canonical append-only input path for the next live-tab probe., _attestation(), BrowserBindingCliTests, _complete_assignment(), Path, _reserved_specialist() (+17 more)

### Community 5 - "retest.py"
Cohesion: 0.17
Nodes (28): expect_url(), canonical_http_origin(), CaptureTargetBinding, Any, Path, Playwright capture, evidence, and finding identity validation., Exact build and origin authority for one capture phase., Return a deterministic http(s) origin or fail closed. (+20 more)

### Community 6 - "canonical_text"
Cohesion: 0.22
Nodes (22): cms_legacy_finding_identity(), canonical_text(), canonical_ticket_target(), finding_key(), required_provider_fields(), tracking_key(), build_scan_plan(), Any (+14 more)

### Community 7 - "verify_artifact_seal"
Cohesion: 0.10
Nodes (71): expect_digest(), verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., Validate exactly one canonical public memory artifact kind., Bind a process-local validation result to sealed bytes and exact context., _remember_validated_artifact(), _validate_candidates() (+63 more)

### Community 8 - "scan_fixture"
Cohesion: 0.05
Nodes (4): scan_fixture(), HarnessContractTests, HarnessMergeTicketingTests, HarnessTicketProviderTests

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "core.py"
Cohesion: 0.07
Nodes (83): _load_finalization_remediation(), Canonical authority loading and retest-path resolution for the CLI., Load the optional fix/PR/retest chain as one bounded authority unit., _load_action_authority(), Any, Validation-only CLI command handling., require_arguments(), validate_artifact() (+75 more)

### Community 11 - "enable_learning_workspace"
Cohesion: 0.18
Nodes (14): cli_json_bytes(), enable_learning_workspace(), initialize_run_for_plan(), MemoryCliSurfaceTests, Any, Path, read_physical_packets(), _agent_packets() (+6 more)

### Community 12 - "cli/__init__.py"
Cohesion: 0.19
Nodes (25): ArgumentParser, main(), print_json(), Any, Stable command-line entry points., _add_action_authority_arguments(), _add_action_parsers(), add_common_input() (+17 more)

### Community 13 - "catalog.py"
Cohesion: 0.15
Nodes (33): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+25 more)

### Community 14 - "derive_feedback_evaluation"
Cohesion: 0.21
Nodes (22): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+14 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "refresh_plan_intake"
Cohesion: 0.09
Nodes (8): fixture_plan(), Real Lead CDP fallback: compiled intent through executed browser proof and…, Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), HarnessContractFinalizationTests, LeadTakeoverHandoffTests, Execute the exact queue in one Lead-first degraded lineage., Build one ordinary specialist segment from the compiled queue.

### Community 17 - "WorkerTurnController"
Cohesion: 0.18
Nodes (10): Any, Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., One durable browser binding used by an assignment-local action loop., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local., WorkerRecoveryResult (+2 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "load_finalization_authority"
Cohesion: 0.24
Nodes (17): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority(), Any (+9 more)

### Community 21 - "lanes.py"
Cohesion: 0.10
Nodes (33): assignment_lane_authority_projection(), _assignment_rows(), build_assignment_lanes(), _optional_digest(), _optional_stable_id(), Any, Per-assignment orchestration lanes and deterministic ready-set scheduling., Create one pristine, digest-addressed lane per assignment. (+25 more)

### Community 22 - "orchestration/__init__.py"
Cohesion: 0.15
Nodes (25): append_browser_binding_attestation(), append_browser_binding_revocation(), BrowserBindingStore, Any, datetime, Path, PathLike, Browser-binding attestations, revocations, and immutable receipt storage. (+17 more)

### Community 23 - "validate_handoff_peer_delivery"
Cohesion: 0.37
Nodes (17): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+9 more)

### Community 24 - "write_json"
Cohesion: 0.13
Nodes (22): console_observations_fixture(), ConsoleObservationContractTests, KnownConsoleNoiseLifecycleTests, Path, MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), MemoryBindingTests (+14 more)

### Community 25 - "expect_stable_id"
Cohesion: 0.07
Nodes (76): Validate a benchmark design without granting it QA authority., validate_performance_benchmark_plan(), expect_id_list(), expect_int(), expect_list(), expect_stable_id(), Validate one canonical expected or observed browser predicate/value., validate_action_observation() (+68 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.14
Nodes (24): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+16 more)

### Community 28 - "fail"
Cohesion: 0.06
Nodes (93): build_assignment_identity(), fail(), Require an exact, unambiguous logical identity from the fixed roster., Project a unique task identity for one fixed-roster assignment slot., Require an exact fixed-roster identity and deterministic task slot label., validate_agent_identity(), validate_assignment_identity(), bind_browser_session_alias() (+85 more)

### Community 29 - "test_orchestration_contract.py"
Cohesion: 0.07
Nodes (25): Validate the pre-call sidecar and reject unfenced operational calls., Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_before(), validate_browser_call_sidecars(), Validate the global claim chain and return historical/current claim state., validate_claim_history(), Enforce one same-worker access probe, then freshly claimed Lead takeover. The…, validate_recovery_policy() (+17 more)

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
Cohesion: 0.11
Nodes (21): init_memory_store(), MemoryStore, Any, Path, PathLike, One JSON catalog authority with CAS-safe writes and promotion history., Persist every distinct receipt as immutable source-keyed history., Read catalog and immutable promotion history under one lock. (+13 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "plan.py"
Cohesion: 0.10
Nodes (27): _claim_requested_event(), _completed_dependency_release_sequence(), Any, Deterministic knowledge-wave claim gating and state lineage validation., Bind a fully validated peer projection to the exact pre-claim state., Cross-check plan-derived locks, claim events, and immutable lineage bindings., validate_peer_claim_authority(), _validate_peer_insight_row() (+19 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+18 more)

### Community 38 - "performance.py"
Cohesion: 0.19
Nodes (24): _assignment_concurrency(), _coordination_rates(), _critical_path(), _delegation_wait(), _distribution(), _execution_mode(), _expect_number(), _expect_rfc3339() (+16 more)

### Community 39 - "browser.py"
Cohesion: 0.14
Nodes (29): Any, Validate exact after/before binding and state-specific proof., validate_browser_call_after(), assess_authorized_intermediate(), _call_timestamp(), _claim_for_call(), _intermediate_mismatch_reason(), _origin() (+21 more)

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

### Community 49 - "document_digest"
Cohesion: 0.05
Nodes (85): Command handlers for deterministic run-local learning reducers., load_claim_peer_authority(), load_peer_classification_authority(), Any, Path, Canonical classifier authority loading for peer-wave reducers., Load the exact predecessor evidence required to claim one knowledge lane., Load exact console annotations and terminal network triage from a run. (+77 more)

### Community 50 - "JiraApi"
Cohesion: 0.13
Nodes (13): FakeJira, JiraApiTransportTests, QaApiUploadAuthorizationTests, ResponseOpener, issue_destination(), JiraApi, JiraApiError, NoRedirect (+5 more)

### Community 51 - "test_worker_turn.py"
Cohesion: 0.19
Nodes (13): Barrier, Validate exact, sorted one-to-one coverage of assignment locks., validate_assignment_lanes(), _assignment(), _controller(), FailingOpenAdapter, FailingResumeAdapter, FakeAdapter (+5 more)

### Community 52 - "run_next_authority.py"
Cohesion: 0.21
Nodes (23): attachment_lease_receipt_path(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer(), handoffs_by_assignment(), load_network_authority(), load_packet_map() (+15 more)

### Community 53 - "canonical_json"
Cohesion: 0.11
Nodes (54): canonical_json(), _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition. (+46 more)

### Community 55 - "expect_bool"
Cohesion: 0.14
Nodes (29): expect_bool(), Any, Structured QA, product, environment, and provider blockers., Validate blocker domains without conflating product and harness failures., validate_blockers(), browser_capability_cache_key(), Runtime capability probing contract and disposable monotonic cache., Validate a non-authoritative, monotonic runtime capability cache row. (+21 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 59 - "GitHubScreenshotsTests"
Cohesion: 0.15
Nodes (4): FakeGitHub, GitHubScreenshotsTests, Path, A saved remote model: writes replace local refs exactly as gh does.

### Community 60 - "merge_referral_outcomes"
Cohesion: 0.25
Nodes (8): append_referral_coverage(), merge_referral_outcomes(), Any, Parent findings already include child candidates through canonical merge., A required child's unresolved or noncritical result cannot become a pass., referral_gaps(), completed_child(), ReferralReportTests

### Community 61 - "diagnose_memory"
Cohesion: 0.09
Nodes (27): _canonical_read(), diagnose_memory(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state(), _presence(), Any (+19 more)

### Community 62 - "DeliveryGateTests"
Cohesion: 0.16
Nodes (8): collect(), layer(), main(), Path, Partition one stable flat suite without overlap or omission., shard(), DeliveryGateTests, TestSuite

### Community 63 - "test_memory_cli.py"
Cohesion: 0.05
Nodes (66): advance_browser_claim(), Any, Advance one explicit claim/release handshake transition., Append the next immutable plan-compiled browser action. The caller supplies…, _seal_state(), start_browser_call(), attachment_lease_observation(), attest_fixture_browser_binding() (+58 more)

### Community 66 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.16
Nodes (27): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+19 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.24
Nodes (12): allowedOrigins, attach(), { chromium }, consoleEvents, execute(), identity(), inScope(), lines (+4 more)

### Community 68 - "plan_fixture"
Cohesion: 0.04
Nodes (49): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, _bind_workflow_sources(), cms_publish_trace_fixture(), plan_fixture(), Bind workflow source descriptors into the sealed intake authority., Overwrite fixture knowledge edges with the harness risk/scope projection. (+41 more)

### Community 69 - "effort.py"
Cohesion: 0.17
Nodes (17): Observed effort, separate from QA authority and causal savings claims., build_performance_span(), load_performance_spans(), measure_performance_span(), performance_span_path(), _prepare_spans_dir(), Path, Build a completed span whose duration comes only from a monotonic clock. (+9 more)

### Community 70 - "memory_commands.py"
Cohesion: 0.10
Nodes (50): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor() (+42 more)

### Community 72 - "assignment_lane_authority_digest"
Cohesion: 0.27
Nodes (10): Event, Queue, assignment_lane_authority_digest(), Locked compare-and-swap storage for the authoritative orchestration snapshot., _assignments(), _initial_state(), _mutate_worker(), OrchestrationStateStoreTests (+2 more)

### Community 74 - "configuration.py"
Cohesion: 0.18
Nodes (27): build_learning_session(), build_memory_configuration(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration(), memory_configuration_path() (+19 more)

### Community 76 - "ModelRoutingContractTests"
Cohesion: 0.21
Nodes (3): capability_block(), escalate_first_assignment(), ModelRoutingContractTests

### Community 77 - "test_observations_action_handoff.py"
Cohesion: 0.08
Nodes (44): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_log() (+36 more)

### Community 78 - "referrals.py"
Cohesion: 0.13
Nodes (27): AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., _merge_findings(), _merge_handoff_content(), merge_run(), _probable_duplicates(), Any, _validate_triage() (+19 more)

### Community 79 - "mapper_execution.py"
Cohesion: 0.17
Nodes (27): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), build_mapper_result() (+19 more)

### Community 80 - "benchmark.py"
Cohesion: 0.29
Nodes (17): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+9 more)

### Community 81 - "render_ticket"
Cohesion: 0.20
Nodes (21): _blocks(), document(), heading(), _inline(), items(), labeled_items(), main(), markdown() (+13 more)

### Community 82 - "finalize_run"
Cohesion: 0.20
Nodes (14): _derive_outcome(), finalize_run(), Any, Path, _summarize_coverage(), _summarize_tickets_findings_cleanup(), derive_independent_verdicts(), Any (+6 more)

### Community 83 - "orchestration_commands.py"
Cohesion: 0.23
Nodes (23): agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run() (+15 more)

### Community 84 - "doctor_retention.py"
Cohesion: 0.43
Nodes (16): _check(), _console_authority(), diagnose_retention(), _exists(), _output_state(), Any, Path, Artifact-derived retention and review state for ``memory-doctor``. (+8 more)

### Community 85 - "IntakeContractTests"
Cohesion: 0.26
Nodes (4): affected_targets(), install_open_intake(), intake_question(), IntakeContractTests

### Community 86 - "browser_state_commands.py"
Cohesion: 0.23
Nodes (27): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+19 more)

### Community 87 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 88 - "build_agent_identity"
Cohesion: 0.27
Nodes (8): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe()

### Community 89 - "storage.py"
Cohesion: 0.20
Nodes (19): build_reference_set_paths(), build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path, Version-neutral on-disk layout for QA run artifacts. (+11 more)

### Community 91 - "finalization_learning.py"
Cohesion: 0.19
Nodes (24): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+16 more)

### Community 92 - "cases.py"
Cohesion: 0.35
Nodes (13): validate_cms_case(), validate_expectation_source(), Any, Workflow graph and coverage-row validation for run plans., _validate_case(), _validate_case_evidence(), _validate_checkpoints(), validate_coverage() (+5 more)

### Community 93 - "run_next_delivery.py"
Cohesion: 0.35
Nodes (17): command_action(), input_action(), ledger_flags(), _load_review_selection(), Any, Authority, Path, Deterministic ticket preparation and delivery stages for ``run-next``. (+9 more)

### Community 94 - "plan_impact.py"
Cohesion: 0.21
Nodes (18): _assignment_for_case(), derive_memory_effects(), _execution_queue(), memory_effect_for_binding(), Any, Canonical structural effects for specialist memory bindings., Derive the only currently supported specialist plan effect. Delivery alone…, _record_payload() (+10 more)

### Community 95 - "expect_object"
Cohesion: 0.10
Nodes (80): _validate_cohort(), _validate_pair(), expect_enum(), expect_keys(), expect_object(), expect_shell_safe_argument(), expect_string(), expect_string_list() (+72 more)

### Community 96 - "OrchestrationStore"
Cohesion: 0.19
Nodes (10): OrchestrationStore, Any, Path, PathLike, Create generation-zero state exactly once under the mutation lock., Apply a global transition if the complete inspected snapshot is current., Remove one lane's mutable rows so a lane CAS cannot edit peers/global authority., Merge one lane transition while accepting unrelated lane progress. (+2 more)

### Community 97 - "compile_reuse_input"
Cohesion: 0.22
Nodes (5): compile_reuse_input(), Bind exact path parameters; never rewrite selectors, assertions or effects., Resolve whole workflows or individual steps; leave all coverage untouched., _route_bind(), WorkflowReuseTests

### Community 98 - "build_developer_action_review"
Cohesion: 0.32
Nodes (5): build_developer_action_review(), Build a digest-bound board whose typed selections cannot drift., Provider-independent draft readiness; delivery never controls QA results., DeveloperActionTests, minimal_review_inputs()

### Community 99 - "run_next_remediation.py"
Cohesion: 0.26
Nodes (25): _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target(), _pr_manifest_gate() (+17 more)

### Community 103 - "build_result_handoff"
Cohesion: 0.17
Nodes (14): build_result_handoff(), _coverage(), FindingDisposition, Any, Deterministic, complete human handoff projected from accepted run artifacts., Require a one-to-one disposition for every accepted finding. Readiness is…, render_result_handoff(), _screenshot_delivery() (+6 more)

### Community 104 - "records.py"
Cohesion: 0.07
Nodes (64): Public constants for the browser-QA learning-loop v3 contract., Deterministic specialist memory delivery projection and validation., Validate one specialist's normalized, byte-bounded memory envelope., validate_packet_memory(), _packet_record(), Machine-derived validation authority for delivered memory feedback., build_console_annotations(), build_peer_insights() (+56 more)

### Community 105 - "test_performance_benchmark.py"
Cohesion: 0.36
Nodes (7): benchmark_plan(), benchmark_spans(), multi_role_spans(), pair_fixture(), PerformanceBenchmarkTests, single_role_spans(), span_fixture()

### Community 106 - "PlaywrightHostTests"
Cohesion: 0.16
Nodes (3): PlaywrightHost, One concrete JSON-lines process; credentials remain in process memory., PlaywrightHostTests

### Community 107 - "performance_commands.py"
Cohesion: 0.43
Nodes (7): _benchmark(), Any, Emit, CLI handlers for explicitly non-authoritative performance telemetry., _record_span(), _reuse_summary(), _summary()

### Community 108 - "BrowserFixture"
Cohesion: 0.15
Nodes (15): RuntimeError, author(), main(), Path, _load_skill_version(), Read the installable skill version from its single package authority., Path, reuse_summary() (+7 more)

### Community 109 - "run_next_batch.py"
Cohesion: 0.24
Nodes (11): _action_order(), build_run_next_batch(), Any, Sealed batch envelope for one or more canonical ``run-next`` actions., Validate one exact run-next batch and every nested action., Wrap independently sealed actions in one deterministic public envelope., _snapshot_digest(), validate_run_next_batch() (+3 more)

### Community 110 - "BrowserCapabilityCache"
Cohesion: 0.14
Nodes (10): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+2 more)

### Community 113 - "digest"
Cohesion: 0.07
Nodes (69): digest(), merge_referral_candidates(), Any, Namespaced specialist findings retain source evidence and join ordinary Lead…, _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates() (+61 more)

### Community 114 - "jira.py"
Cohesion: 0.13
Nodes (22): field_format(), jira_issue_identity(), jira_readback_fields(), jira_required_fields(), jira_site(), jira_summary_query(), _numeric_id(), parse_jira_url() (+14 more)

### Community 115 - "summary.py"
Cohesion: 0.35
Nodes (11): _draft_next_action(), _next_action(), Any, Ticket publication result recording and Lead handoff summary., Return deterministic ticket counts and only selected incomplete work., record_ticket_result(), _summarize_finding(), summarize_ticket_completion() (+3 more)

### Community 116 - "rendering.py"
Cohesion: 0.19
Nodes (19): jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract., display_json_value(), _fix_source(), md_bullets(), md_escape() (+11 more)

### Community 117 - "compile_plan_assignments"
Cohesion: 0.43
Nodes (4): compile_plan_assignments(), Any, Fill derived routing for intent-only plans; retain explicit historical inputs.…, AssignmentCompilerTests

### Community 118 - "agent_summary.py"
Cohesion: 0.48
Nodes (6): _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents()

### Community 119 - "cms_plan_fixture"
Cohesion: 0.17
Nodes (4): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, profile_plan()

### Community 120 - "run_next.py"
Cohesion: 0.14
Nodes (31): _advance_referrals(), _all_handoff_authority(), _console_annotation_action(), authority_row(), build_run_next_action(), command_argv(), Any, Path (+23 more)

### Community 121 - "_completed_authority"
Cohesion: 0.09
Nodes (29): build_learning_trace(), build_persisted_learning_trace(), _fixed_target(), load_persisted_mapper_validation(), project_target_agents(), Any, Roster-bound target identity projections for observable learning., Build cross-role source-to-evidence rows from persisted receipts. (+21 more)

### Community 122 - "run_next_execution.py"
Cohesion: 0.28
Nodes (25): is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., input_schema(), active_assignment_action(), _assignment_lane(), assignment_projection(), _binding_actor(), browser_binding_open_action() (+17 more)

### Community 123 - "qa_harness_lib/constants.py"
Cohesion: 0.31
Nodes (9): Stable schema, status, routing, and safety constants., orchestration_start_action(), _preflight_command(), _present(), Any, Path, Deterministic pre-orchestration bootstrap actions for ``run-next``., Return the one exact setup, preflight, or initialization action. (+1 more)

### Community 124 - "action_review.py"
Cohesion: 0.14
Nodes (29): build_action_selection_from_input(), build_intake_action_selection(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build one selection from an exact typed choice artifact., Project an explicit run-wide filing grant onto the current validated findings. (+21 more)

### Community 129 - "host_executor.py"
Cohesion: 0.18
Nodes (14): next_attachment_lease_sequence(), Return the active claim generation and its next append-only lease sequence., host_worker_digest(), lead_host_input(), Any, Path, Lead-only CDP authority is derived from real host observations and process…, execute_browser_queue() (+6 more)

### Community 136 - "intake.py"
Cohesion: 0.08
Nodes (35): build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document., bind_intake(), build_intake_template(), build_mapper_packet(), Any (+27 more)

## Knowledge Gaps
- **134 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+129 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `HarnessError`, `host_executor.py`, `test_jira_attachments.py`, `retest.py`, `canonical_text`, `verify_artifact_seal`, `intake.py`, `core.py`, `catalog.py`, `derive_feedback_evaluation`, `lanes.py`, `orchestration/__init__.py`, `validate_handoff_peer_delivery`, `expect_stable_id`, `test_orchestration_contract.py`, `plan.py`, `performance.py`, `browser.py`, `github_attachments.py`, `run_next_preplan.py`, `document_digest`, `test_worker_turn.py`, `run_next_authority.py`, `expect_bool`, `diagnose_memory`, `test_memory_cli.py`, `effort.py`, `configuration.py`, `test_observations_action_handoff.py`, `referrals.py`, `mapper_execution.py`, `benchmark.py`, `orchestration_commands.py`, `browser_state_commands.py`, `storage.py`, `cases.py`, `run_next_delivery.py`, `plan_impact.py`, `expect_object`, `compile_reuse_input`, `run_next_remediation.py`, `build_result_handoff`, `records.py`, `run_next_batch.py`, `digest`, `jira.py`, `compile_plan_assignments`, `run_next.py`, `run_next_execution.py`, `action_review.py`?**
  _High betweenness centrality (0.149) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `host_executor.py`, `test_jira_attachments.py`, `run_cli`, `retest.py`, `canonical_text`, `verify_artifact_seal`, `intake.py`, `core.py`, `cli/__init__.py`, `WorkerTurnController`, `load_finalization_authority`, `orchestration/__init__.py`, `write_json`, `fail`, `test_orchestration_contract.py`, `MemoryStore`, `github_attachments.py`, `document_digest`, `JiraApi`, `run_next_authority.py`, `canonical_json`, `expect_bool`, `JiraUploadRecoveryTests`, `diagnose_memory`, `test_memory_cli.py`, `plan_fixture`, `effort.py`, `memory_commands.py`, `assignment_lane_authority_digest`, `configuration.py`, `test_observations_action_handoff.py`, `referrals.py`, `mapper_execution.py`, `orchestration_commands.py`, `doctor_retention.py`, `build_agent_identity`, `finalization_learning.py`, `plan_impact.py`, `expect_object`, `OrchestrationStore`, `build_developer_action_review`, `run_next_remediation.py`, `.initialize`, `build_result_handoff`, `test_performance_benchmark.py`, `run_next_batch.py`, `BrowserCapabilityCache`, `digest`, `summary.py`, `compile_plan_assignments`, `_completed_authority`?**
  _High betweenness centrality (0.116) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `HarnessError`, `materialize_completed_run`, `run_cli`, `scan_fixture`, `enable_learning_workspace`, `derive_feedback_evaluation`, `refresh_plan_intake`, `write_json`, `github_attachments.py`, `GitHubScreenshotsTests`, `test_memory_cli.py`, `learning_loop_e2e_fixtures.py`, `._authority`, `ModelRoutingContractTests`, `test_observations_action_handoff.py`, `referrals.py`, `IntakeContractTests`, `build_agent_identity`, `compile_reuse_input`, `.initialize`, `jira.py`, `compile_plan_assignments`, `cms_plan_fixture`, `_completed_authority`?**
  _High betweenness centrality (0.077) - this node is a cross-community bridge._
- **Are the 35 inferred relationships involving `HarnessError` (e.g. with `AssignmentCompilerTests` and `BrowserBindingContractTests`) actually correct?**
  _`HarnessError` has 35 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _134 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12156633547632963 - nodes in this community are weakly interconnected._
- **Should `HarnessError` be split into smaller, more focused modules?**
  _Cohesion score 0.12336719883889695 - nodes in this community are weakly interconnected._