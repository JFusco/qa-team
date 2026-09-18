# Graph Report - qa-team  (2026-09-18)

## Corpus Check
- 322 files · ~299,752 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4179 nodes · 19200 edges · 146 communities (129 shown, 17 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 517 edges (avg confidence: 0.64)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `973d680d`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- lifecycle.py
- configuration.py
- test_jira_api_upload.py
- memory_record
- plan_fixture
- scan_fixture
- expect_keys
- refresh_plan_intake
- SetupScriptTests
- run_next_remediation.py
- render_ticket
- cli/__init__.py
- catalog.py
- peer.py
- on-merge-sync.cjs
- ModelRoutingContractTests
- WorkerTurnController
- audit-plan-candidates.cjs
- playwright_capture.mjs
- fail
- orchestration/__init__.py
- expect_enum
- BrowserBindingStore
- expect_object
- learning_commands.py
- plans.cjs
- wiki-graph.cjs
- test_performance_telemetry.py
- validate_claim_history
- archive-plan.cjs
- viewer.js
- routing.cjs
- MemoryStore
- browser_state_commands.py
- common.cjs
- validate_browser_call_sidecars
- scripts
- performance.py
- learning_summary.py
- check.cjs
- github_attachments.py
- test_harness_architecture.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- test_browser_binding_cli.py
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- test_worker_turn.py
- JiraApi
- BrowserCapabilityCache
- build_parser
- run_finalization.py
- RetestCaptureBindingTests
- RunNextCliTestCase
- setup.sh
- package.json
- referrals.py
- benchmark.py
- expect_stable_id
- doctor_retention.py
- DeliveryGateTests
- test_orchestration_knowledge_gate.py
- routing.js
- validate_package
- learning_loop_e2e_fixtures.py
- playwright_host.mjs
- timestamp_value
- core.py
- validate_memory_artifact
- execution/__init__.py
- validate_action_review
- seal_artifact
- ._authority
- manifest_build.py
- attachment_lease.py
- expect_list
- feedback_comparison.py
- document_digest
- canonical_json
- orchestration_commands.py
- record_binding.py
- run_next_authority.py
- ActionSelectionRemediationTests
- validate_orchestration_state
- run_next.py
- materialize_completed_run
- PlaywrightHostTests
- MemorySanitizationCacheTests
- dates.cjs
- FixtureHandler
- .initialize_run
- run_cli
- HarnessError
- OrchestrationStore
- planning/templates.py
- mapper_execution.py
- load_mapper_packet_authority
- run_next_delivery.py
- semantic-release
- @semantic-release/npm
- build_result_handoff
- test_learning_trace_roles.py
- host_executor.py
- record_performance_span
- RunNextAdvanceTests
- test_execution_simplification_e2e.py
- _completed_authority
- cms_plan_fixture
- RuntimeError
- rendering.py
- RunNextTailContractTests
- jira.py
- test_referral_report.py
- GitHubScreenshotsTests
- SecretScanCacheTests
- build_run_next_batch
- finalize_run
- ticket_action.py
- Path
- build_run_next_action
- compile_reuse_input
- test_observations_action_handoff.py
- test_orchestration_contract.py
- execution_templates.py
- attachment_lease_input_path
- Q: How should the GitHub issue creator and Jira ticket creator be generalized for global use without QA Team, CEC, handoff, or screenshot coupling?
- learning_identity.py
- run_next_preplan.py
- doctor.py
- CaptureLocatorBindingTests
- summary.py
- compile_plan_assignments
- Q: CEC is just one project though - we shouldn't be targeting one project - those fields exist on bug tickets no matter what project
- Q: Adversarially review the canonical GitHub issue creator implementation before commit, push, PR, and merge.
- Any
- Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?
- @commitlint/cli
- project_execution_queue
- agent_summary.py
- Q: Where should the GitHub issue creator be canonicalized and which QA Team validation and delivery contracts must it align with?
- can_start_unbound_lead_claim
- CmsTraceAndCertificationTests
- @playwright/test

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

## Communities (146 total, 17 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.08
Nodes (84): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+76 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.12
Nodes (42): _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session(), _persist_immutable() (+34 more)

### Community 2 - "configuration.py"
Cohesion: 0.19
Nodes (27): build_learning_session(), build_memory_configuration(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration(), memory_configuration_path() (+19 more)

### Community 3 - "test_jira_api_upload.py"
Cohesion: 0.10
Nodes (30): Ticket targets, validation, rendering, and tracking internals., attachment_name(), evidence_description(), main(), Any, Path, No match permits an initial upload; an uncertain upload always requires a new…, Append deterministic filename/caption bullets without changing other rich nodes. (+22 more)

### Community 4 - "memory_record"
Cohesion: 0.19
Nodes (15): MemoryAdversarialReviewTests, bind_selection(), MemoryBindingTests, Any, Path, initialize_catalog(), make_query(), memory_payload() (+7 more)

### Community 5 - "plan_fixture"
Cohesion: 0.04
Nodes (52): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, _bind_workflow_sources(), cms_publish_trace_fixture(), plan_fixture(), Bind workflow source descriptors into the sealed intake authority., Overwrite fixture knowledge edges with the harness risk/scope projection. (+44 more)

### Community 6 - "scan_fixture"
Cohesion: 0.05
Nodes (4): scan_fixture(), HarnessContractTests, HarnessMergeTicketingTests, HarnessTicketProviderTests

### Community 7 - "expect_keys"
Cohesion: 0.06
Nodes (117): expect_digest(), expect_keys(), verify_artifact_seal(), Exact browser-result projections consumed by specialist handoffs., Validate one lossless projection of a persisted compiled-action result., Require a checkpoint to equal its ordered persisted browser results., validate_action_result_projection(), validate_checkpoint_execution_projection() (+109 more)

### Community 8 - "refresh_plan_intake"
Cohesion: 0.09
Nodes (7): Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), passing_handoff(), HarnessContractFinalizationTests, LeadTakeoverHandoffTests, Execute the exact queue in one Lead-first degraded lineage., Build one ordinary specialist segment from the compiled queue.

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "run_next_remediation.py"
Cohesion: 0.22
Nodes (28): _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target(), _pr_manifest_gate() (+20 more)

### Community 11 - "render_ticket"
Cohesion: 0.20
Nodes (22): descendants(), JiraFormattingTests, Verify deterministic rich-text structure, fact preservation and shared delivery., Any, _blocks(), document(), heading(), _inline() (+14 more)

### Community 12 - "cli/__init__.py"
Cohesion: 0.21
Nodes (16): advance_run(), _local_arguments(), Any, Path, Amortize CLI startup across canonical, local Lead bookkeeping commands. Every…, Allow only native-emitted local commands, with all paths in this run., dispatch(), main() (+8 more)

### Community 13 - "catalog.py"
Cohesion: 0.13
Nodes (37): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+29 more)

### Community 14 - "peer.py"
Cohesion: 0.23
Nodes (17): _active_session(), build_peer_insights(), _checkpoint_action(), _declared_handoff_assignment_id(), _derive_peer_insights(), _event(), _handoff_items(), predecessor_authority_row() (+9 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "ModelRoutingContractTests"
Cohesion: 0.22
Nodes (3): capability_block(), escalate_first_assignment(), ModelRoutingContractTests

### Community 17 - "WorkerTurnController"
Cohesion: 0.18
Nodes (10): Any, Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., One durable browser binding used by an assignment-local action loop., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local., WorkerRecoveryResult (+2 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "fail"
Cohesion: 0.11
Nodes (50): fail(), Validate one canonical expected or observed browser predicate/value., validate_action_observation(), canonical_http_origin(), CaptureTargetBinding, Any, Path, Playwright capture, evidence, and finding identity validation. (+42 more)

### Community 21 - "orchestration/__init__.py"
Cohesion: 0.10
Nodes (38): Deterministic browser ownership, recovery, and run orchestration contracts., assignment_lane_authority_digest(), assignment_lane_authority_projection(), _assignment_rows(), build_assignment_lanes(), _optional_digest(), _optional_stable_id(), Any (+30 more)

### Community 22 - "expect_enum"
Cohesion: 0.13
Nodes (42): expect_enum(), expect_shell_safe_argument(), expect_string_list(), Reject strings that execute or escape when a downstream CLI uses double quotes., Any, Validation phases for the Lead-owned run contract., _validate_browser_profiles(), validate_contract() (+34 more)

### Community 23 - "BrowserBindingStore"
Cohesion: 0.18
Nodes (9): BrowserBindingStore, Any, Path, PathLike, Immutable, non-secret materialization of provider binding receipts., attestation(), BrowserBindingContractTests, BrowserCapabilityCacheTests (+1 more)

### Community 24 - "expect_object"
Cohesion: 0.07
Nodes (66): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), Stable schema, status, routing, and safety constants., expect_bool(), expect_object(), expect_string() (+58 more)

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
Nodes (13): build_performance_span(), measure_performance_span(), Build a completed span whose duration comes only from a monotonic clock., Measure and persist a complete span while preserving caller exceptions., benchmark_plan(), benchmark_spans(), multi_role_spans(), pair_fixture() (+5 more)

### Community 29 - "validate_claim_history"
Cohesion: 0.15
Nodes (6): Validate the global claim chain and return historical/current claim state., validate_claim_history(), ClaimAndCallTests, OrchestrationFixtures, RecoveryAndReducerTests, ResourceAndStorageTests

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
Nodes (22): validate_memory_catalog(), Public constants for the browser-QA learning-loop v3 contract., _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition. (+14 more)

### Community 34 - "browser_state_commands.py"
Cohesion: 0.17
Nodes (33): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+25 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "validate_browser_call_sidecars"
Cohesion: 0.14
Nodes (10): Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_sidecars(), Enforce one assignment, handoff tip, and cleanup identity per lineage., Enforce one same-worker access probe, then freshly claimed Lead takeover. The…, validate_attempt_lineages(), validate_recovery_policy(), Reduce current run state to exactly one ordered, executable next action., reduce_next_action() (+2 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+18 more)

### Community 38 - "performance.py"
Cohesion: 0.20
Nodes (26): _assignment_concurrency(), _coordination_rates(), _critical_path(), _delegation_wait(), _distribution(), _execution_mode(), _expect_number(), _expect_rfc3339() (+18 more)

### Community 39 - "learning_summary.py"
Cohesion: 0.12
Nodes (26): blocked_memory_learning_summary(), _counts(), disabled_memory_learning_summary(), finalize_memory_learning_summary(), _fixed_target(), _guarded_review_reason_codes(), _mapper_required(), Any (+18 more)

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

### Community 46 - "test_browser_binding_cli.py"
Cohesion: 0.20
Nodes (13): seal_browser_binding_revocation(), _attestation(), BrowserBindingCliTests, _complete_assignment(), Path, _reserved_specialist(), _schedule(), CanonicalRunNextTests (+5 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.32
Nodes (4): node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "test_worker_turn.py"
Cohesion: 0.20
Nodes (12): Barrier, validate_browser_binding_records(), _assignment(), _controller(), FailingOpenAdapter, FailingResumeAdapter, FakeAdapter, _resource() (+4 more)

### Community 50 - "JiraApi"
Cohesion: 0.08
Nodes (24): issue_destination(), JiraApi, JiraApiError, NoRedirect, numeric_id(), Any, Exception, QA-owned Jira Cloud attachment client; credentials stay in environment and… (+16 more)

### Community 51 - "BrowserCapabilityCache"
Cohesion: 0.17
Nodes (9): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+1 more)

### Community 52 - "build_parser"
Cohesion: 0.32
Nodes (17): ArgumentParser, _add_action_authority_arguments(), _add_action_parsers(), add_common_input(), _add_finalization_authority_arguments(), add_github_parsers(), add_jira_parsers(), _add_ledger_arguments() (+9 more)

### Community 53 - "run_finalization.py"
Cohesion: 0.08
Nodes (53): build_console_annotations(), build_peer_insights(), Load the peer-wave reducer lazily to avoid planning import cycles., Load the console reducer lazily to avoid planning import cycles., Load the console validator lazily to avoid planning import cycles., validate_console_annotations(), _artifact_path(), _encoded_json() (+45 more)

### Community 55 - "RunNextCliTestCase"
Cohesion: 0.47
Nodes (3): Path, Shared batch-aware run-next CLI assertions for split test modules., RunNextCliTestCase

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 58 - "referrals.py"
Cohesion: 0.14
Nodes (26): _merge_handoff_content(), merge_run(), _probable_duplicates(), Any, Validate and rederive a ledger from its immutable authority inputs., validate_canonical_ledger(), _validate_triage(), _child_metadata() (+18 more)

### Community 59 - "benchmark.py"
Cohesion: 0.29
Nodes (17): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+9 more)

### Community 60 - "expect_stable_id"
Cohesion: 0.07
Nodes (62): build_assignment_identity(), expect_stable_id(), Require an exact, unambiguous logical identity from the fixed roster., Project a unique task identity for one fixed-roster assignment slot., Require an exact fixed-roster identity and deterministic task slot label., validate_agent_identity(), validate_assignment_identity(), bind_browser_session_alias() (+54 more)

### Community 61 - "doctor_retention.py"
Cohesion: 0.43
Nodes (16): _check(), _console_authority(), diagnose_retention(), _exists(), _output_state(), Any, Path, Artifact-derived retention and review state for ``memory-doctor``. (+8 more)

### Community 62 - "DeliveryGateTests"
Cohesion: 0.17
Nodes (8): collect(), layer(), main(), Path, Partition one stable flat suite without overlap or omission., shard(), DeliveryGateTests, TestSuite

### Community 63 - "test_orchestration_knowledge_gate.py"
Cohesion: 0.05
Nodes (69): advance_browser_claim(), Any, Advance one explicit claim/release handshake transition., Append the next immutable plan-compiled browser action. The caller supplies…, _seal_state(), start_browser_call(), attachment_lease_observation(), attest_fixture_browser_binding() (+61 more)

### Community 65 - "validate_package"
Cohesion: 0.22
Nodes (12): Path, SkillPackageValidationTests, frontmatter(), main(), openai_interface(), Path, qualify(), Return structural errors and warnings for one skill package. (+4 more)

### Community 66 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.28
Nodes (20): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+12 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.24
Nodes (12): allowedOrigins, attach(), { chromium }, consoleEvents, execute(), identity(), inScope(), lines (+4 more)

### Community 68 - "timestamp_value"
Cohesion: 0.28
Nodes (23): _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates(), _finding_is_promotable() (+15 more)

### Community 69 - "core.py"
Cohesion: 0.06
Nodes (67): canonical_ticket_target(), derive_checkpoint_disposition(), derive_disposition(), evidence_dimension(), expect_int(), Any, Shared constants, deterministic serialization, and validation primitives., summarize_checkpoints() (+59 more)

### Community 70 - "validate_memory_artifact"
Cohesion: 0.08
Nodes (72): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor() (+64 more)

### Community 72 - "validate_action_review"
Cohesion: 0.17
Nodes (20): build_action_selection_from_input(), build_developer_action_review(), build_intake_action_selection(), _classification(), _held_recommendation(), Any, Build a digest-bound board whose typed selections cannot drift., Build one selection from an exact typed choice artifact. (+12 more)

### Community 74 - "seal_artifact"
Cohesion: 0.13
Nodes (16): seal_artifact(), diagnose_memory(), Produce sealed, actionable health for project and optional run memory., MemoryDoctorAuthorityV2Tests, MemoryPersistedRecallGateTests, Path, _read(), _approval() (+8 more)

### Community 76 - "manifest_build.py"
Cohesion: 0.21
Nodes (22): cms_legacy_finding_identity(), finding_key(), required_provider_fields(), tracking_key(), build_scan_plan(), Any, Deterministic tracker duplicate-scan planning., finding_screenshots() (+14 more)

### Community 77 - "attachment_lease.py"
Cohesion: 0.22
Nodes (21): append_browser_attachment_lease(), _assignment_map(), attachment_lease_status(), _build_lease(), _current_context(), _expected_executor(), next_attachment_lease_sequence(), Any (+13 more)

### Community 78 - "expect_list"
Cohesion: 0.08
Nodes (52): expect_id_list(), expect_list(), validate_expectation_source(), _claim_requested_event(), _completed_dependency_release_sequence(), Any, Deterministic knowledge-wave claim gating and state lineage validation., Bind a fully validated peer projection to the exact pre-claim state. (+44 more)

### Community 79 - "feedback_comparison.py"
Cohesion: 0.19
Nodes (24): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+16 more)

### Community 80 - "document_digest"
Cohesion: 0.11
Nodes (57): _load_action_authority(), Any, Validation-only CLI command handling., require_arguments(), validate_artifact(), validate_generated_envelope(), _validate_ledger_or_manifest(), _validate_remediation_artifact() (+49 more)

### Community 81 - "canonical_json"
Cohesion: 0.09
Nodes (44): canonical_json(), digest(), merge_referral_candidates(), Any, project_memory_delivery(), Project one assignment's compact, binding-aware memory envelope., _assignment_for_case(), derive_memory_effects() (+36 more)

### Community 82 - "orchestration_commands.py"
Cohesion: 0.11
Nodes (42): agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run() (+34 more)

### Community 83 - "record_binding.py"
Cohesion: 0.38
Nodes (11): _binding_case_selectors(), _binding_console_safe(), _binding_overlap(), _binding_payload(), _binding_project_match(), _binding_score(), _binding_variant_compatible(), project_memory_selection() (+3 more)

### Community 84 - "run_next_authority.py"
Cohesion: 0.16
Nodes (29): attachment_lease_receipt_path(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer(), handoffs_by_assignment(), load_network_authority(), load_packets() (+21 more)

### Community 86 - "validate_orchestration_state"
Cohesion: 0.21
Nodes (20): _deferred_recovery_assignment_ids(), Any, Private cross-artifact checks used by the orchestration state contract., Return assignments whose lane proves recovery/fallback is in flight., _validate_binding_lane_authority(), _validate_call_executor_bindings(), _validate_call_run_authority(), _validate_claim_assignment_authority() (+12 more)

### Community 87 - "run_next.py"
Cohesion: 0.17
Nodes (24): AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., _advance_referrals(), _all_handoff_authority(), _console_annotation_action(), command_argv(), _feedback_action(), _finalization_argv() (+16 more)

### Community 88 - "materialize_completed_run"
Cohesion: 0.11
Nodes (26): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation. (+18 more)

### Community 89 - "PlaywrightHostTests"
Cohesion: 0.16
Nodes (3): PlaywrightHost, One concrete JSON-lines process; credentials remain in process memory., PlaywrightHostTests

### Community 91 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 93 - ".initialize_run"
Cohesion: 0.29
Nodes (6): allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe()

### Community 94 - "run_cli"
Cohesion: 0.06
Nodes (41): materialize_lead_run(), Path, Small fixtures for the Lead-only attachment-lease execution path., Return the sole independently sealed action from a validated batch., single_run_next_action(), Compiled assignments preserve expertise/independence without risk-based waits., mapper_required_intake(), materialize_canonical_learning_run() (+33 more)

### Community 95 - "HarnessError"
Cohesion: 0.13
Nodes (31): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+23 more)

### Community 96 - "OrchestrationStore"
Cohesion: 0.16
Nodes (15): Event, Queue, OrchestrationStore, Any, Create generation-zero state exactly once under the mutation lock., Apply a global transition if the complete inspected snapshot is current., Remove one lane's mutable rows so a lane CAS cannot edit peers/global authority., Merge one lane transition while accepting unrelated lane progress. (+7 more)

### Community 97 - "planning/templates.py"
Cohesion: 0.18
Nodes (16): build_intake_template(), Return a sealed, author-editable intake starting shape., build_plan_input_template(), build_plan_template(), Any, Declarative intake and plan starter documents., New-run coverage intent: physical workers and waits are compiler outputs., build_result_template() (+8 more)

### Community 98 - "mapper_execution.py"
Cohesion: 0.16
Nodes (22): build_mapper_memory_probe_result(), build_mapper_memory_projection(), _compile_record_probes(), _delivery(), _memory_status(), _packet_probes(), project_mapper_memory_receipts(), Any (+14 more)

### Community 99 - "load_mapper_packet_authority"
Cohesion: 0.20
Nodes (19): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), build_mapper_validation_receipt() (+11 more)

### Community 100 - "run_next_delivery.py"
Cohesion: 0.35
Nodes (17): command_action(), input_action(), ledger_flags(), _load_review_selection(), Any, Authority, Path, Deterministic ticket preparation and delivery stages for ``run-next``. (+9 more)

### Community 103 - "build_result_handoff"
Cohesion: 0.19
Nodes (13): build_result_handoff(), _coverage(), FindingDisposition, Any, Deterministic, complete human handoff projected from accepted run artifacts., Require a one-to-one disposition for every accepted finding. Readiness is…, render_result_handoff(), _screenshot_delivery() (+5 more)

### Community 104 - "test_learning_trace_roles.py"
Cohesion: 0.36
Nodes (7): CrossRoleLearningProjectionTests, _discovery(), _mapper_intake(), MapperMemoryReceiptTests, _packet_with_records(), Path, _result()

### Community 105 - "host_executor.py"
Cohesion: 0.20
Nodes (11): seal_browser_binding_attestation(), host_worker_digest(), lead_host_input(), Any, Path, Lead-only CDP authority is derived from real host observations and process…, execute_browser_queue(), _now() (+3 more)

### Community 106 - "record_performance_span"
Cohesion: 0.20
Nodes (17): _benchmark(), Any, Emit, CLI handlers for explicitly non-authoritative performance telemetry., _record_span(), _reuse_summary(), _summary(), load_performance_spans() (+9 more)

### Community 108 - "test_execution_simplification_e2e.py"
Cohesion: 0.23
Nodes (12): main(), Path, reuse_summary(), fixture_plan(), now(), Real Lead CDP fallback: compiled intent through executed browser proof and…, RealExecutionSimplificationTests, BrowserFixture (+4 more)

### Community 109 - "_completed_authority"
Cohesion: 0.19
Nodes (10): build_memory_feedback(), Derive every feedback field from persisted delivery and run authority., _lead_only_authority(), _completed_authority(), _match(), MemoryPacketDeliveryV2Tests, _plan(), Any (+2 more)

### Community 110 - "cms_plan_fixture"
Cohesion: 0.14
Nodes (7): cms_plan_fixture(), CmsCatalogAndPlanTests, profile_plan(), affected_targets(), install_open_intake(), intake_question(), IntakeContractTests

### Community 111 - "RuntimeError"
Cohesion: 0.20
Nodes (7): RuntimeError, author(), Path, _load_skill_version(), Read the installable skill version from its single package authority., HostFailure, A host failure never authorizes replay of an already-started operation.

### Community 112 - "rendering.py"
Cohesion: 0.16
Nodes (20): jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract., Provider-independent draft readiness; delivery never controls QA results., display_json_value(), _fix_source(), md_bullets() (+12 more)

### Community 114 - "jira.py"
Cohesion: 0.13
Nodes (18): field_format(), jira_issue_identity(), jira_readback_fields(), jira_required_fields(), jira_site(), _numeric_id(), parse_jira_url(), Any (+10 more)

### Community 115 - "test_referral_report.py"
Cohesion: 0.22
Nodes (10): append_referral_coverage(), merge_referral_outcomes(), Any, Project accepted referral completion without hiding child coverage or cleanup., Parent findings already include child candidates through canonical merge., A required child's unresolved or noncritical result cannot become a pass., referral_gaps(), completed_child() (+2 more)

### Community 116 - "GitHubScreenshotsTests"
Cohesion: 0.15
Nodes (4): FakeGitHub, GitHubScreenshotsTests, Path, A saved remote model: writes replace local refs exactly as gh does.

### Community 118 - "build_run_next_batch"
Cohesion: 0.27
Nodes (8): _action_order(), build_run_next_batch(), Any, Wrap independently sealed actions in one deterministic public envelope., _snapshot_digest(), action(), assignment(), RunNextBatchTests

### Community 119 - "finalize_run"
Cohesion: 0.17
Nodes (16): _derive_outcome(), finalize_run(), Any, Path, _summarize_coverage(), _summarize_tickets_findings_cleanup(), derive_independent_verdicts(), Any (+8 more)

### Community 120 - "ticket_action.py"
Cohesion: 0.20
Nodes (16): Validate an optional review/selection pair against current write authority., Resolve one canonical provider/remediation action from a validated selection., selected_action_for_tracking(), validate_action_authority(), build_ticket_action(), _effective_provider_operation(), _provider_payload(), Any (+8 more)

### Community 121 - "Path"
Cohesion: 0.49
Nodes (3): learning_session(), OrchestrationKnowledgeGateCliTests, Path

### Community 122 - "build_run_next_action"
Cohesion: 0.23
Nodes (31): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., authority_row(), build_run_next_action(), input_schema(), Any (+23 more)

### Community 123 - "compile_reuse_input"
Cohesion: 0.22
Nodes (5): compile_reuse_input(), Bind exact path parameters; never rewrite selectors, assertions or effects., Resolve whole workflows or individual steps; leave all coverage untouched., _route_bind(), WorkflowReuseTests

### Community 124 - "test_observations_action_handoff.py"
Cohesion: 0.07
Nodes (46): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_log() (+38 more)

### Community 125 - "test_orchestration_contract.py"
Cohesion: 0.28
Nodes (13): Validate the pre-call sidecar and reject unfenced operational calls., validate_browser_call_before(), browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path (+5 more)

### Community 126 - "execution_templates.py"
Cohesion: 0.60
Nodes (4): build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document.

### Community 127 - "attachment_lease_input_path"
Cohesion: 0.30
Nodes (5): attachment_lease_input_path(), Path, Project the canonical append-only input path for the next live-tab probe., CrossAgentBrowserIdentityCliTests, Path

### Community 128 - "Q: How should the GitHub issue creator and Jira ticket creator be generalized for global use without QA Team, CEC, handoff, or screenshot coupling?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: How should the GitHub issue creator and Jira ticket creator be generalized for global use without QA Team, CEC, handoff, or screenshot coupling?, Source Nodes

### Community 129 - "learning_identity.py"
Cohesion: 0.26
Nodes (14): build_learning_trace(), build_persisted_learning_trace(), _fixed_target(), load_persisted_mapper_validation(), project_target_agents(), Any, Roster-bound target identity projections for observable learning., Build cross-role source-to-evidence rows from persisted receipts. (+6 more)

### Community 130 - "run_next_preplan.py"
Cohesion: 0.37
Nodes (14): validate_mapper_plan_result(), _intake_required(), _load_mapper_packet(), _load_mapper_recall(), _mapper_generation_required(), _mapper_result_required(), _mapper_validation_argv(), _mapper_validation_required() (+6 more)

### Community 131 - "doctor.py"
Cohesion: 0.52
Nodes (11): _canonical_read(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state(), _presence(), Any, Path (+3 more)

### Community 133 - "summary.py"
Cohesion: 0.38
Nodes (10): _draft_next_action(), _next_action(), Any, Ticket publication result recording and Lead handoff summary., Return deterministic ticket counts and only selected incomplete work., _summarize_finding(), summarize_ticket_completion(), summarize_ticket_handoff() (+2 more)

### Community 134 - "compile_plan_assignments"
Cohesion: 0.43
Nodes (4): compile_plan_assignments(), Any, Fill derived routing for intent-only plans; retain explicit historical inputs.…, AssignmentCompilerTests

### Community 135 - "Q: CEC is just one project though - we shouldn't be targeting one project - those fields exist on bug tickets no matter what project"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: CEC is just one project though - we shouldn't be targeting one project - those fields exist on bug tickets no matter what project, Source Nodes

### Community 136 - "Q: Adversarially review the canonical GitHub issue creator implementation before commit, push, PR, and merge."
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Adversarially review the canonical GitHub issue creator implementation before commit, push, PR, and merge., Source Nodes

### Community 137 - "Any"
Cohesion: 0.36
Nodes (8): _candidate_match(), _case_variant_compatible(), _overlap(), Any, _qualification(), Apply deterministic relevance rules; scores only order qualified rows., _results_status(), _score()

### Community 138 - "Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?, Source Nodes

### Community 140 - "project_execution_queue"
Cohesion: 0.36
Nodes (7): is_repeat_safe_interruption(), project_execution_queue(), Any, QueueProgress, Pure canonical queue progress across one fenced Lead takeover., Only interrupted nonmutating, repeat-safe reads qualify for this retry., Validate ordered calls and retain one exact result per canonical action. Lead…

### Community 141 - "agent_summary.py"
Cohesion: 0.48
Nodes (6): _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents()

### Community 142 - "Q: Where should the GitHub issue creator be canonicalized and which QA Team validation and delivery contracts must it align with?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Where should the GitHub issue creator be canonicalized and which QA Team validation and delivery contracts must it align with?, Source Nodes

### Community 143 - "can_start_unbound_lead_claim"
Cohesion: 0.38
Nodes (6): can_start_unbound_lead_claim(), is_unbound_lead_execution(), Any, Eligibility for serialized Lead execution using attachment leases only., Exclude durable bindings and any specialist execution or takeover history., Only a fresh reserved assignment may enter the lease-only path.

## Knowledge Gaps
- **149 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+144 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Work-memory lessons

**Preferred sources** — corroborated by past sessions; start here.
- `ticket_action.py` (2× useful, score=1.803755537)

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `lifecycle.py`, `run_next_preplan.py`, `doctor.py`, `test_jira_api_upload.py`, `compile_plan_assignments`, `expect_keys`, `run_next_remediation.py`, `cli/__init__.py`, `catalog.py`, `peer.py`, `project_execution_queue`, `orchestration/__init__.py`, `expect_enum`, `expect_object`, `learning_commands.py`, `validate_claim_history`, `MemoryStore`, `browser_state_commands.py`, `validate_browser_call_sidecars`, `performance.py`, `learning_summary.py`, `github_attachments.py`, `test_worker_turn.py`, `referrals.py`, `benchmark.py`, `expect_stable_id`, `test_orchestration_knowledge_gate.py`, `timestamp_value`, `core.py`, `validate_memory_artifact`, `validate_action_review`, `manifest_build.py`, `attachment_lease.py`, `expect_list`, `feedback_comparison.py`, `document_digest`, `canonical_json`, `orchestration_commands.py`, `run_next_authority.py`, `validate_orchestration_state`, `run_next.py`, `HarnessError`, `mapper_execution.py`, `load_mapper_packet_authority`, `run_next_delivery.py`, `build_result_handoff`, `host_executor.py`, `record_performance_span`, `jira.py`, `build_run_next_batch`, `finalize_run`, `ticket_action.py`, `build_run_next_action`, `compile_reuse_input`, `test_observations_action_handoff.py`, `test_orchestration_contract.py`?**
  _High betweenness centrality (0.145) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `learning_identity.py`, `configuration.py`, `doctor.py`, `lifecycle.py`, `summary.py`, `compile_plan_assignments`, `expect_keys`, `test_jira_api_upload.py`, `run_next_remediation.py`, `cli/__init__.py`, `WorkerTurnController`, `fail`, `orchestration/__init__.py`, `BrowserBindingStore`, `expect_object`, `learning_commands.py`, `test_performance_telemetry.py`, `validate_claim_history`, `MemoryStore`, `validate_browser_call_sidecars`, `learning_summary.py`, `github_attachments.py`, `JiraApi`, `BrowserCapabilityCache`, `run_finalization.py`, `referrals.py`, `expect_stable_id`, `doctor_retention.py`, `test_orchestration_knowledge_gate.py`, `core.py`, `validate_memory_artifact`, `validate_action_review`, `seal_artifact`, `manifest_build.py`, `document_digest`, `orchestration_commands.py`, `run_next_authority.py`, `validate_orchestration_state`, `MemorySanitizationCacheTests`, `.initialize_run`, `run_cli`, `OrchestrationStore`, `planning/templates.py`, `mapper_execution.py`, `load_mapper_packet_authority`, `build_result_handoff`, `host_executor.py`, `build_run_next_batch`, `test_observations_action_handoff.py`, `test_orchestration_contract.py`, `attachment_lease_input_path`?**
  _High betweenness centrality (0.116) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `lifecycle.py`, `CaptureLocatorBindingTests`, `memory_record`, `compile_plan_assignments`, `scan_fixture`, `refresh_plan_intake`, `ModelRoutingContractTests`, `PlaywrightCaptureTests`, `referrals.py`, `test_orchestration_knowledge_gate.py`, `._authority`, `feedback_comparison.py`, `orchestration_commands.py`, `materialize_completed_run`, `.initialize_run`, `run_cli`, `test_learning_trace_roles.py`, `test_execution_simplification_e2e.py`, `_completed_authority`, `cms_plan_fixture`, `jira.py`, `GitHubScreenshotsTests`, `compile_reuse_input`, `test_observations_action_handoff.py`, `attachment_lease_input_path`?**
  _High betweenness centrality (0.061) - this node is a cross-community bridge._
- **Are the 36 inferred relationships involving `HarnessError` (e.g. with `AssignmentCompilerTests` and `BrowserBindingContractTests`) actually correct?**
  _`HarnessError` has 36 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _149 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08152900294039027 - nodes in this community are weakly interconnected._
- **Should `lifecycle.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12489795918367347 - nodes in this community are weakly interconnected._