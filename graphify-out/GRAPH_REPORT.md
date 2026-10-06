# Graph Report - qa-team  (2026-10-06)

## Corpus Check
- 356 files · ~332,376 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4641 nodes · 20757 edges · 148 communities (128 shown, 20 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 547 edges (avg confidence: 0.62)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ec241f31`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- lifecycle.py
- configuration.py
- test_jira_attachments.py
- fail
- plan_fixture
- write_json
- document_digest
- initialize_run_for_plan
- SetupScriptTests
- planning/templates.py
- jira_format.py
- cli/__init__.py
- catalog.py
- feedback.py
- on-merge-sync.cjs
- jira_fixture
- expect_list
- audit-plan-candidates.cjs
- playwright_capture.mjs
- read_native
- lanes.py
- peer.py
- MemoryStore
- has_secret
- run_next_authority.py
- plans.cjs
- wiki-graph.cjs
- mapper_discovery.py
- orchestration/__init__.py
- archive-plan.cjs
- viewer.js
- routing.cjs
- validate_memory_artifact
- OrchestrationStore
- common.cjs
- candidates.py
- scripts
- PlaywrightHostTests
- _completed_authority
- browser_state_commands.py
- github_attachments.py
- load_mapper_packet_authority
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- capture.py
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- worker_turn.py
- test_jira_api_upload.py
- BrowserBindingStore
- build_parser
- run_finalization.py
- RetestCaptureBindingTests
- orchestration/workflow.py
- setup.sh
- package.json
- referrals.py
- validate_orchestration_state
- run_next.py
- HarnessError
- DeliveryGateTests
- test_memory_cli.py
- routing.js
- validate_package
- learning_loop_e2e_fixtures.py
- playwright_host.mjs
- storage.py
- canonical_json
- memory_commands.py
- execution/__init__.py
- action_review.py
- seal_artifact
- ._authority
- JiraUploadRecoveryTests
- expect_object
- run_next_remediation.py
- passing_handoff
- orchestration_commands.py
- test_model_policy.py
- intake_question
- scan_fixture
- build_run_next_action
- ActionSelectionRemediationTests
- expect_keys
- @commitlint/config-conventional
- materialize_completed_run
- qa_harness_lib/constants.py
- MemorySanitizationCacheTests
- start_browser_call
- FixtureHandler
- run_cli
- SkillEvaluationTests
- CompanionHostTests
- doctor_retention.py
- manifest_build.py
- reconcile-merges.cjs
- refresh_plan_intake
- schedule_ready_assignments
- test_skill_evals.py
- _process_record
- finalize_run
- project_companions
- host_executor.py
- performance_summary.py
- persistence.py
- BrowserFixture
- run_skill_evals.py
- cms_plan_fixture
- run_process
- rendering.py
- test_run_next_delivery_tail.py
- run_next_bootstrap.py
- build_ticket_action
- GitHubScreenshotsTests
- SecretScanCacheTests
- build_run_next_batch
- assert_session_cleanup
- refresh-issue-state.cjs
- run_trial
- compile_reuse_input
- learning_commands.py
- test_observations_action_handoff.py
- .initialize
- doctor.py
- CompanionIntegrityTests
- materialize_cli_peer_run
- CaptureLocatorBindingTests
- run_next_delivery.py
- record_binding.py
- test_performance_benchmark.py
- validate_plan
- performance.py
- browser_fixture.mjs
- ModelRoutingContractTests
- benchmark.py
- authenticated-session.sh
- capture-workflow.sh
- form-automation.sh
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

## Communities (148 total, 20 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.12
Nodes (52): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), _execute_browser_queue() (+44 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.13
Nodes (41): _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session(), _persist_immutable() (+33 more)

### Community 2 - "configuration.py"
Cohesion: 0.19
Nodes (27): build_learning_session(), build_memory_configuration(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration(), memory_configuration_path() (+19 more)

### Community 3 - "test_jira_attachments.py"
Cohesion: 0.10
Nodes (28): Ticket targets, validation, rendering, and tracking internals., attachment_name(), evidence_description(), main(), Any, Path, No match permits an initial upload; an uncertain upload always requires a new…, Append deterministic filename/caption bullets without changing other rich nodes. (+20 more)

### Community 4 - "fail"
Cohesion: 0.07
Nodes (60): validate_cms_case(), expect_id_list(), fail(), validate_expectation_source(), _validate_after_shape(), _validate_executor_identity(), _claim_requested_event(), _completed_dependency_release_sequence() (+52 more)

### Community 5 - "plan_fixture"
Cohesion: 0.04
Nodes (47): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, Real Lead CDP fallback: compiled intent through executed browser proof and…, _bind_workflow_sources(), cms_publish_trace_fixture(), plan_fixture(), Bind workflow source descriptors into the sealed intake authority. (+39 more)

### Community 6 - "write_json"
Cohesion: 0.10
Nodes (26): console_observations_fixture(), ConsoleObservationContractTests, KnownConsoleNoiseLifecycleTests, Path, MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), materialize_canonical_learning_run() (+18 more)

### Community 7 - "document_digest"
Cohesion: 0.06
Nodes (116): Canonical classifier authority loading for peer-wave reducers., canonical_text(), document_digest(), expect_digest(), verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., Bind a process-local validation result to sealed bytes and exact context. (+108 more)

### Community 8 - "initialize_run_for_plan"
Cohesion: 0.14
Nodes (17): materialize_mapper_discovery(), disabled_run(), MapperMemoryReceiptTests, cli_json_bytes(), enable_learning_workspace(), initialize_run_for_plan(), MemoryCliSurfaceTests, Any (+9 more)

### Community 9 - "SetupScriptTests"
Cohesion: 0.13
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "planning/templates.py"
Cohesion: 0.14
Nodes (19): build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document., build_intake_template(), Return a sealed, author-editable intake starting shape., build_plan_input_template(), build_plan_template() (+11 more)

### Community 11 - "jira_format.py"
Cohesion: 0.25
Nodes (21): _blocks(), document(), heading(), _inline(), items(), labeled_items(), main(), markdown() (+13 more)

### Community 12 - "cli/__init__.py"
Cohesion: 0.21
Nodes (16): advance_run(), _local_arguments(), Any, Path, Amortize CLI startup across canonical, local Lead bookkeeping commands. Every…, Allow only native-emitted local commands, with all paths in this run., dispatch(), main() (+8 more)

### Community 13 - "catalog.py"
Cohesion: 0.15
Nodes (33): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+25 more)

### Community 14 - "feedback.py"
Cohesion: 0.10
Nodes (38): memory_delivery_bindings(), memory_delivery_receipts_digest(), packet_rows(), Any, Deterministic specialist memory delivery projection and validation., Normalize the persisted specialist packet set without inventing rows., Validate one specialist's normalized, byte-bounded memory envelope., Return the exact structured bindings physically carried by packet bytes. (+30 more)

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
Cohesion: 0.16
Nodes (6): Resolve exported, complete connector metadata without making network calls., resolve_jira_target(), JiraFormattingTests, jira_fixture(), jira_metadata(), JiraTicketTests

### Community 17 - "expect_list"
Cohesion: 0.07
Nodes (65): derive_checkpoint_disposition(), derive_disposition(), evidence_dimension(), expect_int(), expect_list(), finding_key(), summarize_checkpoints(), unique_sorted() (+57 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "read_native"
Cohesion: 0.17
Nodes (10): load_stop(), packet_context(), read_native(), round_path(), execute_round(), prepare_resource(), Path, submit_draft() (+2 more)

### Community 21 - "lanes.py"
Cohesion: 0.10
Nodes (33): assignment_lane_authority_projection(), _assignment_rows(), build_assignment_lanes(), _optional_digest(), _optional_stable_id(), Any, Per-assignment orchestration lanes and deterministic ready-set scheduling., Create one pristine, digest-addressed lane per assignment. (+25 more)

### Community 22 - "peer.py"
Cohesion: 0.12
Nodes (34): Verify specialist proof against the exact handoff and current authority., validate_handoff_validation_receipt(), _active_session(), _checkpoint_action(), _checkpoint_action(), _classified_event(), _console_events(), _execution_evidence() (+26 more)

### Community 23 - "MemoryStore"
Cohesion: 0.12
Nodes (21): validate_memory_catalog(), _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition. (+13 more)

### Community 24 - "has_secret"
Cohesion: 0.11
Nodes (44): has_secret(), validate_top(), Run completion, orchestration, cleanup, and verdict reporting., _summarize_remediation(), build_model_retry(), Any, Current model routing and bounded runtime-attempt contracts. These records…, Do not convert a requested model or desktop declaration into observation. (+36 more)

### Community 25 - "run_next_authority.py"
Cohesion: 0.18
Nodes (26): build_peer_insights(), Build one sealed peer projection for an unstarted later-wave assignment., attachment_lease_receipt_path(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer(), handoffs_by_assignment() (+18 more)

### Community 26 - "plans.cjs"
Cohesion: 0.12
Nodes (28): fromArgs(), { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, digest() (+20 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.13
Nodes (25): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, atomicWrite(), slash() (+17 more)

### Community 28 - "mapper_discovery.py"
Cohesion: 0.19
Nodes (32): apply_mapper_draft(), Any, Native resource sealing and deterministic application of worker Mapper drafts., validate_discovery_resource_command(), _has_unredacted_credential_field(), Reject residual credential-bearing structures at the persistence boundary., allowed_destinations(), build_actions() (+24 more)

### Community 29 - "orchestration/__init__.py"
Cohesion: 0.05
Nodes (53): derive_independent_verdicts(), Any, Independent product, QA-orchestration, and completion verdict projection., Add one deterministic finalization blocker without weakening validation., Add deterministic finalization blockers without collapsing their domains., Project canonical ledger rows into the orchestration verdict reducer., with_orchestration_blocker(), with_orchestration_blockers() (+45 more)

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
Cohesion: 0.14
Nodes (35): Validate exactly one canonical public memory artifact kind., _remember_validated_artifact(), validate_memory_artifact(), build_memory_review_queue(), Bind review-required held outcomes to exact post-promotion authority., build_learning_report(), build_memory_review_receipt(), _candidate_index() (+27 more)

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
Cohesion: 0.16
Nodes (3): PlaywrightHost, Default pinned Playwright executor., PlaywrightHostTests

### Community 39 - "_completed_authority"
Cohesion: 0.10
Nodes (25): build_memory_feedback(), Derive every feedback field from persisted delivery and run authority., build_learning_trace(), build_persisted_learning_trace(), _fixed_target(), load_persisted_mapper_validation(), project_target_agents(), Any (+17 more)

### Community 40 - "browser_state_commands.py"
Cohesion: 0.32
Nodes (21): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+13 more)

### Community 41 - "github_attachments.py"
Cohesion: 0.19
Nodes (23): append_screenshots(), image_receipts(), image_reference(), marker(), Any, Path, Exact GitHub screenshot references, staging, and saved-body receipts., saved_assets() (+15 more)

### Community 42 - "load_mapper_packet_authority"
Cohesion: 0.19
Nodes (20): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), build_mapper_result() (+12 more)

### Community 43 - ".make_repo"
Cohesion: 0.30
Nodes (6): clean_git_environment(), HuskyHookParityTests, make_executable(), PrePushHookTests, CompletedProcess, Path

### Community 44 - "check-release-commit.selftest.cjs"
Cohesion: 0.17
Nodes (14): { releaseRules }, git(), releaseCommits(), { analyzeCommits }, analyzedRelease(), assert, { classifyCommit, releaseRules }, main() (+6 more)

### Community 45 - "devDependencies"
Cohesion: 0.10
Nodes (21): agent-browser, @commitlint/cli, husky, devDependencies, agent-browser, @commitlint/cli, husky, @playwright/test (+13 more)

### Community 46 - "capture.py"
Cohesion: 0.23
Nodes (20): canonical_http_origin(), CaptureTargetBinding, Any, Path, Playwright capture, evidence, and finding identity validation., Exact build and origin authority for one capture phase., Return a deterministic http(s) origin or fail closed., _resolve_capture_binding() (+12 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.32
Nodes (4): node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "worker_turn.py"
Cohesion: 0.08
Nodes (30): Barrier, append_browser_binding_attestation(), append_browser_binding_revocation(), Append one exact open/resume attestation to durable binding history., Close one exact active binding with a confirmed provider revocation., validate_browser_binding_records(), assignment_lane_authority_digest(), Locked compare-and-swap storage for the authoritative orchestration snapshot. (+22 more)

### Community 50 - "test_jira_api_upload.py"
Cohesion: 0.11
Nodes (24): issue_destination(), JiraApi, JiraApiError, NoRedirect, numeric_id(), Any, Exception, QA-owned Jira Cloud attachment client; credentials stay in environment and… (+16 more)

### Community 51 - "BrowserBindingStore"
Cohesion: 0.09
Nodes (18): Protocol, BrowserBindingStore, Any, Path, PathLike, Immutable, non-secret materialization of provider binding receipts., BrowserBindingAdapter, BrowserCapabilityCache (+10 more)

### Community 52 - "build_parser"
Cohesion: 0.31
Nodes (18): ArgumentParser, _add_action_authority_arguments(), _add_action_parsers(), add_common_input(), _add_finalization_authority_arguments(), add_github_parsers(), add_jira_parsers(), _add_ledger_arguments() (+10 more)

### Community 53 - "run_finalization.py"
Cohesion: 0.08
Nodes (54): build_console_annotations(), build_peer_insights(), Load the peer-wave reducer lazily to avoid planning import cycles., Load the console reducer lazily to avoid planning import cycles., Load the console validator lazily to avoid planning import cycles., validate_console_annotations(), _artifact_path(), _encoded_json() (+46 more)

### Community 55 - "orchestration/workflow.py"
Cohesion: 0.08
Nodes (49): append_browser_attachment_lease(), _assignment_map(), attachment_lease_status(), _build_lease(), _current_context(), _expected_executor(), next_attachment_lease_sequence(), Any (+41 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.17
Nodes (11): description, engines, node, name, packageManager, pnpm, ignoredBuiltDependencies, private (+3 more)

### Community 58 - "referrals.py"
Cohesion: 0.14
Nodes (26): _merge_handoff_content(), merge_run(), _probable_duplicates(), Any, Validate and rederive a ledger from its immutable authority inputs., validate_canonical_ledger(), _validate_triage(), _child_metadata() (+18 more)

### Community 59 - "validate_orchestration_state"
Cohesion: 0.17
Nodes (25): bind_browser_session_alias(), Any, Append one proven executor-local alias to a stable browser identity., Validate and rederive a sealed bootstrap decision., Rebind a persisted decision to its observation and orchestration setup., validate_browser_bootstrap_authority(), validate_browser_bootstrap_decision(), _deferred_recovery_assignment_ids() (+17 more)

### Community 60 - "run_next.py"
Cohesion: 0.25
Nodes (19): AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., _advance_referrals(), _all_handoff_authority(), _console_annotation_action(), command_argv(), _feedback_action(), _finalization_argv() (+11 more)

### Community 61 - "HarnessError"
Cohesion: 0.14
Nodes (31): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+23 more)

### Community 62 - "DeliveryGateTests"
Cohesion: 0.16
Nodes (8): collect(), layer(), main(), Path, Partition one stable flat suite without overlap or omission., shard(), DeliveryGateTests, TestSuite

### Community 63 - "test_memory_cli.py"
Cohesion: 0.05
Nodes (64): seal_browser_binding_revocation(), attachment_lease_observation(), attest_fixture_browser_binding(), bootstrap_decision(), bootstrap_decision_for_setup(), bootstrap_observation(), browser_binding_attestation(), browser_binding_revocation() (+56 more)

### Community 65 - "validate_package"
Cohesion: 0.08
Nodes (29): AST, AsyncFunctionDef, FunctionDef, ImportFrom, main(), Path, Validate the standalone formatter's vendored source and provenance., verify_formatter() (+21 more)

### Community 66 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.16
Nodes (27): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+19 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.06
Nodes (53): AgentBrowserDriver, exec, executable, packagePath, require, actions, CREDENTIAL_FIELD_REFERENCE, CREDENTIAL_NAME (+45 more)

### Community 68 - "storage.py"
Cohesion: 0.20
Nodes (18): build_reference_set_paths(), build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path, Version-neutral on-disk layout for QA run artifacts. (+10 more)

### Community 69 - "canonical_json"
Cohesion: 0.06
Nodes (68): canonical_json(), digest(), merge_referral_candidates(), Any, Namespaced specialist findings retain source evidence and join ordinary Lead…, project_memory_delivery(), Project one assignment's compact, binding-aware memory envelope., _assignment_for_case() (+60 more)

### Community 70 - "memory_commands.py"
Cohesion: 0.12
Nodes (43): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor() (+35 more)

### Community 72 - "action_review.py"
Cohesion: 0.13
Nodes (33): Public API for the browser-QA harness., build_action_selection_from_input(), build_developer_action_review(), build_intake_action_selection(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections. (+25 more)

### Community 74 - "seal_artifact"
Cohesion: 0.13
Nodes (16): seal_artifact(), diagnose_memory(), Produce sealed, actionable health for project and optional run memory., MemoryDoctorAuthorityV2Tests, MemoryPersistedRecallGateTests, Path, _read(), _approval() (+8 more)

### Community 77 - "expect_object"
Cohesion: 0.11
Nodes (63): _jira_verify(), expect_object(), expect_shell_safe_argument(), expect_string(), expect_string_list(), expect_url(), Reject strings that execute or escape when a downstream CLI uses double quotes., required_provider_fields() (+55 more)

### Community 78 - "run_next_remediation.py"
Cohesion: 0.39
Nodes (18): _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target(), _pr_manifest_gate() (+10 more)

### Community 79 - "passing_handoff"
Cohesion: 0.21
Nodes (22): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+14 more)

### Community 80 - "orchestration_commands.py"
Cohesion: 0.22
Nodes (24): agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run() (+16 more)

### Community 81 - "test_model_policy.py"
Cohesion: 0.35
Nodes (5): build_model_policy(), model_for_role(), ModelPolicyTests, Current policy, provenance boundaries, and bounded retry behavior., retry_input()

### Community 82 - "intake_question"
Cohesion: 0.26
Nodes (4): affected_targets(), install_open_intake(), intake_question(), IntakeContractTests

### Community 83 - "scan_fixture"
Cohesion: 0.07
Nodes (4): scan_fixture(), HarnessContractFinalizationTests, HarnessMergeTicketingTests, HarnessTicketProviderTests

### Community 84 - "build_run_next_action"
Cohesion: 0.17
Nodes (36): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., discovery_action(), Path, Pre-plan discovery action selection; no assignment lane or browser lease., authority_row() (+28 more)

### Community 86 - "expect_keys"
Cohesion: 0.06
Nodes (103): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), build_assignment_identity(), canonical_ticket_target(), expect_bool(), expect_enum() (+95 more)

### Community 88 - "materialize_completed_run"
Cohesion: 0.15
Nodes (22): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation. (+14 more)

### Community 89 - "qa_harness_lib/constants.py"
Cohesion: 0.26
Nodes (15): _load_skill_version(), Stable schema, status, routing, and safety constants., Read the installable skill version from its single package authority., _intake_required(), _load_mapper_packet(), _load_mapper_recall(), _mapper_generation_required(), _mapper_validation_argv() (+7 more)

### Community 91 - "start_browser_call"
Cohesion: 0.10
Nodes (23): complete_browser_call(), Any, Close the current call and bind the result to its fenced executor., _seal_state(), advance_browser_claim(), build_initial_orchestration_state(), Any, Build the first canonical state from generated packets and real tab coordinates. (+15 more)

### Community 93 - "run_cli"
Cohesion: 0.08
Nodes (17): attachment_lease_input_path(), Path, Project the canonical append-only input path for the next live-tab probe., Path, allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination() (+9 more)

### Community 94 - "SkillEvaluationTests"
Cohesion: 0.12
Nodes (3): aggregate(), load_cases(), SkillEvaluationTests

### Community 95 - "CompanionHostTests"
Cohesion: 0.36
Nodes (3): CompanionHostTests, operation(), Real alternate execution, exact diagnostic targeting, and run-local recovery.

### Community 96 - "doctor_retention.py"
Cohesion: 0.43
Nodes (16): _check(), _console_authority(), diagnose_retention(), _exists(), _output_state(), Any, Path, Artifact-derived retention and review state for ``memory-doctor``. (+8 more)

### Community 97 - "manifest_build.py"
Cohesion: 0.33
Nodes (15): cms_legacy_finding_identity(), tracking_key(), finding_screenshots(), render_jira_fields(), build_manifest(), _build_manifest_entry(), _draft_match_gate(), _draft_ticket_operation() (+7 more)

### Community 98 - "reconcile-merges.cjs"
Cohesion: 0.18
Nodes (17): remoteSlug(), collectPulls(), copyWikiForDryRun(), { execFileSync }, flattenPages(), fs, githubRequest(), isWikiBotPull() (+9 more)

### Community 99 - "refresh_plan_intake"
Cohesion: 0.05
Nodes (12): Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), lead_context(), materialize_lead_run(), Path, Small fixtures for the Lead-only attachment-lease execution path., AssignmentCompilerTests, Compiled assignments preserve expertise/independence without risk-based waits. (+4 more)

### Community 100 - "schedule_ready_assignments"
Cohesion: 0.14
Nodes (11): _allocation_map(), derive_assignment_execution_modes(), derive_specialist_capacity(), Any, Global-CAS scheduling for deterministic, conflict-free assignment lanes., Reserve one deterministic maximal independent set in a snapshot copy. The…, Derive a mode independently for every pending assignment. A retained bootstrap…, Return the sealed effective specialist capacity for this bootstrap. The current… (+3 more)

### Community 101 - "test_skill_evals.py"
Cohesion: 0.14
Nodes (28): child_environment(), cleanup_fingerprinted_processes(), _fingerprint_decisions(), FingerprintCleanupError, _fingerprinted_processes(), _freeze_fingerprint(), ProcessIdentity, ProcessRecord (+20 more)

### Community 102 - "_process_record"
Cohesion: 0.18
Nodes (16): _create_git_object_probe(), create_sandbox_fingerprint(), git_isolation_layout(), _git_output(), isolation_prefix(), _ProcBSDInfo, _process_record(), Path (+8 more)

### Community 103 - "finalize_run"
Cohesion: 0.06
Nodes (48): _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents(), _derive_outcome(), finalize_run() (+40 more)

### Community 104 - "project_companions"
Cohesion: 0.22
Nodes (4): project_companions(), Any, Include explicit scoped expertise and tools needed by selected operations., CompanionContractTests

### Community 105 - "host_executor.py"
Cohesion: 0.08
Nodes (27): seal_browser_binding_attestation(), host_worker_digest(), lead_host_input(), Any, Path, Lead-only CDP authority is derived from real host observations and process…, AgentBrowserHost, BrowserHost (+19 more)

### Community 106 - "performance_summary.py"
Cohesion: 0.26
Nodes (20): _assignment_concurrency(), _coordination_rates(), _critical_path(), _delegation_wait(), _distribution(), _execution_mode(), _observed_envelope(), _overlap_metrics() (+12 more)

### Community 107 - "persistence.py"
Cohesion: 0.35
Nodes (11): browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path, Immutable persistence boundary for browser-call before/after sidecars., Return the canonical, lineage-scoped path for one call sidecar. (+3 more)

### Community 108 - "BrowserFixture"
Cohesion: 0.15
Nodes (16): author(), main(), Path, Path, reuse_summary(), discover_browser_workflows(), prepare_browser_run(), Local real Chromium discovery with controlled schema-bound drafts; no provider. (+8 more)

### Community 109 - "run_skill_evals.py"
Cohesion: 0.13
Nodes (21): case_operations(), operation(), prepare(), Synthetic inputs for live trials; only the shipped harness produces receipts., Bootstrap real reducer authority up to the first browser assignment., affected_skills(), _bounded_pid_list(), _darwin_libproc() (+13 more)

### Community 110 - "cms_plan_fixture"
Cohesion: 0.17
Nodes (4): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, profile_plan()

### Community 111 - "run_process"
Cohesion: 0.15
Nodes (14): _cleanup_tracked_processes(), cleanup_trial_processes(), confirm_trial_cleanup(), launch_tracked_process(), Popen, Fast-path ancestry tracker; Seatbelt fingerprinting is authoritative., Arm trusted descendant tracking before any evaluated code can run., Portable fallback for unit probes that do not run under Seatbelt. (+6 more)

### Community 112 - "rendering.py"
Cohesion: 0.13
Nodes (22): jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract., Provider-independent draft readiness; delivery never controls QA results., display_json_value(), _fix_source(), md_bullets() (+14 more)

### Community 113 - "test_run_next_delivery_tail.py"
Cohesion: 0.41
Nodes (8): _failed_handoff(), _fixed_handoff(), _ledger(), Path, _run_directory(), RunNextDeliveryTailTests, _selection(), _ticket_results()

### Community 114 - "run_next_bootstrap.py"
Cohesion: 0.42
Nodes (8): orchestration_start_action(), _preflight_command(), _present(), Any, Path, Deterministic pre-orchestration bootstrap actions for ``run-next``., Return the one exact setup, preflight, or initialization action., _setup_input_action()

### Community 115 - "build_ticket_action"
Cohesion: 0.43
Nodes (7): build_ticket_action(), _effective_provider_operation(), _provider_payload(), Any, Build deterministic current-authority proof before a provider call., Rederive one preflight and reject skipped, stale, or substituted bytes., validate_ticket_action()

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
Cohesion: 0.23
Nodes (6): BrowserFixture, host_command(), run_trial(), runtime_blocker(), EvaluationFixtureTests, The evaluation oracle records real input and derives its browser source.

### Community 123 - "compile_reuse_input"
Cohesion: 0.27
Nodes (3): compile_reuse_input(), Resolve whole workflows or individual steps; leave all coverage untouched., WorkflowReuseTests

### Community 124 - "learning_commands.py"
Cohesion: 0.12
Nodes (40): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+32 more)

### Community 126 - "test_observations_action_handoff.py"
Cohesion: 0.09
Nodes (35): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_log() (+27 more)

### Community 128 - "doctor.py"
Cohesion: 0.52
Nodes (11): _canonical_read(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state(), _presence(), Any, Path (+3 more)

### Community 129 - "CompanionIntegrityTests"
Cohesion: 0.22
Nodes (3): CompanionIntegrityTests, CompletedProcess, Behavioral checks for companion integrity validation without launching browsers.

### Community 130 - "materialize_cli_peer_run"
Cohesion: 0.51
Nodes (4): learning_session(), materialize_cli_peer_run(), OrchestrationKnowledgeGateCliTests, Path

### Community 133 - "run_next_delivery.py"
Cohesion: 0.30
Nodes (19): build_scan_plan(), Any, command_action(), input_action(), ledger_flags(), _load_review_selection(), Any, Authority (+11 more)

### Community 134 - "record_binding.py"
Cohesion: 0.38
Nodes (11): _binding_case_selectors(), _binding_console_safe(), _binding_overlap(), _binding_payload(), _binding_project_match(), _binding_score(), _binding_variant_compatible(), project_memory_selection() (+3 more)

### Community 136 - "test_performance_benchmark.py"
Cohesion: 0.22
Nodes (9): benchmark_plan(), benchmark_spans(), multi_role_spans(), pair_fixture(), PerformanceBenchmarkTests, single_role_spans(), PerformanceTelemetryTests, Path (+1 more)

### Community 137 - "validate_plan"
Cohesion: 0.12
Nodes (47): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+39 more)

### Community 139 - "performance.py"
Cohesion: 0.17
Nodes (20): build_performance_span(), _expect_number(), _expect_rfc3339(), load_performance_spans(), measure_performance_span(), performance_span_path(), _prepare_spans_dir(), Path (+12 more)

### Community 144 - "browser_fixture.mjs"
Cohesion: 0.40
Nodes (4): interactions, lines, requests, server

### Community 147 - "ModelRoutingContractTests"
Cohesion: 0.21
Nodes (3): capability_block(), escalate_first_assignment(), ModelRoutingContractTests

### Community 149 - "benchmark.py"
Cohesion: 0.29
Nodes (17): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+9 more)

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
- **20 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `doctor.py`, `lifecycle.py`, `test_jira_attachments.py`, `run_next_delivery.py`, `document_digest`, `validate_plan`, `performance.py`, `cli/__init__.py`, `catalog.py`, `feedback.py`, `jira_fixture`, `expect_list`, `read_native`, `benchmark.py`, `peer.py`, `MemoryStore`, `has_secret`, `lanes.py`, `run_next_authority.py`, `mapper_discovery.py`, `orchestration/__init__.py`, `validate_memory_artifact`, `candidates.py`, `browser_state_commands.py`, `github_attachments.py`, `load_mapper_packet_authority`, `capture.py`, `worker_turn.py`, `orchestration/workflow.py`, `referrals.py`, `validate_orchestration_state`, `run_next.py`, `HarnessError`, `storage.py`, `canonical_json`, `action_review.py`, `expect_object`, `run_next_remediation.py`, `passing_handoff`, `orchestration_commands.py`, `build_run_next_action`, `expect_keys`, `qa_harness_lib/constants.py`, `start_browser_call`, `manifest_build.py`, `schedule_ready_assignments`, `finalize_run`, `host_executor.py`, `performance_summary.py`, `persistence.py`, `build_ticket_action`, `build_run_next_batch`, `assert_session_cleanup`, `compile_reuse_input`, `learning_commands.py`, `test_observations_action_handoff.py`?**
  _High betweenness centrality (0.147) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `doctor.py`, `configuration.py`, `lifecycle.py`, `fail`, `run_next_delivery.py`, `write_json`, `document_digest`, `test_performance_benchmark.py`, `validate_plan`, `planning/templates.py`, `performance.py`, `cli/__init__.py`, `feedback.py`, `expect_list`, `MemoryStore`, `has_secret`, `run_next_authority.py`, `mapper_discovery.py`, `orchestration/__init__.py`, `validate_memory_artifact`, `OrchestrationStore`, `_completed_authority`, `github_attachments.py`, `load_mapper_packet_authority`, `worker_turn.py`, `test_jira_api_upload.py`, `BrowserBindingStore`, `run_finalization.py`, `referrals.py`, `test_memory_cli.py`, `canonical_json`, `memory_commands.py`, `action_review.py`, `seal_artifact`, `JiraUploadRecoveryTests`, `expect_object`, `orchestration_commands.py`, `test_model_policy.py`, `expect_keys`, `MemorySanitizationCacheTests`, `run_cli`, `doctor_retention.py`, `refresh_plan_intake`, `test_skill_evals.py`, `_process_record`, `finalize_run`, `project_companions`, `host_executor.py`, `run_skill_evals.py`, `run_process`, `rendering.py`, `build_run_next_batch`, `assert_session_cleanup`, `run_trial`, `learning_commands.py`, `test_observations_action_handoff.py`, `.initialize`?**
  _High betweenness centrality (0.098) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `lifecycle.py`, `CaptureLocatorBindingTests`, `write_json`, `initialize_run_for_plan`, `jira_fixture`, `ModelRoutingContractTests`, `read_native`, `_completed_authority`, `github_attachments.py`, `PlaywrightCaptureTests`, `referrals.py`, `test_memory_cli.py`, `learning_loop_e2e_fixtures.py`, `canonical_json`, `._authority`, `passing_handoff`, `intake_question`, `materialize_completed_run`, `start_browser_call`, `run_cli`, `refresh_plan_intake`, `project_companions`, `BrowserFixture`, `cms_plan_fixture`, `test_run_next_delivery_tail.py`, `GitHubScreenshotsTests`, `compile_reuse_input`, `test_observations_action_handoff.py`, `.initialize`?**
  _High betweenness centrality (0.061) - this node is a cross-community bridge._
- **Are the 47 inferred relationships involving `HarnessError` (e.g. with `BrowserFixture` and `FingerprintCleanupError`) actually correct?**
  _`HarnessError` has 47 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `lines`, `interactions` to the rest of the system?**
  _157 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12467532467532468 - nodes in this community are weakly interconnected._
- **Should `lifecycle.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1276595744680851 - nodes in this community are weakly interconnected._