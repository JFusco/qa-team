# Graph Report - qa-team  (2026-09-11)

## Corpus Check
- 282 files · ~270,098 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3707 nodes · 17476 edges · 120 communities (104 shown, 16 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 448 edges (avg confidence: 0.63)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `1ed9c738`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- materialize_completed_run
- lifecycle.py
- learning_commands.py
- expect_stable_id
- run_cli
- feedback_comparison.py
- merge_run_fixture
- verify_artifact_seal
- expect_enum
- SetupScriptTests
- document_digest
- refresh_plan_intake
- host_executor.py
- has_secret
- build_result_handoff
- on-merge-sync.cjs
- test_worker_turn.py
- plan_fixture
- audit-plan-candidates.cjs
- playwright_capture.mjs
- read_json
- core.py
- _completed_authority
- WorkerTurnController
- learning_summary.py
- peer.py
- plans.cjs
- wiki-graph.cjs
- canonical_text
- test_orchestration_contract.py
- archive-plan.cjs
- viewer.js
- routing.cjs
- fail
- .initialize_run
- common.cjs
- expect_object
- scripts
- performance.py
- timestamp_value
- check.cjs
- lanes.py
- test_harness_architecture.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- digest
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- run_next_remediation.py
- scan_fixture
- validate_plan
- MemoryStore
- run_finalization.py
- RetestCaptureBindingTests
- storage.py
- setup.sh
- package.json
- memory_record
- run_next_delivery.py
- memory_commands.py
- diagnose_memory
- DeliveryGateTests
- learning_loop_e2e_fixtures.py
- routing.js
- validate_skill.py
- performance_summary.py
- playwright_host.mjs
- mapper_receipts.py
- test_learning_trace_roles.py
- canonical_json
- execution/__init__.py
- tickets/__init__.py
- seal_artifact
- ._authority
- feedback.py
- observations.py
- benchmark.py
- ActionSelectionRemediationTests
- intake.py
- mapper_execution.py
- assignment_lane_authority_digest
- browser_state_commands.py
- learning_identity.py
- cms_plan_fixture
- cases.py
- dates.cjs
- merge_referral_outcomes
- peer_classification.py
- expect_keys
- HarnessError
- test_performance_benchmark.py
- test_orchestration_cli.py
- orchestration/__init__.py
- manifest.py
- OrchestrationStore
- .test_supported_cli_builds_claim_call_release_and_handoff_lineage
- RunNextTailContractTests
- collect
- span_fixture
- semantic-release
- @semantic-release/npm
- expect_id_list
- run_finalization_artifacts.py
- .initialize
- effects.py
- scheduler.py
- compile_plan_assignments
- planning/templates.py
- BrowserCapabilityCache
- performance_commands.py
- start_browser_call
- run_next.py
- agent_summary.py
- husky
- @playwright/test
- browser.py
- finalization.py
- Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?

## God Nodes (most connected - your core abstractions)
1. `fail()` - 568 edges
2. `expect_object()` - 379 edges
3. `expect_stable_id()` - 291 edges
4. `expect_keys()` - 285 edges
5. `HarnessError` - 270 edges
6. `document_digest()` - 214 edges
7. `expect_enum()` - 209 edges
8. `seal_artifact()` - 202 edges
9. `canonical_json()` - 201 edges
10. `expect_string()` - 199 edges

## Surprising Connections (you probably didn't know these)
- `attach()` --indirect_call--> `candidate()`  [INFERRED]
  scripts/playwright_host.mjs → scripts/wiki/lib/plans.cjs
- `bind_browser_alias()` --calls--> `bind_browser_session_alias()`  [INFERRED]
  scripts/qa_harness_lib/cli/browser_state_commands.py → scripts/qa_harness_lib/orchestration/aliases.py
- `_execute_browser_queue()` --indirect_call--> `complete_call()`  [INFERRED]
  scripts/qa_harness_lib/cli/commands.py → scripts/qa_harness_lib/cli/browser_state_commands.py
- `_manifest()` --calls--> `build_manifest()`  [INFERRED]
  scripts/qa_harness_lib/cli/commands.py → scripts/qa_harness_lib/tickets/manifest_build.py
- `_initial_review_lineage()` --calls--> `validate_memory_review_queue()`  [INFERRED]
  scripts/qa_harness_lib/cli/memory_commands.py → scripts/qa_harness_lib/memory/review_decisions.py

## Import Cycles
- None detected.

## Communities (120 total, 16 thin omitted)

### Community 0 - "materialize_completed_run"
Cohesion: 0.11
Nodes (22): derive_candidates(), init_memory(), materialize_completed_run(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation., Use the candidate artifact's sealed decision time explicitly. (+14 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.17
Nodes (33): resolve_workspace_from_run_dir(), _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session() (+25 more)

### Community 2 - "learning_commands.py"
Cohesion: 0.15
Nodes (36): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+28 more)

### Community 3 - "expect_stable_id"
Cohesion: 0.14
Nodes (32): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), expect_bool(), expect_stable_id(), validate_network_occurrence(), _validate_observation_decision() (+24 more)

### Community 4 - "run_cli"
Cohesion: 0.07
Nodes (42): Compiled assignments preserve expertise/independence without risk-based waits., MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), materialize_canonical_learning_run(), MemoryBindingTests, Any, Path (+34 more)

### Community 5 - "feedback_comparison.py"
Cohesion: 0.34
Nodes (17): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+9 more)

### Community 6 - "merge_run_fixture"
Cohesion: 0.05
Nodes (43): cms_publish_trace_fixture(), Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), remediation_plan_fixture(), AuthorityHandoffs, bind_handoffs_to_packets_fixture(), capture_index_fixture(), checkpoint_result_fixture() (+35 more)

### Community 7 - "verify_artifact_seal"
Cohesion: 0.10
Nodes (63): verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., Validate exactly one canonical public memory artifact kind., _validate_candidates(), validate_case_selector(), validate_console_observations(), validate_memory_artifact() (+55 more)

### Community 8 - "expect_enum"
Cohesion: 0.16
Nodes (32): expect_enum(), validate_top(), canonical_http_origin(), CaptureTargetBinding, Any, Path, Playwright capture, evidence, and finding identity validation., Exact build and origin authority for one capture phase. (+24 more)

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "document_digest"
Cohesion: 0.09
Nodes (45): document_digest(), evidence_dimension(), AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., _merge_coverage(), _merge_findings(), _merge_handoff_content(), merge_run() (+37 more)

### Community 11 - "refresh_plan_intake"
Cohesion: 0.08
Nodes (10): fixture_plan(), Real Lead CDP fallback: compiled intent through executed browser proof and…, _bind_workflow_sources(), Bind workflow source descriptors into the sealed intake authority., Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), HarnessContractFinalizationTests, LeadTakeoverHandoffTests (+2 more)

### Community 12 - "host_executor.py"
Cohesion: 0.06
Nodes (40): ArgumentParser, RuntimeError, main(), print_json(), Any, Stable command-line entry points., _add_action_authority_arguments(), _add_action_parsers() (+32 more)

### Community 13 - "has_secret"
Cohesion: 0.13
Nodes (37): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+29 more)

### Community 14 - "build_result_handoff"
Cohesion: 0.18
Nodes (13): build_result_handoff(), _coverage(), FindingDisposition, Any, Deterministic, complete human handoff projected from accepted run artifacts., Require a one-to-one disposition for every accepted finding. Readiness is…, render_result_handoff(), _text() (+5 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "test_worker_turn.py"
Cohesion: 0.21
Nodes (11): Barrier, _assignment(), _controller(), FailingOpenAdapter, FailingResumeAdapter, FakeAdapter, _resource(), _state() (+3 more)

### Community 17 - "plan_fixture"
Cohesion: 0.11
Nodes (10): plan_fixture(), affected_targets(), install_open_intake(), intake_question(), IntakeContractTests, capability_block(), escalate_first_assignment(), ModelRoutingContractTests (+2 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "read_json"
Cohesion: 0.12
Nodes (59): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), dispatch() (+51 more)

### Community 21 - "core.py"
Cohesion: 0.06
Nodes (80): build_assignment_identity(), derive_checkpoint_disposition(), derive_disposition(), expect_digest(), expect_int(), expect_list(), Any, Shared constants, deterministic serialization, and validation primitives. (+72 more)

### Community 22 - "_completed_authority"
Cohesion: 0.22
Nodes (7): _completed_authority(), _match(), MemoryPacketDeliveryV2Tests, _plan(), Any, _selection(), _two_case_functional_assignment()

### Community 23 - "WorkerTurnController"
Cohesion: 0.19
Nodes (9): Any, Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., One durable browser binding used by an assignment-local action loop., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local., WorkerTurn (+1 more)

### Community 24 - "learning_summary.py"
Cohesion: 0.14
Nodes (24): blocked_memory_learning_summary(), _counts(), disabled_memory_learning_summary(), finalize_memory_learning_summary(), _fixed_target(), _guarded_review_reason_codes(), _mapper_required(), Any (+16 more)

### Community 25 - "peer.py"
Cohesion: 0.24
Nodes (16): _active_session(), build_peer_insights(), _checkpoint_action(), _declared_handoff_assignment_id(), _derive_peer_insights(), _event(), _handoff_items(), predecessor_authority_row() (+8 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.14
Nodes (24): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+16 more)

### Community 28 - "canonical_text"
Cohesion: 0.25
Nodes (20): cms_legacy_finding_identity(), canonical_text(), canonical_ticket_target(), finding_key(), required_provider_fields(), tracking_key(), build_scan_plan(), Any (+12 more)

### Community 29 - "test_orchestration_contract.py"
Cohesion: 0.05
Nodes (42): derive_independent_verdicts(), Any, Independent product, QA-orchestration, and completion verdict projection., Add one deterministic finalization blocker without weakening validation., Add deterministic finalization blockers without collapsing their domains., Project canonical ledger rows into the orchestration verdict reducer., with_orchestration_blocker(), with_orchestration_blockers() (+34 more)

### Community 30 - "archive-plan.cjs"
Cohesion: 0.13
Nodes (24): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+16 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.15
Nodes (24): adjacency(), edgeCost(), edgeKey(), edgeType(), EVIDENCE_TYPE_PRIORITY, formatBytes(), formatGithubRef(), formatRoute() (+16 more)

### Community 33 - "fail"
Cohesion: 0.06
Nodes (99): fail(), Require an exact, unambiguous logical identity from the fixed roster., Require an exact fixed-roster identity and deterministic task slot label., validate_agent_identity(), validate_assignment_identity(), bind_browser_session_alias(), Any, Canonical executor-local browser alias binding. (+91 more)

### Community 34 - ".initialize_run"
Cohesion: 0.29
Nodes (6): allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe()

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "expect_object"
Cohesion: 0.10
Nodes (66): expect_object(), expect_shell_safe_argument(), expect_string(), expect_string_list(), expect_url(), Reject strings that execute or escape when a downstream CLI uses double quotes., Bind a defect disposition to the exact occurrence and later ledger proof., _validate_finding_binding() (+58 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+18 more)

### Community 38 - "performance.py"
Cohesion: 0.17
Nodes (18): build_performance_span(), _expect_number(), _expect_rfc3339(), load_performance_spans(), measure_performance_span(), performance_span_path(), _prepare_spans_dir(), Path (+10 more)

### Community 39 - "timestamp_value"
Cohesion: 0.09
Nodes (46): _reject_future_times(), _approval_map(), forget_memory(), _merged_record(), plan_memory_promotion(), promote_memory(), prune_memory(), Any (+38 more)

### Community 40 - "check.cjs"
Cohesion: 0.15
Nodes (20): fromArgs(), fs, { key: githubRefKey }, { loadPolicy, policyProblems }, main(), path, { repoRoot, walk, slash, digest, hasSymlinkComponent }, { spawnSync } (+12 more)

### Community 41 - "lanes.py"
Cohesion: 0.12
Nodes (28): assignment_lane_authority_projection(), _assignment_rows(), build_assignment_lanes(), _optional_digest(), _optional_stable_id(), Any, Per-assignment orchestration lanes and deterministic ready-set scheduling., Create one pristine, digest-addressed lane per assignment. (+20 more)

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

### Community 46 - "digest"
Cohesion: 0.30
Nodes (20): digest(), _all_execution_times(), _checkpoint_reachability(), _console_candidates(), _edge_candidates(), _expiry(), _finding_candidates(), _finding_is_promotable() (+12 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.19
Nodes (6): BaseHTTPRequestHandler, FixtureHandler, node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "run_next_remediation.py"
Cohesion: 0.14
Nodes (39): _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target(), _pr_manifest_gate() (+31 more)

### Community 50 - "scan_fixture"
Cohesion: 0.04
Nodes (8): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, scan_fixture(), HarnessContractTests, HarnessMergeTicketingTests, HarnessTicketProviderTests, TicketReadinessTests

### Community 51 - "validate_plan"
Cohesion: 0.12
Nodes (51): Namespace, canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority() (+43 more)

### Community 52 - "MemoryStore"
Cohesion: 0.18
Nodes (11): init_memory_store(), MemoryStore, Any, Path, PathLike, Persist every distinct receipt as immutable source-keyed history., Read catalog and immutable promotion history under one lock., Create an empty generation-zero catalog, or verify an exact existing one. (+3 more)

### Community 53 - "run_finalization.py"
Cohesion: 0.08
Nodes (48): _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition., _review_candidate_ids() (+40 more)

### Community 55 - "storage.py"
Cohesion: 0.20
Nodes (19): build_reference_set_paths(), build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path, Version-neutral on-disk layout for QA run artifacts. (+11 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 58 - "memory_record"
Cohesion: 0.32
Nodes (10): Reject any authored outcome or witness that differs from the reducer., require_derived_feedback_evaluation(), _ledger(), MemoryFeedbackComparisonTests, _packets(), _plan(), Any, memory_payload() (+2 more)

### Community 59 - "run_next_delivery.py"
Cohesion: 0.19
Nodes (27): command_action(), input_action(), ledger_flags(), _load_review_selection(), Any, Authority, Path, Deterministic ticket preparation and delivery stages for ``run-next``. (+19 more)

### Community 60 - "memory_commands.py"
Cohesion: 0.17
Nodes (31): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor() (+23 more)

### Community 61 - "diagnose_memory"
Cohesion: 0.07
Nodes (34): _canonical_read(), diagnose_memory(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state(), _presence(), Any (+26 more)

### Community 63 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.16
Nodes (27): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+19 more)

### Community 66 - "performance_summary.py"
Cohesion: 0.26
Nodes (20): _assignment_concurrency(), _coordination_rates(), _critical_path(), _delegation_wait(), _distribution(), _execution_mode(), _observed_envelope(), _overlap_metrics() (+12 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.24
Nodes (12): allowedOrigins, attach(), { chromium }, consoleEvents, execute(), identity(), inScope(), lines (+4 more)

### Community 68 - "mapper_receipts.py"
Cohesion: 0.24
Nodes (14): build_mapper_memory_probe_result(), build_mapper_memory_projection(), _compile_record_probes(), _delivery(), _memory_status(), _packet_probes(), project_mapper_memory_receipts(), Any (+6 more)

### Community 69 - "test_learning_trace_roles.py"
Cohesion: 0.30
Nodes (8): CrossRoleLearningProjectionTests, _lead_only_authority(), _discovery(), _mapper_intake(), MapperMemoryReceiptTests, _packet_with_records(), Path, _result()

### Community 70 - "canonical_json"
Cohesion: 0.18
Nodes (32): canonical_json(), _check(), _console_authority(), diagnose_retention(), _exists(), _output_state(), Any, Path (+24 more)

### Community 74 - "seal_artifact"
Cohesion: 0.18
Nodes (30): seal_artifact(), build_learning_session(), build_memory_configuration(), build_memory_review_queue(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git() (+22 more)

### Community 76 - "feedback.py"
Cohesion: 0.18
Nodes (19): console_authority_digest(), Bind the complete validated console source/annotation pair set., memory_delivery_bindings(), memory_delivery_receipts_digest(), packet_rows(), Any, Normalize the persisted specialist packet set without inventing rows., Return the exact structured bindings physically carried by packet bytes. (+11 more)

### Community 77 - "observations.py"
Cohesion: 0.13
Nodes (30): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Run-wide, privacy-safe network anomaly capture and Lead reconciliation. The…, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations() (+22 more)

### Community 78 - "benchmark.py"
Cohesion: 0.29
Nodes (17): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+9 more)

### Community 80 - "intake.py"
Cohesion: 0.20
Nodes (16): bind_intake(), blocking_intake_questions(), build_mapper_packet(), Any, Bind one revision to its exact predecessor and preserve prior decisions., validate_intake_lineage(), _project_mapper_memory(), Any (+8 more)

### Community 81 - "mapper_execution.py"
Cohesion: 0.19
Nodes (25): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), build_mapper_result() (+17 more)

### Community 82 - "assignment_lane_authority_digest"
Cohesion: 0.32
Nodes (9): Event, Queue, assignment_lane_authority_digest(), _assignments(), _initial_state(), _mutate_worker(), OrchestrationStateStoreTests, _reserve_transform() (+1 more)

### Community 83 - "browser_state_commands.py"
Cohesion: 0.23
Nodes (27): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+19 more)

### Community 84 - "learning_identity.py"
Cohesion: 0.26
Nodes (14): build_learning_trace(), build_persisted_learning_trace(), _fixed_target(), load_persisted_mapper_validation(), project_target_agents(), Any, Roster-bound target identity projections for observable learning., Build cross-role source-to-evidence rows from persisted receipts. (+6 more)

### Community 85 - "cms_plan_fixture"
Cohesion: 0.18
Nodes (4): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, profile_plan()

### Community 86 - "cases.py"
Cohesion: 0.35
Nodes (13): validate_cms_case(), validate_expectation_source(), Any, Workflow graph and coverage-row validation for run plans., _validate_case(), _validate_case_evidence(), _validate_checkpoints(), validate_coverage() (+5 more)

### Community 87 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 88 - "merge_referral_outcomes"
Cohesion: 0.38
Nodes (4): merge_referral_outcomes(), A required child's unresolved or noncritical result cannot become a pass., completed_child(), ReferralReportTests

### Community 89 - "peer_classification.py"
Cohesion: 0.36
Nodes (11): _checkpoint_action(), _classified_event(), _console_events(), _execution_evidence(), _network_events(), prepare_peer_classification_authority(), Any, Machine-classified console and network inputs for peer-wave learning. (+3 more)

### Community 90 - "expect_keys"
Cohesion: 0.14
Nodes (36): expect_keys(), Deterministic specialist memory delivery projection and validation., Validate one specialist's normalized, byte-bounded memory envelope., _validate_omissions(), _validate_packet_bindings(), validate_packet_memory(), _validate_packet_records(), validate_memory_effect() (+28 more)

### Community 91 - "HarnessError"
Cohesion: 0.14
Nodes (32): Exception, blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at() (+24 more)

### Community 92 - "test_performance_benchmark.py"
Cohesion: 0.36
Nodes (6): benchmark_plan(), benchmark_spans(), multi_role_spans(), pair_fixture(), PerformanceBenchmarkTests, single_role_spans()

### Community 93 - "test_orchestration_cli.py"
Cohesion: 0.05
Nodes (67): advance_browser_claim(), Advance one explicit claim/release handshake transition., attachment_lease_observation(), attest_fixture_browser_binding(), bootstrap_decision(), bootstrap_decision_for_setup(), bootstrap_observation(), browser_binding_attestation() (+59 more)

### Community 94 - "orchestration/__init__.py"
Cohesion: 0.15
Nodes (26): append_browser_binding_attestation(), append_browser_binding_revocation(), BrowserBindingStore, Any, datetime, Path, PathLike, Browser-binding attestations, revocations, and immutable receipt storage. (+18 more)

### Community 95 - "manifest.py"
Cohesion: 0.19
Nodes (25): Ticket gates, rendering, manifests, recording, and summaries., Provider-independent draft readiness; delivery never controls QA results., display_json_value(), _fix_source(), html_list(), html_text(), md_bullets(), md_escape() (+17 more)

### Community 96 - "OrchestrationStore"
Cohesion: 0.19
Nodes (10): OrchestrationStore, Any, Path, PathLike, Create generation-zero state exactly once under the mutation lock., Apply a global transition if the complete inspected snapshot is current., Remove one lane's mutable rows so a lane CAS cannot edit peers/global authority., Merge one lane transition while accepting unrelated lane progress. (+2 more)

### Community 99 - "collect"
Cohesion: 0.47
Nodes (5): collect(), layer(), main(), Path, TestSuite

### Community 100 - "span_fixture"
Cohesion: 0.47
Nodes (3): PerformanceTelemetryTests, Path, span_fixture()

### Community 103 - "expect_id_list"
Cohesion: 0.08
Nodes (36): expect_id_list(), Public API for the browser-QA harness., validate_match(), _validate_annotation_shape(), _claim_requested_event(), _completed_dependency_release_sequence(), Any, Deterministic knowledge-wave claim gating and state lineage validation. (+28 more)

### Community 104 - "run_finalization_artifacts.py"
Cohesion: 0.19
Nodes (26): build_memory_plan_impact(), _memory_ids(), Any, Deterministic plan-memory impact projection and validation., Validate plan-memory lineage and optionally its exact source artifacts., Project one plan selection into a compact deterministic lineage artifact., validate_memory_plan_impact(), _validate_plan_impact_sources() (+18 more)

### Community 106 - "effects.py"
Cohesion: 0.44
Nodes (8): _assignment_for_case(), derive_memory_effects(), _execution_queue(), memory_effect_for_binding(), Any, Canonical structural effects for specialist memory bindings., Derive the only currently supported specialist plan effect. Delivery alone…, _record_payload()

### Community 107 - "scheduler.py"
Cohesion: 0.39
Nodes (7): _allocation_map(), derive_assignment_execution_modes(), derive_specialist_capacity(), Any, Global-CAS scheduling for deterministic, conflict-free assignment lanes., Derive a mode independently for every pending assignment. A retained bootstrap…, Return the sealed effective specialist capacity for this bootstrap. The current…

### Community 108 - "compile_plan_assignments"
Cohesion: 0.43
Nodes (4): compile_plan_assignments(), Any, Fill derived routing for intent-only plans; retain explicit historical inputs.…, AssignmentCompilerTests

### Community 109 - "planning/templates.py"
Cohesion: 0.16
Nodes (18): build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document., build_intake_template(), Return a sealed, author-editable intake starting shape., build_plan_input_template(), build_plan_template() (+10 more)

### Community 110 - "BrowserCapabilityCache"
Cohesion: 0.14
Nodes (10): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+2 more)

### Community 111 - "performance_commands.py"
Cohesion: 0.48
Nodes (6): _benchmark(), Any, Emit, CLI handlers for explicitly non-authoritative performance telemetry., _record_span(), _summary()

### Community 112 - "start_browser_call"
Cohesion: 0.12
Nodes (14): complete_browser_call(), Any, Close the current call and bind the result to its fenced executor., _seal_state(), Any, Append the next immutable plan-compiled browser action. The caller supplies…, _seal_state(), start_browser_call() (+6 more)

### Community 113 - "run_next.py"
Cohesion: 0.06
Nodes (111): Stable schema, status, routing, and safety constants., build_agent_identity(), Project one logical harness actor from the fixed role-based roster., is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., _advance_referrals(), _all_handoff_authority(), attachment_lease_receipt_path() (+103 more)

### Community 114 - "agent_summary.py"
Cohesion: 0.48
Nodes (6): _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents()

### Community 123 - "browser.py"
Cohesion: 0.14
Nodes (29): Any, Validate exact after/before binding and state-specific proof., validate_browser_call_after(), assess_authorized_intermediate(), _call_timestamp(), _claim_for_call(), _intermediate_mismatch_reason(), _origin() (+21 more)

### Community 124 - "finalization.py"
Cohesion: 0.08
Nodes (50): _derive_outcome(), finalize_run(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting., _summarize_coverage(), _summarize_remediation(), _summarize_tickets_findings_cleanup() (+42 more)

### Community 127 - "Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?, Source Nodes

## Knowledge Gaps
- **137 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+132 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `lifecycle.py`, `learning_commands.py`, `expect_stable_id`, `feedback_comparison.py`, `verify_artifact_seal`, `expect_enum`, `document_digest`, `host_executor.py`, `has_secret`, `build_result_handoff`, `read_json`, `core.py`, `learning_summary.py`, `peer.py`, `canonical_text`, `test_orchestration_contract.py`, `expect_object`, `performance.py`, `timestamp_value`, `lanes.py`, `digest`, `run_next_remediation.py`, `validate_plan`, `storage.py`, `memory_record`, `run_next_delivery.py`, `memory_commands.py`, `diagnose_memory`, `performance_summary.py`, `mapper_receipts.py`, `canonical_json`, `seal_artifact`, `feedback.py`, `observations.py`, `benchmark.py`, `intake.py`, `mapper_execution.py`, `browser_state_commands.py`, `cases.py`, `peer_classification.py`, `expect_keys`, `HarnessError`, `test_orchestration_cli.py`, `orchestration/__init__.py`, `manifest.py`, `expect_id_list`, `effects.py`, `scheduler.py`, `compile_plan_assignments`, `start_browser_call`, `run_next.py`, `browser.py`, `finalization.py`?**
  _High betweenness centrality (0.127) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `lifecycle.py`, `learning_commands.py`, `run_cli`, `verify_artifact_seal`, `expect_enum`, `document_digest`, `host_executor.py`, `build_result_handoff`, `read_json`, `core.py`, `WorkerTurnController`, `learning_summary.py`, `canonical_text`, `test_orchestration_contract.py`, `fail`, `.initialize_run`, `expect_object`, `performance.py`, `timestamp_value`, `run_next_remediation.py`, `validate_plan`, `MemoryStore`, `run_finalization.py`, `memory_commands.py`, `diagnose_memory`, `canonical_json`, `seal_artifact`, `observations.py`, `mapper_execution.py`, `assignment_lane_authority_digest`, `learning_identity.py`, `test_performance_benchmark.py`, `test_orchestration_cli.py`, `orchestration/__init__.py`, `OrchestrationStore`, `.test_supported_cli_builds_claim_call_release_and_handoff_lineage`, `span_fixture`, `run_finalization_artifacts.py`, `.initialize`, `compile_plan_assignments`, `planning/templates.py`, `BrowserCapabilityCache`, `run_next.py`, `finalization.py`?**
  _High betweenness centrality (0.076) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `materialize_completed_run`, `lifecycle.py`, `run_cli`, `merge_run_fixture`, `document_digest`, `refresh_plan_intake`, `_completed_authority`, `.initialize_run`, `scan_fixture`, `memory_record`, `diagnose_memory`, `test_learning_trace_roles.py`, `._authority`, `cms_plan_fixture`, `test_orchestration_cli.py`, `.test_supported_cli_builds_claim_call_release_and_handoff_lineage`, `.initialize`, `compile_plan_assignments`, `start_browser_call`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Are the 30 inferred relationships involving `HarnessError` (e.g. with `AssignmentCompilerTests` and `BrowserBindingContractTests`) actually correct?**
  _`HarnessError` has 30 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _137 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `materialize_completed_run` be split into smaller, more focused modules?**
  _Cohesion score 0.11450980392156863 - nodes in this community are weakly interconnected._
- **Should `expect_stable_id` be split into smaller, more focused modules?**
  _Cohesion score 0.14260249554367202 - nodes in this community are weakly interconnected._