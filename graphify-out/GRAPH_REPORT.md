# Graph Report - qa-team-history  (2026-10-08)

## Corpus Check
- 363 files · ~336,360 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4673 nodes · 20887 edges · 145 communities (124 shown, 21 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 547 edges (avg confidence: 0.62)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `4edd683b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- HarnessError
- seal_artifact
- stage_screenshots
- expect_object
- handoff_fixture
- write_json
- verify_artifact_seal
- initialize_run_for_plan
- SetupScriptTests
- expect_digest
- jira_format.py
- cli/__init__.py
- catalog.py
- build_agent_identity
- on-merge-sync.cjs
- jira_fixture
- core.py
- audit-plan-candidates.cjs
- playwright_capture.mjs
- timestamp_value
- orchestration/__init__.py
- document_digest
- MemoryStore
- orchestration_commands.py
- run_next_authority.py
- plans.cjs
- wiki-graph.cjs
- mapper_execution.py
- test_orchestration_contract.py
- archive-plan.cjs
- viewer.js
- routing.cjs
- expect_id_list
- OrchestrationStore
- common.cjs
- candidates.py
- scripts
- PlaywrightHostTests
- memory_run_finalization_fixtures.py
- browser_state_commands.py
- github_attachments.py
- run_next_preplan.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- fail
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- test_worker_turn.py
- JiraApi
- worker_turn.py
- browser.py
- canonical_json
- RetestCaptureBindingTests
- schedule_ready_assignments
- setup.sh
- package.json
- storage.py
- validate_orchestration_state
- run_next.py
- finalization_learning.py
- DeliveryGateTests
- refresh_plan_intake
- routing.js
- validate_package
- learning_loop_e2e_fixtures.py
- playwright_host.mjs
- console.py
- feedback.py
- memory_commands.py
- execution/__init__.py
- summary.py
- diagnose_memory
- ._authority
- JiraUploadRecoveryTests
- Any
- run_next_remediation.py
- feedback_comparison.py
- BrowserCapabilityCache
- model_policy.py
- ticket_action.py
- HarnessContractTests
- JiraScreenshotFilesTests
- ActionSelectionRemediationTests
- browser_bindings.py
- @commitlint/config-conventional
- materialize_completed_run
- expect_enum
- MemorySanitizationCacheTests
- start_browser_call
- qa_harness.py
- run_cli
- SkillEvaluationTests
- CompanionHostTests
- validate_orchestration_summary
- manifest_build.py
- reconcile-merges.cjs
- test_jira_api_upload.py
- test_jira_formatting.py
- run_skill_evals.py
- test_skill_evals.py
- finalization.py
- merge_run
- host_executor.py
- performance.py
- persistence.py
- BrowserFixture
- planning/templates.py
- cms_plan_fixture
- run_process
- rendering.py
- run_host_version_preflight
- ArchivalVersionTests
- digest
- GitHubScreenshotsTests
- SecretScanCacheTests
- build_run_next_batch
- assert_session_cleanup
- refresh-issue-state.cjs
- run_trial
- ReleaseNotesTests
- compile_reuse_input
- learning_commands.py
- CompanionHostContractsTests
- test_observations_action_handoff.py
- .initialize
- CompanionIntegrityTests
- materialize_cli_peer_run
- HostFailure
- CaptureLocatorBindingTests
- run_next_delivery.py
- validate_plan
- browser_fixture.mjs
- plan_fixture
- authenticated-session.sh
- capture-workflow.sh
- form-automation.sh
- build_parser
- validate_pr_body.cjs
- semantic-release-notes.cjs
- PullRequestBodyTests
- WorkerTurnController
- chrome-devtools-mcp

## God Nodes (most connected - your core abstractions)
1. `fail()` - 651 edges
2. `expect_object()` - 408 edges
3. `expect_keys()` - 310 edges
4. `HarnessError` - 296 edges
5. `expect_stable_id()` - 294 edges
6. `document_digest()` - 251 edges
7. `expect_string()` - 222 edges
8. `seal_artifact()` - 220 edges
9. `expect_enum()` - 217 edges
10. `expect_list()` - 213 edges

## Surprising Connections (you probably didn't know these)
- `prepare()` --calls--> `now()`  [INFERRED]
  evals/companions/fixture.py → scripts/qa_harness_lib/orchestration/mapper_discovery_executor.py
- `grade()` --calls--> `case_operations()`  [EXTRACTED]
  scripts/run_skill_evals.py → evals/companions/fixture.py
- `prepare()` --calls--> `atomic_write_json()`  [EXTRACTED]
  evals/companions/fixture.py → scripts/qa_harness_lib/core.py
- `prepare()` --calls--> `read_json()`  [EXTRACTED]
  evals/companions/fixture.py → scripts/qa_harness_lib/core.py
- `prepare()` --calls--> `seal_artifact()`  [EXTRACTED]
  evals/companions/fixture.py → scripts/qa_harness_lib/core.py

## Import Cycles
- None detected.

## Communities (145 total, 21 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.12
Nodes (54): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), _execute_browser_queue() (+46 more)

### Community 1 - "HarnessError"
Cohesion: 0.10
Nodes (52): HarnessError, Exception, Expected command failure with a stable machine-readable code., derive_memory_effects(), _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path() (+44 more)

### Community 2 - "seal_artifact"
Cohesion: 0.17
Nodes (32): _memory_enable(), seal_artifact(), build_learning_session(), build_memory_configuration(), build_memory_review_queue(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory() (+24 more)

### Community 3 - "stage_screenshots"
Cohesion: 0.14
Nodes (23): Ticket targets, validation, rendering, and tracking internals., attachment_name(), evidence_description(), main(), Any, Path, No match permits an initial upload; an uncertain upload always requires a new…, Append deterministic filename/caption bullets without changing other rich nodes. (+15 more)

### Community 4 - "expect_object"
Cohesion: 0.09
Nodes (75): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), _validate_exact_coordinates(), _cross_validate_coordinates(), Any, CMS authoring contract and specialist-packet projection. (+67 more)

### Community 5 - "handoff_fixture"
Cohesion: 0.03
Nodes (43): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), bind_handoffs_to_packets_fixture(), checkpoint_result_fixture(), _handoff_binding() (+35 more)

### Community 6 - "write_json"
Cohesion: 0.11
Nodes (25): console_observations_fixture(), ConsoleObservationContractTests, KnownConsoleNoiseLifecycleTests, Path, MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), materialize_canonical_learning_run() (+17 more)

### Community 7 - "verify_artifact_seal"
Cohesion: 0.09
Nodes (64): verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., Validate exactly one canonical public memory artifact kind., Bind a process-local validation result to sealed bytes and exact context., _remember_validated_artifact(), _validate_candidates(), validate_case_selector() (+56 more)

### Community 8 - "initialize_run_for_plan"
Cohesion: 0.14
Nodes (16): disabled_run(), MapperMemoryReceiptTests, cli_json_bytes(), enable_learning_workspace(), initialize_run_for_plan(), MemoryCliSurfaceTests, Any, Path (+8 more)

### Community 9 - "SetupScriptTests"
Cohesion: 0.13
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "expect_digest"
Cohesion: 0.08
Nodes (45): expect_digest(), expect_int(), Validate one canonical expected or observed browser predicate/value., validate_action_observation(), _prepare_handoff(), Any, Deterministic handoff validation receipts and Lead acceptance., Verify specialist proof against the exact handoff and current authority. (+37 more)

### Community 11 - "jira_format.py"
Cohesion: 0.30
Nodes (19): _blocks(), document(), heading(), _inline(), items(), labeled_items(), main(), markdown() (+11 more)

### Community 12 - "cli/__init__.py"
Cohesion: 0.18
Nodes (18): Explicit process-scoped historical validation; never an execution adapter.…, require_current_execution(), advance_run(), _local_arguments(), Any, Path, Amortize CLI startup across canonical, local Lead bookkeeping commands. Every…, Allow only native-emitted local commands, with all paths in this run. (+10 more)

### Community 13 - "catalog.py"
Cohesion: 0.17
Nodes (27): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+19 more)

### Community 14 - "build_agent_identity"
Cohesion: 0.11
Nodes (30): build_agent_identity(), build_assignment_identity(), Project one logical harness actor from the fixed role-based roster., Project a unique task identity for one fixed-roster assignment slot., _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization. (+22 more)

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

### Community 16 - "jira_fixture"
Cohesion: 0.18
Nodes (7): jira_readback_fields(), Resolve exported, complete connector metadata without making network calls., Project expanded Jira identity/option objects onto the written value shape., resolve_jira_target(), jira_fixture(), jira_metadata(), JiraTicketTests

### Community 17 - "core.py"
Cohesion: 0.07
Nodes (84): canonical_text(), canonical_ticket_target(), derive_checkpoint_disposition(), derive_disposition(), expect_bool(), expect_shell_safe_argument(), expect_string(), expect_string_list() (+76 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (30): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+22 more)

### Community 20 - "timestamp_value"
Cohesion: 0.14
Nodes (30): _approval_map(), forget_memory(), inspect_memory(), _merged_record(), plan_memory_promotion(), promote_memory(), prune_memory(), Any (+22 more)

### Community 21 - "orchestration/__init__.py"
Cohesion: 0.07
Nodes (55): _load_skill_version(), Stable schema, status, routing, and safety constants., Read the installable skill version from its single package authority., append_browser_attachment_lease(), attachment_lease_status(), Return missing, expired, or current for the active claim's latest lease., Seal a state update after a fresh exact live-tab attachment probe., _claim_event() (+47 more)

### Community 22 - "document_digest"
Cohesion: 0.08
Nodes (45): document_digest(), build_finalization_failure(), Any, Seal the immutable inputs needed to reproduce a blocked report., Validate the exact projection snapshot and typed failure receipt., validate_finalization_failure(), build_mapper_memory_probe_result(), build_mapper_memory_projection() (+37 more)

### Community 23 - "MemoryStore"
Cohesion: 0.14
Nodes (16): init_memory_store(), MemoryStore, Any, Path, PathLike, Persist every distinct receipt as immutable source-keyed history., Read catalog and immutable promotion history under one lock., Create an empty generation-zero catalog, or verify an exact existing one. (+8 more)

### Community 24 - "orchestration_commands.py"
Cohesion: 0.23
Nodes (23): agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run() (+15 more)

### Community 25 - "run_next_authority.py"
Cohesion: 0.15
Nodes (31): Rebind a persisted decision to its observation and orchestration setup., validate_browser_bootstrap_authority(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer(), handoffs_by_assignment(), load_network_authority() (+23 more)

### Community 26 - "plans.cjs"
Cohesion: 0.12
Nodes (28): fromArgs(), { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, digest() (+20 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.13
Nodes (25): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, atomicWrite(), slash() (+17 more)

### Community 28 - "mapper_execution.py"
Cohesion: 0.07
Nodes (76): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), apply_mapper_draft() (+68 more)

### Community 29 - "test_orchestration_contract.py"
Cohesion: 0.08
Nodes (22): Validate the pre-call sidecar and reject unfenced operational calls., Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_before(), validate_browser_call_sidecars(), Any, Validate the global claim chain and return historical/current claim state., _require_binding(), _transition_claim() (+14 more)

### Community 30 - "archive-plan.cjs"
Cohesion: 0.09
Nodes (38): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+30 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.15
Nodes (25): adjacency(), edgeCost(), edgeKey(), edgeType(), EVIDENCE_TYPE_PRIORITY, formatBytes(), formatGithubRef(), formatRoute() (+17 more)

### Community 33 - "expect_id_list"
Cohesion: 0.11
Nodes (40): expect_id_list(), execution_proof_index(), Any, Exact browser-result projections consumed by specialist handoffs., Validate one lossless projection of a persisted compiled-action result., Index one validated proof by planned checkpoint and executable case., Require a checkpoint to equal its ordered persisted browser results., Require one handoff execution for every case represented by the queue. (+32 more)

### Community 34 - "OrchestrationStore"
Cohesion: 0.13
Nodes (18): Event, Queue, OrchestrationStore, Any, Path, PathLike, Create generation-zero state exactly once under the mutation lock., Apply a global transition if the complete inspected snapshot is current. (+10 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "candidates.py"
Cohesion: 0.16
Nodes (32): _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates(), _finding_is_promotable() (+24 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, lint:commit, lint:commits:last, lint:pr (+18 more)

### Community 38 - "PlaywrightHostTests"
Cohesion: 0.13
Nodes (4): PlaywrightHost, Default pinned Playwright executor., prepare_browser_run(), PlaywrightHostTests

### Community 39 - "memory_run_finalization_fixtures.py"
Cohesion: 0.14
Nodes (15): build_memory_feedback(), Derive every feedback field from persisted delivery and run authority., AuthorityHandoffs, orchestration_state_fixture(), Reduce bound fixture handoffs through canonical risk-derived waves., canonical_delivery_authority(), CrossRoleLearningProjectionTests, _lead_only_authority() (+7 more)

### Community 40 - "browser_state_commands.py"
Cohesion: 0.21
Nodes (28): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+20 more)

### Community 41 - "github_attachments.py"
Cohesion: 0.21
Nodes (20): append_screenshots(), image_receipts(), image_reference(), marker(), Any, Path, Exact GitHub screenshot references, staging, and saved-body receipts., saved_assets() (+12 more)

### Community 42 - "run_next_preplan.py"
Cohesion: 0.41
Nodes (12): _intake_required(), _load_mapper_packet(), _load_mapper_recall(), _mapper_generation_required(), _mapper_validation_argv(), _mapper_validation_required(), _plan_required(), Any (+4 more)

### Community 43 - ".make_repo"
Cohesion: 0.30
Nodes (6): clean_git_environment(), HuskyHookParityTests, make_executable(), PrePushHookTests, CompletedProcess, Path

### Community 44 - "check-release-commit.selftest.cjs"
Cohesion: 0.17
Nodes (14): { releaseRules }, git(), releaseCommits(), { analyzeCommits }, analyzedRelease(), assert, { classifyCommit, releaseRules }, main() (+6 more)

### Community 45 - "devDependencies"
Cohesion: 0.10
Nodes (21): agent-browser, @commitlint/cli, husky, devDependencies, agent-browser, @commitlint/cli, husky, @playwright/test (+13 more)

### Community 46 - "fail"
Cohesion: 0.13
Nodes (40): expect_url(), fail(), deployment_git_sha(), Any, Deployment observations are attribution, never execution authority., validate_deployment_identity(), validate_target_identity(), canonical_http_origin() (+32 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.32
Nodes (4): node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "test_worker_turn.py"
Cohesion: 0.17
Nodes (13): Barrier, Validate exact, sorted one-to-one coverage of assignment locks., validate_assignment_lanes(), _assignment(), _controller(), FailingOpenAdapter, FailingResumeAdapter, FakeAdapter (+5 more)

### Community 50 - "JiraApi"
Cohesion: 0.13
Nodes (13): issue_destination(), JiraApi, JiraApiError, NoRedirect, numeric_id(), Any, Exception, QA-owned Jira Cloud attachment client; credentials stay in environment and… (+5 more)

### Community 51 - "worker_turn.py"
Cohesion: 0.15
Nodes (14): BrowserBindingStore, Any, Path, PathLike, Immutable, non-secret materialization of provider binding receipts., seal_browser_binding_attestation(), seal_browser_binding_revocation(), validate_browser_binding_records() (+6 more)

### Community 52 - "browser.py"
Cohesion: 0.16
Nodes (25): Any, Validate exact after/before binding and state-specific proof., validate_browser_call_after(), assess_authorized_intermediate(), _call_timestamp(), _claim_for_call(), _intermediate_mismatch_reason(), _origin() (+17 more)

### Community 53 - "canonical_json"
Cohesion: 0.09
Nodes (60): canonical_json(), _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition. (+52 more)

### Community 55 - "schedule_ready_assignments"
Cohesion: 0.21
Nodes (13): _allocation_map(), derive_assignment_execution_modes(), derive_specialist_capacity(), Any, Global-CAS scheduling for deterministic, conflict-free assignment lanes., Reserve one deterministic maximal independent set in a snapshot copy. The…, Derive a mode independently for every pending assignment. A retained bootstrap…, Return the sealed effective specialist capacity for this bootstrap. The current… (+5 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.17
Nodes (11): description, engines, node, name, packageManager, pnpm, ignoredBuiltDependencies, private (+3 more)

### Community 58 - "storage.py"
Cohesion: 0.08
Nodes (42): _child_metadata(), _child_plan(), load_referral_authority(), load_referral_summary(), Any, Path, Evidence-bound specialist referrals as bounded, independently runnable child…, Read-only rederivation: persisted summary/status is never treated as authority. (+34 more)

### Community 59 - "validate_orchestration_state"
Cohesion: 0.13
Nodes (29): Close packet-compiled browser calls with fenced executor proof., _deferred_recovery_assignment_ids(), Any, Private cross-artifact checks used by the orchestration state contract., Return assignments whose lane proves recovery/fallback is in flight., _validate_binding_lane_authority(), _validate_call_executor_bindings(), _validate_call_run_authority() (+21 more)

### Community 60 - "run_next.py"
Cohesion: 0.12
Nodes (55): AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., _advance_referrals(), _all_handoff_authority(), _console_annotation_action(), authority_row() (+47 more)

### Community 61 - "finalization_learning.py"
Cohesion: 0.19
Nodes (25): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+17 more)

### Community 62 - "DeliveryGateTests"
Cohesion: 0.16
Nodes (8): collect(), layer(), main(), Path, Partition one stable flat suite without overlap or omission., shard(), DeliveryGateTests, TestSuite

### Community 63 - "refresh_plan_intake"
Cohesion: 0.05
Nodes (53): attachment_lease_observation(), attest_fixture_browser_binding(), bootstrap_decision(), bootstrap_decision_for_setup(), browser_binding_attestation(), browser_binding_revocation(), lead_attachment_lease_observation(), Shared exact browser-bootstrap observations for v12 CLI tests. (+45 more)

### Community 65 - "validate_package"
Cohesion: 0.08
Nodes (29): AST, AsyncFunctionDef, FunctionDef, ImportFrom, main(), Path, Validate the standalone formatter's vendored source and provenance., verify_formatter() (+21 more)

### Community 66 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.18
Nodes (26): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+18 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.06
Nodes (53): AgentBrowserDriver, exec, executable, packagePath, require, actions, CREDENTIAL_FIELD_REFERENCE, CREDENTIAL_NAME (+45 more)

### Community 68 - "console.py"
Cohesion: 0.22
Nodes (17): _active_session(), _annotation(), build_console_annotations(), _candidate_records(), console_authority_digest(), _derive_console_annotations(), _exact_known_noise(), load_console_authorities() (+9 more)

### Community 69 - "feedback.py"
Cohesion: 0.11
Nodes (37): memory_delivery_bindings(), memory_delivery_receipts_digest(), packet_rows(), Any, Deterministic specialist memory delivery projection and validation., Normalize the persisted specialist packet set without inventing rows., Validate one specialist's normalized, byte-bounded memory envelope., Return the exact structured bindings physically carried by packet bytes. (+29 more)

### Community 70 - "memory_commands.py"
Cohesion: 0.12
Nodes (45): _emit_review(), _initial_review_lineage(), _load_observations(), _memory_review(), _parse_selectors(), Path, CLI handlers for the opt-in cross-run QA memory sidecars., _review_output_paths() (+37 more)

### Community 72 - "summary.py"
Cohesion: 0.12
Nodes (31): build_action_selection_from_input(), build_developer_action_review(), build_intake_action_selection(), _classification(), _held_recommendation(), Any, Build a digest-bound board whose typed selections cannot drift., Build one selection from an exact typed choice artifact. (+23 more)

### Community 74 - "diagnose_memory"
Cohesion: 0.09
Nodes (27): _canonical_read(), diagnose_memory(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state(), _presence(), Any (+19 more)

### Community 77 - "Any"
Cohesion: 0.25
Nodes (17): _catalog_namespace(), _derive_candidates_from_sources(), _memory_bind(), _memory_candidates(), _memory_doctor(), _memory_forget(), _memory_init(), _memory_inspect() (+9 more)

### Community 78 - "run_next_remediation.py"
Cohesion: 0.22
Nodes (27): _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target(), _pr_manifest_gate() (+19 more)

### Community 79 - "feedback_comparison.py"
Cohesion: 0.19
Nodes (24): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+16 more)

### Community 80 - "BrowserCapabilityCache"
Cohesion: 0.19
Nodes (8): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.…

### Community 81 - "model_policy.py"
Cohesion: 0.21
Nodes (13): Lead intake, planning, templates, and specialist routing., build_model_policy(), build_model_retry(), model_for_role(), Any, Current model routing and bounded runtime-attempt contracts. These records…, Do not convert a requested model or desktop declaration into observation., Bind one retry to a stopped routine attempt and an explicit scoped grant. (+5 more)

### Community 82 - "ticket_action.py"
Cohesion: 0.20
Nodes (16): Validate an optional review/selection pair against current write authority., Resolve one canonical provider/remediation action from a validated selection., selected_action_for_tracking(), validate_action_authority(), build_ticket_action(), _effective_provider_operation(), _provider_payload(), Any (+8 more)

### Community 84 - "JiraScreenshotFilesTests"
Cohesion: 0.23
Nodes (4): issue_attachments(), JiraScreenshotDeliveryTests, JiraScreenshotFilesTests, Path

### Community 86 - "browser_bindings.py"
Cohesion: 0.07
Nodes (57): Require an exact, unambiguous logical identity from the fixed roster., validate_agent_identity(), bind_browser_session_alias(), Any, Canonical executor-local browser alias binding., Append one proven executor-local alias to a stable browser identity., _assignment_map(), _build_lease() (+49 more)

### Community 88 - "materialize_completed_run"
Cohesion: 0.15
Nodes (22): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation. (+14 more)

### Community 89 - "expect_enum"
Cohesion: 0.12
Nodes (42): expect_enum(), expect_list(), Validate explicit probe execution against packet actions and fresh evidence., validate_mapper_memory_probe_results(), Any, Structured QA, product, environment, and provider blockers., Validate blocker domains without conflating product and harness failures., validate_blockers() (+34 more)

### Community 91 - "start_browser_call"
Cohesion: 0.15
Nodes (13): complete_browser_call(), Any, Close the current call and bind the result to its fenced executor., _seal_state(), Append the next immutable plan-compiled browser action. The caller supplies…, start_browser_call(), ExecutionQueueAdversarialTests, _finish_queue() (+5 more)

### Community 92 - "qa_harness.py"
Cohesion: 0.06
Nodes (29): BaseHTTPRequestHandler, Real Lead CDP fallback: compiled intent through executed browser proof and…, deployment_identity(), Explicit synthetic deployment observations for native contract tests., bootstrap_observation(), cms_publish_trace_fixture(), remediation_plan_fixture(), capture_index_fixture() (+21 more)

### Community 93 - "run_cli"
Cohesion: 0.07
Nodes (26): attachment_lease_input_path(), Path, Project the canonical append-only input path for the next live-tab probe., Path, Path, Shared batch-aware run-next CLI assertions for split test modules., RunNextCliTestCase, _attestation() (+18 more)

### Community 94 - "SkillEvaluationTests"
Cohesion: 0.09
Nodes (6): affected_skills(), aggregate(), load_cases(), main(), Small explicit mapping; shared authority/execution changes select all., SkillEvaluationTests

### Community 95 - "CompanionHostTests"
Cohesion: 0.36
Nodes (3): CompanionHostTests, operation(), Real alternate execution, exact diagnostic targeting, and run-local recovery.

### Community 96 - "validate_orchestration_summary"
Cohesion: 0.23
Nodes (12): derive_independent_verdicts(), Any, Independent product, QA-orchestration, and completion verdict projection., Add one deterministic finalization blocker without weakening validation., Add deterministic finalization blockers without collapsing their domains., Project canonical ledger rows into the orchestration verdict reducer., with_orchestration_blocker(), with_orchestration_blockers() (+4 more)

### Community 97 - "manifest_build.py"
Cohesion: 0.21
Nodes (22): cms_legacy_finding_identity(), finding_key(), required_provider_fields(), tracking_key(), build_scan_plan(), Any, Deterministic tracker duplicate-scan planning., finding_screenshots() (+14 more)

### Community 98 - "reconcile-merges.cjs"
Cohesion: 0.18
Nodes (17): remoteSlug(), collectPulls(), copyWikiForDryRun(), { execFileSync }, flattenPages(), fs, githubRequest(), isWikiBotPull() (+9 more)

### Community 99 - "test_jira_api_upload.py"
Cohesion: 0.40
Nodes (11): artifact_paths(), binding(), main(), Any, Namespace, Path, upload(), upload_state() (+3 more)

### Community 100 - "test_jira_formatting.py"
Cohesion: 0.24
Nodes (7): jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract., descendants(), JiraFormattingTests, Verify deterministic rich-text structure, fact preservation and shared delivery.

### Community 101 - "run_skill_evals.py"
Cohesion: 0.20
Nodes (25): cleanup_fingerprinted_processes(), _darwin_libproc(), _darwin_sandbox(), _fingerprint_decisions(), _fingerprinted_processes(), _freeze_fingerprint(), _ProcBSDInfo, _process_record() (+17 more)

### Community 102 - "test_skill_evals.py"
Cohesion: 0.14
Nodes (23): _bounded_pid_list(), _create_git_object_probe(), create_sandbox_fingerprint(), _direct_child_pids(), git_isolation_layout(), _git_output(), host_command(), isolation_prefix() (+15 more)

### Community 103 - "finalization.py"
Cohesion: 0.09
Nodes (35): _derive_outcome(), finalize_run(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting., _summarize_coverage(), _summarize_remediation(), _summarize_tickets_findings_cleanup() (+27 more)

### Community 104 - "merge_run"
Cohesion: 0.35
Nodes (10): evidence_dimension(), _merge_coverage(), _merge_findings(), _merge_handoff_content(), merge_run(), _probable_duplicates(), Any, merge_referral_candidates() (+2 more)

### Community 105 - "host_executor.py"
Cohesion: 0.13
Nodes (23): next_attachment_lease_sequence(), Return the active claim generation and its next append-only lease sequence., host_worker_digest(), lead_host_input(), Any, Path, Lead-only CDP authority is derived from real host observations and process…, AgentBrowserHost (+15 more)

### Community 106 - "performance.py"
Cohesion: 0.06
Nodes (73): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+65 more)

### Community 107 - "persistence.py"
Cohesion: 0.35
Nodes (11): browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path, Immutable persistence boundary for browser-call before/after sidecars., Return the canonical, lineage-scoped path for one call sidecar. (+3 more)

### Community 108 - "BrowserFixture"
Cohesion: 0.20
Nodes (13): author(), main(), Path, Path, reuse_summary(), fixture_plan(), now(), RealExecutionSimplificationTests (+5 more)

### Community 109 - "planning/templates.py"
Cohesion: 0.13
Nodes (24): case_operations(), operation(), prepare(), Synthetic inputs for live trials; only the shipped harness produces receipts., Bootstrap real reducer authority up to the first browser assignment., unverified_template(), build_handoff_template(), _capture_index_template() (+16 more)

### Community 110 - "cms_plan_fixture"
Cohesion: 0.18
Nodes (5): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, passing_cms_handoff(), profile_plan()

### Community 111 - "run_process"
Cohesion: 0.15
Nodes (14): _cleanup_tracked_processes(), cleanup_trial_processes(), confirm_trial_cleanup(), launch_tracked_process(), Popen, Fast-path ancestry tracker; Seatbelt fingerprinting is authoritative., Arm trusted descendant tracking before any evaluated code can run., Portable fallback for unit probes that do not run under Seatbelt. (+6 more)

### Community 112 - "rendering.py"
Cohesion: 0.24
Nodes (16): Provider-independent draft readiness; delivery never controls QA results., display_json_value(), _fix_source(), md_bullets(), md_escape(), md_numbered(), Any, Provider-safe Markdown ticket rendering. (+8 more)

### Community 113 - "run_host_version_preflight"
Cohesion: 0.20
Nodes (8): child_environment(), FingerprintCleanupError, CompletedProcess, Keep host authentication; local fixture runs do not need tracker secrets., The runner could not prove teardown of a fingerprinted launch., Run a fingerprinted host probe and always prove descendant teardown., redact_text(), run_host_version_preflight()

### Community 115 - "digest"
Cohesion: 0.09
Nodes (39): project_cms_contract(), digest(), _assignment_for_case(), _execution_queue(), memory_effect_for_binding(), Any, Canonical structural effects for specialist memory bindings., Derive the only currently supported specialist plan effect. Delivery alone… (+31 more)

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
Cohesion: 0.21
Nodes (7): BrowserFixture, grade(), Grade already-validated native state against independently observed effects., run_trial(), runtime_blocker(), EvaluationFixtureTests, The evaluation oracle records real input and derives its browser source.

### Community 123 - "compile_reuse_input"
Cohesion: 0.24
Nodes (5): compile_reuse_input(), Bind exact path parameters; never rewrite selectors, assertions or effects., Resolve whole workflows or individual steps; leave all coverage untouched., _route_bind(), WorkflowReuseTests

### Community 124 - "learning_commands.py"
Cohesion: 0.14
Nodes (38): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+30 more)

### Community 126 - "test_observations_action_handoff.py"
Cohesion: 0.07
Nodes (46): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_log() (+38 more)

### Community 129 - "CompanionIntegrityTests"
Cohesion: 0.22
Nodes (3): CompanionIntegrityTests, CompletedProcess, Behavioral checks for companion integrity validation without launching browsers.

### Community 130 - "materialize_cli_peer_run"
Cohesion: 0.51
Nodes (4): learning_session(), materialize_cli_peer_run(), OrchestrationKnowledgeGateCliTests, Path

### Community 131 - "HostFailure"
Cohesion: 0.38
Nodes (4): HostFailure, RuntimeError, A host failure never authorizes replay of an already-started operation., ControlledDiscoveryHost

### Community 133 - "run_next_delivery.py"
Cohesion: 0.35
Nodes (17): command_action(), input_action(), ledger_flags(), _load_review_selection(), Any, Authority, Path, Deterministic ticket preparation and delivery stages for ``run-next``. (+9 more)

### Community 137 - "validate_plan"
Cohesion: 0.11
Nodes (55): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+47 more)

### Community 144 - "browser_fixture.mjs"
Cohesion: 0.40
Nodes (4): interactions, lines, requests, server

### Community 147 - "plan_fixture"
Cohesion: 0.10
Nodes (12): _bind_workflow_sources(), plan_fixture(), Bind workflow source descriptors into the sealed intake authority., affected_targets(), install_open_intake(), intake_question(), IntakeContractTests, capability_block() (+4 more)

### Community 161 - "build_parser"
Cohesion: 0.19
Nodes (20): ArgumentParser, _add_action_authority_arguments(), _add_action_parsers(), add_common_input(), _add_finalization_authority_arguments(), add_github_parsers(), add_jira_parsers(), _add_ledger_arguments() (+12 more)

### Community 162 - "validate_pr_body.cjs"
Cohesion: 0.39
Nodes (8): fs, main(), readableText(), REQUIRED_CHECKS, REQUIRED_SECTIONS, sections(), validatePullRequestBody(), withoutComments()

### Community 166 - "semantic-release-notes.cjs"
Cohesion: 0.46
Nodes (7): classify(), clean(), compareText(), generateNotes(), GROUPS, plural(), renderEntry()

### Community 169 - "WorkerTurnController"
Cohesion: 0.17
Nodes (12): assignment_lane_authority_digest(), Any, Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., One durable browser binding used by an assignment-local action loop., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local. (+4 more)

## Knowledge Gaps
- **157 isolated node(s):** `{ releaseRules }`, `lines`, `interactions`, `requests`, `server` (+152 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `HarnessError`, `seal_artifact`, `stage_screenshots`, `expect_object`, `run_next_delivery.py`, `verify_artifact_seal`, `validate_plan`, `expect_digest`, `cli/__init__.py`, `catalog.py`, `jira_fixture`, `core.py`, `orchestration/__init__.py`, `document_digest`, `orchestration_commands.py`, `run_next_authority.py`, `mapper_execution.py`, `test_orchestration_contract.py`, `expect_id_list`, `candidates.py`, `browser_state_commands.py`, `github_attachments.py`, `run_next_preplan.py`, `test_worker_turn.py`, `worker_turn.py`, `browser.py`, `schedule_ready_assignments`, `storage.py`, `validate_orchestration_state`, `run_next.py`, `console.py`, `feedback.py`, `memory_commands.py`, `summary.py`, `diagnose_memory`, `run_next_remediation.py`, `feedback_comparison.py`, `model_policy.py`, `ticket_action.py`, `browser_bindings.py`, `expect_enum`, `start_browser_call`, `validate_orchestration_summary`, `manifest_build.py`, `finalization.py`, `merge_run`, `host_executor.py`, `performance.py`, `persistence.py`, `digest`, `build_run_next_batch`, `assert_session_cleanup`, `compile_reuse_input`, `learning_commands.py`, `test_observations_action_handoff.py`?**
  _High betweenness centrality (0.161) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `seal_artifact`, `write_json`, `verify_artifact_seal`, `validate_plan`, `expect_digest`, `cli/__init__.py`, `build_agent_identity`, `core.py`, `timestamp_value`, `document_digest`, `MemoryStore`, `orchestration_commands.py`, `run_next_authority.py`, `mapper_execution.py`, `test_orchestration_contract.py`, `OrchestrationStore`, `WorkerTurnController`, `github_attachments.py`, `fail`, `JiraApi`, `worker_turn.py`, `canonical_json`, `storage.py`, `validate_orchestration_state`, `finalization_learning.py`, `refresh_plan_intake`, `feedback.py`, `memory_commands.py`, `summary.py`, `diagnose_memory`, `JiraUploadRecoveryTests`, `Any`, `run_next_remediation.py`, `BrowserCapabilityCache`, `model_policy.py`, `browser_bindings.py`, `expect_enum`, `MemorySanitizationCacheTests`, `qa_harness.py`, `run_cli`, `manifest_build.py`, `test_jira_api_upload.py`, `run_skill_evals.py`, `finalization.py`, `merge_run`, `host_executor.py`, `performance.py`, `planning/templates.py`, `run_process`, `run_host_version_preflight`, `digest`, `build_run_next_batch`, `assert_session_cleanup`, `run_trial`, `learning_commands.py`, `CompanionHostContractsTests`, `test_observations_action_handoff.py`, `.initialize`?**
  _High betweenness centrality (0.084) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `HarnessError`, `CaptureLocatorBindingTests`, `handoff_fixture`, `write_json`, `initialize_run_for_plan`, `build_agent_identity`, `jira_fixture`, `mapper_execution.py`, `memory_run_finalization_fixtures.py`, `PlaywrightCaptureTests`, `storage.py`, `refresh_plan_intake`, `learning_loop_e2e_fixtures.py`, `._authority`, `feedback_comparison.py`, `HarnessContractTests`, `materialize_completed_run`, `start_browser_call`, `qa_harness.py`, `run_cli`, `BrowserFixture`, `cms_plan_fixture`, `digest`, `GitHubScreenshotsTests`, `test_observations_action_handoff.py`, `.initialize`?**
  _High betweenness centrality (0.058) - this node is a cross-community bridge._
- **Are the 47 inferred relationships involving `HarnessError` (e.g. with `BrowserFixture` and `FingerprintCleanupError`) actually correct?**
  _`HarnessError` has 47 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `lines`, `interactions` to the rest of the system?**
  _157 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12462189957652753 - nodes in this community are weakly interconnected._
- **Should `HarnessError` be split into smaller, more focused modules?**
  _Cohesion score 0.0992063492063492 - nodes in this community are weakly interconnected._