# Graph Report - qa-team  (2026-09-16)

## Corpus Check
- 322 files · ~299,604 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4178 nodes · 19193 edges · 141 communities (121 shown, 20 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 517 edges (avg confidence: 0.64)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `90359372`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- lifecycle.py
- console_observations_fixture
- test_jira_attachments.py
- write_json
- handoff_fixture
- HarnessContractTests
- verify_artifact_seal
- merge_run_fixture
- SetupScriptTests
- HarnessError
- render_ticket
- cli/__init__.py
- catalog.py
- complete_browser_call
- on-merge-sync.cjs
- plan_fixture
- WorkerTurnController
- audit-plan-candidates.cjs
- playwright_capture.mjs
- expect_enum
- seal_artifact
- attachment_lease.py
- browser_bindings.py
- expect_object
- learning_commands.py
- plans.cjs
- wiki-graph.cjs
- test_performance_telemetry.py
- browser.py
- archive-plan.cjs
- viewer.js
- routing.cjs
- MemoryStore
- OrchestrationStore
- common.cjs
- finalization.py
- scripts
- performance.py
- mapper_execution.py
- check.cjs
- github_attachments.py
- test_harness_architecture.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- run_cli
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- configuration.py
- test_jira_api_upload.py
- BrowserCapabilityCache
- build_parser
- canonical_json
- RetestCaptureBindingTests
- RunNextCliTestCase
- setup.sh
- package.json
- document_digest
- benchmark.py
- validate_orchestration_state
- doctor_retention.py
- DeliveryGateTests
- qa_harness.py
- routing.js
- validate_package
- learning_loop_e2e_fixtures.py
- playwright_host.mjs
- candidates.py
- core.py
- memory_commands.py
- execution/__init__.py
- action_review.py
- doctor.py
- ._authority
- manifest_build.py
- HarnessTicketProviderTests
- expect_id_list
- feedback_comparison.py
- run_next_remediation.py
- digest
- orchestration_commands.py
- retrieval.py
- husky
- ActionSelectionRemediationTests
- fail
- dates.cjs
- materialize_completed_run
- PlaywrightHostTests
- MemorySanitizationCacheTests
- .initialize
- FixtureHandler
- build_agent_identity
- enable_learning_workspace
- finalization_learning.py
- _validate_test_state
- planning/templates.py
- validate_orchestration_summary
- records.py
- HarnessSecurityFinalizationTests
- semantic-release
- @semantic-release/npm
- build_result_handoff
- storage.py
- host_executor.py
- performance_commands.py
- RunNextAdvanceTests
- test_execution_simplification_e2e.py
- memory_run_finalization_fixtures.py
- cms_plan_fixture
- RuntimeError
- rendering.py
- RunNextTailContractTests
- jira.py
- MidQueueFixture
- GitHubScreenshotsTests
- SecretScanCacheTests
- validate_run_next_batch
- console.py
- ticket_action.py
- materialize_cli_peer_run
- run_next.py
- action_selection_fixture
- test_observations_action_handoff.py
- test_run_next_delivery_tail.py
- execution_templates.py
- compile_reuse_input
- Q: How should the GitHub issue creator and Jira ticket creator be generalized for global use without QA Team, CEC, handoff, or screenshot coupling?
- build_finding_readiness
- test_performance_benchmark.py
- project_execution_queue
- CaptureLocatorBindingTests
- run_finalization_artifacts.py
- compile_plan_assignments
- Q: CEC is just one project though - we shouldn't be targeting one project - those fields exist on bug tickets no matter what project
- Q: Adversarially review the canonical GitHub issue creator implementation before commit, push, PR, and merge.
- validate_ticket_record_against_manifest
- Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?
- @commitlint/cli
- Q: Where should the GitHub issue creator be canonicalized and which QA Team validation and delivery contracts must it align with?

## God Nodes (most connected - your core abstractions)
1. `fail()` - 615 edges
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

## Communities (141 total, 20 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.15
Nodes (50): _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), _execute_browser_queue(), _github_action_file(), _github_publish() (+42 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.14
Nodes (39): _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session(), _persist_immutable() (+31 more)

### Community 2 - "console_observations_fixture"
Cohesion: 0.36
Nodes (4): console_observations_fixture(), ConsoleObservationContractTests, KnownConsoleNoiseLifecycleTests, Path

### Community 3 - "test_jira_attachments.py"
Cohesion: 0.10
Nodes (28): Ticket targets, validation, rendering, and tracking internals., attachment_name(), evidence_description(), main(), Any, Path, No match permits an initial upload; an uncertain upload always requires a new…, Append deterministic filename/caption bullets without changing other rich nodes. (+20 more)

### Community 4 - "write_json"
Cohesion: 0.13
Nodes (22): MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), materialize_canonical_learning_run(), MemoryBindingTests, Any, Path, Complete one stable run after automatic plan recall and packet projection. (+14 more)

### Community 5 - "handoff_fixture"
Cohesion: 0.12
Nodes (20): cms_publish_trace_fixture(), remediation_plan_fixture(), bind_handoffs_to_packets_fixture(), capture_index_fixture(), _handoff_binding(), handoff_fixture(), materialize_capture_index_files(), materialize_handoff_authority_fixture() (+12 more)

### Community 7 - "verify_artifact_seal"
Cohesion: 0.12
Nodes (53): canonical_text(), verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., Validate exactly one canonical public memory artifact kind., Bind a process-local validation result to sealed bytes and exact context., _remember_validated_artifact(), _validate_candidates() (+45 more)

### Community 8 - "merge_run_fixture"
Cohesion: 0.06
Nodes (6): merge_run_fixture(), validation_receipts_fixture(), provider_field_validation_fixture(), scan_fixture(), HarnessContractFinalizationTests, HarnessMergeTicketingTests

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "HarnessError"
Cohesion: 0.10
Nodes (48): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+40 more)

### Community 11 - "render_ticket"
Cohesion: 0.16
Nodes (25): jira_ticket_content(), profile_content(), Any, descendants(), JiraFormattingTests, Verify deterministic rich-text structure, fact preservation and shared delivery., Any, _blocks() (+17 more)

### Community 12 - "cli/__init__.py"
Cohesion: 0.21
Nodes (16): advance_run(), _local_arguments(), Any, Path, Amortize CLI startup across canonical, local Lead bookkeeping commands. Every…, Allow only native-emitted local commands, with all paths in this run., dispatch(), main() (+8 more)

### Community 13 - "catalog.py"
Cohesion: 0.13
Nodes (37): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+29 more)

### Community 14 - "complete_browser_call"
Cohesion: 0.14
Nodes (11): complete_browser_call(), Any, Close the current call and bind the result to its fenced executor., _seal_state(), ExecutionQueueAdversarialTests, _finish_queue(), _finish_readiness(), _plan_packet_state() (+3 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "plan_fixture"
Cohesion: 0.07
Nodes (17): _bind_workflow_sources(), plan_fixture(), Bind workflow source descriptors into the sealed intake authority., Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), Compiled assignments preserve expertise/independence without risk-based waits., affected_targets(), install_open_intake() (+9 more)

### Community 17 - "WorkerTurnController"
Cohesion: 0.10
Nodes (21): Barrier, Any, Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., One durable browser binding used by an assignment-local action loop., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local. (+13 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "expect_enum"
Cohesion: 0.08
Nodes (60): build_assignment_identity(), canonical_ticket_target(), expect_bool(), expect_digest(), expect_enum(), expect_int(), Any, Validate one canonical expected or observed browser predicate/value. (+52 more)

### Community 21 - "seal_artifact"
Cohesion: 0.07
Nodes (64): seal_artifact(), _claim_event(), Any, Fenced specialist-to-Lead browser fallback transitions., Transfer a closed specialist interruption after revocation and Lead attach., transition_to_lead_fallback(), Deterministic browser ownership, recovery, and run orchestration contracts., assignment_lane_authority_digest() (+56 more)

### Community 22 - "attachment_lease.py"
Cohesion: 0.22
Nodes (22): append_browser_attachment_lease(), _assignment_map(), attachment_lease_status(), _build_lease(), _current_context(), _expected_executor(), next_attachment_lease_sequence(), Any (+14 more)

### Community 23 - "browser_bindings.py"
Cohesion: 0.13
Nodes (27): Stable schema, status, routing, and safety constants., append_browser_binding_attestation(), append_browser_binding_revocation(), BrowserBindingStore, Any, datetime, Path, PathLike (+19 more)

### Community 24 - "expect_object"
Cohesion: 0.09
Nodes (97): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), expect_keys(), expect_list(), expect_object(), expect_shell_safe_argument() (+89 more)

### Community 25 - "learning_commands.py"
Cohesion: 0.10
Nodes (50): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+42 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.14
Nodes (24): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+16 more)

### Community 28 - "test_performance_telemetry.py"
Cohesion: 0.17
Nodes (17): build_performance_span(), load_performance_spans(), measure_performance_span(), performance_span_path(), _prepare_spans_dir(), Path, Build a completed span whose duration comes only from a monotonic clock., Return the fixed non-authoritative path for one immutable span. (+9 more)

### Community 29 - "browser.py"
Cohesion: 0.09
Nodes (24): assess_authorized_intermediate(), _call_timestamp(), _claim_for_call(), _intermediate_mismatch_reason(), _origin(), Any, Browser-call sidecars, authorized intermediate states, and live claim gates., Validate sealed consequential-action authorizations by stable ID. (+16 more)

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
Nodes (20): _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition., _review_candidate_ids() (+12 more)

### Community 34 - "OrchestrationStore"
Cohesion: 0.12
Nodes (37): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+29 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "finalization.py"
Cohesion: 0.10
Nodes (41): _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents(), _derive_outcome(), finalize_run() (+33 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+18 more)

### Community 38 - "performance.py"
Cohesion: 0.20
Nodes (26): _assignment_concurrency(), _coordination_rates(), _critical_path(), _delegation_wait(), _distribution(), _execution_mode(), _expect_number(), _expect_rfc3339() (+18 more)

### Community 39 - "mapper_execution.py"
Cohesion: 0.05
Nodes (79): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), build_learning_trace() (+71 more)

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
Nodes (19): dotenv, devDependencies, dotenv, @playwright/test, @semantic-release/changelog, @semantic-release/commit-analyzer, @semantic-release/git, @semantic-release/github (+11 more)

### Community 46 - "run_cli"
Cohesion: 0.09
Nodes (18): attachment_lease_input_path(), Path, Project the canonical append-only input path for the next live-tab probe., _attestation(), BrowserBindingCliTests, Path, _reserved_specialist(), _schedule() (+10 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.32
Nodes (4): node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "configuration.py"
Cohesion: 0.19
Nodes (27): build_learning_session(), build_memory_configuration(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration(), memory_configuration_path() (+19 more)

### Community 50 - "test_jira_api_upload.py"
Cohesion: 0.08
Nodes (25): issue_destination(), JiraApi, JiraApiError, NoRedirect, numeric_id(), Any, Exception, QA-owned Jira Cloud attachment client; credentials stay in environment and… (+17 more)

### Community 51 - "BrowserCapabilityCache"
Cohesion: 0.13
Nodes (12): Protocol, browser_capability_cache_key(), BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority. (+4 more)

### Community 52 - "build_parser"
Cohesion: 0.32
Nodes (17): ArgumentParser, _add_action_authority_arguments(), _add_action_parsers(), add_common_input(), _add_finalization_authority_arguments(), add_github_parsers(), add_jira_parsers(), _add_ledger_arguments() (+9 more)

### Community 53 - "canonical_json"
Cohesion: 0.10
Nodes (49): canonical_json(), build_memory_review_queue(), Bind review-required held outcomes to exact post-promotion authority., build_console_annotations(), build_peer_insights(), Load the peer-wave reducer lazily to avoid planning import cycles., Load the console reducer lazily to avoid planning import cycles., Load the console validator lazily to avoid planning import cycles. (+41 more)

### Community 55 - "RunNextCliTestCase"
Cohesion: 0.19
Nodes (8): lead_context(), materialize_lead_run(), Path, Path, Shared batch-aware run-next CLI assertions for split test modules., RunNextCliTestCase, claimed_context(), LeadCuaExecutionTests

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 58 - "document_digest"
Cohesion: 0.15
Nodes (25): document_digest(), AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., load_handoffs(), Path, _child_metadata(), _child_plan(), load_referral_authority() (+17 more)

### Community 59 - "benchmark.py"
Cohesion: 0.29
Nodes (17): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+9 more)

### Community 60 - "validate_orchestration_state"
Cohesion: 0.07
Nodes (61): Require an exact, unambiguous logical identity from the fixed roster., validate_agent_identity(), bind_browser_session_alias(), Any, Canonical executor-local browser alias binding., Append one proven executor-local alias to a stable browser identity., build_browser_bootstrap_decision(), _derive_capability() (+53 more)

### Community 61 - "doctor_retention.py"
Cohesion: 0.14
Nodes (37): _check(), _console_authority(), diagnose_retention(), _exists(), _output_state(), Any, Path, Artifact-derived retention and review state for ``memory-doctor``. (+29 more)

### Community 62 - "DeliveryGateTests"
Cohesion: 0.17
Nodes (8): collect(), layer(), main(), Path, Partition one stable flat suite without overlap or omission., shard(), DeliveryGateTests, TestSuite

### Community 63 - "qa_harness.py"
Cohesion: 0.07
Nodes (53): attachment_lease_observation(), attest_fixture_browser_binding(), bootstrap_decision(), bootstrap_decision_for_setup(), bootstrap_observation(), browser_binding_attestation(), browser_binding_revocation(), lead_attachment_lease_observation() (+45 more)

### Community 65 - "validate_package"
Cohesion: 0.22
Nodes (12): Path, SkillPackageValidationTests, frontmatter(), main(), openai_interface(), Path, qualify(), Return structural errors and warnings for one skill package. (+4 more)

### Community 66 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.15
Nodes (28): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+20 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.24
Nodes (12): allowedOrigins, attach(), { chromium }, consoleEvents, execute(), identity(), inScope(), lines (+4 more)

### Community 68 - "candidates.py"
Cohesion: 0.17
Nodes (30): _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates(), _finding_is_promotable() (+22 more)

### Community 69 - "core.py"
Cohesion: 0.07
Nodes (58): derive_checkpoint_disposition(), derive_disposition(), evidence_dimension(), finding_key(), Shared constants, deterministic serialization, and validation primitives., summarize_checkpoints(), unique_sorted(), execution_proof_index() (+50 more)

### Community 70 - "memory_commands.py"
Cohesion: 0.18
Nodes (31): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor() (+23 more)

### Community 72 - "action_review.py"
Cohesion: 0.11
Nodes (39): build_action_selection_from_input(), build_developer_action_review(), build_intake_action_selection(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build a digest-bound board whose typed selections cannot drift. (+31 more)

### Community 74 - "doctor.py"
Cohesion: 0.07
Nodes (36): _canonical_read(), diagnose_memory(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state(), _presence(), Any (+28 more)

### Community 76 - "manifest_build.py"
Cohesion: 0.24
Nodes (19): cms_legacy_finding_identity(), required_provider_fields(), tracking_key(), build_scan_plan(), Any, Deterministic tracker duplicate-scan planning., finding_screenshots(), render_jira_fields() (+11 more)

### Community 78 - "expect_id_list"
Cohesion: 0.06
Nodes (66): expect_id_list(), _active_session(), build_peer_insights(), _checkpoint_action(), Validate the exact classifier digests embedded in a peer artifact., validate_peer_classification_projection(), _declared_handoff_assignment_id(), _derive_peer_insights() (+58 more)

### Community 79 - "feedback_comparison.py"
Cohesion: 0.19
Nodes (25): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+17 more)

### Community 80 - "run_next_remediation.py"
Cohesion: 0.17
Nodes (39): command_action(), input_action(), ledger_flags(), _load_review_selection(), Any, Authority, Path, Deterministic ticket preparation and delivery stages for ``run-next``. (+31 more)

### Community 81 - "digest"
Cohesion: 0.09
Nodes (36): digest(), Public API for the browser-QA harness., project_memory_delivery(), Project one assignment's compact, binding-aware memory envelope., Deterministic delegated-runtime Luna rejection to Terra escalation., _build_action(), build_assignment_execution_queue(), Any (+28 more)

### Community 82 - "orchestration_commands.py"
Cohesion: 0.22
Nodes (24): agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run() (+16 more)

### Community 83 - "retrieval.py"
Cohesion: 0.14
Nodes (30): _binding_case_selectors(), _binding_console_safe(), _binding_overlap(), _binding_payload(), _binding_project_match(), _binding_score(), _binding_variant_compatible(), project_memory_selection() (+22 more)

### Community 86 - "fail"
Cohesion: 0.19
Nodes (28): expect_url(), fail(), canonical_http_origin(), CaptureTargetBinding, Any, Path, Playwright capture, evidence, and finding identity validation., Exact build and origin authority for one capture phase. (+20 more)

### Community 87 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 88 - "materialize_completed_run"
Cohesion: 0.15
Nodes (22): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation. (+14 more)

### Community 93 - "build_agent_identity"
Cohesion: 0.27
Nodes (8): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe()

### Community 94 - "enable_learning_workspace"
Cohesion: 0.18
Nodes (14): cli_json_bytes(), enable_learning_workspace(), initialize_run_for_plan(), MemoryCliSurfaceTests, Any, Path, read_physical_packets(), _agent_packets() (+6 more)

### Community 95 - "finalization_learning.py"
Cohesion: 0.16
Nodes (27): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+19 more)

### Community 96 - "_validate_test_state"
Cohesion: 0.36
Nodes (7): Event, Queue, _assignments(), _initial_state(), _mutate_worker(), OrchestrationStateStoreTests, _validate_test_state()

### Community 97 - "planning/templates.py"
Cohesion: 0.18
Nodes (16): build_intake_template(), Return a sealed, author-editable intake starting shape., build_plan_input_template(), build_plan_template(), Any, Declarative intake and plan starter documents., New-run coverage intent: physical workers and waits are compiler outputs., build_result_template() (+8 more)

### Community 98 - "validate_orchestration_summary"
Cohesion: 0.11
Nodes (14): derive_independent_verdicts(), Any, Independent product, QA-orchestration, and completion verdict projection., Add one deterministic finalization blocker without weakening validation., Add deterministic finalization blockers without collapsing their domains., Project canonical ledger rows into the orchestration verdict reducer., with_orchestration_blocker(), with_orchestration_blockers() (+6 more)

### Community 99 - "records.py"
Cohesion: 0.17
Nodes (25): _approval_map(), forget_memory(), _merged_record(), plan_memory_promotion(), prune_memory(), Any, Catalog promotion, inspection, revocation, and expiry operations., Purely derive one promotion receipt and its exact catalog-after snapshot. (+17 more)

### Community 100 - "HarnessSecurityFinalizationTests"
Cohesion: 0.13
Nodes (5): Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), checkpoint_result_fixture(), Build one typed no-orchestration checkpoint projection for unit fixtures., HarnessSecurityFinalizationTests

### Community 103 - "build_result_handoff"
Cohesion: 0.11
Nodes (23): append_referral_coverage(), merge_referral_outcomes(), Any, Project accepted referral completion without hiding child coverage or cleanup., Parent findings already include child candidates through canonical merge., A required child's unresolved or noncritical result cannot become a pass., referral_gaps(), build_result_handoff() (+15 more)

### Community 104 - "storage.py"
Cohesion: 0.20
Nodes (19): build_reference_set_paths(), build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path, Version-neutral on-disk layout for QA run artifacts. (+11 more)

### Community 105 - "host_executor.py"
Cohesion: 0.18
Nodes (12): host_worker_digest(), Any, execute_browser_queue(), HostFailure, _now(), PlaywrightHost, Any, Execute canonical browser work through the shipped exact-tab Playwright host. (+4 more)

### Community 106 - "performance_commands.py"
Cohesion: 0.43
Nodes (7): _benchmark(), Any, Emit, CLI handlers for explicitly non-authoritative performance telemetry., _record_span(), _reuse_summary(), _summary()

### Community 108 - "test_execution_simplification_e2e.py"
Cohesion: 0.23
Nodes (13): author(), main(), Path, Path, reuse_summary(), fixture_plan(), now(), Real Lead CDP fallback: compiled intent through executed browser proof and… (+5 more)

### Community 109 - "memory_run_finalization_fixtures.py"
Cohesion: 0.14
Nodes (17): AuthorityHandoffs, orchestration_state_fixture(), Reduce bound fixture handoffs through canonical risk-derived waves., canonical_delivery_authority(), finalize_prepared_run(), insert_record(), prepared_finalization_run(), Any (+9 more)

### Community 110 - "cms_plan_fixture"
Cohesion: 0.18
Nodes (5): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, passing_cms_handoff(), profile_plan()

### Community 111 - "RuntimeError"
Cohesion: 0.33
Nodes (3): RuntimeError, _load_skill_version(), Read the installable skill version from its single package authority.

### Community 112 - "rendering.py"
Cohesion: 0.21
Nodes (17): Project QA facts into the standalone Jira template's content contract., Provider-independent draft readiness; delivery never controls QA results., display_json_value(), _fix_source(), md_bullets(), md_escape(), md_numbered(), Any (+9 more)

### Community 114 - "jira.py"
Cohesion: 0.13
Nodes (23): field_format(), jira_issue_identity(), jira_readback_fields(), jira_required_fields(), jira_site(), jira_summary_query(), metadata_index(), _numeric_id() (+15 more)

### Community 115 - "MidQueueFixture"
Cohesion: 0.21
Nodes (3): MidQueueFixture, Path, LeadMidQueueFallbackTests

### Community 116 - "GitHubScreenshotsTests"
Cohesion: 0.15
Nodes (4): FakeGitHub, GitHubScreenshotsTests, Path, A saved remote model: writes replace local refs exactly as gh does.

### Community 118 - "validate_run_next_batch"
Cohesion: 0.26
Nodes (10): _action_order(), build_run_next_batch(), Any, Validate one exact run-next batch and every nested action., Wrap independently sealed actions in one deterministic public envelope., _snapshot_digest(), validate_run_next_batch(), action() (+2 more)

### Community 119 - "console.py"
Cohesion: 0.26
Nodes (15): _active_session(), _annotation(), build_console_annotations(), _candidate_records(), _derive_console_annotations(), _exact_known_noise(), load_console_authorities(), _payload() (+7 more)

### Community 120 - "ticket_action.py"
Cohesion: 0.23
Nodes (14): Resolve one canonical provider/remediation action from a validated selection., selected_action_for_tracking(), build_ticket_action(), _effective_provider_operation(), _provider_payload(), Any, Canonical per-finding authority emitted immediately before provider work., Build deterministic current-authority proof before a provider call. (+6 more)

### Community 121 - "materialize_cli_peer_run"
Cohesion: 0.51
Nodes (4): learning_session(), materialize_cli_peer_run(), OrchestrationKnowledgeGateCliTests, Path

### Community 122 - "run_next.py"
Cohesion: 0.08
Nodes (87): is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., _advance_referrals(), _all_handoff_authority(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer() (+79 more)

### Community 123 - "action_selection_fixture"
Cohesion: 0.24
Nodes (3): action_selection_fixture(), Build a digest-bound selection from the public typed input contract., TicketActionPreflightTests

### Community 124 - "test_observations_action_handoff.py"
Cohesion: 0.11
Nodes (38): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_log() (+30 more)

### Community 125 - "test_run_next_delivery_tail.py"
Cohesion: 0.41
Nodes (8): _failed_handoff(), _fixed_handoff(), _ledger(), Path, _run_directory(), RunNextDeliveryTailTests, _selection(), _ticket_results()

### Community 126 - "execution_templates.py"
Cohesion: 0.60
Nodes (4): build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document.

### Community 127 - "compile_reuse_input"
Cohesion: 0.24
Nodes (5): compile_reuse_input(), Bind exact path parameters; never rewrite selectors, assertions or effects., Resolve whole workflows or individual steps; leave all coverage untouched., _route_bind(), WorkflowReuseTests

### Community 128 - "Q: How should the GitHub issue creator and Jira ticket creator be generalized for global use without QA Team, CEC, handoff, or screenshot coupling?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: How should the GitHub issue creator and Jira ticket creator be generalized for global use without QA Team, CEC, handoff, or screenshot coupling?, Source Nodes

### Community 129 - "build_finding_readiness"
Cohesion: 0.33
Nodes (4): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, TicketReadinessTests

### Community 130 - "test_performance_benchmark.py"
Cohesion: 0.36
Nodes (6): benchmark_plan(), benchmark_spans(), multi_role_spans(), pair_fixture(), PerformanceBenchmarkTests, single_role_spans()

### Community 131 - "project_execution_queue"
Cohesion: 0.36
Nodes (7): is_repeat_safe_interruption(), project_execution_queue(), Any, QueueProgress, Pure canonical queue progress across one fenced Lead takeover., Only interrupted nonmutating, repeat-safe reads qualify for this retry., Validate ordered calls and retain one exact result per canonical action. Lead…

### Community 133 - "run_finalization_artifacts.py"
Cohesion: 0.08
Nodes (46): console_authority_digest(), Bind the complete validated console source/annotation pair set., memory_delivery_bindings(), memory_delivery_receipts_digest(), packet_rows(), Any, Deterministic specialist memory delivery projection and validation., Normalize the persisted specialist packet set without inventing rows. (+38 more)

### Community 134 - "compile_plan_assignments"
Cohesion: 0.43
Nodes (4): compile_plan_assignments(), Any, Fill derived routing for intent-only plans; retain explicit historical inputs.…, AssignmentCompilerTests

### Community 135 - "Q: CEC is just one project though - we shouldn't be targeting one project - those fields exist on bug tickets no matter what project"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: CEC is just one project though - we shouldn't be targeting one project - those fields exist on bug tickets no matter what project, Source Nodes

### Community 136 - "Q: Adversarially review the canonical GitHub issue creator implementation before commit, push, PR, and merge."
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Adversarially review the canonical GitHub issue creator implementation before commit, push, PR, and merge., Source Nodes

### Community 137 - "validate_ticket_record_against_manifest"
Cohesion: 0.67
Nodes (4): effective_ticket_operation(), Any, Resolve a selected scanned draft to create/reuse without mutating it., validate_ticket_record_against_manifest()

### Community 138 - "Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?, Source Nodes

### Community 142 - "Q: Where should the GitHub issue creator be canonicalized and which QA Team validation and delivery contracts must it align with?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Where should the GitHub issue creator be canonicalized and which QA Team validation and delivery contracts must it align with?, Source Nodes

## Knowledge Gaps
- **149 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+144 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **20 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Work-memory lessons

**Preferred sources** — corroborated by past sessions; start here.
- `ticket_action.py` (2× useful, score=1.895267609)

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `lifecycle.py`, `project_execution_queue`, `test_jira_attachments.py`, `run_finalization_artifacts.py`, `compile_plan_assignments`, `verify_artifact_seal`, `HarnessError`, `cli/__init__.py`, `catalog.py`, `complete_browser_call`, `expect_enum`, `seal_artifact`, `attachment_lease.py`, `browser_bindings.py`, `expect_object`, `learning_commands.py`, `test_performance_telemetry.py`, `browser.py`, `OrchestrationStore`, `finalization.py`, `performance.py`, `mapper_execution.py`, `github_attachments.py`, `document_digest`, `benchmark.py`, `validate_orchestration_state`, `doctor_retention.py`, `candidates.py`, `core.py`, `action_review.py`, `doctor.py`, `manifest_build.py`, `expect_id_list`, `feedback_comparison.py`, `run_next_remediation.py`, `digest`, `orchestration_commands.py`, `retrieval.py`, `validate_orchestration_summary`, `records.py`, `build_result_handoff`, `storage.py`, `host_executor.py`, `jira.py`, `validate_run_next_batch`, `console.py`, `ticket_action.py`, `run_next.py`, `test_observations_action_handoff.py`, `compile_reuse_input`?**
  _High betweenness centrality (0.144) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `lifecycle.py`, `test_performance_benchmark.py`, `write_json`, `run_finalization_artifacts.py`, `compile_plan_assignments`, `verify_artifact_seal`, `validate_ticket_record_against_manifest`, `cli/__init__.py`, `plan_fixture`, `WorkerTurnController`, `expect_enum`, `seal_artifact`, `browser_bindings.py`, `expect_object`, `learning_commands.py`, `test_performance_telemetry.py`, `browser.py`, `MemoryStore`, `OrchestrationStore`, `finalization.py`, `mapper_execution.py`, `github_attachments.py`, `run_cli`, `configuration.py`, `test_jira_api_upload.py`, `BrowserCapabilityCache`, `canonical_json`, `document_digest`, `doctor_retention.py`, `qa_harness.py`, `core.py`, `memory_commands.py`, `action_review.py`, `doctor.py`, `manifest_build.py`, `orchestration_commands.py`, `fail`, `MemorySanitizationCacheTests`, `.initialize`, `build_agent_identity`, `finalization_learning.py`, `_validate_test_state`, `planning/templates.py`, `validate_orchestration_summary`, `records.py`, `build_result_handoff`, `memory_run_finalization_fixtures.py`, `validate_run_next_batch`, `run_next.py`, `test_observations_action_handoff.py`?**
  _High betweenness centrality (0.115) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `lifecycle.py`, `console_observations_fixture`, `build_finding_readiness`, `CaptureLocatorBindingTests`, `handoff_fixture`, `compile_plan_assignments`, `write_json`, `merge_run_fixture`, `complete_browser_call`, `mapper_execution.py`, `github_attachments.py`, `run_cli`, `PlaywrightCaptureTests`, `RunNextCliTestCase`, `document_digest`, `qa_harness.py`, `learning_loop_e2e_fixtures.py`, `core.py`, `doctor.py`, `._authority`, `feedback_comparison.py`, `materialize_completed_run`, `.initialize`, `build_agent_identity`, `enable_learning_workspace`, `HarnessSecurityFinalizationTests`, `test_execution_simplification_e2e.py`, `memory_run_finalization_fixtures.py`, `cms_plan_fixture`, `jira.py`, `GitHubScreenshotsTests`, `action_selection_fixture`, `test_run_next_delivery_tail.py`?**
  _High betweenness centrality (0.064) - this node is a cross-community bridge._
- **Are the 36 inferred relationships involving `HarnessError` (e.g. with `AssignmentCompilerTests` and `BrowserBindingContractTests`) actually correct?**
  _`HarnessError` has 36 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _149 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14705882352941177 - nodes in this community are weakly interconnected._
- **Should `lifecycle.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13783533765032377 - nodes in this community are weakly interconnected._