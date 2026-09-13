# Graph Report - qa-team  (2026-09-12)

## Corpus Check
- 299 files · ~286,904 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3959 nodes · 18456 edges · 137 communities (121 shown, 16 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 526 edges (avg confidence: 0.64)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b30c9a68`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- lifecycle.py
- run_cli
- test_jira_attachments.py
- record_binding.py
- feedback.py
- manifest_build.py
- expect_object
- scan_fixture
- SetupScriptTests
- finalization.py
- HarnessError
- cli/__init__.py
- catalog.py
- browser.py
- on-merge-sync.cjs
- refresh_plan_intake
- browser_state_commands.py
- audit-plan-candidates.cjs
- playwright_capture.mjs
- validate_plan
- seal_artifact
- orchestration/__init__.py
- learning_commands.py
- memory_record
- storage.py
- plans.cjs
- wiki-graph.cjs
- test_memory_mapper_gate.py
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
- document_digest
- check.cjs
- github_attachments.py
- test_harness_architecture.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- run_next.py
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- ._prepared
- JiraApi
- validate_orchestration_state
- mapper_receipts.py
- run_finalization.py
- RetestCaptureBindingTests
- expect_bool
- setup.sh
- package.json
- JiraUploadRecoveryTests
- GitHubScreenshotsTests
- scripts/jira_upload.py
- test_memory_review_cli_v2.py
- DeliveryGateTests
- qa_harness.py
- routing.js
- validate_skill.py
- learning_loop_e2e_fixtures.py
- playwright_host.mjs
- merge_run_fixture
- peer.py
- memory_commands.py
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
- WorkerTurnController
- orchestration_commands.py
- summary.py
- cms_plan_fixture
- JiraScreenshotFilesTests
- dates.cjs
- .initialize_run
- build_run_next_batch
- ActionSelectionRemediationTests
- finalization_learning.py
- build_agent_packets
- ticket_action.py
- materialize_cli_peer_run
- expect_string
- OrchestrationStore
- expect_keys
- test_referral_report.py
- run_next_remediation.py
- .initialize
- semantic-release
- @semantic-release/npm
- build_result_handoff
- validate_learning_session
- attachment_lease.py
- test_peer_learning_v2.py
- compile_plan_assignments
- run_finalization_artifacts.py
- intake.py
- BrowserCapabilityCache
- host_executor.py
- @playwright/test
- digest
- jira.py
- jira_fixture
- manifest.py
- core.py
- render_ticket
- test_jira_formatting.py
- run_next_delivery.py
- feedback_comparison.py
- command_argv
- learning_identity.py
- action_review.py
- build_run_next_action
- run_next_preplan.py
- report_context.py
- console.py
- PlaywrightHostTests
- peer_classification.py
- BrowserFixture
- run_next_bootstrap.py
- RunNextTailContractTests
- blocked_learning_action
- execution_templates.py
- validate_intake_lineage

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
- `upload()` --calls--> `screenshot_bytes()`  [EXTRACTED]
  skills/jira-ticket-creator/scripts/jira_upload.py → scripts/qa_harness_lib/tickets/jira_attachment_files.py
- `artifact_paths()` --calls--> `verify_staged()`  [EXTRACTED]
  skills/jira-ticket-creator/scripts/jira_upload.py → scripts/qa_harness_lib/tickets/jira_attachment_files.py

## Import Cycles
- None detected.

## Communities (137 total, 16 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.14
Nodes (51): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), dispatch() (+43 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.19
Nodes (30): _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session(), _persist_immutable() (+22 more)

### Community 2 - "run_cli"
Cohesion: 0.08
Nodes (32): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation. (+24 more)

### Community 3 - "test_jira_attachments.py"
Cohesion: 0.14
Nodes (25): attachment_name(), evidence_description(), main(), No match permits an initial upload; an uncertain upload always requires a new…, Append deterministic filename/caption bullets without changing other rich nodes., Stage only explicitly listed, reviewed images; bind exact bytes before upload., reconcile(), screenshot_bytes() (+17 more)

### Community 4 - "record_binding.py"
Cohesion: 0.38
Nodes (11): _binding_case_selectors(), _binding_console_safe(), _binding_overlap(), _binding_payload(), _binding_project_match(), _binding_score(), _binding_variant_compatible(), project_memory_selection() (+3 more)

### Community 5 - "feedback.py"
Cohesion: 0.08
Nodes (51): memory_delivery_bindings(), memory_delivery_receipts_digest(), packet_rows(), project_memory_delivery(), Any, Deterministic specialist memory delivery projection and validation., Project one assignment's compact, binding-aware memory envelope., Normalize the persisted specialist packet set without inventing rows. (+43 more)

### Community 6 - "manifest_build.py"
Cohesion: 0.24
Nodes (19): cms_legacy_finding_identity(), required_provider_fields(), tracking_key(), build_scan_plan(), Any, Deterministic tracker duplicate-scan planning., finding_screenshots(), render_jira_fields() (+11 more)

### Community 7 - "expect_object"
Cohesion: 0.08
Nodes (89): canonical_text(), expect_digest(), expect_object(), verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., _validate_candidates(), validate_case_selector() (+81 more)

### Community 8 - "scan_fixture"
Cohesion: 0.05
Nodes (4): scan_fixture(), HarnessContractTests, HarnessMergeTicketingTests, HarnessTicketProviderTests

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "finalization.py"
Cohesion: 0.19
Nodes (18): _derive_outcome(), finalize_run(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting., _summarize_coverage(), _summarize_remediation(), _summarize_tickets_findings_cleanup() (+10 more)

### Community 11 - "HarnessError"
Cohesion: 0.26
Nodes (21): HarnessError, Exception, Expected command failure with a stable machine-readable code., Revalidate and accept exactly one receipt-bound tip per lineage., validated_handoff_tips(), _check(), _console_authority(), diagnose_retention() (+13 more)

### Community 12 - "cli/__init__.py"
Cohesion: 0.23
Nodes (21): ArgumentParser, main(), print_json(), Any, Stable command-line entry points., _add_action_authority_arguments(), _add_action_parsers(), add_common_input() (+13 more)

### Community 13 - "catalog.py"
Cohesion: 0.14
Nodes (35): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+27 more)

### Community 14 - "browser.py"
Cohesion: 0.10
Nodes (40): Validate one canonical expected or observed browser predicate/value., validate_action_observation(), Any, Validate exact after/before binding and state-specific proof., validate_browser_call_after(), assess_authorized_intermediate(), _call_timestamp(), _claim_for_call() (+32 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "refresh_plan_intake"
Cohesion: 0.08
Nodes (9): fixture_plan(), _bind_workflow_sources(), Bind workflow source descriptors into the sealed intake authority., Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), HarnessContractFinalizationTests, LeadTakeoverHandoffTests, Execute the exact queue in one Lead-first degraded lineage. (+1 more)

### Community 17 - "browser_state_commands.py"
Cohesion: 0.32
Nodes (21): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+13 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "validate_plan"
Cohesion: 0.11
Nodes (55): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+47 more)

### Community 21 - "seal_artifact"
Cohesion: 0.09
Nodes (48): Stable schema, status, routing, and safety constants., seal_artifact(), complete_browser_call(), Any, Close packet-compiled browser calls with fenced executor proof., Close the current call and bind the result to its fenced executor., _seal_state(), _claim_event() (+40 more)

### Community 22 - "orchestration/__init__.py"
Cohesion: 0.12
Nodes (29): append_browser_binding_attestation(), append_browser_binding_revocation(), BrowserBindingStore, Any, datetime, Path, PathLike, Browser-binding attestations, revocations, and immutable receipt storage. (+21 more)

### Community 23 - "learning_commands.py"
Cohesion: 0.14
Nodes (37): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+29 more)

### Community 24 - "memory_record"
Cohesion: 0.14
Nodes (20): MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), materialize_canonical_learning_run(), MemoryBindingTests, Any, Path, Complete one stable run after automatic plan recall and packet projection. (+12 more)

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
Cohesion: 0.19
Nodes (14): cli_json_bytes(), enable_learning_workspace(), initialize_run_for_plan(), MemoryCliSurfaceTests, Any, Path, read_physical_packets(), _agent_packets() (+6 more)

### Community 29 - "test_orchestration_contract.py"
Cohesion: 0.08
Nodes (19): Validate the pre-call sidecar and reject unfenced operational calls., Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_before(), validate_browser_call_sidecars(), Validate the global claim chain and return historical/current claim state., validate_claim_history(), Enforce one assignment, handoff tip, and cleanup identity per lineage., Enforce one same-worker access probe, then freshly claimed Lead takeover. The… (+11 more)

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

### Community 36 - "fail"
Cohesion: 0.09
Nodes (60): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), validate_cms_case(), expect_id_list(), expect_stable_id(), fail() (+52 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+18 more)

### Community 38 - "performance.py"
Cohesion: 0.05
Nodes (78): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+70 more)

### Community 39 - "document_digest"
Cohesion: 0.11
Nodes (34): canonical_json(), document_digest(), merge_referral_candidates(), Any, Namespaced specialist findings retain source evidence and join ordinary Lead…, Validate exactly one canonical public memory artifact kind., validate_memory_artifact(), validate_memory_catalog() (+26 more)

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

### Community 46 - "run_next.py"
Cohesion: 0.18
Nodes (27): build_peer_insights(), Build one sealed peer projection for an unstarted later-wave assignment., attachment_lease_receipt_path(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer(), handoffs_by_assignment() (+19 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.19
Nodes (6): BaseHTTPRequestHandler, FixtureHandler, node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "._prepared"
Cohesion: 0.17
Nodes (5): ExecutionProofPromotionTests, MemoryPersistedRecallGateTests, Path, _read(), MemoryRunFinalizationV2Tests

### Community 50 - "JiraApi"
Cohesion: 0.13
Nodes (13): FakeJira, JiraApiTransportTests, QaApiUploadAuthorizationTests, ResponseOpener, issue_destination(), JiraApi, JiraApiError, NoRedirect (+5 more)

### Community 51 - "validate_orchestration_state"
Cohesion: 0.14
Nodes (29): Validate sealed consequential-action authorizations by stable ID., validate_authorizations(), _deferred_recovery_assignment_ids(), Any, Private cross-artifact checks used by the orchestration state contract., Return assignments whose lane proves recovery/fallback is in flight., _validate_binding_lane_authority(), _validate_call_executor_bindings() (+21 more)

### Community 52 - "mapper_receipts.py"
Cohesion: 0.24
Nodes (13): build_mapper_memory_probe_result(), _compile_record_probes(), _memory_status(), _packet_probes(), project_mapper_memory_receipts(), Any, Deterministic Mapper-memory delivery, probe, and receipt projections. Mapper…, Build one explicit result for a packet-compiled Mapper probe. (+5 more)

### Community 53 - "run_finalization.py"
Cohesion: 0.10
Nodes (40): _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition., _review_candidate_ids() (+32 more)

### Community 55 - "expect_bool"
Cohesion: 0.22
Nodes (21): expect_bool(), Any, Structured QA, product, environment, and provider blockers., Validate blocker domains without conflating product and harness failures., validate_blockers(), build_orchestration_summary(), derive_orchestration_verdicts(), Any (+13 more)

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

### Community 61 - "test_memory_review_cli_v2.py"
Cohesion: 0.25
Nodes (10): MemoryDoctorAuthorityV2Tests, _approval(), _invoke(), MemoryReviewCliV2Tests, Any, Path, _read(), _review_mutation_bytes() (+2 more)

### Community 63 - "qa_harness.py"
Cohesion: 0.05
Nodes (76): advance_browser_claim(), Advance one explicit claim/release handshake transition., Real Lead CDP fallback: compiled intent through executed browser proof and…, attachment_lease_observation(), attest_fixture_browser_binding(), bootstrap_decision(), bootstrap_decision_for_setup(), bootstrap_observation() (+68 more)

### Community 66 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.20
Nodes (23): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+15 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.24
Nodes (12): allowedOrigins, attach(), { chromium }, consoleEvents, execute(), identity(), inScope(), lines (+4 more)

### Community 68 - "merge_run_fixture"
Cohesion: 0.05
Nodes (38): cms_publish_trace_fixture(), Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), remediation_plan_fixture(), bind_handoffs_to_packets_fixture(), capture_index_fixture(), checkpoint_result_fixture(), _handoff_binding() (+30 more)

### Community 69 - "peer.py"
Cohesion: 0.17
Nodes (22): _active_session(), _checkpoint_action(), Validate the exact classifier digests embedded in a peer artifact., validate_peer_classification_projection(), _declared_handoff_assignment_id(), _derive_peer_insights(), _event(), _handoff_items() (+14 more)

### Community 70 - "memory_commands.py"
Cohesion: 0.15
Nodes (35): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor() (+27 more)

### Community 72 - "collect"
Cohesion: 0.38
Nodes (5): collect(), layer(), main(), Path, TestSuite

### Community 74 - "configuration.py"
Cohesion: 0.19
Nodes (26): build_learning_session(), build_memory_configuration(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration(), memory_configuration_path() (+18 more)

### Community 76 - "plan_fixture"
Cohesion: 0.07
Nodes (15): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, plan_fixture(), ExecutionQueueAdversarialTests, affected_targets(), install_open_intake(), intake_question() (+7 more)

### Community 77 - "test_observations_action_handoff.py"
Cohesion: 0.22
Nodes (15): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_log() (+7 more)

### Community 78 - "referrals.py"
Cohesion: 0.13
Nodes (29): AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., _merge_findings(), _merge_handoff_content(), merge_run(), _probable_duplicates(), Any, Validate and rederive a ledger from its immutable authority inputs. (+21 more)

### Community 79 - "persistence.py"
Cohesion: 0.14
Nodes (22): browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path, Immutable persistence boundary for browser-call before/after sidecars., Return the canonical, lineage-scoped path for one call sidecar. (+14 more)

### Community 80 - "doctor.py"
Cohesion: 0.45
Nodes (13): _canonical_read(), diagnose_memory(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state(), _presence(), Any (+5 more)

### Community 81 - "load_mapper_packet_authority"
Cohesion: 0.20
Nodes (18): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), build_mapper_validation_receipt() (+10 more)

### Community 82 - "WorkerTurnController"
Cohesion: 0.09
Nodes (23): Barrier, RuntimeError, _load_skill_version(), Read the installable skill version from its single package authority., Any, Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume. (+15 more)

### Community 83 - "orchestration_commands.py"
Cohesion: 0.23
Nodes (23): agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run() (+15 more)

### Community 84 - "summary.py"
Cohesion: 0.38
Nodes (10): _draft_next_action(), _next_action(), Any, Ticket publication result recording and Lead handoff summary., Return deterministic ticket counts and only selected incomplete work., _summarize_finding(), summarize_ticket_completion(), summarize_ticket_handoff() (+2 more)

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

### Community 89 - "build_run_next_batch"
Cohesion: 0.27
Nodes (8): _action_order(), build_run_next_batch(), Any, Wrap independently sealed actions in one deterministic public envelope., _snapshot_digest(), action(), assignment(), RunNextBatchTests

### Community 91 - "finalization_learning.py"
Cohesion: 0.16
Nodes (27): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+19 more)

### Community 92 - "build_agent_packets"
Cohesion: 0.18
Nodes (15): build_assignment_identity(), Project a unique task identity for one fixed-roster assignment slot., _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents() (+7 more)

### Community 93 - "ticket_action.py"
Cohesion: 0.27
Nodes (12): build_ticket_action(), _effective_provider_operation(), _provider_payload(), Any, Canonical per-finding authority emitted immediately before provider work., Build deterministic current-authority proof before a provider call., Rederive one preflight and reject skipped, stale, or substituted bytes., Return the only ticket-action digest valid for each selected key. (+4 more)

### Community 94 - "materialize_cli_peer_run"
Cohesion: 0.51
Nodes (4): learning_session(), materialize_cli_peer_run(), OrchestrationKnowledgeGateCliTests, Path

### Community 95 - "expect_string"
Cohesion: 0.08
Nodes (87): expect_enum(), expect_shell_safe_argument(), expect_string(), expect_string_list(), expect_url(), has_secret(), Reject strings that execute or escape when a downstream CLI uses double quotes., validate_top() (+79 more)

### Community 96 - "OrchestrationStore"
Cohesion: 0.13
Nodes (17): Event, Queue, OrchestrationStore, Any, Path, PathLike, Create generation-zero state exactly once under the mutation lock., Apply a global transition if the complete inspected snapshot is current. (+9 more)

### Community 97 - "expect_keys"
Cohesion: 0.09
Nodes (49): expect_keys(), Any, Require an exact, unambiguous logical identity from the fixed roster., Require an exact fixed-roster identity and deterministic task slot label., validate_agent_identity(), validate_assignment_identity(), validate_capture_binding(), validate_cleanup() (+41 more)

### Community 98 - "test_referral_report.py"
Cohesion: 0.22
Nodes (10): append_referral_coverage(), merge_referral_outcomes(), Any, Project accepted referral completion without hiding child coverage or cleanup., Parent findings already include child candidates through canonical merge., A required child's unresolved or noncritical result cannot become a pass., referral_gaps(), completed_child() (+2 more)

### Community 99 - "run_next_remediation.py"
Cohesion: 0.23
Nodes (28): input_action(), _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target() (+20 more)

### Community 103 - "build_result_handoff"
Cohesion: 0.19
Nodes (13): build_result_handoff(), _coverage(), FindingDisposition, Any, Deterministic, complete human handoff projected from accepted run artifacts., Require a one-to-one disposition for every accepted finding. Readiness is…, render_result_handoff(), _screenshot_delivery() (+5 more)

### Community 104 - "validate_learning_session"
Cohesion: 0.19
Nodes (26): validate_learning_session(), build_learning_report(), build_memory_review_receipt(), _candidate_index(), _catalog_health(), _candidate_index(), Any, validate_memory_review_approval() (+18 more)

### Community 105 - "attachment_lease.py"
Cohesion: 0.17
Nodes (26): append_browser_attachment_lease(), _assignment_map(), attachment_lease_input_path(), attachment_lease_status(), _build_lease(), _current_context(), _expected_executor(), next_attachment_lease_sequence() (+18 more)

### Community 106 - "test_peer_learning_v2.py"
Cohesion: 0.26
Nodes (7): ConsoleLearningV2Tests, observations(), selection(), learning_plan(), learning_session(), peer_authority(), PeerLearningV2Tests

### Community 107 - "compile_plan_assignments"
Cohesion: 0.43
Nodes (4): compile_plan_assignments(), Any, Fill derived routing for intent-only plans; retain explicit historical inputs.…, AssignmentCompilerTests

### Community 108 - "run_finalization_artifacts.py"
Cohesion: 0.23
Nodes (21): Canonical classifier authority loading for peer-wave reducers., Load the peer-wave validator lazily to avoid planning import cycles., validate_peer_insights(), _artifact_path(), _encoded_json(), _fresh_evidence(), load_finalization_delivery(), load_finalization_recall() (+13 more)

### Community 109 - "intake.py"
Cohesion: 0.12
Nodes (22): Lead intake, planning, templates, and specialist routing., blocking_intake_questions(), build_intake_template(), Any, Adaptive Lead-QA intake validation and pre-plan routing gates., Return deterministic open-question gates for routing and reporting., Cross-check an embedded intake against its final plan., Return a sealed, author-editable intake starting shape. (+14 more)

### Community 110 - "BrowserCapabilityCache"
Cohesion: 0.17
Nodes (9): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+1 more)

### Community 111 - "host_executor.py"
Cohesion: 0.16
Nodes (15): host_worker_digest(), lead_host_input(), Any, Path, Lead-only CDP authority is derived from real host observations and process…, execute_browser_queue(), HostFailure, _now() (+7 more)

### Community 113 - "digest"
Cohesion: 0.15
Nodes (35): digest(), _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates() (+27 more)

### Community 114 - "jira.py"
Cohesion: 0.23
Nodes (19): field_format(), jira_issue_identity(), jira_readback_fields(), jira_required_fields(), jira_site(), jira_summary_query(), metadata_index(), _numeric_id() (+11 more)

### Community 115 - "jira_fixture"
Cohesion: 0.21
Nodes (5): Resolve exported, complete connector metadata without making network calls., resolve_jira_target(), jira_fixture(), jira_metadata(), JiraTicketTests

### Community 116 - "manifest.py"
Cohesion: 0.24
Nodes (17): Ticket gates, rendering, manifests, recording, and summaries., Provider-independent draft readiness; delivery never controls QA results., display_json_value(), _fix_source(), md_bullets(), md_escape(), md_numbered(), Any (+9 more)

### Community 117 - "core.py"
Cohesion: 0.07
Nodes (65): canonical_ticket_target(), derive_checkpoint_disposition(), derive_disposition(), evidence_dimension(), expect_int(), expect_list(), finding_key(), Shared constants, deterministic serialization, and validation primitives. (+57 more)

### Community 118 - "render_ticket"
Cohesion: 0.33
Nodes (18): _blocks(), document(), heading(), _inline(), items(), labeled_items(), main(), markdown() (+10 more)

### Community 119 - "test_jira_formatting.py"
Cohesion: 0.21
Nodes (8): plain_text(), jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract., descendants(), JiraFormattingTests, Verify deterministic rich-text structure, fact preservation and shared delivery.

### Community 120 - "run_next_delivery.py"
Cohesion: 0.35
Nodes (16): command_action(), ledger_flags(), _load_review_selection(), Any, Authority, Path, Deterministic ticket preparation and delivery stages for ``run-next``., Require an exact, complete tracker scan before an auto manifest. (+8 more)

### Community 121 - "feedback_comparison.py"
Cohesion: 0.07
Nodes (52): build_memory_feedback(), _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation() (+44 more)

### Community 122 - "command_argv"
Cohesion: 0.28
Nodes (16): _advance_referrals(), _all_handoff_authority(), _console_annotation_action(), command_argv(), _feedback_action(), _finalization_argv(), _observation_input_action(), Any (+8 more)

### Community 123 - "learning_identity.py"
Cohesion: 0.26
Nodes (14): build_learning_trace(), build_persisted_learning_trace(), _fixed_target(), load_persisted_mapper_validation(), project_target_agents(), Any, Roster-bound target identity projections for observable learning., Build cross-role source-to-evidence rows from persisted receipts. (+6 more)

### Community 124 - "action_review.py"
Cohesion: 0.14
Nodes (29): build_action_selection_from_input(), build_developer_action_review(), build_intake_action_selection(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build a digest-bound board whose typed selections cannot drift. (+21 more)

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
Cohesion: 0.27
Nodes (13): _active_session(), _annotation(), _candidate_records(), console_authority_digest(), _derive_console_annotations(), _exact_known_noise(), load_console_authorities(), _payload() (+5 more)

### Community 130 - "peer_classification.py"
Cohesion: 0.36
Nodes (11): _checkpoint_action(), _classified_event(), _console_events(), _execution_evidence(), _network_events(), prepare_peer_classification_authority(), Any, Machine-classified console and network inputs for peer-wave learning. (+3 more)

### Community 131 - "BrowserFixture"
Cohesion: 0.30
Nodes (5): prepare_browser_run(), now(), RealExecutionSimplificationTests, BrowserFixture, A live HTTP + Chromium fixture with actual endpoint, target, version, and…

### Community 132 - "run_next_bootstrap.py"
Cohesion: 0.42
Nodes (8): orchestration_start_action(), _preflight_command(), _present(), Any, Path, Deterministic pre-orchestration bootstrap actions for ``run-next``., Return the one exact setup, preflight, or initialization action., _setup_input_action()

### Community 134 - "blocked_learning_action"
Cohesion: 0.33
Nodes (5): blocked_learning_action(), Any, Path, Terminal learning-failure projection for the canonical run reducer., Settle a product-complete run with the exact current learning diagnosis.

### Community 135 - "execution_templates.py"
Cohesion: 0.60
Nodes (4): build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document.

### Community 136 - "validate_intake_lineage"
Cohesion: 0.67
Nodes (3): Any, Bind one revision to its exact predecessor and preserve prior decisions., validate_intake_lineage()

## Knowledge Gaps
- **134 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+129 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `console.py`, `peer_classification.py`, `test_jira_attachments.py`, `feedback.py`, `manifest_build.py`, `expect_object`, `validate_intake_lineage`, `finalization.py`, `HarnessError`, `catalog.py`, `browser.py`, `browser_state_commands.py`, `validate_plan`, `seal_artifact`, `orchestration/__init__.py`, `learning_commands.py`, `storage.py`, `test_orchestration_contract.py`, `performance.py`, `document_digest`, `github_attachments.py`, `run_next.py`, `validate_orchestration_state`, `mapper_receipts.py`, `expect_bool`, `qa_harness.py`, `peer.py`, `memory_commands.py`, `test_observations_action_handoff.py`, `referrals.py`, `persistence.py`, `doctor.py`, `load_mapper_packet_authority`, `orchestration_commands.py`, `build_run_next_batch`, `ticket_action.py`, `expect_string`, `expect_keys`, `run_next_remediation.py`, `build_result_handoff`, `validate_learning_session`, `attachment_lease.py`, `compile_plan_assignments`, `run_finalization_artifacts.py`, `intake.py`, `host_executor.py`, `digest`, `jira.py`, `jira_fixture`, `manifest.py`, `core.py`, `run_next_delivery.py`, `feedback_comparison.py`, `command_argv`, `action_review.py`, `build_run_next_action`, `run_next_preplan.py`, `report_context.py`?**
  _High betweenness centrality (0.156) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `lifecycle.py`, `run_cli`, `test_jira_attachments.py`, `feedback.py`, `manifest_build.py`, `expect_object`, `cli/__init__.py`, `validate_plan`, `seal_artifact`, `orchestration/__init__.py`, `learning_commands.py`, `memory_record`, `test_orchestration_contract.py`, `MemoryStore`, `fail`, `performance.py`, `document_digest`, `github_attachments.py`, `run_next.py`, `._prepared`, `JiraApi`, `run_finalization.py`, `JiraUploadRecoveryTests`, `test_memory_review_cli_v2.py`, `qa_harness.py`, `memory_commands.py`, `configuration.py`, `test_observations_action_handoff.py`, `referrals.py`, `doctor.py`, `load_mapper_packet_authority`, `WorkerTurnController`, `orchestration_commands.py`, `summary.py`, `.initialize_run`, `build_run_next_batch`, `finalization_learning.py`, `expect_string`, `OrchestrationStore`, `expect_keys`, `run_next_remediation.py`, `.initialize`, `build_result_handoff`, `validate_learning_session`, `compile_plan_assignments`, `run_finalization_artifacts.py`, `intake.py`, `BrowserCapabilityCache`, `host_executor.py`, `core.py`, `learning_identity.py`, `action_review.py`?**
  _High betweenness centrality (0.091) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `lifecycle.py`, `run_cli`, `scan_fixture`, `refresh_plan_intake`, `memory_record`, `test_memory_mapper_gate.py`, `github_attachments.py`, `GitHubScreenshotsTests`, `qa_harness.py`, `merge_run_fixture`, `._authority`, `referrals.py`, `cms_plan_fixture`, `.initialize_run`, `.initialize`, `test_peer_learning_v2.py`, `compile_plan_assignments`, `jira.py`, `jira_fixture`, `feedback_comparison.py`?**
  _High betweenness centrality (0.064) - this node is a cross-community bridge._
- **Are the 35 inferred relationships involving `HarnessError` (e.g. with `AssignmentCompilerTests` and `BrowserBindingContractTests`) actually correct?**
  _`HarnessError` has 35 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _134 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14078374455732948 - nodes in this community are weakly interconnected._
- **Should `run_cli` be split into smaller, more focused modules?**
  _Cohesion score 0.07640317367029092 - nodes in this community are weakly interconnected._