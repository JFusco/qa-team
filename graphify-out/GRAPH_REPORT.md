# Graph Report - qa-team  (2026-09-12)

## Corpus Check
- 296 files · ~284,316 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3910 nodes · 18234 edges · 140 communities (123 shown, 17 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 517 edges (avg confidence: 0.64)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `286e8f33`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- lifecycle.py
- materialize_completed_run
- test_jira_attachments.py
- expect_stable_id
- learning_summary.py
- jira.py
- retrieval.py
- merge_run_fixture
- SetupScriptTests
- expect_id_list
- canonical_json
- execute_browser_queue
- catalog.py
- MemoryStore
- on-merge-sync.cjs
- test_worker_turn.py
- validate_orchestration_state
- audit-plan-candidates.cjs
- playwright_capture.mjs
- validate_plan
- seal_artifact
- worker_turn.py
- document_digest
- memory_record
- storage.py
- plans.cjs
- wiki-graph.cjs
- run_cli
- test_orchestration_contract.py
- archive-plan.cjs
- viewer.js
- routing.cjs
- expect_keys
- refresh_plan_intake
- common.cjs
- expect_object
- scripts
- performance.py
- run_next_authority.py
- check.cjs
- schedule_ready_assignments
- test_harness_architecture.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- _completed_authority
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- build_parser
- JiraApi
- JiraScreenshotFilesTests
- intake.py
- run_finalization.py
- RetestCaptureBindingTests
- expect_bool
- setup.sh
- package.json
- JiraUploadRecoveryTests
- run_next_remediation.py
- scripts/jira_upload.py
- test_memory_review_cli_v2.py
- DeliveryGateTests
- learning_loop_e2e_fixtures.py
- routing.js
- validate_skill.py
- expect_string
- playwright_host.mjs
- qa_harness.py
- has_secret
- memory_commands.py
- execution/__init__.py
- collect
- configuration.py
- ._authority
- plan_fixture
- observations.py
- test_browser_binding_cli.py
- ActionSelectionRemediationTests
- WorkerTurnController
- mapper_execution.py
- command_argv
- orchestration_commands.py
- finalization.py
- cms_plan_fixture
- core.py
- dates.cjs
- test_browser_bootstrap.py
- ._prepared
- feedback.py
- HarnessError
- build_agent_identity
- .initialize
- run_next_delivery.py
- manifest.py
- OrchestrationStore
- attachment_lease.py
- render_ticket
- test_peer_learning_v2.py
- doctor_retention.py
- semantic-release
- @semantic-release/npm
- build_result_handoff
- HarnessSecurityFinalizationTests
- manifest_build.py
- console.py
- validate_run_next_batch
- test_learning_trace_roles.py
- planning/templates.py
- BrowserCapabilityCache
- fail
- test_orchestration_cli.py
- digest
- ModelRoutingContractTests
- doctor.py
- run_next_preplan.py
- expect_list
- action_selection_fixture
- test_referral_report.py
- @playwright/test
- feedback_comparison.py
- timestamp_value
- RunNextTailContractTests
- action_review.py
- run_next.py
- passing_handoff
- Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?
- LeadTakeoverHandoffTests
- learning_identity.py
- HarnessTicketProviderTests
- test_run_next_delivery_tail.py
- knowledge.py
- build_finding_readiness
- run_next_bootstrap.py
- jira_ticket_content
- project_mapper_memory_receipts
- Path
- RunNextCliTestCase
- husky

## God Nodes (most connected - your core abstractions)
1. `fail()` - 589 edges
2. `expect_object()` - 390 edges
3. `expect_keys()` - 291 edges
4. `expect_stable_id()` - 291 edges
5. `HarnessError` - 276 edges
6. `document_digest()` - 217 edges
7. `expect_string()` - 210 edges
8. `expect_enum()` - 209 edges
9. `canonical_json()` - 207 edges
10. `seal_artifact()` - 202 edges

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

## Communities (140 total, 17 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.11
Nodes (61): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), dispatch() (+53 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.13
Nodes (41): build_console_annotations(), build_peer_insights(), Deterministic, namespace-scoped QA learning-loop primitives. The JSON catalog…, Load the peer-wave reducer lazily to avoid planning import cycles., Load the console reducer lazily to avoid planning import cycles., Load the console validator lazily to avoid planning import cycles., validate_console_annotations(), _build_mapper_query() (+33 more)

### Community 2 - "materialize_completed_run"
Cohesion: 0.11
Nodes (26): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation. (+18 more)

### Community 3 - "test_jira_attachments.py"
Cohesion: 0.14
Nodes (26): Ticket targets, validation, rendering, and tracking internals., finding_screenshots(), Any, Path, Bind opt-in Jira screenshots to reviewed QA evidence and delivery receipts., stage_action_screenshots(), validate_action_bundle(), verify_action_screenshots() (+18 more)

### Community 4 - "expect_stable_id"
Cohesion: 0.09
Nodes (44): expect_stable_id(), _active_session(), build_peer_insights(), _checkpoint_action(), prepare_peer_classification_authority(), Validate the exact classifier digests embedded in a peer artifact., Validate classifiers and return their exact, deterministic authority., validate_peer_classification_projection() (+36 more)

### Community 5 - "learning_summary.py"
Cohesion: 0.16
Nodes (21): memory_delivery_bindings(), packet_rows(), Any, Normalize the persisted specialist packet set without inventing rows., Return the exact structured bindings physically carried by packet bytes., blocked_memory_learning_summary(), _counts(), disabled_memory_learning_summary() (+13 more)

### Community 6 - "jira.py"
Cohesion: 0.13
Nodes (25): field_format(), jira_issue_identity(), jira_readback_fields(), jira_required_fields(), jira_site(), jira_summary_query(), metadata_index(), _numeric_id() (+17 more)

### Community 7 - "retrieval.py"
Cohesion: 0.14
Nodes (27): Public constants for the browser-QA learning-loop v3 contract., _binding_case_selectors(), _binding_console_safe(), _binding_overlap(), _binding_payload(), _binding_project_match(), _binding_score(), _binding_variant_compatible() (+19 more)

### Community 8 - "merge_run_fixture"
Cohesion: 0.07
Nodes (5): merge_run_fixture(), validation_receipts_fixture(), scan_fixture(), HarnessContractFinalizationTests, HarnessMergeTicketingTests

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "expect_id_list"
Cohesion: 0.11
Nodes (38): _actor_persona(), _expected_actor_role(), Any, CMS execution-trace and cleanup validation., validate_cms_cleanup(), validate_cms_execution_trace(), _validate_publish_job(), derive_checkpoint_disposition() (+30 more)

### Community 11 - "canonical_json"
Cohesion: 0.16
Nodes (37): _initial_review_lineage(), _memory_review(), Path, _review_output_paths(), canonical_json(), Validate exactly one canonical public memory artifact kind., validate_memory_artifact(), build_memory_review_queue() (+29 more)

### Community 12 - "execute_browser_queue"
Cohesion: 0.05
Nodes (36): RuntimeError, agent_packets(), Write only isolated specialist packets into a validated stable run., _load_skill_version(), Read the installable skill version from its single package authority., execute_browser_queue(), HostFailure, _now() (+28 more)

### Community 13 - "catalog.py"
Cohesion: 0.17
Nodes (29): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+21 more)

### Community 14 - "MemoryStore"
Cohesion: 0.12
Nodes (21): validate_memory_catalog(), _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition. (+13 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "test_worker_turn.py"
Cohesion: 0.20
Nodes (13): Barrier, One durable browser binding used by an assignment-local action loop., WorkerTurn, _assignment(), _controller(), FailingOpenAdapter, FailingResumeAdapter, FakeAdapter (+5 more)

### Community 17 - "validate_orchestration_state"
Cohesion: 0.10
Nodes (31): Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_sidecars(), _deferred_recovery_assignment_ids(), Any, Private cross-artifact checks used by the orchestration state contract., Return assignments whose lane proves recovery/fallback is in flight., _validate_binding_lane_authority(), _validate_call_executor_bindings() (+23 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "validate_plan"
Cohesion: 0.09
Nodes (64): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+56 more)

### Community 21 - "seal_artifact"
Cohesion: 0.09
Nodes (55): Stable schema, status, routing, and safety constants., seal_artifact(), complete_browser_call(), Any, Close packet-compiled browser calls with fenced executor proof., Close the current call and bind the result to its fenced executor., _seal_state(), _claim_event() (+47 more)

### Community 22 - "worker_turn.py"
Cohesion: 0.11
Nodes (23): append_browser_binding_attestation(), append_browser_binding_revocation(), BrowserBindingStore, Any, Path, PathLike, Append one exact open/resume attestation to durable binding history., Close one exact active binding with a confirmed provider revocation. (+15 more)

### Community 23 - "document_digest"
Cohesion: 0.07
Nodes (70): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+62 more)

### Community 24 - "memory_record"
Cohesion: 0.18
Nodes (16): MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), MemoryBindingTests, Any, Path, initialize_catalog(), make_query() (+8 more)

### Community 25 - "storage.py"
Cohesion: 0.11
Nodes (34): _child_metadata(), _child_plan(), load_referral_authority(), load_referral_summary(), Any, Path, Evidence-bound specialist referrals as bounded, independently runnable child…, Read-only rederivation: persisted summary/status is never treated as authority. (+26 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.14
Nodes (24): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+16 more)

### Community 28 - "run_cli"
Cohesion: 0.08
Nodes (29): Return the sole independently sealed action from a validated batch., single_run_next_action(), materialize_canonical_learning_run(), Complete one stable run after automatic plan recall and packet projection., cli_json_bytes(), enable_learning_workspace(), initialize_run_for_plan(), MemoryCliSurfaceTests (+21 more)

### Community 29 - "test_orchestration_contract.py"
Cohesion: 0.10
Nodes (19): Validate the pre-call sidecar and reject unfenced operational calls., validate_browser_call_before(), Validate the global claim chain and return historical/current claim state., validate_claim_history(), browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before() (+11 more)

### Community 30 - "archive-plan.cjs"
Cohesion: 0.13
Nodes (24): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+16 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.15
Nodes (24): adjacency(), edgeCost(), edgeKey(), edgeType(), EVIDENCE_TYPE_PRIORITY, formatBytes(), formatGithubRef(), formatRoute() (+16 more)

### Community 33 - "expect_keys"
Cohesion: 0.09
Nodes (77): canonical_text(), expect_digest(), expect_int(), expect_keys(), Require an exact fixed-roster identity and deterministic task slot label., validate_assignment_identity(), verify_artifact_seal(), Any (+69 more)

### Community 34 - "refresh_plan_intake"
Cohesion: 0.06
Nodes (5): _bind_workflow_sources(), Bind workflow source descriptors into the sealed intake authority., Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), HarnessContractTests

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "expect_object"
Cohesion: 0.11
Nodes (59): validate_cms_case(), expect_enum(), expect_object(), expect_shell_safe_argument(), expect_string_list(), Reject strings that execute or escape when a downstream CLI uses double quotes., validate_capture_contract(), _validate_findings() (+51 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+18 more)

### Community 38 - "performance.py"
Cohesion: 0.06
Nodes (72): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+64 more)

### Community 39 - "run_next_authority.py"
Cohesion: 0.27
Nodes (19): attachment_lease_receipt_path(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer(), handoffs_by_assignment(), load_network_authority(), load_packet_map() (+11 more)

### Community 40 - "check.cjs"
Cohesion: 0.15
Nodes (20): fromArgs(), fs, { key: githubRefKey }, { loadPolicy, policyProblems }, main(), path, { repoRoot, walk, slash, digest, hasSymlinkComponent }, { spawnSync } (+12 more)

### Community 41 - "schedule_ready_assignments"
Cohesion: 0.21
Nodes (13): _allocation_map(), derive_assignment_execution_modes(), derive_specialist_capacity(), Any, Global-CAS scheduling for deterministic, conflict-free assignment lanes., Reserve one deterministic maximal independent set in a snapshot copy. The…, Derive a mode independently for every pending assignment. A retained bootstrap…, Return the sealed effective specialist capacity for this bootstrap. The current… (+5 more)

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

### Community 46 - "_completed_authority"
Cohesion: 0.23
Nodes (7): _completed_authority(), _match(), MemoryPacketDeliveryV2Tests, _plan(), Any, _selection(), _two_case_functional_assignment()

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.19
Nodes (6): BaseHTTPRequestHandler, FixtureHandler, node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "build_parser"
Cohesion: 0.33
Nodes (16): ArgumentParser, _add_action_authority_arguments(), _add_action_parsers(), add_common_input(), _add_finalization_authority_arguments(), add_jira_parsers(), _add_ledger_arguments(), _add_memory_parsers() (+8 more)

### Community 50 - "JiraApi"
Cohesion: 0.13
Nodes (13): FakeJira, JiraApiTransportTests, QaApiUploadAuthorizationTests, ResponseOpener, issue_destination(), JiraApi, JiraApiError, NoRedirect (+5 more)

### Community 51 - "JiraScreenshotFilesTests"
Cohesion: 0.21
Nodes (4): issue_attachments(), JiraScreenshotDeliveryTests, JiraScreenshotFilesTests, Path

### Community 52 - "intake.py"
Cohesion: 0.15
Nodes (19): build_mapper_memory_projection(), Project a bounded packet surface with exact deliveries and safe probes., bind_intake(), build_mapper_packet(), Any, Cross-revision integrity checks for sealed Lead-QA intake artifacts., Bind one revision to its exact predecessor and preserve prior decisions., validate_intake_lineage() (+11 more)

### Community 53 - "run_finalization.py"
Cohesion: 0.19
Nodes (25): _build_transaction(), _candidate_authority(), _contradicted_ids(), finalize_run_learning(), _guard_contradicted_candidates(), _load_completed_outputs(), _output_state(), _persist_transaction_outputs() (+17 more)

### Community 55 - "expect_bool"
Cohesion: 0.14
Nodes (29): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), expect_bool(), Any, Structured QA, product, environment, and provider blockers., Validate blocker domains without conflating product and harness failures. (+21 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 59 - "run_next_remediation.py"
Cohesion: 0.24
Nodes (25): _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target(), _pr_manifest_gate() (+17 more)

### Community 60 - "scripts/jira_upload.py"
Cohesion: 0.45
Nodes (10): artifact_paths(), binding(), main(), Any, Namespace, Path, upload(), upload_state() (+2 more)

### Community 61 - "test_memory_review_cli_v2.py"
Cohesion: 0.25
Nodes (10): MemoryDoctorAuthorityV2Tests, _approval(), _invoke(), MemoryReviewCliV2Tests, Any, Path, _read(), _review_mutation_bytes() (+2 more)

### Community 63 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.18
Nodes (26): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+18 more)

### Community 66 - "expect_string"
Cohesion: 0.15
Nodes (33): expect_string(), expect_url(), canonical_http_origin(), CaptureTargetBinding, Any, Path, Playwright capture, evidence, and finding identity validation., Exact build and origin authority for one capture phase. (+25 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.24
Nodes (12): allowedOrigins, attach(), { chromium }, consoleEvents, execute(), identity(), inScope(), lines (+4 more)

### Community 68 - "qa_harness.py"
Cohesion: 0.13
Nodes (18): cms_publish_trace_fixture(), remediation_plan_fixture(), bind_handoffs_to_packets_fixture(), capture_index_fixture(), _handoff_binding(), handoff_fixture(), materialize_capture_index_files(), materialize_handoff_authority_fixture() (+10 more)

### Community 69 - "has_secret"
Cohesion: 0.13
Nodes (25): has_secret(), bind_browser_session_alias(), Any, Canonical executor-local browser alias binding., Append one proven executor-local alias to a stable browser identity., datetime, Browser-binding attestations, revocations, and immutable receipt storage., _timestamp_instant() (+17 more)

### Community 70 - "memory_commands.py"
Cohesion: 0.21
Nodes (25): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor(), _memory_enable() (+17 more)

### Community 72 - "collect"
Cohesion: 0.38
Nodes (5): collect(), layer(), main(), Path, TestSuite

### Community 74 - "configuration.py"
Cohesion: 0.19
Nodes (26): build_learning_session(), build_memory_configuration(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration(), memory_configuration_path() (+18 more)

### Community 76 - "plan_fixture"
Cohesion: 0.20
Nodes (7): plan_fixture(), affected_targets(), install_open_intake(), intake_question(), IntakeContractTests, assignment_dependencies(), PlanKnowledgeWaveTests

### Community 77 - "observations.py"
Cohesion: 0.10
Nodes (40): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Run-wide, privacy-safe network anomaly capture and Lead reconciliation. The…, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations() (+32 more)

### Community 78 - "test_browser_binding_cli.py"
Cohesion: 0.16
Nodes (15): Any, Validate the one JSON-line envelope emitted by the run-next CLI., validate_cli_run_next_batch(), _attestation(), BrowserBindingCliTests, _complete_assignment(), Path, _reserved_specialist() (+7 more)

### Community 80 - "WorkerTurnController"
Cohesion: 0.18
Nodes (9): Any, Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local., WorkerLoopResult, WorkerRecoveryResult (+1 more)

### Community 81 - "mapper_execution.py"
Cohesion: 0.19
Nodes (25): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), build_mapper_result() (+17 more)

### Community 82 - "command_argv"
Cohesion: 0.28
Nodes (26): is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., command_argv(), input_schema(), active_assignment_action(), _assignment_lane(), assignment_projection(), _binding_actor() (+18 more)

### Community 83 - "orchestration_commands.py"
Cohesion: 0.31
Nodes (22): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+14 more)

### Community 84 - "finalization.py"
Cohesion: 0.10
Nodes (39): _derive_outcome(), finalize_run(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting., _summarize_coverage(), _summarize_remediation(), _summarize_tickets_findings_cleanup() (+31 more)

### Community 85 - "cms_plan_fixture"
Cohesion: 0.18
Nodes (4): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, profile_plan()

### Community 86 - "core.py"
Cohesion: 0.12
Nodes (22): canonical_ticket_target(), Any, Shared constants, deterministic serialization, and validation primitives., summarize_checkpoints(), validate_capture_binding(), validate_cleanup(), validate_evidence(), _prepare_handoff() (+14 more)

### Community 87 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 88 - "test_browser_bootstrap.py"
Cohesion: 0.29
Nodes (6): allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe()

### Community 89 - "._prepared"
Cohesion: 0.16
Nodes (5): ExecutionProofPromotionTests, MemoryPersistedRecallGateTests, Path, _read(), MemoryRunFinalizationV2Tests

### Community 90 - "feedback.py"
Cohesion: 0.16
Nodes (20): memory_delivery_receipts_digest(), Bind the exact accepted specialist validation-receipt set., build_memory_feedback(), Any, Receipt-bound specialist memory delivery feedback for learning-loop v3., Validate exact feedback for every delivered packet case binding., Derive every feedback field from persisted delivery and run authority., Validate persisted learning authority and return its exact summary. (+12 more)

### Community 91 - "HarnessError"
Cohesion: 0.09
Nodes (53): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+45 more)

### Community 92 - "build_agent_identity"
Cohesion: 0.33
Nodes (10): build_agent_identity(), build_assignment_identity(), Project one logical harness actor from the fixed role-based roster., Project a unique task identity for one fixed-roster assignment slot., _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization. (+2 more)

### Community 94 - "run_next_delivery.py"
Cohesion: 0.35
Nodes (17): command_action(), input_action(), ledger_flags(), _load_review_selection(), Any, Authority, Path, Deterministic ticket preparation and delivery stages for ``run-next``. (+9 more)

### Community 95 - "manifest.py"
Cohesion: 0.17
Nodes (26): Public API for the browser-QA harness., Ticket gates, rendering, manifests, recording, and summaries., Provider-independent draft readiness; delivery never controls QA results., display_json_value(), _fix_source(), html_list(), html_text(), md_bullets() (+18 more)

### Community 96 - "OrchestrationStore"
Cohesion: 0.14
Nodes (16): Event, Queue, OrchestrationStore, Any, PathLike, Create generation-zero state exactly once under the mutation lock., Apply a global transition if the complete inspected snapshot is current., Remove one lane's mutable rows so a lane CAS cannot edit peers/global authority. (+8 more)

### Community 97 - "attachment_lease.py"
Cohesion: 0.18
Nodes (24): append_browser_attachment_lease(), _assignment_map(), attachment_lease_input_path(), attachment_lease_status(), _build_lease(), _current_context(), _expected_executor(), next_attachment_lease_sequence() (+16 more)

### Community 98 - "render_ticket"
Cohesion: 0.25
Nodes (20): descendants(), Any, _blocks(), document(), heading(), _inline(), items(), labeled_items() (+12 more)

### Community 99 - "test_peer_learning_v2.py"
Cohesion: 0.26
Nodes (7): ConsoleLearningV2Tests, observations(), selection(), learning_plan(), learning_session(), peer_authority(), PeerLearningV2Tests

### Community 100 - "doctor_retention.py"
Cohesion: 0.43
Nodes (16): _check(), _console_authority(), diagnose_retention(), _exists(), _output_state(), Any, Path, Artifact-derived retention and review state for ``memory-doctor``. (+8 more)

### Community 103 - "build_result_handoff"
Cohesion: 0.18
Nodes (13): build_result_handoff(), _coverage(), FindingDisposition, Any, Deterministic, complete human handoff projected from accepted run artifacts., Require a one-to-one disposition for every accepted finding. Readiness is…, render_result_handoff(), _text() (+5 more)

### Community 104 - "HarnessSecurityFinalizationTests"
Cohesion: 0.13
Nodes (5): Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), checkpoint_result_fixture(), Build one typed no-orchestration checkpoint projection for unit fixtures., HarnessSecurityFinalizationTests

### Community 105 - "manifest_build.py"
Cohesion: 0.24
Nodes (19): cms_legacy_finding_identity(), finding_key(), required_provider_fields(), tracking_key(), build_scan_plan(), Any, Deterministic tracker duplicate-scan planning., render_jira_fields() (+11 more)

### Community 106 - "console.py"
Cohesion: 0.24
Nodes (15): _active_session(), _annotation(), build_console_annotations(), _candidate_records(), console_authority_digest(), _derive_console_annotations(), _exact_known_noise(), load_console_authorities() (+7 more)

### Community 107 - "validate_run_next_batch"
Cohesion: 0.26
Nodes (10): _action_order(), build_run_next_batch(), Any, Validate one exact run-next batch and every nested action., Wrap independently sealed actions in one deterministic public envelope., _snapshot_digest(), validate_run_next_batch(), action() (+2 more)

### Community 108 - "test_learning_trace_roles.py"
Cohesion: 0.30
Nodes (8): CrossRoleLearningProjectionTests, _lead_only_authority(), _discovery(), _mapper_intake(), MapperMemoryReceiptTests, _packet_with_records(), Path, _result()

### Community 109 - "planning/templates.py"
Cohesion: 0.13
Nodes (22): build_memory_template(), placeholder_namespace(), Any, Build a sealed template for exactly one canonical artifact kind., build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document. (+14 more)

### Community 110 - "BrowserCapabilityCache"
Cohesion: 0.19
Nodes (8): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.…

### Community 111 - "fail"
Cohesion: 0.10
Nodes (51): fail(), Require an exact, unambiguous logical identity from the fixed roster., validate_agent_identity(), validate_top(), _validate_lease_shape(), build_browser_bootstrap_decision(), _derive_capability(), Any (+43 more)

### Community 112 - "test_orchestration_cli.py"
Cohesion: 0.07
Nodes (51): attachment_lease_observation(), attest_fixture_browser_binding(), bootstrap_decision(), bootstrap_decision_for_setup(), bootstrap_observation(), browser_binding_attestation(), browser_binding_revocation(), lead_attachment_lease_observation() (+43 more)

### Community 113 - "digest"
Cohesion: 0.17
Nodes (31): digest(), _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates() (+23 more)

### Community 114 - "ModelRoutingContractTests"
Cohesion: 0.22
Nodes (3): capability_block(), escalate_first_assignment(), ModelRoutingContractTests

### Community 115 - "doctor.py"
Cohesion: 0.45
Nodes (13): _canonical_read(), diagnose_memory(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state(), _presence(), Any (+5 more)

### Community 116 - "run_next_preplan.py"
Cohesion: 0.41
Nodes (13): _intake_required(), _load_mapper_packet(), _load_mapper_recall(), _mapper_generation_required(), _mapper_result_required(), _mapper_validation_argv(), _mapper_validation_required(), _plan_required() (+5 more)

### Community 117 - "expect_list"
Cohesion: 0.11
Nodes (39): expect_list(), Validate one canonical expected or observed browser predicate/value., validate_action_observation(), validate_expectation_source(), _packet_probes(), Deterministic Mapper-memory delivery, probe, and receipt projections. Mapper…, Validate explicit probe execution against packet actions and fresh evidence., validate_mapper_memory_probe_results() (+31 more)

### Community 118 - "action_selection_fixture"
Cohesion: 0.15
Nodes (4): action_selection_fixture(), Build a digest-bound selection from the public typed input contract., HarnessRemediationTests, TicketActionPreflightTests

### Community 119 - "test_referral_report.py"
Cohesion: 0.22
Nodes (10): append_referral_coverage(), merge_referral_outcomes(), Any, Project accepted referral completion without hiding child coverage or cleanup., Parent findings already include child candidates through canonical merge., A required child's unresolved or noncritical result cannot become a pass., referral_gaps(), completed_child() (+2 more)

### Community 121 - "feedback_comparison.py"
Cohesion: 0.34
Nodes (17): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+9 more)

### Community 122 - "timestamp_value"
Cohesion: 0.23
Nodes (17): _approval_map(), forget_memory(), _merged_record(), plan_memory_promotion(), promote_memory(), prune_memory(), Any, Catalog promotion, inspection, revocation, and expiry operations. (+9 more)

### Community 124 - "action_review.py"
Cohesion: 0.11
Nodes (35): build_action_selection_from_input(), build_developer_action_review(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build a digest-bound board whose typed selections cannot drift., Build one selection from an exact typed choice artifact. (+27 more)

### Community 125 - "run_next.py"
Cohesion: 0.13
Nodes (31): Execute canonical browser work through the shipped exact-tab Playwright host., _advance_referrals(), _all_handoff_authority(), _console_annotation_action(), authority_row(), build_run_next_action(), Any, Path (+23 more)

### Community 126 - "passing_handoff"
Cohesion: 0.38
Nodes (8): Reject any authored outcome or witness that differs from the reducer., require_derived_feedback_evaluation(), passing_handoff(), _ledger(), MemoryFeedbackComparisonTests, _packets(), _plan(), Any

### Community 127 - "Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?, Source Nodes

### Community 129 - "learning_identity.py"
Cohesion: 0.26
Nodes (14): build_learning_trace(), build_persisted_learning_trace(), _fixed_target(), load_persisted_mapper_validation(), project_target_agents(), Any, Roster-bound target identity projections for observable learning., Build cross-role source-to-evidence rows from persisted receipts. (+6 more)

### Community 131 - "test_run_next_delivery_tail.py"
Cohesion: 0.41
Nodes (8): _failed_handoff(), _fixed_handoff(), _ledger(), Path, _run_directory(), RunNextDeliveryTailTests, _selection(), _ticket_results()

### Community 132 - "knowledge.py"
Cohesion: 0.30
Nodes (11): _claim_requested_event(), _completed_dependency_release_sequence(), Any, Deterministic knowledge-wave claim gating and state lineage validation., Bind a fully validated peer projection to the exact pre-claim state., Match every state lock to the canonical plan-derived knowledge DAG., Cross-check plan-derived locks, claim events, and immutable lineage bindings., validate_peer_claim_authority() (+3 more)

### Community 133 - "build_finding_readiness"
Cohesion: 0.33
Nodes (4): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, TicketReadinessTests

### Community 134 - "run_next_bootstrap.py"
Cohesion: 0.33
Nodes (10): Rebind a persisted decision to its observation and orchestration setup., validate_browser_bootstrap_authority(), orchestration_start_action(), _preflight_command(), _present(), Any, Path, Deterministic pre-orchestration bootstrap actions for ``run-next``. (+2 more)

### Community 135 - "jira_ticket_content"
Cohesion: 0.25
Nodes (5): jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract., JiraFormattingTests

### Community 136 - "project_mapper_memory_receipts"
Cohesion: 0.24
Nodes (10): build_mapper_memory_probe_result(), _compile_record_probes(), _delivery(), _memory_status(), project_mapper_memory_receipts(), Any, Build one explicit result for a packet-compiled Mapper probe., Derive sealed per-record receipts solely from packet and explicit proof. (+2 more)

### Community 137 - "Path"
Cohesion: 0.49
Nodes (3): learning_session(), OrchestrationKnowledgeGateCliTests, Path

### Community 138 - "RunNextCliTestCase"
Cohesion: 0.47
Nodes (3): Path, Shared batch-aware run-next CLI assertions for split test modules., RunNextCliTestCase

## Knowledge Gaps
- **137 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+132 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `lifecycle.py`, `test_jira_attachments.py`, `expect_stable_id`, `learning_summary.py`, `run_next_bootstrap.py`, `retrieval.py`, `knowledge.py`, `jira.py`, `expect_id_list`, `canonical_json`, `execute_browser_queue`, `catalog.py`, `MemoryStore`, `validate_orchestration_state`, `validate_plan`, `seal_artifact`, `worker_turn.py`, `document_digest`, `storage.py`, `test_orchestration_contract.py`, `expect_keys`, `expect_object`, `performance.py`, `run_next_authority.py`, `schedule_ready_assignments`, `intake.py`, `expect_bool`, `run_next_remediation.py`, `expect_string`, `has_secret`, `observations.py`, `mapper_execution.py`, `command_argv`, `orchestration_commands.py`, `finalization.py`, `core.py`, `feedback.py`, `HarnessError`, `run_next_delivery.py`, `manifest.py`, `attachment_lease.py`, `build_result_handoff`, `manifest_build.py`, `console.py`, `validate_run_next_batch`, `planning/templates.py`, `digest`, `doctor.py`, `run_next_preplan.py`, `expect_list`, `feedback_comparison.py`, `action_review.py`, `run_next.py`, `passing_handoff`?**
  _High betweenness centrality (0.145) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `LeadTakeoverHandoffTests`, `lifecycle.py`, `materialize_completed_run`, `test_run_next_delivery_tail.py`, `build_finding_readiness`, `jira.py`, `merge_run_fixture`, `execute_browser_queue`, `memory_record`, `storage.py`, `run_cli`, `refresh_plan_intake`, `_completed_authority`, `learning_loop_e2e_fixtures.py`, `qa_harness.py`, `._authority`, `cms_plan_fixture`, `test_browser_bootstrap.py`, `feedback.py`, `.initialize`, `test_peer_learning_v2.py`, `HarnessSecurityFinalizationTests`, `test_learning_trace_roles.py`, `test_orchestration_cli.py`, `ModelRoutingContractTests`, `action_selection_fixture`, `passing_handoff`?**
  _High betweenness centrality (0.104) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `learning_identity.py`, `lifecycle.py`, `test_jira_attachments.py`, `learning_summary.py`, `canonical_json`, `execute_browser_queue`, `MemoryStore`, `validate_orchestration_state`, `validate_plan`, `seal_artifact`, `worker_turn.py`, `document_digest`, `storage.py`, `run_cli`, `test_orchestration_contract.py`, `expect_keys`, `expect_object`, `performance.py`, `run_next_authority.py`, `JiraApi`, `run_finalization.py`, `JiraUploadRecoveryTests`, `run_next_remediation.py`, `test_memory_review_cli_v2.py`, `expect_string`, `has_secret`, `memory_commands.py`, `configuration.py`, `observations.py`, `WorkerTurnController`, `mapper_execution.py`, `orchestration_commands.py`, `finalization.py`, `core.py`, `test_browser_bootstrap.py`, `._prepared`, `feedback.py`, `.initialize`, `OrchestrationStore`, `doctor_retention.py`, `build_result_handoff`, `manifest_build.py`, `validate_run_next_batch`, `planning/templates.py`, `BrowserCapabilityCache`, `fail`, `test_orchestration_cli.py`, `doctor.py`, `timestamp_value`, `action_review.py`?**
  _High betweenness centrality (0.082) - this node is a cross-community bridge._
- **Are the 35 inferred relationships involving `HarnessError` (e.g. with `AssignmentCompilerTests` and `BrowserBindingContractTests`) actually correct?**
  _`HarnessError` has 35 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _137 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11259920634920635 - nodes in this community are weakly interconnected._
- **Should `lifecycle.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12585034013605442 - nodes in this community are weakly interconnected._