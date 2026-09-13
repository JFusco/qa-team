# Graph Report - qa-team-native-browser-fix  (2026-09-12)

## Corpus Check
- 298 files · ~286,236 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3955 nodes · 18435 edges · 112 communities (98 shown, 14 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 523 edges (avg confidence: 0.64)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `fd129011`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- HarnessError
- materialize_completed_run
- jira_attachments.py
- memory/__init__.py
- digest
- jira.py
- expect_keys
- scan_fixture
- SetupScriptTests
- finalization.py
- doctor_retention.py
- host_executor.py
- execution/handoff.py
- fail
- on-merge-sync.cjs
- WorkerTurnController
- browser_state_commands.py
- audit-plan-candidates.cjs
- playwright_capture.mjs
- validation.py
- orchestration/__init__.py
- browser_bindings.py
- learning_commands.py
- write_json
- storage.py
- plans.cjs
- wiki-graph.cjs
- run_cli
- OrchestrationFixtures
- archive-plan.cjs
- viewer.js
- routing.cjs
- MemoryStore
- @commitlint/cli
- common.cjs
- expect_object
- scripts
- performance.py
- test_orchestration_contract.py
- check.cjs
- github_attachments.py
- test_harness_architecture.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- start_browser_call
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- ._prepared
- JiraApi
- validate_orchestration_state
- intake.py
- run_finalization.py
- RetestCaptureBindingTests
- expect_bool
- setup.sh
- package.json
- JiraUploadRecoveryTests
- GitHubScreenshotsTests
- scripts/jira_upload.py
- seal_artifact
- DeliveryGateTests
- test_memory_cli.py
- routing.js
- validate_skill.py
- learning_loop_e2e_fixtures.py
- playwright_host.mjs
- merge_run_fixture
- document_digest
- canonical_json
- execution/__init__.py
- collect
- configuration.py
- ._authority
- plan_fixture
- test_observations_action_handoff.py
- referrals.py
- persistence.py
- doctor.py
- load_mapper_packet_authority
- test_worker_turn.py
- orchestration_commands.py
- summary.py
- cms_plan_fixture
- JiraScreenshotFilesTests
- dates.cjs
- .initialize_run
- validate_run_next_batch
- ActionSelectionRemediationTests
- finalization_learning.py
- agent_summary.py
- ticket_action.py
- materialize_cli_peer_run
- expect_string
- OrchestrationStore
- expect_stable_id
- merge_referral_outcomes
- .initialize
- semantic-release
- @semantic-release/npm
- build_result_handoff
- compile_plan_assignments
- planning/templates.py
- BrowserCapabilityCache
- @playwright/test
- candidates.py
- expect_int
- feedback_comparison.py
- action_review.py
- run_next.py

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
10. `expect_list()` - 204 edges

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

## Communities (112 total, 14 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.15
Nodes (47): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), dispatch() (+39 more)

### Community 1 - "HarnessError"
Cohesion: 0.14
Nodes (38): HarnessError, Exception, Expected command failure with a stable machine-readable code., _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall() (+30 more)

### Community 2 - "materialize_completed_run"
Cohesion: 0.15
Nodes (22): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation. (+14 more)

### Community 3 - "jira_attachments.py"
Cohesion: 0.15
Nodes (23): attachment_name(), evidence_description(), main(), No match permits an initial upload; an uncertain upload always requires a new…, Append deterministic filename/caption bullets without changing other rich nodes., Stage only explicitly listed, reviewed images; bind exact bytes before upload., reconcile(), screenshot_bytes() (+15 more)

### Community 4 - "memory/__init__.py"
Cohesion: 0.08
Nodes (53): Public constants for the browser-QA learning-loop v3 contract., Deterministic, namespace-scoped QA learning-loop primitives. The JSON catalog…, _approval_map(), forget_memory(), inspect_memory(), _merged_record(), plan_memory_promotion(), prune_memory() (+45 more)

### Community 5 - "digest"
Cohesion: 0.08
Nodes (52): digest(), memory_delivery_bindings(), memory_delivery_receipts_digest(), packet_rows(), project_memory_delivery(), Any, Deterministic specialist memory delivery projection and validation., Project one assignment's compact, binding-aware memory envelope. (+44 more)

### Community 6 - "jira.py"
Cohesion: 0.05
Nodes (85): _blocks(), document(), heading(), _inline(), items(), labeled_items(), main(), markdown() (+77 more)

### Community 7 - "expect_keys"
Cohesion: 0.11
Nodes (71): canonical_text(), expect_digest(), expect_keys(), verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., _validate_candidates(), validate_case_selector() (+63 more)

### Community 8 - "scan_fixture"
Cohesion: 0.03
Nodes (9): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, scan_fixture(), HarnessContractFinalizationTests, HarnessContractTests, HarnessMergeTicketingTests, HarnessTicketProviderTests (+1 more)

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "finalization.py"
Cohesion: 0.09
Nodes (36): _derive_outcome(), finalize_run(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting., _summarize_coverage(), _summarize_remediation(), _summarize_tickets_findings_cleanup() (+28 more)

### Community 11 - "doctor_retention.py"
Cohesion: 0.43
Nodes (16): _check(), _console_authority(), diagnose_retention(), _exists(), _output_state(), Any, Path, Artifact-derived retention and review state for ``memory-doctor``. (+8 more)

### Community 12 - "host_executor.py"
Cohesion: 0.06
Nodes (43): ArgumentParser, main(), print_json(), Any, Stable command-line entry points., _add_action_authority_arguments(), _add_action_parsers(), add_common_input() (+35 more)

### Community 13 - "execution/handoff.py"
Cohesion: 0.09
Nodes (47): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+39 more)

### Community 14 - "fail"
Cohesion: 0.09
Nodes (66): expect_enum(), expect_url(), fail(), Validate one canonical expected or observed browser predicate/value., validate_action_observation(), validate_top(), canonical_http_origin(), CaptureTargetBinding (+58 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "WorkerTurnController"
Cohesion: 0.18
Nodes (10): Any, Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., One durable browser binding used by an assignment-local action loop., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local., WorkerRecoveryResult (+2 more)

### Community 17 - "browser_state_commands.py"
Cohesion: 0.24
Nodes (26): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+18 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "validation.py"
Cohesion: 0.10
Nodes (57): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+49 more)

### Community 21 - "orchestration/__init__.py"
Cohesion: 0.11
Nodes (35): Transfer a closed specialist interruption after revocation and Lead attach., transition_to_lead_fallback(), Deterministic browser ownership, recovery, and run orchestration contracts., assignment_lane_authority_digest(), assignment_lane_authority_projection(), _assignment_rows(), build_assignment_lanes(), _optional_digest() (+27 more)

### Community 22 - "browser_bindings.py"
Cohesion: 0.14
Nodes (23): append_browser_binding_attestation(), append_browser_binding_revocation(), BrowserBindingStore, Any, datetime, Path, PathLike, Browser-binding attestations, revocations, and immutable receipt storage. (+15 more)

### Community 23 - "learning_commands.py"
Cohesion: 0.13
Nodes (38): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+30 more)

### Community 24 - "write_json"
Cohesion: 0.13
Nodes (21): console_observations_fixture(), ConsoleObservationContractTests, KnownConsoleNoiseLifecycleTests, Path, MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), MemoryBindingTests (+13 more)

### Community 25 - "storage.py"
Cohesion: 0.20
Nodes (19): build_reference_set_paths(), build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path, Version-neutral on-disk layout for QA run artifacts. (+11 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.14
Nodes (24): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+16 more)

### Community 28 - "run_cli"
Cohesion: 0.06
Nodes (38): attachment_lease_input_path(), Path, Project the canonical append-only input path for the next live-tab probe., Compiled assignments preserve expertise/independence without risk-based waits., materialize_canonical_learning_run(), Complete one stable run after automatic plan recall and packet projection., cli_json_bytes(), enable_learning_workspace() (+30 more)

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
Cohesion: 0.16
Nodes (12): init_memory_store(), MemoryStore, Any, Path, PathLike, One JSON catalog authority with CAS-safe writes and promotion history., Persist every distinct receipt as immutable source-keyed history., Read catalog and immutable promotion history under one lock. (+4 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "expect_object"
Cohesion: 0.06
Nodes (84): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), expect_id_list(), expect_list(), expect_object(), has_secret() (+76 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+18 more)

### Community 38 - "performance.py"
Cohesion: 0.06
Nodes (75): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+67 more)

### Community 39 - "test_orchestration_contract.py"
Cohesion: 0.15
Nodes (12): Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_sidecars(), Validate the global claim chain and return historical/current claim state., validate_claim_history(), Enforce one assignment, handoff tip, and cleanup identity per lineage., Enforce one same-worker access probe, then freshly claimed Lead takeover. The…, validate_attempt_lineages(), validate_recovery_policy() (+4 more)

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

### Community 46 - "start_browser_call"
Cohesion: 0.12
Nodes (14): complete_browser_call(), Any, Close the current call and bind the result to its fenced executor., _seal_state(), Any, Append the next immutable plan-compiled browser action. The caller supplies…, _seal_state(), start_browser_call() (+6 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.19
Nodes (6): BaseHTTPRequestHandler, FixtureHandler, node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "._prepared"
Cohesion: 0.16
Nodes (5): ExecutionProofPromotionTests, MemoryPersistedRecallGateTests, Path, _read(), MemoryRunFinalizationV2Tests

### Community 50 - "JiraApi"
Cohesion: 0.12
Nodes (14): FakeJira, JiraApiTransportTests, QaApiUploadAuthorizationTests, REST multipart transport, durable upload recovery, and current QA authorization., ResponseOpener, issue_destination(), JiraApi, JiraApiError (+6 more)

### Community 51 - "validate_orchestration_state"
Cohesion: 0.21
Nodes (22): Bind every packet-compiled call to the exact lease consumed at start., validate_call_attachment_leases(), Validate sealed consequential-action authorizations by stable ID., validate_authorizations(), _deferred_recovery_assignment_ids(), Any, Private cross-artifact checks used by the orchestration state contract., Return assignments whose lane proves recovery/fallback is in flight. (+14 more)

### Community 52 - "intake.py"
Cohesion: 0.10
Nodes (32): build_mapper_memory_probe_result(), build_mapper_memory_projection(), _compile_record_probes(), _delivery(), _memory_status(), _packet_probes(), project_mapper_memory_receipts(), Any (+24 more)

### Community 53 - "run_finalization.py"
Cohesion: 0.09
Nodes (45): _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition., _review_candidate_ids() (+37 more)

### Community 55 - "expect_bool"
Cohesion: 0.15
Nodes (28): expect_bool(), Run-wide, privacy-safe network anomaly capture and Lead reconciliation. The…, Bind a defect disposition to the exact occurrence and later ledger proof., _validate_finding_binding(), validate_network_occurrence(), _validate_observation_decision(), _validate_route(), Any (+20 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 59 - "GitHubScreenshotsTests"
Cohesion: 0.15
Nodes (4): FakeGitHub, GitHubScreenshotsTests, Path, A saved remote model: writes replace local refs exactly as gh does.

### Community 60 - "scripts/jira_upload.py"
Cohesion: 0.45
Nodes (10): artifact_paths(), binding(), main(), Any, Namespace, Path, upload(), upload_state() (+2 more)

### Community 61 - "seal_artifact"
Cohesion: 0.27
Nodes (10): seal_artifact(), MemoryDoctorAuthorityV2Tests, _approval(), _invoke(), MemoryReviewCliV2Tests, Any, Path, _read() (+2 more)

### Community 63 - "test_memory_cli.py"
Cohesion: 0.06
Nodes (64): advance_browser_claim(), Advance one explicit claim/release handshake transition., attachment_lease_observation(), attest_fixture_browser_binding(), bootstrap_decision(), bootstrap_decision_for_setup(), bootstrap_observation(), browser_binding_attestation() (+56 more)

### Community 66 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.28
Nodes (20): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+12 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.24
Nodes (12): allowedOrigins, attach(), { chromium }, consoleEvents, execute(), identity(), inScope(), lines (+4 more)

### Community 68 - "merge_run_fixture"
Cohesion: 0.04
Nodes (57): build_memory_feedback(), Any, Derive every feedback field from persisted delivery and run authority., cms_publish_trace_fixture(), Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), remediation_plan_fixture(), AuthorityHandoffs (+49 more)

### Community 69 - "document_digest"
Cohesion: 0.08
Nodes (61): canonical_ticket_target(), derive_disposition(), document_digest(), evidence_dimension(), finding_key(), Any, Shared constants, deterministic serialization, and validation primitives., summarize_checkpoints() (+53 more)

### Community 70 - "canonical_json"
Cohesion: 0.11
Nodes (61): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor() (+53 more)

### Community 72 - "collect"
Cohesion: 0.38
Nodes (5): collect(), layer(), main(), Path, TestSuite

### Community 74 - "configuration.py"
Cohesion: 0.19
Nodes (26): build_learning_session(), build_memory_configuration(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration(), memory_configuration_path() (+18 more)

### Community 76 - "plan_fixture"
Cohesion: 0.07
Nodes (19): fixture_plan(), Real Lead CDP fallback: compiled intent through executed browser proof and…, _bind_workflow_sources(), plan_fixture(), Bind workflow source descriptors into the sealed intake authority., Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), affected_targets() (+11 more)

### Community 77 - "test_observations_action_handoff.py"
Cohesion: 0.09
Nodes (37): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_log() (+29 more)

### Community 78 - "referrals.py"
Cohesion: 0.12
Nodes (30): AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., _merge_findings(), _merge_handoff_content(), merge_run(), _probable_duplicates(), Any, merge_referral_candidates() (+22 more)

### Community 79 - "persistence.py"
Cohesion: 0.35
Nodes (11): browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path, Immutable persistence boundary for browser-call before/after sidecars., Return the canonical, lineage-scoped path for one call sidecar. (+3 more)

### Community 80 - "doctor.py"
Cohesion: 0.28
Nodes (17): load_console_authorities(), Path, Load exact run-local console pairs, returning the first missing source., _canonical_read(), diagnose_memory(), _doctor_check(), _encoded_json(), _feedback_state() (+9 more)

### Community 81 - "load_mapper_packet_authority"
Cohesion: 0.20
Nodes (19): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), build_mapper_validation_receipt() (+11 more)

### Community 82 - "test_worker_turn.py"
Cohesion: 0.15
Nodes (14): Barrier, RuntimeError, _load_skill_version(), Read the installable skill version from its single package authority., _assignment(), _controller(), FailingOpenAdapter, FailingResumeAdapter (+6 more)

### Community 83 - "orchestration_commands.py"
Cohesion: 0.23
Nodes (23): agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run() (+15 more)

### Community 84 - "summary.py"
Cohesion: 0.35
Nodes (11): _draft_next_action(), _next_action(), Any, Ticket publication result recording and Lead handoff summary., Return deterministic ticket counts and only selected incomplete work., record_ticket_result(), _summarize_finding(), summarize_ticket_completion() (+3 more)

### Community 85 - "cms_plan_fixture"
Cohesion: 0.17
Nodes (4): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, profile_plan()

### Community 86 - "JiraScreenshotFilesTests"
Cohesion: 0.21
Nodes (4): issue_attachments(), JiraScreenshotDeliveryTests, JiraScreenshotFilesTests, Path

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
Cohesion: 0.12
Nodes (42): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+34 more)

### Community 92 - "agent_summary.py"
Cohesion: 0.48
Nodes (6): _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents()

### Community 93 - "ticket_action.py"
Cohesion: 0.23
Nodes (14): Validate an optional review/selection pair against current write authority., validate_action_authority(), build_ticket_action(), _effective_provider_operation(), _provider_payload(), Any, Canonical per-finding authority emitted immediately before provider work., Build deterministic current-authority proof before a provider call. (+6 more)

### Community 94 - "materialize_cli_peer_run"
Cohesion: 0.51
Nodes (4): learning_session(), materialize_cli_peer_run(), OrchestrationKnowledgeGateCliTests, Path

### Community 95 - "expect_string"
Cohesion: 0.13
Nodes (42): expect_shell_safe_argument(), expect_string(), expect_string_list(), Reject strings that execute or escape when a downstream CLI uses double quotes., Any, Validation phases for the Lead-owned run contract., _validate_browser_profiles(), validate_contract() (+34 more)

### Community 96 - "OrchestrationStore"
Cohesion: 0.13
Nodes (18): Event, Queue, OrchestrationStore, Any, Path, PathLike, Create generation-zero state exactly once under the mutation lock., Apply a global transition if the complete inspected snapshot is current. (+10 more)

### Community 97 - "expect_stable_id"
Cohesion: 0.06
Nodes (71): Stable schema, status, routing, and safety constants., build_assignment_identity(), expect_stable_id(), Require an exact, unambiguous logical identity from the fixed roster., Project a unique task identity for one fixed-roster assignment slot., Require an exact fixed-roster identity and deterministic task slot label., validate_agent_identity(), validate_assignment_identity() (+63 more)

### Community 98 - "merge_referral_outcomes"
Cohesion: 0.38
Nodes (4): merge_referral_outcomes(), A required child's unresolved or noncritical result cannot become a pass., completed_child(), ReferralReportTests

### Community 103 - "build_result_handoff"
Cohesion: 0.17
Nodes (14): build_result_handoff(), _coverage(), FindingDisposition, Any, Deterministic, complete human handoff projected from accepted run artifacts., Require a one-to-one disposition for every accepted finding. Readiness is…, render_result_handoff(), _screenshot_delivery() (+6 more)

### Community 107 - "compile_plan_assignments"
Cohesion: 0.43
Nodes (4): compile_plan_assignments(), Any, Fill derived routing for intent-only plans; retain explicit historical inputs.…, AssignmentCompilerTests

### Community 109 - "planning/templates.py"
Cohesion: 0.16
Nodes (18): build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document., build_intake_template(), Return a sealed, author-editable intake starting shape., build_plan_input_template(), build_plan_template() (+10 more)

### Community 110 - "BrowserCapabilityCache"
Cohesion: 0.17
Nodes (9): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+1 more)

### Community 113 - "candidates.py"
Cohesion: 0.06
Nodes (67): _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates(), _finding_is_promotable() (+59 more)

### Community 117 - "expect_int"
Cohesion: 0.15
Nodes (25): expect_int(), _prepare_handoff(), Any, Validation of canonical ledger source and takeover attribution., Validate packet assignment separately from the actual handoff executor., validate_ledger_sources(), Any, Retain reported host values, or explicit ``unreported`` for unavailable fields.… (+17 more)

### Community 121 - "feedback_comparison.py"
Cohesion: 0.19
Nodes (25): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+17 more)

### Community 124 - "action_review.py"
Cohesion: 0.13
Nodes (29): build_action_selection_from_input(), build_developer_action_review(), build_intake_action_selection(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build a digest-bound board whose typed selections cannot drift. (+21 more)

### Community 125 - "run_next.py"
Cohesion: 0.05
Nodes (143): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., build_browser_bootstrap_decision(), _derive_capability(), Any, Bind successful attach/create proof to setup coordinates and roster authority., Build a sealed pre-orchestration decision from bounded capability evidence., Validate and rederive a sealed bootstrap decision. (+135 more)

## Knowledge Gaps
- **134 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+129 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `HarnessError`, `jira_attachments.py`, `memory/__init__.py`, `digest`, `jira.py`, `expect_keys`, `finalization.py`, `host_executor.py`, `execution/handoff.py`, `browser_state_commands.py`, `validation.py`, `orchestration/__init__.py`, `browser_bindings.py`, `learning_commands.py`, `storage.py`, `OrchestrationFixtures`, `expect_object`, `performance.py`, `test_orchestration_contract.py`, `github_attachments.py`, `start_browser_call`, `validate_orchestration_state`, `intake.py`, `expect_bool`, `test_memory_cli.py`, `document_digest`, `canonical_json`, `test_observations_action_handoff.py`, `referrals.py`, `persistence.py`, `doctor.py`, `load_mapper_packet_authority`, `orchestration_commands.py`, `validate_run_next_batch`, `ticket_action.py`, `expect_string`, `expect_stable_id`, `build_result_handoff`, `compile_plan_assignments`, `candidates.py`, `expect_int`, `feedback_comparison.py`, `action_review.py`, `run_next.py`?**
  _High betweenness centrality (0.160) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `memory/__init__.py`, `jira.py`, `expect_keys`, `finalization.py`, `doctor_retention.py`, `host_executor.py`, `fail`, `WorkerTurnController`, `validation.py`, `orchestration/__init__.py`, `browser_bindings.py`, `learning_commands.py`, `write_json`, `run_cli`, `OrchestrationFixtures`, `MemoryStore`, `performance.py`, `test_orchestration_contract.py`, `github_attachments.py`, `._prepared`, `JiraApi`, `run_finalization.py`, `JiraUploadRecoveryTests`, `seal_artifact`, `test_memory_cli.py`, `document_digest`, `canonical_json`, `configuration.py`, `test_observations_action_handoff.py`, `referrals.py`, `doctor.py`, `load_mapper_packet_authority`, `orchestration_commands.py`, `summary.py`, `.initialize_run`, `validate_run_next_batch`, `finalization_learning.py`, `expect_string`, `OrchestrationStore`, `expect_stable_id`, `.initialize`, `build_result_handoff`, `compile_plan_assignments`, `planning/templates.py`, `BrowserCapabilityCache`, `candidates.py`, `action_review.py`, `run_next.py`?**
  _High betweenness centrality (0.085) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `HarnessError`, `materialize_completed_run`, `jira.py`, `scan_fixture`, `write_json`, `run_cli`, `start_browser_call`, `GitHubScreenshotsTests`, `test_memory_cli.py`, `merge_run_fixture`, `._authority`, `test_observations_action_handoff.py`, `referrals.py`, `cms_plan_fixture`, `.initialize_run`, `.initialize`, `compile_plan_assignments`, `candidates.py`, `feedback_comparison.py`?**
  _High betweenness centrality (0.055) - this node is a cross-community bridge._
- **Are the 35 inferred relationships involving `HarnessError` (e.g. with `AssignmentCompilerTests` and `BrowserBindingContractTests`) actually correct?**
  _`HarnessError` has 35 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _134 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `HarnessError` be split into smaller, more focused modules?**
  _Cohesion score 0.14153561517113783 - nodes in this community are weakly interconnected._
- **Should `materialize_completed_run` be split into smaller, more focused modules?**
  _Cohesion score 0.1461794019933555 - nodes in this community are weakly interconnected._