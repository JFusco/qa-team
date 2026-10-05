# Graph Report - qa-team  (2026-10-05)

## Corpus Check
- 356 files · ~331,634 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4638 nodes · 20743 edges · 154 communities (133 shown, 21 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 547 edges (avg confidence: 0.62)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `bce8956f`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- lifecycle.py
- configuration.py
- test_jira_api_upload.py
- plan.py
- plan_fixture
- memory_record
- expect_object
- run_cli
- SetupScriptTests
- intake.py
- jira_format.py
- cli/__init__.py
- catalog.py
- learning_summary.py
- on-merge-sync.cjs
- jira.py
- expect_list
- audit-plan-candidates.cjs
- playwright_capture.mjs
- retrieve_memory
- seal_artifact
- peer.py
- MemoryStore
- document_digest
- learning_identity.py
- plans.cjs
- wiki-graph.cjs
- mapper_execution.py
- test_orchestration_contract.py
- archive-plan.cjs
- viewer.js
- routing.cjs
- validate_memory_artifact
- OrchestrationStore
- common.cjs
- candidates.py
- scripts
- browser.py
- test_memory_delivery_v2.py
- mapper_receipts.py
- github_attachments.py
- ._prepared
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- test_browser_binding_cli.py
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- WorkerTurnController
- JiraApi
- BrowserCapabilityCache
- build_parser
- run_finalization.py
- RetestCaptureBindingTests
- attachment_lease.py
- setup.sh
- package.json
- storage.py
- validate_orchestration_state
- test_peer_learning_v2.py
- HarnessError
- DeliveryGateTests
- refresh_plan_intake
- routing.js
- validate_package
- learning_loop_e2e_fixtures.py
- playwright_host.mjs
- load_finalization_recall
- routing.py
- memory_commands.py
- execution/__init__.py
- action_review.py
- diagnose_memory
- ._authority
- JiraUploadRecoveryTests
- fail
- expect_bool
- feedback_comparison.py
- orchestration_commands.py
- model_policy.py
- finalize_run
- scan_fixture
- run_next.py
- ActionSelectionRemediationTests
- expect_stable_id
- @commitlint/config-conventional
- materialize_completed_run
- run_host_version_preflight
- MemorySanitizationCacheTests
- start_browser_call
- FixtureHandler
- .test_supported_cli_builds_claim_call_release_and_handoff_lineage
- SkillEvaluationTests
- prepare
- doctor_retention.py
- manifest_build.py
- reconcile-merges.cjs
- compile_plan_assignments
- schedule_ready_assignments
- run_skill_evals.py
- test_skill_evals.py
- build_result_handoff
- report_context.py
- orchestration/__init__.py
- performance_summary.py
- persistence.py
- PlaywrightHostTests
- RuntimeError
- cms_plan_fixture
- run_process
- rendering.py
- _validate_test_state
- workflow_promotion_basis
- RunNextTailContractTests
- GitHubScreenshotsTests
- SecretScanCacheTests
- build_run_next_batch
- assert_session_cleanup
- refresh-issue-state.cjs
- run_trial
- orchestration/workflow.py
- compile_reuse_input
- learning_commands.py
- build_developer_action_review
- test_observations_action_handoff.py
- .initialize
- doctor.py
- CompanionIntegrityTests
- materialize_cli_peer_run
- peer_classification.py
- CaptureLocatorBindingTests
- core.py
- timestamp_value
- span_fixture
- validate_plan
- _derive_console_annotations
- performance.py
- browser_fixture.mjs
- ModelRoutingContractTests
- benchmark.py
- test_referral_report.py
- authenticated-session.sh
- capture-workflow.sh
- form-automation.sh
- test_performance_benchmark.py
- RunNextAdvanceTests
- validate_pr_body.cjs
- performance_commands.py
- semantic-release-notes.cjs
- PullRequestBodyTests
- ReleaseNotesTests
- chrome-devtools-mcp

## God Nodes (most connected - your core abstractions)
1. `fail()` - 646 edges
2. `expect_object()` - 406 edges
3. `expect_keys()` - 308 edges
4. `HarnessError` - 296 edges
5. `expect_stable_id()` - 294 edges
6. `document_digest()` - 251 edges
7. `seal_artifact()` - 220 edges
8. `expect_string()` - 220 edges
9. `expect_enum()` - 215 edges
10. `expect_list()` - 213 edges

## Surprising Connections (you probably didn't know these)
- `prepare()` --calls--> `now()`  [INFERRED]
  evals/companions/fixture.py → scripts/qa_harness_lib/orchestration/mapper_discovery_executor.py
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

## Communities (154 total, 21 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.11
Nodes (57): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _decision_queue(), _developer_action_review() (+49 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.11
Nodes (48): _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session(), _persist_immutable() (+40 more)

### Community 2 - "configuration.py"
Cohesion: 0.19
Nodes (27): build_learning_session(), build_memory_configuration(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration(), memory_configuration_path() (+19 more)

### Community 3 - "test_jira_api_upload.py"
Cohesion: 0.10
Nodes (31): Ticket targets, validation, rendering, and tracking internals., attachment_name(), evidence_description(), main(), Any, Path, No match permits an initial upload; an uncertain upload always requires a new…, Append deterministic filename/caption bullets without changing other rich nodes. (+23 more)

### Community 4 - "plan.py"
Cohesion: 0.10
Nodes (28): _claim_requested_event(), _completed_dependency_release_sequence(), Any, Deterministic knowledge-wave claim gating and state lineage validation., Bind a fully validated peer projection to the exact pre-claim state., Match every state lock to the canonical plan-derived knowledge DAG., Cross-check plan-derived locks, claim events, and immutable lineage bindings., validate_peer_claim_authority() (+20 more)

### Community 5 - "plan_fixture"
Cohesion: 0.05
Nodes (45): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, cms_publish_trace_fixture(), plan_fixture(), remediation_plan_fixture(), bind_handoffs_to_packets_fixture(), capture_index_fixture() (+37 more)

### Community 6 - "memory_record"
Cohesion: 0.14
Nodes (18): MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), MemoryBindingTests, Any, Path, MemoryFinalityTests, Path (+10 more)

### Community 7 - "expect_object"
Cohesion: 0.06
Nodes (123): canonical_json(), expect_digest(), expect_object(), verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., Bind a process-local validation result to sealed bytes and exact context., _validate_candidates() (+115 more)

### Community 8 - "run_cli"
Cohesion: 0.05
Nodes (50): Small fixtures for the Lead-only attachment-lease execution path., finish_ux_assignment(), Any, Path, Execution helpers kept outside the bounded run-next test module., Shared batch-aware run-next CLI assertions for split test modules., Validate the one JSON-line envelope emitted by the run-next CLI., Return the sole independently sealed action from a validated batch. (+42 more)

### Community 9 - "SetupScriptTests"
Cohesion: 0.13
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "intake.py"
Cohesion: 0.06
Nodes (51): build_agent_identity(), build_assignment_identity(), Project one logical harness actor from the fixed role-based roster., Project a unique task identity for one fixed-roster assignment slot., _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization. (+43 more)

### Community 11 - "jira_format.py"
Cohesion: 0.25
Nodes (21): _blocks(), document(), heading(), _inline(), items(), labeled_items(), main(), markdown() (+13 more)

### Community 12 - "cli/__init__.py"
Cohesion: 0.21
Nodes (16): advance_run(), _local_arguments(), Any, Path, Amortize CLI startup across canonical, local Lead bookkeeping commands. Every…, Allow only native-emitted local commands, with all paths in this run., dispatch(), main() (+8 more)

### Community 13 - "catalog.py"
Cohesion: 0.14
Nodes (34): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+26 more)

### Community 14 - "learning_summary.py"
Cohesion: 0.15
Nodes (21): Validate persisted learning authority and return its exact summary., resolve_memory_learning(), blocked_memory_learning_summary(), _counts(), disabled_memory_learning_summary(), finalize_memory_learning_summary(), _fixed_target(), _guarded_review_reason_codes() (+13 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.11
Nodes (36): fs, { key: githubRefKey }, { loadPolicy, policyProblems }, main(), path, {
  repoRoot,
  walk,
  slash,
  digest,
  hasSymlinkComponent,
}, { spawnSync }, {
  splitFrontmatter,
  scalar,
  list,
  frontmatterProblems,
} (+28 more)

### Community 16 - "jira.py"
Cohesion: 0.11
Nodes (20): field_format(), jira_issue_identity(), jira_readback_fields(), jira_required_fields(), jira_summary_query(), _numeric_id(), parse_jira_url(), Any (+12 more)

### Community 17 - "expect_list"
Cohesion: 0.09
Nodes (45): expect_id_list(), expect_list(), validate_cleanup(), validate_evidence(), execution_proof_index(), Any, Exact browser-result projections consumed by specialist handoffs., Validate one lossless projection of a persisted compiled-action result. (+37 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "retrieve_memory"
Cohesion: 0.29
Nodes (10): _candidate_match(), _case_variant_compatible(), _overlap(), Any, _qualification(), Apply deterministic relevance rules; scores only order qualified rows., Retrieve active, unexpired records under count and byte caps., _results_status() (+2 more)

### Community 21 - "seal_artifact"
Cohesion: 0.10
Nodes (39): _load_skill_version(), Stable schema, status, routing, and safety constants., Read the installable skill version from its single package authority., seal_artifact(), Close packet-compiled browser calls with fenced executor proof., Fenced specialist-to-Lead browser fallback transitions., Transfer a closed specialist interruption after revocation and Lead attach., transition_to_lead_fallback() (+31 more)

### Community 22 - "peer.py"
Cohesion: 0.17
Nodes (23): Verify specialist proof against the exact handoff and current authority., validate_handoff_validation_receipt(), _active_session(), _checkpoint_action(), Validate the exact classifier digests embedded in a peer artifact., validate_peer_classification_projection(), _declared_handoff_assignment_id(), _derive_peer_insights() (+15 more)

### Community 23 - "MemoryStore"
Cohesion: 0.16
Nodes (12): init_memory_store(), MemoryStore, Any, Path, PathLike, One JSON catalog authority with CAS-safe writes and promotion history., Persist every distinct receipt as immutable source-keyed history., Read catalog and immutable promotion history under one lock. (+4 more)

### Community 24 - "document_digest"
Cohesion: 0.12
Nodes (59): document_digest(), has_secret(), validate_top(), Run completion, orchestration, cleanup, and verdict reporting., _summarize_remediation(), _commit_gate(), _decision_gate(), _fix_input_action() (+51 more)

### Community 25 - "learning_identity.py"
Cohesion: 0.26
Nodes (14): build_learning_trace(), build_persisted_learning_trace(), _fixed_target(), load_persisted_mapper_validation(), project_target_agents(), Any, Roster-bound target identity projections for observable learning., Build cross-role source-to-evidence rows from persisted receipts. (+6 more)

### Community 26 - "plans.cjs"
Cohesion: 0.12
Nodes (28): fromArgs(), { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, digest() (+20 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.13
Nodes (25): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, atomicWrite(), slash() (+17 more)

### Community 28 - "mapper_execution.py"
Cohesion: 0.05
Nodes (85): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), apply_mapper_draft() (+77 more)

### Community 29 - "test_orchestration_contract.py"
Cohesion: 0.08
Nodes (18): Validate the pre-call sidecar and reject unfenced operational calls., Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_before(), validate_browser_call_sidecars(), Validate the global claim chain and return historical/current claim state., validate_claim_history(), Enforce one assignment, handoff tip, and cleanup identity per lineage., Enforce one same-worker access probe, then freshly claimed Lead takeover. The… (+10 more)

### Community 30 - "archive-plan.cjs"
Cohesion: 0.09
Nodes (38): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+30 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.15
Nodes (25): adjacency(), edgeCost(), edgeKey(), edgeType(), EVIDENCE_TYPE_PRIORITY, formatBytes(), formatGithubRef(), formatRoute() (+17 more)

### Community 33 - "validate_memory_artifact"
Cohesion: 0.16
Nodes (27): Validate exactly one canonical public memory artifact kind., _remember_validated_artifact(), validate_memory_artifact(), build_memory_review_queue(), Bind review-required held outcomes to exact post-promotion authority., build_learning_report(), build_memory_review_receipt(), _candidate_index() (+19 more)

### Community 34 - "OrchestrationStore"
Cohesion: 0.12
Nodes (34): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+26 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "candidates.py"
Cohesion: 0.24
Nodes (24): _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates(), _finding_is_promotable() (+16 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, lint:commit, lint:commits:last, lint:pr (+18 more)

### Community 38 - "browser.py"
Cohesion: 0.13
Nodes (31): Validate one canonical expected or observed browser predicate/value., validate_action_observation(), Any, Validate exact after/before binding and state-specific proof., validate_browser_call_after(), assess_authorized_intermediate(), _call_timestamp(), _claim_for_call() (+23 more)

### Community 39 - "test_memory_delivery_v2.py"
Cohesion: 0.09
Nodes (15): build_memory_feedback(), Any, Derive every feedback field from persisted delivery and run authority., Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), AuthorityHandoffs, HarnessSecurityFinalizationTests, _lead_only_authority() (+7 more)

### Community 40 - "mapper_receipts.py"
Cohesion: 0.21
Nodes (16): build_mapper_memory_probe_result(), build_mapper_memory_projection(), _compile_record_probes(), _delivery(), _memory_status(), _packet_probes(), project_mapper_memory_receipts(), Any (+8 more)

### Community 41 - "github_attachments.py"
Cohesion: 0.20
Nodes (22): append_screenshots(), image_receipts(), image_reference(), marker(), Any, Path, Exact GitHub screenshot references, staging, and saved-body receipts., saved_assets() (+14 more)

### Community 42 - "._prepared"
Cohesion: 0.16
Nodes (5): ExecutionProofPromotionTests, MemoryPersistedRecallGateTests, Path, _read(), MemoryRunFinalizationV2Tests

### Community 43 - ".make_repo"
Cohesion: 0.30
Nodes (6): clean_git_environment(), HuskyHookParityTests, make_executable(), PrePushHookTests, CompletedProcess, Path

### Community 44 - "check-release-commit.selftest.cjs"
Cohesion: 0.17
Nodes (14): { releaseRules }, git(), releaseCommits(), { analyzeCommits }, analyzedRelease(), assert, { classifyCommit, releaseRules }, main() (+6 more)

### Community 45 - "devDependencies"
Cohesion: 0.10
Nodes (21): agent-browser, @commitlint/cli, husky, devDependencies, agent-browser, @commitlint/cli, husky, @playwright/test (+13 more)

### Community 46 - "test_browser_binding_cli.py"
Cohesion: 0.47
Nodes (7): _attestation(), BrowserBindingCliTests, _complete_assignment(), Path, _reserved_specialist(), _schedule(), materialize_unstarted_run()

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.32
Nodes (4): node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "WorkerTurnController"
Cohesion: 0.10
Nodes (18): Barrier, Any, Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., One durable browser binding used by an assignment-local action loop., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local. (+10 more)

### Community 50 - "JiraApi"
Cohesion: 0.13
Nodes (12): issue_destination(), JiraApi, JiraApiError, NoRedirect, numeric_id(), Any, Exception, QA-owned Jira Cloud attachment client; credentials stay in environment and… (+4 more)

### Community 51 - "BrowserCapabilityCache"
Cohesion: 0.14
Nodes (10): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+2 more)

### Community 52 - "build_parser"
Cohesion: 0.31
Nodes (18): ArgumentParser, _add_action_authority_arguments(), _add_action_parsers(), add_common_input(), _add_finalization_authority_arguments(), add_github_parsers(), add_jira_parsers(), _add_ledger_arguments() (+10 more)

### Community 53 - "run_finalization.py"
Cohesion: 0.11
Nodes (39): _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition., _review_candidate_ids() (+31 more)

### Community 55 - "attachment_lease.py"
Cohesion: 0.18
Nodes (24): append_browser_attachment_lease(), _assignment_map(), attachment_lease_input_path(), attachment_lease_status(), _build_lease(), _current_context(), _expected_executor(), next_attachment_lease_sequence() (+16 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.17
Nodes (11): description, engines, node, name, packageManager, pnpm, ignoredBuiltDependencies, private (+3 more)

### Community 58 - "storage.py"
Cohesion: 0.09
Nodes (44): AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., _merge_handoff_content(), merge_run(), _probable_duplicates(), Any, _validate_triage(), _child_metadata() (+36 more)

### Community 59 - "validate_orchestration_state"
Cohesion: 0.17
Nodes (25): _deferred_recovery_assignment_ids(), Any, Private cross-artifact checks used by the orchestration state contract., Return assignments whose lane proves recovery/fallback is in flight., _validate_binding_lane_authority(), _validate_call_executor_bindings(), _validate_call_run_authority(), _validate_claim_assignment_authority() (+17 more)

### Community 60 - "test_peer_learning_v2.py"
Cohesion: 0.26
Nodes (7): ConsoleLearningV2Tests, observations(), selection(), learning_plan(), learning_session(), peer_authority(), PeerLearningV2Tests

### Community 61 - "HarnessError"
Cohesion: 0.14
Nodes (31): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+23 more)

### Community 62 - "DeliveryGateTests"
Cohesion: 0.16
Nodes (8): collect(), layer(), main(), Path, Partition one stable flat suite without overlap or omission., shard(), DeliveryGateTests, TestSuite

### Community 63 - "refresh_plan_intake"
Cohesion: 0.05
Nodes (56): attachment_lease_observation(), attest_fixture_browser_binding(), bootstrap_decision(), bootstrap_decision_for_setup(), bootstrap_observation(), browser_binding_attestation(), browser_binding_revocation(), lead_attachment_lease_observation() (+48 more)

### Community 65 - "validate_package"
Cohesion: 0.08
Nodes (29): AST, AsyncFunctionDef, FunctionDef, ImportFrom, main(), Path, Validate the standalone formatter's vendored source and provenance., verify_formatter() (+21 more)

### Community 66 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.20
Nodes (23): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+15 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.06
Nodes (53): AgentBrowserDriver, exec, executable, packagePath, require, actions, CREDENTIAL_FIELD_REFERENCE, CREDENTIAL_NAME (+45 more)

### Community 68 - "load_finalization_recall"
Cohesion: 0.34
Nodes (15): _artifact_path(), _encoded_json(), load_finalization_delivery(), load_finalization_recall(), persist_finalization_artifacts(), Any, Path, Validate immutable run inputs before any catalog mutation. (+7 more)

### Community 69 - "routing.py"
Cohesion: 0.10
Nodes (31): project_memory_delivery(), Project one assignment's compact, binding-aware memory envelope., project_companions(), Any, Include explicit scoped expertise and tools needed by selected operations., _build_action(), build_assignment_execution_queue(), Any (+23 more)

### Community 70 - "memory_commands.py"
Cohesion: 0.11
Nodes (45): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor() (+37 more)

### Community 72 - "action_review.py"
Cohesion: 0.23
Nodes (20): build_action_selection_from_input(), build_intake_action_selection(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build one selection from an exact typed choice artifact., Project an explicit run-wide filing grant onto the current validated findings. (+12 more)

### Community 74 - "diagnose_memory"
Cohesion: 0.25
Nodes (11): diagnose_memory(), Produce sealed, actionable health for project and optional run memory., MemoryDoctorAuthorityV2Tests, _approval(), _invoke(), MemoryReviewCliV2Tests, Any, Path (+3 more)

### Community 76 - "JiraUploadRecoveryTests"
Cohesion: 0.18
Nodes (11): artifact_paths(), binding(), main(), Any, Namespace, Path, upload(), upload_state() (+3 more)

### Community 77 - "fail"
Cohesion: 0.09
Nodes (96): _validate_cohort(), _validate_pair(), expect_enum(), expect_keys(), expect_shell_safe_argument(), expect_string(), expect_string_list(), expect_url() (+88 more)

### Community 78 - "expect_bool"
Cohesion: 0.14
Nodes (30): expect_bool(), derive_independent_verdicts(), Any, Independent product, QA-orchestration, and completion verdict projection., Add one deterministic finalization blocker without weakening validation., Add deterministic finalization blockers without collapsing their domains., Project canonical ledger rows into the orchestration verdict reducer., with_orchestration_blocker() (+22 more)

### Community 79 - "feedback_comparison.py"
Cohesion: 0.19
Nodes (24): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+16 more)

### Community 80 - "orchestration_commands.py"
Cohesion: 0.23
Nodes (23): agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run() (+15 more)

### Community 81 - "model_policy.py"
Cohesion: 0.25
Nodes (11): build_model_policy(), build_model_retry(), model_for_role(), Any, Current model routing and bounded runtime-attempt contracts. These records…, Do not convert a requested model or desktop declaration into observation., Bind one retry to a stopped routine attempt and an explicit scoped grant., validate_model_runtime() (+3 more)

### Community 82 - "finalize_run"
Cohesion: 0.23
Nodes (16): _derive_outcome(), finalize_run(), Any, Path, _summarize_coverage(), _summarize_tickets_findings_cleanup(), _draft_next_action(), _next_action() (+8 more)

### Community 83 - "scan_fixture"
Cohesion: 0.04
Nodes (5): scan_fixture(), HarnessContractFinalizationTests, HarnessContractTests, HarnessMergeTicketingTests, HarnessTicketProviderTests

### Community 84 - "run_next.py"
Cohesion: 0.07
Nodes (108): _now(), Execute canonical browser work through the shipped exact-tab Playwright host., is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., _advance_referrals(), _all_handoff_authority(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority() (+100 more)

### Community 86 - "expect_stable_id"
Cohesion: 0.07
Nodes (54): Validate a benchmark design without granting it QA authority., validate_performance_benchmark_plan(), expect_int(), expect_stable_id(), Require an exact, unambiguous logical identity from the fixed roster., Require an exact fixed-roster identity and deterministic task slot label., validate_agent_identity(), validate_assignment_identity() (+46 more)

### Community 88 - "materialize_completed_run"
Cohesion: 0.11
Nodes (26): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation. (+18 more)

### Community 89 - "run_host_version_preflight"
Cohesion: 0.20
Nodes (8): child_environment(), FingerprintCleanupError, CompletedProcess, Keep host authentication; local fixture runs do not need tracker secrets., The runner could not prove teardown of a fingerprinted launch., Run a fingerprinted host probe and always prove descendant teardown., redact_text(), run_host_version_preflight()

### Community 91 - "start_browser_call"
Cohesion: 0.15
Nodes (10): complete_browser_call(), Any, Close the current call and bind the result to its fenced executor., _seal_state(), Append the next immutable plan-compiled browser action. The caller supplies…, start_browser_call(), ExecutionQueueAdversarialTests, _finish_readiness() (+2 more)

### Community 94 - "SkillEvaluationTests"
Cohesion: 0.12
Nodes (3): aggregate(), load_cases(), SkillEvaluationTests

### Community 95 - "prepare"
Cohesion: 0.32
Nodes (7): case_operations(), operation(), prepare(), Synthetic inputs for live trials; only the shipped harness produces receipts., Bootstrap real reducer authority up to the first browser assignment., grade(), Grade already-validated native state against independently observed effects.

### Community 96 - "doctor_retention.py"
Cohesion: 0.43
Nodes (16): _check(), _console_authority(), diagnose_retention(), _exists(), _output_state(), Any, Path, Artifact-derived retention and review state for ``memory-doctor``. (+8 more)

### Community 97 - "manifest_build.py"
Cohesion: 0.35
Nodes (11): finding_screenshots(), render_jira_fields(), _build_manifest_entry(), _draft_match_gate(), _draft_ticket_operation(), gate_reasons(), _provider_payload(), Any (+3 more)

### Community 98 - "reconcile-merges.cjs"
Cohesion: 0.18
Nodes (17): remoteSlug(), collectPulls(), copyWikiForDryRun(), { execFileSync }, flattenPages(), fs, githubRequest(), isWikiBotPull() (+9 more)

### Community 99 - "compile_plan_assignments"
Cohesion: 0.43
Nodes (4): compile_plan_assignments(), Any, Fill derived routing for intent-only plans; retain explicit historical inputs.…, AssignmentCompilerTests

### Community 100 - "schedule_ready_assignments"
Cohesion: 0.23
Nodes (11): _allocation_map(), derive_assignment_execution_modes(), derive_specialist_capacity(), Any, Global-CAS scheduling for deterministic, conflict-free assignment lanes., Reserve one deterministic maximal independent set in a snapshot copy. The…, Derive a mode independently for every pending assignment. A retained bootstrap…, Return the sealed effective specialist capacity for this bootstrap. The current… (+3 more)

### Community 101 - "run_skill_evals.py"
Cohesion: 0.20
Nodes (23): cleanup_fingerprinted_processes(), _darwin_sandbox(), _fingerprint_decisions(), _fingerprinted_processes(), _freeze_fingerprint(), _ProcBSDInfo, _process_record(), ProcessIdentity (+15 more)

### Community 102 - "test_skill_evals.py"
Cohesion: 0.21
Nodes (14): _create_git_object_probe(), create_sandbox_fingerprint(), git_isolation_layout(), _git_output(), host_command(), isolation_prefix(), Path, Create a balanced, trial-unique Seatbelt decision vector. (+6 more)

### Community 103 - "build_result_handoff"
Cohesion: 0.17
Nodes (15): build_result_handoff(), _coverage(), FindingDisposition, Any, Deterministic, complete human handoff projected from accepted run artifacts., Project the sealed run outcome and existing five-section handoff for people., Require a one-to-one disposition for every accepted finding. Readiness is…, render_final_report() (+7 more)

### Community 104 - "report_context.py"
Cohesion: 0.29
Nodes (13): _action_item(), append_runtime_observation_action_board(), _observation_blocker(), Any, Final-report projection for runtime network observations., Place unresolved network work beside, but outside, FILE/FIX authority., Keep the exact, sanitized state needed to reproduce a network symptom., Require occurrence evidence plus exact finding identity/reproduction proof. (+5 more)

### Community 105 - "orchestration/__init__.py"
Cohesion: 0.12
Nodes (31): append_browser_binding_attestation(), append_browser_binding_revocation(), BrowserBindingStore, Any, datetime, Path, PathLike, Browser-binding attestations, revocations, and immutable receipt storage. (+23 more)

### Community 106 - "performance_summary.py"
Cohesion: 0.26
Nodes (20): _assignment_concurrency(), _coordination_rates(), _critical_path(), _delegation_wait(), _distribution(), _execution_mode(), _observed_envelope(), _overlap_metrics() (+12 more)

### Community 107 - "persistence.py"
Cohesion: 0.35
Nodes (11): browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path, Immutable persistence boundary for browser-call before/after sidecars., Return the canonical, lineage-scoped path for one call sidecar. (+3 more)

### Community 108 - "PlaywrightHostTests"
Cohesion: 0.07
Nodes (25): author(), main(), Path, Path, reuse_summary(), AgentBrowserHost, PlaywrightHost, Default pinned Playwright executor. (+17 more)

### Community 109 - "RuntimeError"
Cohesion: 0.23
Nodes (10): _bounded_pid_list(), _darwin_libproc(), _direct_child_pids(), Any, RuntimeError, Retry racy libproc sizing and fail closed rather than truncate., Read current kernel parentage; retained identities survive reparenting., Count started calls once; completed events do not count a second time. (+2 more)

### Community 110 - "cms_plan_fixture"
Cohesion: 0.10
Nodes (8): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, profile_plan(), affected_targets(), install_open_intake(), intake_question(), IntakeContractTests

### Community 111 - "run_process"
Cohesion: 0.16
Nodes (14): _cleanup_tracked_processes(), cleanup_trial_processes(), confirm_trial_cleanup(), launch_tracked_process(), Popen, Fast-path ancestry tracker; Seatbelt fingerprinting is authoritative., Arm trusted descendant tracking before any evaluated code can run., Portable fallback for unit probes that do not run under Seatbelt. (+6 more)

### Community 112 - "rendering.py"
Cohesion: 0.18
Nodes (20): jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract., Provider-independent draft readiness; delivery never controls QA results., display_json_value(), _fix_source(), md_bullets() (+12 more)

### Community 113 - "_validate_test_state"
Cohesion: 0.36
Nodes (7): Event, Queue, _assignments(), _initial_state(), _mutate_worker(), OrchestrationStateStoreTests, _validate_test_state()

### Community 114 - "workflow_promotion_basis"
Cohesion: 0.38
Nodes (6): Any, Deterministic guarded-hybrid candidate promotion classifications., Return every workflow fact source as one canonical, duplicate-free set., Classify workflow authority from exact sealed-intake source membership., workflow_promotion_basis(), workflow_source_descriptors()

### Community 116 - "GitHubScreenshotsTests"
Cohesion: 0.15
Nodes (4): FakeGitHub, GitHubScreenshotsTests, Path, A saved remote model: writes replace local refs exactly as gh does.

### Community 118 - "build_run_next_batch"
Cohesion: 0.27
Nodes (8): _action_order(), build_run_next_batch(), Any, Wrap independently sealed actions in one deterministic public envelope., _snapshot_digest(), action(), assignment(), RunNextBatchTests

### Community 119 - "assert_session_cleanup"
Cohesion: 0.17
Nodes (7): assert_session_cleanup(), Path, Authentication recovery state must be gone before a run is finalized., Map the canonical validator to the evaluator's zero-tolerance gate., session_cleanup_errors(), Encrypt real recovery artifacts and reject mismatched scopes or unsafe paths., SessionRecoveryTests

### Community 120 - "refresh-issue-state.cjs"
Cohesion: 0.18
Nodes (21): advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery(), normalizeRepository(), parseGithubQuery(), ref() (+13 more)

### Community 121 - "run_trial"
Cohesion: 0.17
Nodes (9): affected_skills(), BrowserFixture, main(), Small explicit mapping; shared authority/execution changes select all., run_trial(), runtime_blocker(), write_json(), EvaluationFixtureTests (+1 more)

### Community 122 - "orchestration/workflow.py"
Cohesion: 0.09
Nodes (36): build_browser_bootstrap_decision(), _derive_capability(), Any, Bind successful attach/create proof to setup coordinates and roster authority., Build a sealed pre-orchestration decision from bounded capability evidence., Validate and rederive a sealed bootstrap decision., Rebind a persisted decision to its observation and orchestration setup., validate_browser_bootstrap_authority() (+28 more)

### Community 123 - "compile_reuse_input"
Cohesion: 0.22
Nodes (5): compile_reuse_input(), Bind exact path parameters; never rewrite selectors, assertions or effects., Resolve whole workflows or individual steps; leave all coverage untouched., _route_bind(), WorkflowReuseTests

### Community 124 - "learning_commands.py"
Cohesion: 0.13
Nodes (38): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+30 more)

### Community 125 - "build_developer_action_review"
Cohesion: 0.29
Nodes (6): build_developer_action_review(), Build a digest-bound board whose typed selections cannot drift., _recommended_selection(), _source_binding(), DeveloperActionTests, minimal_review_inputs()

### Community 126 - "test_observations_action_handoff.py"
Cohesion: 0.22
Nodes (15): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_log() (+7 more)

### Community 128 - "doctor.py"
Cohesion: 0.40
Nodes (12): _canonical_read(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state(), _presence(), Any, Path (+4 more)

### Community 129 - "CompanionIntegrityTests"
Cohesion: 0.22
Nodes (3): CompanionIntegrityTests, CompletedProcess, Behavioral checks for companion integrity validation without launching browsers.

### Community 130 - "materialize_cli_peer_run"
Cohesion: 0.51
Nodes (4): learning_session(), materialize_cli_peer_run(), OrchestrationKnowledgeGateCliTests, Path

### Community 131 - "peer_classification.py"
Cohesion: 0.36
Nodes (11): _checkpoint_action(), _classified_event(), _console_events(), _execution_evidence(), _network_events(), prepare_peer_classification_authority(), Any, Machine-classified console and network inputs for peer-wave learning. (+3 more)

### Community 133 - "core.py"
Cohesion: 0.09
Nodes (43): cms_legacy_finding_identity(), canonical_text(), canonical_ticket_target(), derive_checkpoint_disposition(), derive_disposition(), digest(), evidence_dimension(), finding_key() (+35 more)

### Community 134 - "timestamp_value"
Cohesion: 0.37
Nodes (12): _binding_case_selectors(), _binding_console_safe(), _binding_overlap(), _binding_payload(), _binding_project_match(), _binding_score(), _binding_variant_compatible(), project_memory_selection() (+4 more)

### Community 136 - "span_fixture"
Cohesion: 0.47
Nodes (3): PerformanceTelemetryTests, Path, span_fixture()

### Community 137 - "validate_plan"
Cohesion: 0.09
Nodes (60): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+52 more)

### Community 138 - "_derive_console_annotations"
Cohesion: 0.26
Nodes (12): _active_session(), _annotation(), build_console_annotations(), _candidate_records(), _derive_console_annotations(), _exact_known_noise(), load_console_authorities(), _payload() (+4 more)

### Community 139 - "performance.py"
Cohesion: 0.17
Nodes (20): build_performance_span(), _expect_number(), _expect_rfc3339(), load_performance_spans(), measure_performance_span(), performance_span_path(), _prepare_spans_dir(), Path (+12 more)

### Community 144 - "browser_fixture.mjs"
Cohesion: 0.40
Nodes (4): interactions, lines, requests, server

### Community 147 - "ModelRoutingContractTests"
Cohesion: 0.23
Nodes (3): capability_block(), escalate_first_assignment(), ModelRoutingContractTests

### Community 149 - "benchmark.py"
Cohesion: 0.29
Nodes (17): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+9 more)

### Community 150 - "test_referral_report.py"
Cohesion: 0.22
Nodes (10): append_referral_coverage(), merge_referral_outcomes(), Any, Project accepted referral completion without hiding child coverage or cleanup., Parent findings already include child candidates through canonical merge., A required child's unresolved or noncritical result cannot become a pass., referral_gaps(), completed_child() (+2 more)

### Community 160 - "test_performance_benchmark.py"
Cohesion: 0.36
Nodes (6): benchmark_plan(), benchmark_spans(), multi_role_spans(), pair_fixture(), PerformanceBenchmarkTests, single_role_spans()

### Community 162 - "validate_pr_body.cjs"
Cohesion: 0.39
Nodes (8): fs, main(), readableText(), REQUIRED_CHECKS, REQUIRED_SECTIONS, sections(), validatePullRequestBody(), withoutComments()

### Community 163 - "performance_commands.py"
Cohesion: 0.43
Nodes (7): _benchmark(), Any, Emit, CLI handlers for explicitly non-authoritative performance telemetry., _record_span(), _reuse_summary(), _summary()

### Community 166 - "semantic-release-notes.cjs"
Cohesion: 0.46
Nodes (7): classify(), clean(), compareText(), generateNotes(), GROUPS, plural(), renderEntry()

## Knowledge Gaps
- **157 isolated node(s):** `{ releaseRules }`, `lines`, `interactions`, `requests`, `server` (+152 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `doctor.py`, `lifecycle.py`, `peer_classification.py`, `plan.py`, `core.py`, `test_jira_api_upload.py`, `expect_object`, `validate_plan`, `_derive_console_annotations`, `performance.py`, `cli/__init__.py`, `catalog.py`, `learning_summary.py`, `intake.py`, `jira.py`, `expect_list`, `retrieve_memory`, `benchmark.py`, `peer.py`, `seal_artifact`, `document_digest`, `mapper_execution.py`, `test_orchestration_contract.py`, `validate_memory_artifact`, `OrchestrationStore`, `candidates.py`, `browser.py`, `mapper_receipts.py`, `github_attachments.py`, `attachment_lease.py`, `storage.py`, `validate_orchestration_state`, `HarnessError`, `routing.py`, `memory_commands.py`, `action_review.py`, `expect_bool`, `feedback_comparison.py`, `orchestration_commands.py`, `model_policy.py`, `run_next.py`, `expect_stable_id`, `start_browser_call`, `manifest_build.py`, `compile_plan_assignments`, `schedule_ready_assignments`, `build_result_handoff`, `report_context.py`, `orchestration/__init__.py`, `performance_summary.py`, `persistence.py`, `build_run_next_batch`, `assert_session_cleanup`, `orchestration/workflow.py`, `compile_reuse_input`, `learning_commands.py`, `test_observations_action_handoff.py`?**
  _High betweenness centrality (0.148) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `doctor.py`, `configuration.py`, `lifecycle.py`, `test_jira_api_upload.py`, `core.py`, `memory_record`, `expect_object`, `run_cli`, `validate_plan`, `intake.py`, `performance.py`, `cli/__init__.py`, `span_fixture`, `learning_summary.py`, `expect_list`, `seal_artifact`, `MemoryStore`, `document_digest`, `learning_identity.py`, `mapper_execution.py`, `test_orchestration_contract.py`, `test_performance_benchmark.py`, `validate_memory_artifact`, `OrchestrationStore`, `github_attachments.py`, `._prepared`, `WorkerTurnController`, `JiraApi`, `BrowserCapabilityCache`, `run_finalization.py`, `storage.py`, `refresh_plan_intake`, `load_finalization_recall`, `routing.py`, `memory_commands.py`, `diagnose_memory`, `JiraUploadRecoveryTests`, `fail`, `orchestration_commands.py`, `model_policy.py`, `finalize_run`, `run_next.py`, `expect_stable_id`, `run_host_version_preflight`, `MemorySanitizationCacheTests`, `.test_supported_cli_builds_claim_call_release_and_handoff_lineage`, `doctor_retention.py`, `compile_plan_assignments`, `run_skill_evals.py`, `build_result_handoff`, `orchestration/__init__.py`, `run_process`, `_validate_test_state`, `build_run_next_batch`, `assert_session_cleanup`, `run_trial`, `learning_commands.py`, `build_developer_action_review`, `test_observations_action_handoff.py`, `.initialize`?**
  _High betweenness centrality (0.098) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `lifecycle.py`, `memory_record`, `run_cli`, `intake.py`, `jira.py`, `ModelRoutingContractTests`, `mapper_execution.py`, `test_memory_delivery_v2.py`, `PlaywrightCaptureTests`, `storage.py`, `test_peer_learning_v2.py`, `refresh_plan_intake`, `routing.py`, `._authority`, `feedback_comparison.py`, `scan_fixture`, `materialize_completed_run`, `start_browser_call`, `.test_supported_cli_builds_claim_call_release_and_handoff_lineage`, `compile_plan_assignments`, `PlaywrightHostTests`, `cms_plan_fixture`, `GitHubScreenshotsTests`, `compile_reuse_input`, `.initialize`?**
  _High betweenness centrality (0.052) - this node is a cross-community bridge._
- **Are the 47 inferred relationships involving `HarnessError` (e.g. with `BrowserFixture` and `FingerprintCleanupError`) actually correct?**
  _`HarnessError` has 47 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `lines`, `interactions` to the rest of the system?**
  _157 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11263881544156532 - nodes in this community are weakly interconnected._
- **Should `lifecycle.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10707803992740472 - nodes in this community are weakly interconnected._