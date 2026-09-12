# Graph Report - qa-team  (2026-09-12)

## Corpus Check
- 296 files · ~284,260 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3912 nodes · 18169 edges · 122 communities (105 shown, 17 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 519 edges (avg confidence: 0.64)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `2edce162`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- read_json
- lifecycle.py
- materialize_completed_run
- jira_attachments.py
- peer.py
- feedback_comparison.py
- jira.py
- memory/__init__.py
- merge_run_fixture
- SetupScriptTests
- expect_list
- HarnessContractTests
- host_executor.py
- catalog.py
- build_result_handoff
- on-merge-sync.cjs
- test_worker_turn.py
- plan_fixture
- audit-plan-candidates.cjs
- playwright_capture.mjs
- validation.py
- expect_int
- BrowserBindingStore
- learning_commands.py
- memory_record
- document_digest
- plans.cjs
- wiki-graph.cjs
- run_cli
- OrchestrationFixtures
- archive-plan.cjs
- viewer.js
- routing.cjs
- expect_keys
- orchestration_commands.py
- common.cjs
- expect_object
- scripts
- performance.py
- run_next_authority.py
- check.cjs
- core.py
- test_harness_architecture.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- _completed_authority
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- cli/__init__.py
- JiraApi
- feedback.py
- validate_intake
- run_finalization_artifacts.py
- RetestCaptureBindingTests
- expect_stable_id
- setup.sh
- package.json
- storage.py
- run_next_remediation.py
- assignment_lane_authority_digest
- seal_artifact
- DeliveryGateTests
- learning_loop_e2e_fixtures.py
- routing.js
- validate_skill.py
- browser_bindings.py
- playwright_host.mjs
- test_run_next_delivery_tail.py
- persist_browser_call_before
- canonical_json
- execution/__init__.py
- summary.py
- configuration.py
- ._authority
- refresh_plan_intake
- observations.py
- merge_referral_outcomes
- ActionSelectionRemediationTests
- WorkerTurnController
- mapper_execution.py
- build_agent_identity
- browser_state_commands.py
- finalization.py
- cms_plan_fixture
- learning_summary.py
- dates.cjs
- .initialize_run
- CrossRoleLearningProjectionTests
- test_learning_trace_roles.py
- HarnessError
- agent_summary.py
- test_orchestration_cli.py
- run_next_delivery.py
- manifest.py
- OrchestrationStore
- Emit
- render_ticket
- doctor_retention.py
- semantic-release
- @semantic-release/npm
- validate_timestamp
- validate_run_next_batch
- compile_plan_assignments
- planning/templates.py
- BrowserCapabilityCache
- fail
- test_orchestration_knowledge_gate.py
- digest
- learning_identity.py
- doctor.py
- run_next_preplan.py
- validate_plan
- @playwright/test
- build_mapper_memory_projection
- Namespace
- RunNextTailContractTests
- action_review.py
- run_next.py
- @commitlint/cli
- Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?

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
- `QaApiUploadAuthorizationTests` --uses--> `JiraApi`  [INFERRED]
  scripts/tests/unit/test_jira_api_upload.py → skills/jira-ticket-creator/scripts/jira_api.py
- `QaApiUploadAuthorizationTests` --uses--> `JiraApiError`  [INFERRED]
  scripts/tests/unit/test_jira_api_upload.py → skills/jira-ticket-creator/scripts/jira_api.py
- `QaApiUploadAuthorizationTests` --uses--> `NoRedirect`  [INFERRED]
  scripts/tests/unit/test_jira_api_upload.py → skills/jira-ticket-creator/scripts/jira_api.py
- `upload()` --calls--> `screenshot_bytes()`  [EXTRACTED]
  skills/jira-ticket-creator/scripts/jira_upload.py → scripts/qa_harness_lib/tickets/jira_attachment_files.py
- `artifact_paths()` --calls--> `verify_staged()`  [EXTRACTED]
  skills/jira-ticket-creator/scripts/jira_upload.py → scripts/qa_harness_lib/tickets/jira_attachment_files.py

## Import Cycles
- None detected.

## Communities (122 total, 17 thin omitted)

### Community 0 - "read_json"
Cohesion: 0.14
Nodes (47): Emit, _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), dispatch(), _execute_browser_queue() (+39 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.12
Nodes (41): _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session(), _persist_immutable() (+33 more)

### Community 2 - "materialize_completed_run"
Cohesion: 0.12
Nodes (22): derive_candidates(), init_memory(), materialize_completed_run(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation., Use the candidate artifact's sealed decision time explicitly. (+14 more)

### Community 3 - "jira_attachments.py"
Cohesion: 0.11
Nodes (25): Ticket targets, validation, rendering, and tracking internals., finding_screenshots(), Any, Bind opt-in Jira screenshots to reviewed QA evidence and delivery receipts., validate_action_bundle(), verify_action_screenshots(), Invoke the global Jira API companion only for an authorized screenshot action., issue_attachments() (+17 more)

### Community 4 - "peer.py"
Cohesion: 0.14
Nodes (31): _active_session(), build_peer_insights(), _checkpoint_action(), _checkpoint_action(), _classified_event(), _console_events(), _execution_evidence(), _network_events() (+23 more)

### Community 5 - "feedback_comparison.py"
Cohesion: 0.19
Nodes (25): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+17 more)

### Community 6 - "jira.py"
Cohesion: 0.11
Nodes (30): jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract., field_format(), jira_issue_identity(), jira_readback_fields(), jira_required_fields() (+22 more)

### Community 7 - "memory/__init__.py"
Cohesion: 0.10
Nodes (39): build_console_annotations(), build_peer_insights(), Deterministic, namespace-scoped QA learning-loop primitives. The JSON catalog…, Load the peer-wave reducer lazily to avoid planning import cycles., Load the console reducer lazily to avoid planning import cycles., Load the console validator lazily to avoid planning import cycles., validate_console_annotations(), _binding_case_selectors() (+31 more)

### Community 8 - "merge_run_fixture"
Cohesion: 0.04
Nodes (30): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, cms_publish_trace_fixture(), Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), remediation_plan_fixture(), capture_index_fixture() (+22 more)

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "expect_list"
Cohesion: 0.08
Nodes (60): derive_checkpoint_disposition(), derive_disposition(), expect_id_list(), expect_list(), has_secret(), Any, Validate one canonical expected or observed browser predicate/value., summarize_checkpoints() (+52 more)

### Community 12 - "host_executor.py"
Cohesion: 0.09
Nodes (18): RuntimeError, _load_skill_version(), Read the installable skill version from its single package authority., execute_browser_queue(), HostFailure, _now(), PlaywrightHost, Any (+10 more)

### Community 13 - "catalog.py"
Cohesion: 0.13
Nodes (37): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+29 more)

### Community 14 - "build_result_handoff"
Cohesion: 0.17
Nodes (13): build_result_handoff(), _coverage(), FindingDisposition, Any, Deterministic, complete human handoff projected from accepted run artifacts., Require a one-to-one disposition for every accepted finding. Readiness is…, render_result_handoff(), _text() (+5 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "test_worker_turn.py"
Cohesion: 0.21
Nodes (12): Barrier, One durable browser binding used by an assignment-local action loop., WorkerTurn, _assignment(), _controller(), FailingOpenAdapter, FailingResumeAdapter, FakeAdapter (+4 more)

### Community 17 - "plan_fixture"
Cohesion: 0.12
Nodes (10): plan_fixture(), affected_targets(), install_open_intake(), intake_question(), IntakeContractTests, capability_block(), escalate_first_assignment(), ModelRoutingContractTests (+2 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "validation.py"
Cohesion: 0.09
Nodes (61): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+53 more)

### Community 21 - "expect_int"
Cohesion: 0.14
Nodes (28): expect_int(), _prepare_handoff(), Any, Validation of canonical ledger source and takeover attribution., Validate packet assignment separately from the actual handoff executor., validate_ledger_sources(), Any, Observed Lead runtime provenance, independent of specialist routing policy. (+20 more)

### Community 22 - "BrowserBindingStore"
Cohesion: 0.14
Nodes (16): BrowserBindingStore, Any, Path, PathLike, Immutable, non-secret materialization of provider binding receipts., seal_browser_binding_attestation(), seal_browser_binding_revocation(), host_worker_digest() (+8 more)

### Community 23 - "learning_commands.py"
Cohesion: 0.11
Nodes (45): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+37 more)

### Community 24 - "memory_record"
Cohesion: 0.18
Nodes (16): MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), MemoryBindingTests, Any, Path, initialize_catalog(), make_query() (+8 more)

### Community 25 - "document_digest"
Cohesion: 0.08
Nodes (47): document_digest(), evidence_dimension(), AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., _merge_coverage(), _merge_findings(), _merge_handoff_content(), merge_run() (+39 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.14
Nodes (24): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+16 more)

### Community 28 - "run_cli"
Cohesion: 0.07
Nodes (36): Real Lead CDP fallback: compiled intent through executed browser proof and…, Change the fixture run while preserving nested capture-index digest links., _rebind_handoff_run(), Compiled assignments preserve expertise/independence without risk-based waits., materialize_canonical_learning_run(), Complete one stable run after automatic plan recall and packet projection., cli_json_bytes(), enable_learning_workspace() (+28 more)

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

### Community 33 - "expect_keys"
Cohesion: 0.07
Nodes (85): expect_digest(), expect_keys(), validate_capture_binding(), verify_artifact_seal(), Bind a defect disposition to the exact occurrence and later ledger proof., _validate_finding_binding(), Any, Strict run-sidecar and catalog artifact validation. (+77 more)

### Community 34 - "orchestration_commands.py"
Cohesion: 0.23
Nodes (23): agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run() (+15 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "expect_object"
Cohesion: 0.09
Nodes (80): expect_enum(), expect_object(), expect_shell_safe_argument(), expect_string(), expect_string_list(), expect_url(), Reject strings that execute or escape when a downstream CLI uses double quotes., validate_evidence() (+72 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+18 more)

### Community 38 - "performance.py"
Cohesion: 0.06
Nodes (70): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+62 more)

### Community 39 - "run_next_authority.py"
Cohesion: 0.26
Nodes (19): bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer(), handoffs_by_assignment(), load_network_authority(), load_packet_map(), load_packets() (+11 more)

### Community 40 - "check.cjs"
Cohesion: 0.15
Nodes (20): fromArgs(), fs, { key: githubRefKey }, { loadPolicy, policyProblems }, main(), path, { repoRoot, walk, slash, digest, hasSymlinkComponent }, { spawnSync } (+12 more)

### Community 41 - "core.py"
Cohesion: 0.07
Nodes (46): Stable schema, status, routing, and safety constants., Shared constants, deterministic serialization, and validation primitives., complete_browser_call(), Any, Close packet-compiled browser calls with fenced executor proof., Close the current call and bind the result to its fenced executor., _seal_state(), Fenced specialist-to-Lead browser fallback transitions. (+38 more)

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

### Community 46 - "_completed_authority"
Cohesion: 0.23
Nodes (7): _completed_authority(), _match(), MemoryPacketDeliveryV2Tests, _plan(), Any, _selection(), _two_case_functional_assignment()

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.19
Nodes (6): BaseHTTPRequestHandler, FixtureHandler, node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "cli/__init__.py"
Cohesion: 0.23
Nodes (20): ArgumentParser, main(), print_json(), Any, Stable command-line entry points., _add_action_authority_arguments(), _add_action_parsers(), add_common_input() (+12 more)

### Community 50 - "JiraApi"
Cohesion: 0.07
Nodes (28): Namespace, collect(), layer(), main(), Path, FakeJira, JiraApiTransportTests, JiraUploadRecoveryTests (+20 more)

### Community 51 - "feedback.py"
Cohesion: 0.20
Nodes (17): memory_delivery_bindings(), memory_delivery_receipts_digest(), packet_rows(), Any, Normalize the persisted specialist packet set without inventing rows., Return the exact structured bindings physically carried by packet bytes., Bind the exact accepted specialist validation-receipt set., build_memory_feedback() (+9 more)

### Community 52 - "validate_intake"
Cohesion: 0.21
Nodes (13): bind_intake(), blocking_intake_questions(), build_mapper_packet(), Any, Bind one revision to its exact predecessor and preserve prior decisions., validate_intake_lineage(), _project_mapper_memory(), Any (+5 more)

### Community 53 - "run_finalization_artifacts.py"
Cohesion: 0.10
Nodes (53): _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition., _review_candidate_ids() (+45 more)

### Community 55 - "expect_stable_id"
Cohesion: 0.11
Nodes (44): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), expect_bool(), expect_stable_id(), validate_expectation_source(), _validate_observation_decision() (+36 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 58 - "storage.py"
Cohesion: 0.21
Nodes (17): build_reference_set_paths(), build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path, Version-neutral on-disk layout for QA run artifacts. (+9 more)

### Community 59 - "run_next_remediation.py"
Cohesion: 0.22
Nodes (27): _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target(), _pr_manifest_gate() (+19 more)

### Community 60 - "assignment_lane_authority_digest"
Cohesion: 0.32
Nodes (9): Event, Queue, assignment_lane_authority_digest(), _assignments(), _initial_state(), _mutate_worker(), OrchestrationStateStoreTests, _reserve_transform() (+1 more)

### Community 61 - "seal_artifact"
Cohesion: 0.12
Nodes (17): seal_artifact(), diagnose_memory(), Produce sealed, actionable health for project and optional run memory., ExecutionProofPromotionTests, MemoryDoctorAuthorityV2Tests, MemoryPersistedRecallGateTests, Path, _read() (+9 more)

### Community 63 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.17
Nodes (27): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+19 more)

### Community 66 - "browser_bindings.py"
Cohesion: 0.21
Nodes (18): append_browser_binding_attestation(), append_browser_binding_revocation(), datetime, Browser-binding attestations, revocations, and immutable receipt storage., Append one exact open/resume attestation to durable binding history., Close one exact active binding with a confirmed provider revocation., _timestamp_instant(), validate_browser_binding_attestation() (+10 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.24
Nodes (12): allowedOrigins, attach(), { chromium }, consoleEvents, execute(), identity(), inScope(), lines (+4 more)

### Community 68 - "test_run_next_delivery_tail.py"
Cohesion: 0.41
Nodes (8): _failed_handoff(), _fixed_handoff(), _ledger(), Path, _run_directory(), RunNextDeliveryTailTests, _selection(), _ticket_results()

### Community 69 - "persist_browser_call_before"
Cohesion: 0.38
Nodes (10): browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path, Return the canonical, lineage-scoped path for one call sidecar., Persist a validated open call immediately before browser execution. (+2 more)

### Community 70 - "canonical_json"
Cohesion: 0.08
Nodes (75): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor() (+67 more)

### Community 72 - "summary.py"
Cohesion: 0.38
Nodes (10): _draft_next_action(), _next_action(), Any, Ticket publication result recording and Lead handoff summary., Return deterministic ticket counts and only selected incomplete work., _summarize_finding(), summarize_ticket_completion(), summarize_ticket_handoff() (+2 more)

### Community 74 - "configuration.py"
Cohesion: 0.20
Nodes (26): build_learning_session(), build_memory_configuration(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration(), memory_configuration_path(), memory_directory() (+18 more)

### Community 76 - "refresh_plan_intake"
Cohesion: 0.08
Nodes (9): fixture_plan(), _bind_workflow_sources(), Bind workflow source descriptors into the sealed intake authority., Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), HarnessContractFinalizationTests, LeadTakeoverHandoffTests, Execute the exact queue in one Lead-first degraded lineage. (+1 more)

### Community 77 - "observations.py"
Cohesion: 0.09
Nodes (39): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Run-wide, privacy-safe network anomaly capture and Lead reconciliation. The…, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations() (+31 more)

### Community 78 - "merge_referral_outcomes"
Cohesion: 0.38
Nodes (4): merge_referral_outcomes(), A required child's unresolved or noncritical result cannot become a pass., completed_child(), ReferralReportTests

### Community 80 - "WorkerTurnController"
Cohesion: 0.18
Nodes (9): Any, Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local., WorkerLoopResult, WorkerRecoveryResult (+1 more)

### Community 81 - "mapper_execution.py"
Cohesion: 0.17
Nodes (27): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), build_mapper_result() (+19 more)

### Community 82 - "build_agent_identity"
Cohesion: 0.23
Nodes (29): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., Any, _setup_input_action(), command_argv(), input_schema() (+21 more)

### Community 83 - "browser_state_commands.py"
Cohesion: 0.30
Nodes (22): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+14 more)

### Community 84 - "finalization.py"
Cohesion: 0.14
Nodes (23): _derive_outcome(), finalize_run(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting., _summarize_coverage(), _summarize_remediation(), _summarize_tickets_findings_cleanup() (+15 more)

### Community 85 - "cms_plan_fixture"
Cohesion: 0.17
Nodes (4): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, profile_plan()

### Community 86 - "learning_summary.py"
Cohesion: 0.14
Nodes (24): blocked_memory_learning_summary(), _counts(), disabled_memory_learning_summary(), finalize_memory_learning_summary(), _fixed_target(), _guarded_review_reason_codes(), _mapper_required(), Any (+16 more)

### Community 87 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 88 - ".initialize_run"
Cohesion: 0.29
Nodes (6): allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe()

### Community 90 - "test_learning_trace_roles.py"
Cohesion: 0.39
Nodes (6): _discovery(), _mapper_intake(), MapperMemoryReceiptTests, _packet_with_records(), Path, _result()

### Community 91 - "HarnessError"
Cohesion: 0.08
Nodes (44): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+36 more)

### Community 92 - "agent_summary.py"
Cohesion: 0.48
Nodes (6): _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents()

### Community 93 - "test_orchestration_cli.py"
Cohesion: 0.05
Nodes (56): attachment_lease_input_path(), Path, Project the canonical append-only input path for the next live-tab probe., attachment_lease_observation(), bootstrap_decision(), bootstrap_decision_for_setup(), bootstrap_observation(), browser_binding_attestation() (+48 more)

### Community 94 - "run_next_delivery.py"
Cohesion: 0.30
Nodes (19): command_action(), input_action(), ledger_flags(), _load_review_selection(), Any, Authority, Path, Deterministic ticket preparation and delivery stages for ``run-next``. (+11 more)

### Community 95 - "manifest.py"
Cohesion: 0.11
Nodes (47): cms_legacy_finding_identity(), canonical_text(), canonical_ticket_target(), finding_key(), required_provider_fields(), tracking_key(), build_scan_plan(), Any (+39 more)

### Community 96 - "OrchestrationStore"
Cohesion: 0.19
Nodes (10): OrchestrationStore, Any, Path, PathLike, Create generation-zero state exactly once under the mutation lock., Apply a global transition if the complete inspected snapshot is current., Remove one lane's mutable rows so a lane CAS cannot edit peers/global authority., Merge one lane transition while accepting unrelated lane progress. (+2 more)

### Community 98 - "render_ticket"
Cohesion: 0.19
Nodes (21): descendants(), JiraFormattingTests, Any, _blocks(), document(), heading(), _inline(), items() (+13 more)

### Community 100 - "doctor_retention.py"
Cohesion: 0.43
Nodes (16): _check(), _console_authority(), diagnose_retention(), _exists(), _output_state(), Any, Path, Artifact-derived retention and review state for ``memory-doctor``. (+8 more)

### Community 106 - "validate_timestamp"
Cohesion: 0.15
Nodes (31): validate_console_observations(), _active_session(), _annotation(), build_console_annotations(), _candidate_records(), console_authority_digest(), _derive_console_annotations(), _exact_known_noise() (+23 more)

### Community 107 - "validate_run_next_batch"
Cohesion: 0.26
Nodes (10): _action_order(), build_run_next_batch(), Any, Validate one exact run-next batch and every nested action., Wrap independently sealed actions in one deterministic public envelope., _snapshot_digest(), validate_run_next_batch(), action() (+2 more)

### Community 108 - "compile_plan_assignments"
Cohesion: 0.43
Nodes (4): compile_plan_assignments(), Any, Fill derived routing for intent-only plans; retain explicit historical inputs.…, AssignmentCompilerTests

### Community 109 - "planning/templates.py"
Cohesion: 0.13
Nodes (22): build_memory_template(), placeholder_namespace(), Any, Build a sealed template for exactly one canonical artifact kind., build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document. (+14 more)

### Community 110 - "BrowserCapabilityCache"
Cohesion: 0.17
Nodes (9): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+1 more)

### Community 111 - "fail"
Cohesion: 0.04
Nodes (142): build_assignment_identity(), fail(), Require an exact, unambiguous logical identity from the fixed roster., Project a unique task identity for one fixed-roster assignment slot., Require an exact fixed-roster identity and deterministic task slot label., validate_agent_identity(), validate_assignment_identity(), bind_browser_session_alias() (+134 more)

### Community 112 - "test_orchestration_knowledge_gate.py"
Cohesion: 0.09
Nodes (28): advance_browser_claim(), Advance one explicit claim/release handshake transition., Append the next immutable plan-compiled browser action. The caller supplies…, start_browser_call(), attest_fixture_browser_binding(), Apply the canonical attestation state transition in direct fixtures., Apply the canonical scheduler reservation required before fixture claims., reserve_ready_assignment() (+20 more)

### Community 113 - "digest"
Cohesion: 0.28
Nodes (23): digest(), _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates() (+15 more)

### Community 114 - "learning_identity.py"
Cohesion: 0.26
Nodes (14): build_learning_trace(), build_persisted_learning_trace(), _fixed_target(), load_persisted_mapper_validation(), project_target_agents(), Any, Roster-bound target identity projections for observable learning., Build cross-role source-to-evidence rows from persisted receipts. (+6 more)

### Community 115 - "doctor.py"
Cohesion: 0.40
Nodes (12): _canonical_read(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state(), _presence(), Any, Path (+4 more)

### Community 116 - "run_next_preplan.py"
Cohesion: 0.41
Nodes (13): _intake_required(), _load_mapper_packet(), _load_mapper_recall(), _mapper_generation_required(), _mapper_result_required(), _mapper_validation_argv(), _mapper_validation_required(), _plan_required() (+5 more)

### Community 117 - "validate_plan"
Cohesion: 0.08
Nodes (37): Public API for the browser-QA harness., _claim_requested_event(), _completed_dependency_release_sequence(), Any, Deterministic knowledge-wave claim gating and state lineage validation., Bind a fully validated peer projection to the exact pre-claim state., Cross-check plan-derived locks, claim events, and immutable lineage bindings., validate_peer_claim_authority() (+29 more)

### Community 121 - "build_mapper_memory_projection"
Cohesion: 0.27
Nodes (10): build_mapper_memory_probe_result(), build_mapper_memory_projection(), _compile_record_probes(), _delivery(), _memory_status(), Any, Project a bounded packet surface with exact deliveries and safe probes., Build one explicit result for a packet-compiled Mapper probe. (+2 more)

### Community 124 - "action_review.py"
Cohesion: 0.14
Nodes (27): build_action_selection_from_input(), build_developer_action_review(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build a digest-bound board whose typed selections cannot drift., Build one selection from an exact typed choice artifact. (+19 more)

### Community 125 - "run_next.py"
Cohesion: 0.15
Nodes (30): _all_handoff_authority(), _console_annotation_action(), authority_row(), build_run_next_action(), Any, Path, _feedback_action(), _finalization_argv() (+22 more)

### Community 127 - "Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?, Source Nodes

## Knowledge Gaps
- **137 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+132 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `read_json`, `jira_attachments.py`, `peer.py`, `feedback_comparison.py`, `jira.py`, `memory/__init__.py`, `expect_list`, `host_executor.py`, `catalog.py`, `build_result_handoff`, `validation.py`, `expect_int`, `BrowserBindingStore`, `learning_commands.py`, `document_digest`, `expect_keys`, `orchestration_commands.py`, `expect_object`, `performance.py`, `run_next_authority.py`, `core.py`, `feedback.py`, `validate_intake`, `expect_stable_id`, `storage.py`, `run_next_remediation.py`, `browser_bindings.py`, `persist_browser_call_before`, `canonical_json`, `observations.py`, `mapper_execution.py`, `build_agent_identity`, `browser_state_commands.py`, `finalization.py`, `learning_summary.py`, `HarnessError`, `run_next_delivery.py`, `manifest.py`, `validate_timestamp`, `validate_run_next_batch`, `compile_plan_assignments`, `planning/templates.py`, `test_orchestration_knowledge_gate.py`, `digest`, `doctor.py`, `run_next_preplan.py`, `validate_plan`, `build_mapper_memory_projection`, `action_review.py`, `run_next.py`?**
  _High betweenness centrality (0.149) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `read_json`, `lifecycle.py`, `expect_list`, `build_result_handoff`, `validation.py`, `BrowserBindingStore`, `learning_commands.py`, `document_digest`, `run_cli`, `OrchestrationFixtures`, `expect_keys`, `orchestration_commands.py`, `expect_object`, `performance.py`, `run_next_authority.py`, `core.py`, `cli/__init__.py`, `JiraApi`, `run_finalization_artifacts.py`, `run_next_remediation.py`, `assignment_lane_authority_digest`, `seal_artifact`, `browser_bindings.py`, `canonical_json`, `summary.py`, `configuration.py`, `observations.py`, `WorkerTurnController`, `mapper_execution.py`, `learning_summary.py`, `.initialize_run`, `test_orchestration_cli.py`, `manifest.py`, `OrchestrationStore`, `doctor_retention.py`, `validate_timestamp`, `validate_run_next_batch`, `compile_plan_assignments`, `planning/templates.py`, `BrowserCapabilityCache`, `fail`, `learning_identity.py`, `doctor.py`, `action_review.py`?**
  _High betweenness centrality (0.099) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `lifecycle.py`, `materialize_completed_run`, `feedback_comparison.py`, `jira.py`, `merge_run_fixture`, `HarnessContractTests`, `memory_record`, `document_digest`, `run_cli`, `_completed_authority`, `test_run_next_delivery_tail.py`, `._authority`, `refresh_plan_intake`, `observations.py`, `cms_plan_fixture`, `.initialize_run`, `test_learning_trace_roles.py`, `test_orchestration_cli.py`, `compile_plan_assignments`, `test_orchestration_knowledge_gate.py`?**
  _High betweenness centrality (0.059) - this node is a cross-community bridge._
- **Are the 35 inferred relationships involving `HarnessError` (e.g. with `AssignmentCompilerTests` and `BrowserBindingContractTests`) actually correct?**
  _`HarnessError` has 35 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _137 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `read_json` be split into smaller, more focused modules?**
  _Cohesion score 0.14274509803921567 - nodes in this community are weakly interconnected._
- **Should `lifecycle.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12489795918367347 - nodes in this community are weakly interconnected._