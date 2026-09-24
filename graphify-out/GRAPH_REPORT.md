# Graph Report - qa-team  (2026-09-24)

## Corpus Check
- 347 files · ~322,644 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4519 nodes · 20153 edges · 144 communities (122 shown, 22 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 539 edges (avg confidence: 0.63)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `4c3e541a`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- lifecycle.py
- validate_plan
- test_jira_attachments.py
- run_cli
- qa_harness.py
- host_executor.py
- seal_artifact
- refresh_plan_intake
- SetupScriptTests
- mapper_execution.py
- render_ticket
- cli/__init__.py
- execution/handoff.py
- plan_impact.py
- on-merge-sync.cjs
- jira_fixture
- intake.py
- audit-plan-candidates.cjs
- playwright_capture.mjs
- plan_fixture
- lanes.py
- start_browser_call
- browser_bindings.py
- validation.py
- learning_commands.py
- plans.cjs
- wiki-graph.cjs
- test_performance_benchmark.py
- test_orchestration_contract.py
- archive-plan.cjs
- viewer.js
- routing.cjs
- run_next_authority.py
- OrchestrationStore
- common.cjs
- digest
- scripts
- performance_summary.py
- _completed_authority
- check.cjs
- github_attachments.py
- test_harness_architecture.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- test_browser_binding_cli.py
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- WorkerTurnController
- test_jira_api_upload.py
- BrowserCapabilityCache
- build_parser
- canonical_json
- RetestCaptureBindingTests
- write_json
- setup.sh
- package.json
- document_digest
- benchmark.py
- browser_state_commands.py
- verify_artifact_seal
- DeliveryGateTests
- test_orchestration_knowledge_gate.py
- routing.js
- validate_package
- learning_loop_e2e_fixtures.py
- playwright_host.mjs
- feedback.py
- expect_object
- HarnessError
- execution/__init__.py
- has_secret
- ._prepared
- ._authority
- JiraUploadRecoveryTests
- expect_string
- expect_bool
- feedback_comparison.py
- peer.py
- model_policy.py
- orchestration_commands.py
- HarnessContractTests
- run_next.py
- ActionSelectionRemediationTests
- fail
- plan.py
- materialize_completed_run
- PlaywrightHostTests
- MemorySanitizationCacheTests
- dates.cjs
- FixtureHandler
- .initialize_run
- SkillEvaluationTests
- finalization_learning.py
- test_worker_turn.py
- planning/templates.py
- cases.py
- run_next_preplan.py
- scheduler.py
- run_skill_evals.py
- test_skill_evals.py
- finalization.py
- RuntimeError
- BrowserBindingStore
- performance.py
- RunNextAdvanceTests
- test_execution_simplification_e2e.py
- run_trial
- cms_plan_fixture
- run_process
- manifest_build.py
- span_fixture
- storage.py
- prepare
- GitHubScreenshotsTests
- SecretScanCacheTests
- build_run_next_batch
- assert_session_cleanup
- build_developer_action_review
- compile_reuse_input
- test_observations_action_handoff.py
- CompanionHostTests
- .test_supported_cli_builds_claim_call_release_and_handoff_lineage
- Q: How should the GitHub issue creator and Jira ticket creator be generalized for global use without QA Team, CEC, handoff, or screenshot coupling?
- CompanionIntegrityTests
- CaptureLocatorBindingTests
- run_next_remediation.py
- project_companions
- Q: CEC is just one project though - we shouldn't be targeting one project - those fields exist on bug tickets no matter what project
- Q: Adversarially review the canonical GitHub issue creator implementation before commit, push, PR, and merge.
- authority.py
- Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?
- Q: Where should the GitHub issue creator be canonicalized and which QA Team validation and delivery contracts must it align with?
- browser_fixture.mjs
- dotenv
- husky
- @semantic-release/changelog
- @semantic-release/git
- @verndale/ai-commit
- authenticated-session.sh
- capture-workflow.sh
- form-automation.sh

## God Nodes (most connected - your core abstractions)
1. `fail()` - 627 edges
2. `expect_object()` - 399 edges
3. `expect_keys()` - 301 edges
4. `HarnessError` - 295 edges
5. `expect_stable_id()` - 294 edges
6. `document_digest()` - 238 edges
7. `expect_string()` - 217 edges
8. `expect_enum()` - 215 edges
9. `seal_artifact()` - 213 edges
10. `canonical_json()` - 211 edges

## Surprising Connections (you probably didn't know these)
- `prepare()` --calls--> `now()`  [INFERRED]
  evals/companions/fixture.py → scripts/tests/browser/test_execution_simplification_e2e.py
- `prepare()` --calls--> `atomic_write_json()`  [EXTRACTED]
  evals/companions/fixture.py → scripts/qa_harness_lib/core.py
- `prepare()` --calls--> `read_json()`  [EXTRACTED]
  evals/companions/fixture.py → scripts/qa_harness_lib/core.py
- `prepare()` --calls--> `seal_artifact()`  [EXTRACTED]
  evals/companions/fixture.py → scripts/qa_harness_lib/core.py
- `prepare()` --calls--> `build_intake_template()`  [EXTRACTED]
  evals/companions/fixture.py → scripts/qa_harness_lib/planning/intake.py

## Import Cycles
- None detected.

## Communities (144 total, 22 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.12
Nodes (54): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), _execute_browser_queue() (+46 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.12
Nodes (45): _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session(), _persist_immutable() (+37 more)

### Community 2 - "validate_plan"
Cohesion: 0.12
Nodes (44): load_handoffs(), Path, build_learning_session(), build_memory_configuration(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git() (+36 more)

### Community 3 - "test_jira_attachments.py"
Cohesion: 0.10
Nodes (29): Ticket targets, validation, rendering, and tracking internals., attachment_name(), evidence_description(), main(), Any, Path, No match permits an initial upload; an uncertain upload always requires a new…, Append deterministic filename/caption bullets without changing other rich nodes. (+21 more)

### Community 4 - "run_cli"
Cohesion: 0.06
Nodes (33): materialize_lead_run(), Path, Small fixtures for the Lead-only attachment-lease execution path., Return the sole independently sealed action from a validated batch., single_run_next_action(), Compiled assignments preserve expertise/independence without risk-based waits., materialize_canonical_learning_run(), Complete one stable run after automatic plan recall and packet projection. (+25 more)

### Community 5 - "qa_harness.py"
Cohesion: 0.04
Nodes (40): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, cms_publish_trace_fixture(), Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), remediation_plan_fixture(), AuthorityHandoffs (+32 more)

### Community 6 - "host_executor.py"
Cohesion: 0.09
Nodes (28): host_worker_digest(), lead_host_input(), Any, Path, Lead-only CDP authority is derived from real host observations and process…, AgentBrowserHost, BrowserHost, execute_browser_queue() (+20 more)

### Community 7 - "seal_artifact"
Cohesion: 0.06
Nodes (89): seal_artifact(), Any, Strict run-sidecar and catalog artifact validation., Bind a process-local validation result to sealed bytes and exact context., _validate_candidates(), validate_case_selector(), validate_console_observations(), validate_memory_candidate() (+81 more)

### Community 8 - "refresh_plan_intake"
Cohesion: 0.08
Nodes (9): _bind_workflow_sources(), Bind workflow source descriptors into the sealed intake authority., Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), passing_handoff(), HarnessContractFinalizationTests, LeadTakeoverHandoffTests, Execute the exact queue in one Lead-first degraded lineage. (+1 more)

### Community 9 - "SetupScriptTests"
Cohesion: 0.13
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "mapper_execution.py"
Cohesion: 0.15
Nodes (27): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), _load_action_authority() (+19 more)

### Community 11 - "render_ticket"
Cohesion: 0.15
Nodes (26): jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract., descendants(), JiraFormattingTests, Verify deterministic rich-text structure, fact preservation and shared delivery., Any (+18 more)

### Community 12 - "cli/__init__.py"
Cohesion: 0.21
Nodes (16): advance_run(), _local_arguments(), Any, Path, Amortize CLI startup across canonical, local Lead bookkeeping commands. Every…, Allow only native-emitted local commands, with all paths in this run., dispatch(), main() (+8 more)

### Community 13 - "execution/handoff.py"
Cohesion: 0.11
Nodes (39): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+31 more)

### Community 14 - "plan_impact.py"
Cohesion: 0.19
Nodes (18): project_memory_delivery(), Project one assignment's compact, binding-aware memory envelope., _assignment_for_case(), derive_memory_effects(), _execution_queue(), memory_effect_for_binding(), Any, Canonical structural effects for specialist memory bindings. (+10 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "jira_fixture"
Cohesion: 0.16
Nodes (10): jira_readback_fields(), jira_summary_query(), Resolve exported, complete connector metadata without making network calls., Project expanded Jira identity/option objects onto the written value shape., Escape the Lucene phrase, then the enclosing JQL string literal., resolve_jira_target(), jira_fixture(), jira_metadata() (+2 more)

### Community 17 - "intake.py"
Cohesion: 0.07
Nodes (35): build_assignment_identity(), Project a unique task identity for one fixed-roster assignment slot., build_mapper_memory_probe_result(), build_mapper_memory_projection(), _compile_record_probes(), _delivery(), _memory_status(), _packet_probes() (+27 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "plan_fixture"
Cohesion: 0.09
Nodes (17): plan_fixture(), affected_targets(), install_open_intake(), intake_question(), IntakeContractTests, CrossRoleLearningProjectionTests, _discovery(), _mapper_intake() (+9 more)

### Community 21 - "lanes.py"
Cohesion: 0.09
Nodes (35): _load_skill_version(), Stable schema, status, routing, and safety constants., Read the installable skill version from its single package authority., assignment_lane_authority_projection(), _assignment_rows(), build_assignment_lanes(), _optional_digest(), _optional_stable_id() (+27 more)

### Community 22 - "start_browser_call"
Cohesion: 0.10
Nodes (23): complete_browser_call(), Any, Close the current call and bind the result to its fenced executor., _seal_state(), can_start_unbound_lead_claim(), is_unbound_lead_execution(), Any, Eligibility for serialized Lead execution using attachment leases only. (+15 more)

### Community 23 - "browser_bindings.py"
Cohesion: 0.21
Nodes (19): append_browser_binding_attestation(), append_browser_binding_revocation(), Any, datetime, Browser-binding attestations, revocations, and immutable receipt storage., Append one exact open/resume attestation to durable binding history., Close one exact active binding with a confirmed provider revocation., seal_browser_binding_attestation() (+11 more)

### Community 24 - "validation.py"
Cohesion: 0.10
Nodes (54): Validation-only CLI command handling., validate_artifact(), validate_generated_envelope(), _validate_remediation_artifact(), validate_top(), canonical_http_origin(), CaptureTargetBinding, Any (+46 more)

### Community 25 - "learning_commands.py"
Cohesion: 0.16
Nodes (33): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+25 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.14
Nodes (24): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+16 more)

### Community 28 - "test_performance_benchmark.py"
Cohesion: 0.36
Nodes (6): benchmark_plan(), benchmark_spans(), multi_role_spans(), pair_fixture(), PerformanceBenchmarkTests, single_role_spans()

### Community 29 - "test_orchestration_contract.py"
Cohesion: 0.07
Nodes (30): Validate the pre-call sidecar and reject unfenced operational calls., Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_before(), validate_browser_call_sidecars(), Validate the global claim chain and return historical/current claim state., validate_claim_history(), Any, Enforce one assignment, handoff tip, and cleanup identity per lineage. (+22 more)

### Community 30 - "archive-plan.cjs"
Cohesion: 0.13
Nodes (24): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+16 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.15
Nodes (24): adjacency(), edgeCost(), edgeKey(), edgeType(), EVIDENCE_TYPE_PRIORITY, formatBytes(), formatGithubRef(), formatRoute() (+16 more)

### Community 33 - "run_next_authority.py"
Cohesion: 0.15
Nodes (31): attachment_lease_receipt_path(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer(), handoffs_by_assignment(), load_network_authority(), load_packet_map() (+23 more)

### Community 34 - "OrchestrationStore"
Cohesion: 0.13
Nodes (19): Event, Queue, assignment_lane_authority_digest(), OrchestrationStore, Any, Path, PathLike, Create generation-zero state exactly once under the mutation lock. (+11 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "digest"
Cohesion: 0.21
Nodes (26): digest(), _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates() (+18 more)

### Community 37 - "scripts"
Cohesion: 0.07
Nodes (27): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+19 more)

### Community 38 - "performance_summary.py"
Cohesion: 0.26
Nodes (20): _assignment_concurrency(), _coordination_rates(), _critical_path(), _delegation_wait(), _distribution(), _execution_mode(), _observed_envelope(), _overlap_metrics() (+12 more)

### Community 39 - "_completed_authority"
Cohesion: 0.20
Nodes (7): _completed_authority(), _match(), MemoryPacketDeliveryV2Tests, _plan(), Any, _selection(), _two_case_functional_assignment()

### Community 40 - "check.cjs"
Cohesion: 0.15
Nodes (20): fromArgs(), fs, { key: githubRefKey }, { loadPolicy, policyProblems }, main(), path, { repoRoot, walk, slash, digest, hasSymlinkComponent }, { spawnSync } (+12 more)

### Community 41 - "github_attachments.py"
Cohesion: 0.20
Nodes (21): append_screenshots(), image_receipts(), image_reference(), marker(), Any, Path, Exact GitHub screenshot references, staging, and saved-body receipts., saved_assets() (+13 more)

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
Cohesion: 0.10
Nodes (21): agent-browser, chrome-devtools-mcp, @commitlint/cli, devDependencies, agent-browser, chrome-devtools-mcp, @commitlint/cli, @playwright/test (+13 more)

### Community 46 - "test_browser_binding_cli.py"
Cohesion: 0.20
Nodes (12): _attestation(), BrowserBindingCliTests, _complete_assignment(), Path, _reserved_specialist(), _schedule(), CanonicalRunNextTests, mapper_discovery() (+4 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.32
Nodes (4): node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "WorkerTurnController"
Cohesion: 0.17
Nodes (11): Any, Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., One durable browser binding used by an assignment-local action loop., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local., WorkerLoopResult (+3 more)

### Community 50 - "test_jira_api_upload.py"
Cohesion: 0.11
Nodes (24): issue_destination(), JiraApi, JiraApiError, NoRedirect, numeric_id(), Any, Exception, QA-owned Jira Cloud attachment client; credentials stay in environment and… (+16 more)

### Community 51 - "BrowserCapabilityCache"
Cohesion: 0.14
Nodes (10): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+2 more)

### Community 52 - "build_parser"
Cohesion: 0.32
Nodes (17): ArgumentParser, _add_action_authority_arguments(), _add_action_parsers(), add_common_input(), _add_finalization_authority_arguments(), add_github_parsers(), add_jira_parsers(), _add_ledger_arguments() (+9 more)

### Community 53 - "canonical_json"
Cohesion: 0.08
Nodes (66): canonical_json(), build_memory_review_queue(), Bind review-required held outcomes to exact post-promotion authority., _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions. (+58 more)

### Community 55 - "write_json"
Cohesion: 0.13
Nodes (21): console_observations_fixture(), ConsoleObservationContractTests, KnownConsoleNoiseLifecycleTests, Path, MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), MemoryBindingTests (+13 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.17
Nodes (11): description, engines, node, name, packageManager, pnpm, ignoredBuiltDependencies, private (+3 more)

### Community 58 - "document_digest"
Cohesion: 0.07
Nodes (56): Canonical classifier authority loading for peer-wave reducers., canonical_text(), canonical_ticket_target(), derive_checkpoint_disposition(), derive_disposition(), document_digest(), evidence_dimension(), finding_key() (+48 more)

### Community 59 - "benchmark.py"
Cohesion: 0.29
Nodes (17): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+9 more)

### Community 60 - "browser_state_commands.py"
Cohesion: 0.32
Nodes (21): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+13 more)

### Community 61 - "verify_artifact_seal"
Cohesion: 0.15
Nodes (42): verify_artifact_seal(), Validate exactly one canonical public memory artifact kind., _remember_validated_artifact(), validate_memory_artifact(), _check(), _console_authority(), diagnose_retention(), _exists() (+34 more)

### Community 62 - "DeliveryGateTests"
Cohesion: 0.17
Nodes (8): collect(), layer(), main(), Path, Partition one stable flat suite without overlap or omission., shard(), DeliveryGateTests, TestSuite

### Community 63 - "test_orchestration_knowledge_gate.py"
Cohesion: 0.05
Nodes (62): attachment_lease_observation(), attest_fixture_browser_binding(), bootstrap_decision(), bootstrap_decision_for_setup(), bootstrap_observation(), browser_binding_attestation(), browser_binding_revocation(), lead_attachment_lease_observation() (+54 more)

### Community 65 - "validate_package"
Cohesion: 0.22
Nodes (12): Path, SkillPackageValidationTests, frontmatter(), main(), openai_interface(), Path, qualify(), Return structural errors and warnings for one skill package. (+4 more)

### Community 66 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.18
Nodes (26): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+18 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.06
Nodes (53): AgentBrowserDriver, exec, executable, packagePath, require, actions, CREDENTIAL_FIELD_REFERENCE, CREDENTIAL_NAME (+45 more)

### Community 68 - "feedback.py"
Cohesion: 0.06
Nodes (60): console_authority_digest(), Bind the complete validated console source/annotation pair set., memory_delivery_bindings(), memory_delivery_receipts_digest(), packet_rows(), Any, Normalize the persisted specialist packet set without inventing rows., Return the exact structured bindings physically carried by packet bytes. (+52 more)

### Community 69 - "expect_object"
Cohesion: 0.06
Nodes (103): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), expect_digest(), expect_id_list(), expect_int(), expect_keys() (+95 more)

### Community 70 - "HarnessError"
Cohesion: 0.07
Nodes (62): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor() (+54 more)

### Community 72 - "has_secret"
Cohesion: 0.12
Nodes (41): has_secret(), build_action_selection_from_input(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build one selection from an exact typed choice artifact., _recommended_selection() (+33 more)

### Community 74 - "._prepared"
Cohesion: 0.12
Nodes (14): ExecutionProofPromotionTests, MemoryDoctorAuthorityV2Tests, MemoryPersistedRecallGateTests, Path, _read(), _approval(), _invoke(), MemoryReviewCliV2Tests (+6 more)

### Community 77 - "expect_string"
Cohesion: 0.10
Nodes (70): expect_enum(), expect_list(), expect_shell_safe_argument(), expect_string(), expect_string_list(), expect_url(), Any, Require an exact fixed-roster identity and deterministic task slot label. (+62 more)

### Community 78 - "expect_bool"
Cohesion: 0.14
Nodes (29): expect_bool(), Any, Structured QA, product, environment, and provider blockers., Validate blocker domains without conflating product and harness failures., validate_blockers(), browser_capability_cache_key(), Runtime capability probing contract and disposable monotonic cache., Validate a non-authoritative, monotonic runtime capability cache row. (+21 more)

### Community 79 - "feedback_comparison.py"
Cohesion: 0.19
Nodes (24): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+16 more)

### Community 80 - "peer.py"
Cohesion: 0.20
Nodes (20): _active_session(), build_peer_insights(), _checkpoint_action(), prepare_peer_classification_authority(), Validate classifiers and return their exact, deterministic authority., _declared_handoff_assignment_id(), _derive_peer_insights(), _event() (+12 more)

### Community 81 - "model_policy.py"
Cohesion: 0.25
Nodes (12): build_model_policy(), build_model_retry(), model_for_role(), Any, Current model routing and bounded runtime-attempt contracts. These records…, Do not convert a requested model or desktop declaration into observation., Bind one retry to a stopped routine attempt and an explicit scoped grant., validate_model_runtime() (+4 more)

### Community 82 - "orchestration_commands.py"
Cohesion: 0.23
Nodes (23): agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run() (+15 more)

### Community 84 - "run_next.py"
Cohesion: 0.11
Nodes (60): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., _advance_referrals(), _all_handoff_authority() (+52 more)

### Community 86 - "fail"
Cohesion: 0.05
Nodes (130): fail(), Require an exact, unambiguous logical identity from the fixed roster., validate_agent_identity(), bind_browser_session_alias(), Any, Canonical executor-local browser alias binding., Append one proven executor-local alias to a stable browser identity., append_browser_attachment_lease() (+122 more)

### Community 87 - "plan.py"
Cohesion: 0.07
Nodes (46): _prepare_handoff(), Any, Deterministic handoff validation receipts and Lead acceptance., validate_handoff(), Public API for the browser-QA harness., derive_handoff_execution_proof(), Return the exact latest completed fenced segment authorized to hand off., Derive exact queue/action/result authority for one released handoff tip. (+38 more)

### Community 88 - "materialize_completed_run"
Cohesion: 0.15
Nodes (22): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation. (+14 more)

### Community 89 - "PlaywrightHostTests"
Cohesion: 0.18
Nodes (3): PlaywrightHost, Default pinned Playwright executor., PlaywrightHostTests

### Community 91 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 93 - ".initialize_run"
Cohesion: 0.29
Nodes (6): allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe()

### Community 94 - "SkillEvaluationTests"
Cohesion: 0.13
Nodes (3): aggregate(), load_cases(), SkillEvaluationTests

### Community 95 - "finalization_learning.py"
Cohesion: 0.22
Nodes (22): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+14 more)

### Community 96 - "test_worker_turn.py"
Cohesion: 0.16
Nodes (12): Barrier, Locked compare-and-swap storage for the authoritative orchestration snapshot., _assignment(), _controller(), FailingOpenAdapter, FailingResumeAdapter, FakeAdapter, _resource() (+4 more)

### Community 97 - "planning/templates.py"
Cohesion: 0.16
Nodes (18): build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document., build_intake_template(), Return a sealed, author-editable intake starting shape., build_plan_input_template(), build_plan_template() (+10 more)

### Community 98 - "cases.py"
Cohesion: 0.35
Nodes (13): validate_cms_case(), validate_expectation_source(), Any, Workflow graph and coverage-row validation for run plans., _validate_case(), _validate_case_evidence(), _validate_checkpoints(), validate_coverage() (+5 more)

### Community 99 - "run_next_preplan.py"
Cohesion: 0.41
Nodes (13): _intake_required(), _load_mapper_packet(), _load_mapper_recall(), _mapper_generation_required(), _mapper_result_required(), _mapper_validation_argv(), _mapper_validation_required(), _plan_required() (+5 more)

### Community 100 - "scheduler.py"
Cohesion: 0.39
Nodes (7): _allocation_map(), derive_assignment_execution_modes(), derive_specialist_capacity(), Any, Global-CAS scheduling for deterministic, conflict-free assignment lanes., Derive a mode independently for every pending assignment. A retained bootstrap…, Return the sealed effective specialist capacity for this bootstrap. The current…

### Community 101 - "run_skill_evals.py"
Cohesion: 0.20
Nodes (23): cleanup_fingerprinted_processes(), _darwin_sandbox(), _fingerprint_decisions(), _fingerprinted_processes(), _freeze_fingerprint(), _ProcBSDInfo, _process_record(), ProcessIdentity (+15 more)

### Community 102 - "test_skill_evals.py"
Cohesion: 0.15
Nodes (15): child_environment(), create_sandbox_fingerprint(), FingerprintCleanupError, isolation_prefix(), CompletedProcess, Keep host authentication; local fixture runs do not need tracker secrets., The runner could not prove teardown of a fingerprinted launch., Run a fingerprinted host probe and always prove descendant teardown. (+7 more)

### Community 103 - "finalization.py"
Cohesion: 0.06
Nodes (59): _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents(), _derive_outcome(), finalize_run() (+51 more)

### Community 104 - "RuntimeError"
Cohesion: 0.15
Nodes (15): _bounded_pid_list(), _create_git_object_probe(), _darwin_libproc(), _direct_child_pids(), git_isolation_layout(), _git_output(), Any, RuntimeError (+7 more)

### Community 105 - "BrowserBindingStore"
Cohesion: 0.40
Nodes (4): BrowserBindingStore, Path, PathLike, Immutable, non-secret materialization of provider binding receipts.

### Community 106 - "performance.py"
Cohesion: 0.13
Nodes (25): _benchmark(), Any, Emit, CLI handlers for explicitly non-authoritative performance telemetry., _record_span(), _reuse_summary(), _summary(), build_performance_span() (+17 more)

### Community 108 - "test_execution_simplification_e2e.py"
Cohesion: 0.18
Nodes (15): author(), main(), Path, Path, reuse_summary(), prepare_browser_run(), fixture_plan(), now() (+7 more)

### Community 109 - "run_trial"
Cohesion: 0.12
Nodes (13): affected_skills(), BrowserFixture, host_command(), main(), Path, Map the canonical validator to the evaluator's zero-tolerance gate., Small explicit mapping; shared authority/execution changes select all., run_trial() (+5 more)

### Community 110 - "cms_plan_fixture"
Cohesion: 0.17
Nodes (4): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, profile_plan()

### Community 111 - "run_process"
Cohesion: 0.19
Nodes (12): _cleanup_tracked_processes(), cleanup_trial_processes(), launch_tracked_process(), Popen, Fast-path ancestry tracker; Seatbelt fingerprinting is authoritative., Arm trusted descendant tracking before any evaluated code can run., Portable fallback for unit probes that do not run under Seatbelt., Use inherited kernel policy as production cleanup ownership. (+4 more)

### Community 112 - "manifest_build.py"
Cohesion: 0.30
Nodes (16): cms_legacy_finding_identity(), required_provider_fields(), tracking_key(), finding_screenshots(), render_jira_fields(), build_manifest(), _build_manifest_entry(), _draft_match_gate() (+8 more)

### Community 113 - "span_fixture"
Cohesion: 0.47
Nodes (3): PerformanceTelemetryTests, Path, span_fixture()

### Community 114 - "storage.py"
Cohesion: 0.20
Nodes (19): build_reference_set_paths(), build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path, Version-neutral on-disk layout for QA run artifacts. (+11 more)

### Community 115 - "prepare"
Cohesion: 0.32
Nodes (7): case_operations(), operation(), prepare(), Synthetic inputs for live trials; only the shipped harness produces receipts., Bootstrap real reducer authority up to the first browser assignment., grade(), Grade already-validated native state against independently observed effects.

### Community 116 - "GitHubScreenshotsTests"
Cohesion: 0.15
Nodes (4): FakeGitHub, GitHubScreenshotsTests, Path, A saved remote model: writes replace local refs exactly as gh does.

### Community 118 - "build_run_next_batch"
Cohesion: 0.36
Nodes (5): build_run_next_batch(), Wrap independently sealed actions in one deterministic public envelope., action(), assignment(), RunNextBatchTests

### Community 119 - "assert_session_cleanup"
Cohesion: 0.31
Nodes (3): assert_session_cleanup(), Path, SessionRecoveryTests

### Community 122 - "build_developer_action_review"
Cohesion: 0.15
Nodes (20): build_developer_action_review(), Build a digest-bound board whose typed selections cannot drift., Provider-independent draft readiness; delivery never controls QA results., display_json_value(), _fix_source(), md_bullets(), md_escape(), md_numbered() (+12 more)

### Community 123 - "compile_reuse_input"
Cohesion: 0.27
Nodes (3): compile_reuse_input(), Resolve whole workflows or individual steps; leave all coverage untouched., WorkflowReuseTests

### Community 124 - "test_observations_action_handoff.py"
Cohesion: 0.08
Nodes (44): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_log() (+36 more)

### Community 127 - ".test_supported_cli_builds_claim_call_release_and_handoff_lineage"
Cohesion: 0.18
Nodes (7): attachment_lease_input_path(), Path, Project the canonical append-only input path for the next live-tab probe., CrossAgentBrowserIdentityCliTests, Path, OrchestrationCliPersistenceTests, Path

### Community 128 - "Q: How should the GitHub issue creator and Jira ticket creator be generalized for global use without QA Team, CEC, handoff, or screenshot coupling?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: How should the GitHub issue creator and Jira ticket creator be generalized for global use without QA Team, CEC, handoff, or screenshot coupling?, Source Nodes

### Community 129 - "CompanionIntegrityTests"
Cohesion: 0.22
Nodes (3): CompanionIntegrityTests, CompletedProcess, Behavioral checks for companion integrity validation without launching browsers.

### Community 133 - "run_next_remediation.py"
Cohesion: 0.11
Nodes (52): command_action(), input_action(), ledger_flags(), _load_review_selection(), Any, Authority, Path, Deterministic ticket preparation and delivery stages for ``run-next``. (+44 more)

### Community 134 - "project_companions"
Cohesion: 0.24
Nodes (4): project_companions(), Any, Include explicit scoped expertise and tools needed by selected operations., CompanionContractTests

### Community 135 - "Q: CEC is just one project though - we shouldn't be targeting one project - those fields exist on bug tickets no matter what project"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: CEC is just one project though - we shouldn't be targeting one project - those fields exist on bug tickets no matter what project, Source Nodes

### Community 136 - "Q: Adversarially review the canonical GitHub issue creator implementation before commit, push, PR, and merge."
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Adversarially review the canonical GitHub issue creator implementation before commit, push, PR, and merge., Source Nodes

### Community 137 - "authority.py"
Cohesion: 0.10
Nodes (45): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+37 more)

### Community 138 - "Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?, Source Nodes

### Community 142 - "Q: Where should the GitHub issue creator be canonicalized and which QA Team validation and delivery contracts must it align with?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Where should the GitHub issue creator be canonicalized and which QA Team validation and delivery contracts must it align with?, Source Nodes

### Community 144 - "browser_fixture.mjs"
Cohesion: 0.40
Nodes (4): interactions, lines, requests, server

## Knowledge Gaps
- **167 isolated node(s):** `{ releaseRules }`, `lines`, `interactions`, `requests`, `server` (+162 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **22 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Work-memory lessons

**Preferred sources** — corroborated by past sessions; start here.
- `ticket_action.py` (2× useful, score=1.568547945)

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `lifecycle.py`, `validate_plan`, `test_jira_attachments.py`, `run_next_remediation.py`, `host_executor.py`, `seal_artifact`, `authority.py`, `mapper_execution.py`, `cli/__init__.py`, `execution/handoff.py`, `plan_impact.py`, `jira_fixture`, `intake.py`, `lanes.py`, `start_browser_call`, `browser_bindings.py`, `validation.py`, `learning_commands.py`, `test_orchestration_contract.py`, `run_next_authority.py`, `digest`, `performance_summary.py`, `github_attachments.py`, `canonical_json`, `document_digest`, `benchmark.py`, `browser_state_commands.py`, `verify_artifact_seal`, `feedback.py`, `expect_object`, `HarnessError`, `has_secret`, `expect_string`, `expect_bool`, `feedback_comparison.py`, `peer.py`, `model_policy.py`, `orchestration_commands.py`, `run_next.py`, `plan.py`, `cases.py`, `run_next_preplan.py`, `scheduler.py`, `finalization.py`, `performance.py`, `manifest_build.py`, `storage.py`, `build_run_next_batch`, `assert_session_cleanup`, `compile_reuse_input`, `test_observations_action_handoff.py`?**
  _High betweenness centrality (0.158) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `lifecycle.py`, `validate_plan`, `run_cli`, `run_next_remediation.py`, `project_companions`, `seal_artifact`, `host_executor.py`, `authority.py`, `mapper_execution.py`, `cli/__init__.py`, `plan_impact.py`, `intake.py`, `browser_bindings.py`, `validation.py`, `learning_commands.py`, `test_performance_benchmark.py`, `test_orchestration_contract.py`, `run_next_authority.py`, `OrchestrationStore`, `github_attachments.py`, `WorkerTurnController`, `test_jira_api_upload.py`, `BrowserCapabilityCache`, `canonical_json`, `document_digest`, `verify_artifact_seal`, `test_orchestration_knowledge_gate.py`, `feedback.py`, `expect_object`, `._prepared`, `JiraUploadRecoveryTests`, `expect_string`, `expect_bool`, `model_policy.py`, `orchestration_commands.py`, `fail`, `plan.py`, `MemorySanitizationCacheTests`, `.initialize_run`, `finalization_learning.py`, `test_worker_turn.py`, `planning/templates.py`, `run_skill_evals.py`, `test_skill_evals.py`, `finalization.py`, `BrowserBindingStore`, `performance.py`, `run_trial`, `run_process`, `span_fixture`, `build_run_next_batch`, `assert_session_cleanup`, `build_developer_action_review`, `test_observations_action_handoff.py`, `.test_supported_cli_builds_claim_call_release_and_handoff_lineage`?**
  _High betweenness centrality (0.106) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `lifecycle.py`, `run_cli`, `qa_harness.py`, `run_next_remediation.py`, `refresh_plan_intake`, `jira_fixture`, `intake.py`, `start_browser_call`, `_completed_authority`, `github_attachments.py`, `PlaywrightCaptureTests`, `write_json`, `document_digest`, `test_orchestration_knowledge_gate.py`, `learning_loop_e2e_fixtures.py`, `._authority`, `feedback_comparison.py`, `HarnessContractTests`, `plan.py`, `materialize_completed_run`, `.initialize_run`, `test_execution_simplification_e2e.py`, `cms_plan_fixture`, `GitHubScreenshotsTests`, `compile_reuse_input`, `test_observations_action_handoff.py`, `.test_supported_cli_builds_claim_call_release_and_handoff_lineage`?**
  _High betweenness centrality (0.051) - this node is a cross-community bridge._
- **Are the 47 inferred relationships involving `HarnessError` (e.g. with `BrowserFixture` and `FingerprintCleanupError`) actually correct?**
  _`HarnessError` has 47 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `lines`, `interactions` to the rest of the system?**
  _167 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12406015037593984 - nodes in this community are weakly interconnected._
- **Should `lifecycle.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11740041928721175 - nodes in this community are weakly interconnected._