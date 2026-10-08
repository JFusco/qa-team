# Graph Report - qa-team  (2026-10-07)

## Corpus Check
- 361 files · ~335,027 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4664 nodes · 20874 edges · 151 communities (129 shown, 22 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 547 edges (avg confidence: 0.62)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a1a1174a`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- lifecycle.py
- configuration.py
- test_jira_api_upload.py
- fail
- plan_fixture
- write_json
- records.py
- single_run_next_action
- SetupScriptTests
- expect_keys
- jira_format.py
- cli/__init__.py
- catalog.py
- learning_summary.py
- on-merge-sync.cjs
- jira.py
- core.py
- audit-plan-candidates.cjs
- playwright_capture.mjs
- MapperDiscoveryTests
- orchestration/__init__.py
- peer.py
- MemoryStore
- finalization.py
- run_next_authority.py
- plans.cjs
- wiki-graph.cjs
- mapper_discovery.py
- test_orchestration_contract.py
- archive-plan.cjs
- viewer.js
- routing.cjs
- verify_artifact_seal
- OrchestrationStore
- common.cjs
- candidates.py
- scripts
- PlaywrightHostTests
- memory_run_finalization_fixtures.py
- orchestration_commands.py
- github_attachments.py
- mapper_execution.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- expect_string
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- test_worker_turn.py
- JiraApi
- browser_bindings.py
- browser.py
- run_finalization_artifacts.py
- RetestCaptureBindingTests
- orchestration/workflow.py
- setup.sh
- package.json
- intake.py
- validate_orchestration_state
- run_next.py
- HarnessError
- DeliveryGateTests
- refresh_plan_intake
- routing.js
- validate_package
- learning_loop_e2e_fixtures.py
- playwright_host.mjs
- storage.py
- document_digest
- seal_artifact
- execution/__init__.py
- action_review.py
- diagnose_memory
- ._authority
- JiraUploadRecoveryTests
- expect_object
- run_next_remediation.py
- feedback_comparison.py
- BrowserCapabilityCache
- has_secret
- build_agent_identity
- scan_fixture
- command_argv
- ActionSelectionRemediationTests
- bootstrap.py
- @commitlint/config-conventional
- materialize_completed_run
- expect_enum
- MemorySanitizationCacheTests
- start_browser_call
- FixtureHandler
- run_cli
- SkillEvaluationTests
- CompanionHostTests
- doctor_retention.py
- ledger.py
- reconcile-merges.cjs
- compile_plan_assignments
- HarnessSecurityFinalizationTests
- test_skill_evals.py
- _process_record
- build_result_handoff
- project_companions
- host_executor.py
- performance.py
- persistence.py
- reuse_summary
- run_skill_evals.py
- CmsCatalogAndPlanTests
- run_process
- rendering.py
- test_run_next_delivery_tail.py
- run_next_bootstrap.py
- planning/execution.py
- GitHubScreenshotsTests
- SecretScanCacheTests
- build_run_next_batch
- assert_session_cleanup
- refresh-issue-state.cjs
- run_trial
- plan_impact.py
- compile_reuse_input
- learning_commands.py
- CompanionHostContractsTests
- test_observations_action_handoff.py
- .initialize
- RunNextTailContractTests
- CompanionIntegrityTests
- materialize_cli_peer_run
- HostFailure
- CaptureLocatorBindingTests
- run_next_delivery.py
- CmsTraceAndCertificationTests
- test_performance_benchmark.py
- validate_plan
- test_performance_telemetry.py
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

## Communities (151 total, 22 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.10
Nodes (67): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), _execute_browser_queue() (+59 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.12
Nodes (46): agent_packets(), Write only isolated specialist packets into a validated stable run., _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall() (+38 more)

### Community 2 - "configuration.py"
Cohesion: 0.18
Nodes (28): build_learning_session(), build_memory_configuration(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration(), memory_configuration_path() (+20 more)

### Community 3 - "test_jira_api_upload.py"
Cohesion: 0.10
Nodes (31): Ticket targets, validation, rendering, and tracking internals., attachment_name(), evidence_description(), main(), Any, Path, No match permits an initial upload; an uncertain upload always requires a new…, Append deterministic filename/caption bullets without changing other rich nodes. (+23 more)

### Community 4 - "fail"
Cohesion: 0.08
Nodes (55): validate_cms_case(), expect_id_list(), fail(), validate_expectation_source(), validate_match(), _validate_fallback_request(), _claim_requested_event(), _completed_dependency_release_sequence() (+47 more)

### Community 5 - "plan_fixture"
Cohesion: 0.04
Nodes (47): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, deployment_identity(), Explicit synthetic deployment observations for native contract tests., _bind_workflow_sources(), cms_plan_fixture(), cms_publish_trace_fixture() (+39 more)

### Community 6 - "write_json"
Cohesion: 0.10
Nodes (27): Real Lead CDP fallback: compiled intent through executed browser proof and…, MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), materialize_canonical_learning_run(), MemoryBindingTests, Any, Path (+19 more)

### Community 7 - "records.py"
Cohesion: 0.08
Nodes (54): Public constants for the browser-QA learning-loop v3 contract., Deterministic specialist memory delivery projection and validation., _assignment_for_case(), _execution_queue(), memory_effect_for_binding(), Any, Canonical structural effects for specialist memory bindings., Derive the only currently supported specialist plan effect. Delivery alone… (+46 more)

### Community 8 - "single_run_next_action"
Cohesion: 0.14
Nodes (17): Return the sole independently sealed action from a validated batch., single_run_next_action(), disabled_run(), MapperMemoryReceiptTests, cli_json_bytes(), enable_learning_workspace(), initialize_run_for_plan(), MemoryCliSurfaceTests (+9 more)

### Community 9 - "SetupScriptTests"
Cohesion: 0.13
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "expect_keys"
Cohesion: 0.08
Nodes (64): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), expect_digest(), expect_int(), expect_keys(), expect_stable_id() (+56 more)

### Community 11 - "jira_format.py"
Cohesion: 0.25
Nodes (21): _blocks(), document(), heading(), _inline(), items(), labeled_items(), main(), markdown() (+13 more)

### Community 12 - "cli/__init__.py"
Cohesion: 0.12
Nodes (36): ArgumentParser, Explicit process-scoped historical validation; never an execution adapter.…, require_current_execution(), advance_run(), _local_arguments(), Any, Path, Amortize CLI startup across canonical, local Lead bookkeeping commands. Every… (+28 more)

### Community 13 - "catalog.py"
Cohesion: 0.14
Nodes (36): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+28 more)

### Community 14 - "learning_summary.py"
Cohesion: 0.11
Nodes (33): build_learning_trace(), build_persisted_learning_trace(), _fixed_target(), load_persisted_mapper_validation(), project_target_agents(), Any, Roster-bound target identity projections for observable learning., Build cross-role source-to-evidence rows from persisted receipts. (+25 more)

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
Nodes (23): field_format(), jira_issue_identity(), jira_readback_fields(), jira_required_fields(), jira_site(), jira_summary_query(), _numeric_id(), parse_jira_url() (+15 more)

### Community 17 - "core.py"
Cohesion: 0.10
Nodes (38): canonical_ticket_target(), derive_checkpoint_disposition(), expect_bool(), expect_shell_safe_argument(), Any, Shared constants, deterministic serialization, and validation primitives., Validate one canonical expected or observed browser predicate/value., Reject strings that execute or escape when a downstream CLI uses double quotes. (+30 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (30): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+22 more)

### Community 20 - "MapperDiscoveryTests"
Cohesion: 0.17
Nodes (5): execute_round(), materialize_mapper_discovery(), Path, submit_draft(), MapperDiscoveryTests

### Community 21 - "orchestration/__init__.py"
Cohesion: 0.09
Nodes (41): Deterministic browser ownership, recovery, and run orchestration contracts., assignment_lane_authority_projection(), _assignment_rows(), build_assignment_lanes(), _optional_digest(), _optional_stable_id(), Any, Per-assignment orchestration lanes and deterministic ready-set scheduling. (+33 more)

### Community 22 - "peer.py"
Cohesion: 0.12
Nodes (35): _active_session(), build_peer_insights(), _checkpoint_action(), _checkpoint_action(), _classified_event(), _console_events(), _execution_evidence(), _network_events() (+27 more)

### Community 23 - "MemoryStore"
Cohesion: 0.18
Nodes (11): init_memory_store(), MemoryStore, Any, Path, PathLike, Persist every distinct receipt as immutable source-keyed history., Read catalog and immutable promotion history under one lock., Create an empty generation-zero catalog, or verify an exact existing one. (+3 more)

### Community 24 - "finalization.py"
Cohesion: 0.11
Nodes (38): _derive_outcome(), finalize_run(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting., _summarize_coverage(), _summarize_remediation(), _summarize_tickets_findings_cleanup() (+30 more)

### Community 25 - "run_next_authority.py"
Cohesion: 0.22
Nodes (22): bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer(), handoffs_by_assignment(), load_network_authority(), load_packet_map(), load_packets() (+14 more)

### Community 26 - "plans.cjs"
Cohesion: 0.12
Nodes (28): fromArgs(), { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, digest() (+20 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.13
Nodes (25): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, atomicWrite(), slash() (+17 more)

### Community 28 - "mapper_discovery.py"
Cohesion: 0.16
Nodes (41): apply_mapper_draft(), Any, Native resource sealing and deterministic application of worker Mapper drafts., validate_discovery_resource_command(), allowed_destinations(), build_actions(), discovery_projection(), execute_mapper_discovery() (+33 more)

### Community 29 - "test_orchestration_contract.py"
Cohesion: 0.06
Nodes (37): derive_independent_verdicts(), Any, Independent product, QA-orchestration, and completion verdict projection., Add one deterministic finalization blocker without weakening validation., Add deterministic finalization blockers without collapsing their domains., Project canonical ledger rows into the orchestration verdict reducer., with_orchestration_blocker(), with_orchestration_blockers() (+29 more)

### Community 30 - "archive-plan.cjs"
Cohesion: 0.09
Nodes (38): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+30 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.15
Nodes (25): adjacency(), edgeCost(), edgeKey(), edgeType(), EVIDENCE_TYPE_PRIORITY, formatBytes(), formatGithubRef(), formatRoute() (+17 more)

### Community 33 - "verify_artifact_seal"
Cohesion: 0.14
Nodes (46): verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., Validate exactly one canonical public memory artifact kind., Bind a process-local validation result to sealed bytes and exact context., _remember_validated_artifact(), _validate_candidates(), validate_case_selector() (+38 more)

### Community 34 - "OrchestrationStore"
Cohesion: 0.12
Nodes (20): Event, Queue, assignment_lane_authority_digest(), OrchestrationStore, Any, Path, PathLike, Locked compare-and-swap storage for the authoritative orchestration snapshot. (+12 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "candidates.py"
Cohesion: 0.17
Nodes (30): _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates(), _finding_is_promotable() (+22 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, lint:commit, lint:commits:last, lint:pr (+18 more)

### Community 38 - "PlaywrightHostTests"
Cohesion: 0.11
Nodes (7): PlaywrightHost, Default pinned Playwright executor., prepare_browser_run(), BrowserFixture, PlaywrightHostTests, Real Chromium/CDP behavior of the shipped browser host; no synthetic…, A live HTTP + Chromium fixture with actual endpoint, target, version, and…

### Community 39 - "memory_run_finalization_fixtures.py"
Cohesion: 0.12
Nodes (18): AuthorityHandoffs, orchestration_state_fixture(), Reduce bound fixture handoffs through canonical risk-derived waves., canonical_delivery_authority(), finalize_prepared_run(), insert_record(), prepared_finalization_run(), Any (+10 more)

### Community 40 - "orchestration_commands.py"
Cohesion: 0.24
Nodes (27): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+19 more)

### Community 41 - "github_attachments.py"
Cohesion: 0.19
Nodes (23): append_screenshots(), image_receipts(), image_reference(), marker(), Any, Path, Exact GitHub screenshot references, staging, and saved-body receipts., saved_assets() (+15 more)

### Community 42 - "mapper_execution.py"
Cohesion: 0.18
Nodes (31): CLI persistence boundary for the structured Workflow Mapper result., build_mapper_result(), build_mapper_validation_receipt(), _evidence_receipts(), load_mapper_packet_authority(), _packet_identity(), Any, Path (+23 more)

### Community 43 - ".make_repo"
Cohesion: 0.30
Nodes (6): clean_git_environment(), HuskyHookParityTests, make_executable(), PrePushHookTests, CompletedProcess, Path

### Community 44 - "check-release-commit.selftest.cjs"
Cohesion: 0.17
Nodes (14): { releaseRules }, git(), releaseCommits(), { analyzeCommits }, analyzedRelease(), assert, { classifyCommit, releaseRules }, main() (+6 more)

### Community 45 - "devDependencies"
Cohesion: 0.10
Nodes (21): agent-browser, @commitlint/cli, husky, devDependencies, agent-browser, @commitlint/cli, husky, @playwright/test (+13 more)

### Community 46 - "expect_string"
Cohesion: 0.14
Nodes (37): expect_string(), expect_url(), deployment_git_sha(), Any, Deployment observations are attribution, never execution authority., validate_deployment_identity(), validate_target_identity(), canonical_http_origin() (+29 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.32
Nodes (4): node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "test_worker_turn.py"
Cohesion: 0.18
Nodes (13): Barrier, One durable browser binding used by an assignment-local action loop., WorkerTurn, _assignment(), _controller(), FailingOpenAdapter, FailingResumeAdapter, FakeAdapter (+5 more)

### Community 50 - "JiraApi"
Cohesion: 0.13
Nodes (12): issue_destination(), JiraApi, JiraApiError, NoRedirect, numeric_id(), Any, Exception, QA-owned Jira Cloud attachment client; credentials stay in environment and… (+4 more)

### Community 51 - "browser_bindings.py"
Cohesion: 0.14
Nodes (24): append_browser_binding_attestation(), append_browser_binding_revocation(), BrowserBindingStore, Any, datetime, Path, PathLike, Browser-binding attestations, revocations, and immutable receipt storage. (+16 more)

### Community 52 - "browser.py"
Cohesion: 0.16
Nodes (27): validate_top(), Any, Validate exact after/before binding and state-specific proof., validate_browser_call_after(), assess_authorized_intermediate(), _call_timestamp(), _claim_for_call(), _intermediate_mismatch_reason() (+19 more)

### Community 53 - "run_finalization_artifacts.py"
Cohesion: 0.09
Nodes (58): _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition., _review_candidate_ids() (+50 more)

### Community 55 - "orchestration/workflow.py"
Cohesion: 0.08
Nodes (45): _load_skill_version(), Stable schema, status, routing, and safety constants., Read the installable skill version from its single package authority., append_browser_attachment_lease(), _assignment_map(), attachment_lease_status(), _build_lease(), _current_context() (+37 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.17
Nodes (11): description, engines, node, name, packageManager, pnpm, ignoredBuiltDependencies, private (+3 more)

### Community 58 - "intake.py"
Cohesion: 0.07
Nodes (46): unverified_template(), AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., _merge_handoff_content(), _child_metadata(), _child_plan(), load_referral_authority(), load_referral_summary() (+38 more)

### Community 59 - "validate_orchestration_state"
Cohesion: 0.13
Nodes (30): bind_browser_session_alias(), Any, Canonical executor-local browser alias binding., Append one proven executor-local alias to a stable browser identity., Bind successful attach/create proof to setup coordinates and roster authority., Validate and rederive a sealed bootstrap decision., validate_browser_bootstrap_bindings(), validate_browser_bootstrap_decision() (+22 more)

### Community 60 - "run_next.py"
Cohesion: 0.14
Nodes (29): _advance_referrals(), _all_handoff_authority(), _console_annotation_action(), authority_row(), build_run_next_action(), Any, Path, _feedback_action() (+21 more)

### Community 61 - "HarnessError"
Cohesion: 0.12
Nodes (34): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+26 more)

### Community 62 - "DeliveryGateTests"
Cohesion: 0.16
Nodes (8): collect(), layer(), main(), Path, Partition one stable flat suite without overlap or omission., shard(), DeliveryGateTests, TestSuite

### Community 63 - "refresh_plan_intake"
Cohesion: 0.05
Nodes (64): attachment_lease_observation(), attest_fixture_browser_binding(), bootstrap_decision(), bootstrap_decision_for_setup(), bootstrap_observation(), browser_binding_attestation(), browser_binding_revocation(), lead_attachment_lease_observation() (+56 more)

### Community 65 - "validate_package"
Cohesion: 0.08
Nodes (29): AST, AsyncFunctionDef, FunctionDef, ImportFrom, main(), Path, Validate the standalone formatter's vendored source and provenance., verify_formatter() (+21 more)

### Community 66 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.15
Nodes (30): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+22 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.06
Nodes (53): AgentBrowserDriver, exec, executable, packagePath, require, actions, CREDENTIAL_FIELD_REFERENCE, CREDENTIAL_NAME (+45 more)

### Community 68 - "storage.py"
Cohesion: 0.20
Nodes (19): build_reference_set_paths(), build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path, Version-neutral on-disk layout for QA run artifacts. (+11 more)

### Community 69 - "document_digest"
Cohesion: 0.06
Nodes (68): _load_packets(), canonical_json(), document_digest(), _active_session(), _annotation(), build_console_annotations(), _candidate_records(), console_authority_digest() (+60 more)

### Community 70 - "seal_artifact"
Cohesion: 0.09
Nodes (57): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor() (+49 more)

### Community 72 - "action_review.py"
Cohesion: 0.10
Nodes (40): build_action_selection_from_input(), build_developer_action_review(), build_intake_action_selection(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build a digest-bound board whose typed selections cannot drift. (+32 more)

### Community 74 - "diagnose_memory"
Cohesion: 0.09
Nodes (27): _canonical_read(), diagnose_memory(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state(), _presence(), Any (+19 more)

### Community 76 - "JiraUploadRecoveryTests"
Cohesion: 0.18
Nodes (11): artifact_paths(), binding(), main(), Any, Namespace, Path, upload(), upload_state() (+3 more)

### Community 77 - "expect_object"
Cohesion: 0.11
Nodes (55): expect_list(), expect_object(), expect_string_list(), validate_capture_contract(), _validate_decision_details(), _validate_decisions(), Any, Model capability blocks and physical-agent assignment validation. (+47 more)

### Community 78 - "run_next_remediation.py"
Cohesion: 0.39
Nodes (18): _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target(), _pr_manifest_gate() (+10 more)

### Community 79 - "feedback_comparison.py"
Cohesion: 0.19
Nodes (25): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+17 more)

### Community 80 - "BrowserCapabilityCache"
Cohesion: 0.17
Nodes (9): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+1 more)

### Community 81 - "has_secret"
Cohesion: 0.16
Nodes (18): has_secret(), Run-wide, privacy-safe network anomaly capture and Lead reconciliation. The…, Bind a defect disposition to the exact occurrence and later ledger proof., _validate_finding_binding(), validate_network_occurrence(), _validate_observation_decision(), _validate_route(), build_model_policy() (+10 more)

### Community 82 - "build_agent_identity"
Cohesion: 0.17
Nodes (19): build_agent_identity(), build_assignment_identity(), Project one logical harness actor from the fixed role-based roster., Project a unique task identity for one fixed-roster assignment slot., _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization. (+11 more)

### Community 83 - "scan_fixture"
Cohesion: 0.04
Nodes (5): scan_fixture(), HarnessContractFinalizationTests, HarnessContractTests, HarnessMergeTicketingTests, HarnessTicketProviderTests

### Community 84 - "command_argv"
Cohesion: 0.28
Nodes (26): is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., command_argv(), input_schema(), active_assignment_action(), _assignment_lane(), assignment_projection(), _binding_actor() (+18 more)

### Community 86 - "bootstrap.py"
Cohesion: 0.11
Nodes (29): Require an exact, unambiguous logical identity from the fixed roster., validate_agent_identity(), build_browser_bootstrap_decision(), _derive_capability(), Any, Bounded browser-allocation preflight and deterministic execution-mode policy., Build a sealed pre-orchestration decision from bounded capability evidence., _target_url() (+21 more)

### Community 88 - "materialize_completed_run"
Cohesion: 0.12
Nodes (22): derive_candidates(), init_memory(), materialize_completed_run(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation., Use the candidate artifact's sealed decision time explicitly. (+14 more)

### Community 89 - "expect_enum"
Cohesion: 0.24
Nodes (18): expect_enum(), Any, Structured QA, product, environment, and provider blockers., Validate blocker domains without conflating product and harness failures., validate_blockers(), _action(), derive_orchestration_verdicts(), Any (+10 more)

### Community 91 - "start_browser_call"
Cohesion: 0.12
Nodes (15): advance_browser_claim(), build_initial_orchestration_state(), Any, Build the first canonical state from generated packets and real tab coordinates., Advance one explicit claim/release handshake transition., Append the next immutable plan-compiled browser action. The caller supplies…, _seal_state(), start_browser_call() (+7 more)

### Community 93 - "run_cli"
Cohesion: 0.07
Nodes (26): attachment_lease_input_path(), Path, Project the canonical append-only input path for the next live-tab probe., Path, Shared batch-aware run-next CLI assertions for split test modules., RunNextCliTestCase, _attestation(), BrowserBindingCliTests (+18 more)

### Community 94 - "SkillEvaluationTests"
Cohesion: 0.12
Nodes (3): aggregate(), load_cases(), SkillEvaluationTests

### Community 95 - "CompanionHostTests"
Cohesion: 0.36
Nodes (3): CompanionHostTests, operation(), Real alternate execution, exact diagnostic targeting, and run-local recovery.

### Community 96 - "doctor_retention.py"
Cohesion: 0.43
Nodes (16): _check(), _console_authority(), diagnose_retention(), _exists(), _output_state(), Any, Path, Artifact-derived retention and review state for ``memory-doctor``. (+8 more)

### Community 97 - "ledger.py"
Cohesion: 0.12
Nodes (39): cms_legacy_finding_identity(), canonical_text(), derive_disposition(), digest(), evidence_dimension(), finding_key(), required_provider_fields(), summarize_checkpoints() (+31 more)

### Community 98 - "reconcile-merges.cjs"
Cohesion: 0.18
Nodes (17): remoteSlug(), collectPulls(), copyWikiForDryRun(), { execFileSync }, flattenPages(), fs, githubRequest(), isWikiBotPull() (+9 more)

### Community 99 - "compile_plan_assignments"
Cohesion: 0.43
Nodes (4): compile_plan_assignments(), Any, Fill derived routing for intent-only plans; retain explicit historical inputs.…, AssignmentCompilerTests

### Community 100 - "HarnessSecurityFinalizationTests"
Cohesion: 0.17
Nodes (3): Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), HarnessSecurityFinalizationTests

### Community 101 - "test_skill_evals.py"
Cohesion: 0.14
Nodes (28): child_environment(), cleanup_fingerprinted_processes(), _fingerprint_decisions(), FingerprintCleanupError, _fingerprinted_processes(), _freeze_fingerprint(), ProcessIdentity, ProcessRecord (+20 more)

### Community 102 - "_process_record"
Cohesion: 0.18
Nodes (16): _create_git_object_probe(), create_sandbox_fingerprint(), git_isolation_layout(), _git_output(), isolation_prefix(), _ProcBSDInfo, _process_record(), Path (+8 more)

### Community 103 - "build_result_handoff"
Cohesion: 0.10
Nodes (25): append_referral_coverage(), merge_referral_outcomes(), Any, Project accepted referral completion without hiding child coverage or cleanup., Parent findings already include child candidates through canonical merge., A required child's unresolved or noncritical result cannot become a pass., referral_gaps(), build_result_handoff() (+17 more)

### Community 104 - "project_companions"
Cohesion: 0.24
Nodes (4): project_companions(), Any, Include explicit scoped expertise and tools needed by selected operations., CompanionContractTests

### Community 105 - "host_executor.py"
Cohesion: 0.13
Nodes (23): host_worker_digest(), lead_host_input(), Any, Path, Lead-only CDP authority is derived from real host observations and process…, AgentBrowserHost, BrowserHost, execute_browser_queue() (+15 more)

### Community 106 - "performance.py"
Cohesion: 0.22
Nodes (23): _assignment_concurrency(), _coordination_rates(), _critical_path(), _delegation_wait(), _distribution(), _execution_mode(), _observed_envelope(), _overlap_metrics() (+15 more)

### Community 107 - "persistence.py"
Cohesion: 0.35
Nodes (11): browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path, Immutable persistence boundary for browser-call before/after sidecars., Return the canonical, lineage-scoped path for one call sidecar. (+3 more)

### Community 108 - "reuse_summary"
Cohesion: 0.25
Nodes (10): author(), main(), Path, Path, reuse_summary(), fixture_plan(), now(), RealExecutionSimplificationTests (+2 more)

### Community 109 - "run_skill_evals.py"
Cohesion: 0.13
Nodes (21): case_operations(), operation(), prepare(), Synthetic inputs for live trials; only the shipped harness produces receipts., Bootstrap real reducer authority up to the first browser assignment., affected_skills(), _bounded_pid_list(), _darwin_libproc() (+13 more)

### Community 111 - "run_process"
Cohesion: 0.15
Nodes (14): _cleanup_tracked_processes(), cleanup_trial_processes(), confirm_trial_cleanup(), launch_tracked_process(), Popen, Fast-path ancestry tracker; Seatbelt fingerprinting is authoritative., Arm trusted descendant tracking before any evaluated code can run., Portable fallback for unit probes that do not run under Seatbelt. (+6 more)

### Community 112 - "rendering.py"
Cohesion: 0.18
Nodes (20): jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract., Provider-independent draft readiness; delivery never controls QA results., display_json_value(), _fix_source(), md_bullets() (+12 more)

### Community 113 - "test_run_next_delivery_tail.py"
Cohesion: 0.41
Nodes (8): _failed_handoff(), _fixed_handoff(), _ledger(), Path, _run_directory(), RunNextDeliveryTailTests, _selection(), _ticket_results()

### Community 114 - "run_next_bootstrap.py"
Cohesion: 0.33
Nodes (10): Rebind a persisted decision to its observation and orchestration setup., validate_browser_bootstrap_authority(), orchestration_start_action(), _preflight_command(), _present(), Any, Path, Deterministic pre-orchestration bootstrap actions for ``run-next``. (+2 more)

### Community 115 - "planning/execution.py"
Cohesion: 0.30
Nodes (13): _build_action(), build_assignment_execution_queue(), Any, Typed browser actions compiled from plan checkpoints into agent packets. The…, Validate one plan-owned list of typed operations., Compile exact checkpoint actions for one physical assignment., validate_execution_action(), validate_execution_queue() (+5 more)

### Community 116 - "GitHubScreenshotsTests"
Cohesion: 0.15
Nodes (4): FakeGitHub, GitHubScreenshotsTests, Path, A saved remote model: writes replace local refs exactly as gh does.

### Community 118 - "build_run_next_batch"
Cohesion: 0.36
Nodes (5): build_run_next_batch(), Wrap independently sealed actions in one deterministic public envelope., action(), assignment(), RunNextBatchTests

### Community 119 - "assert_session_cleanup"
Cohesion: 0.17
Nodes (7): assert_session_cleanup(), Path, Authentication recovery state must be gone before a run is finalized., Map the canonical validator to the evaluator's zero-tolerance gate., session_cleanup_errors(), Encrypt real recovery artifacts and reject mismatched scopes or unsafe paths., SessionRecoveryTests

### Community 120 - "refresh-issue-state.cjs"
Cohesion: 0.18
Nodes (21): advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery(), normalizeRepository(), parseGithubQuery(), ref() (+13 more)

### Community 121 - "run_trial"
Cohesion: 0.23
Nodes (6): BrowserFixture, host_command(), run_trial(), runtime_blocker(), EvaluationFixtureTests, The evaluation oracle records real input and derives its browser source.

### Community 122 - "plan_impact.py"
Cohesion: 0.38
Nodes (9): derive_memory_effects(), build_memory_plan_impact(), _memory_ids(), Any, Deterministic plan-memory impact projection and validation., Validate plan-memory lineage and optionally its exact source artifacts., Project one plan selection into a compact deterministic lineage artifact., validate_memory_plan_impact() (+1 more)

### Community 123 - "compile_reuse_input"
Cohesion: 0.31
Nodes (3): compile_reuse_input(), Resolve whole workflows or individual steps; leave all coverage untouched., WorkflowReuseTests

### Community 124 - "learning_commands.py"
Cohesion: 0.11
Nodes (45): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+37 more)

### Community 126 - "test_observations_action_handoff.py"
Cohesion: 0.09
Nodes (35): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_log() (+27 more)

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

### Community 136 - "test_performance_benchmark.py"
Cohesion: 0.36
Nodes (6): benchmark_plan(), benchmark_spans(), multi_role_spans(), pair_fixture(), PerformanceBenchmarkTests, single_role_spans()

### Community 137 - "validate_plan"
Cohesion: 0.10
Nodes (55): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+47 more)

### Community 139 - "test_performance_telemetry.py"
Cohesion: 0.18
Nodes (16): build_performance_span(), load_performance_spans(), measure_performance_span(), performance_span_path(), _prepare_spans_dir(), Path, Build a completed span whose duration comes only from a monotonic clock., Return the fixed non-authoritative path for one immutable span. (+8 more)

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

### Community 169 - "WorkerTurnController"
Cohesion: 0.15
Nodes (9): Any, Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local., WorkerLoopResult, WorkerRecoveryResult, WorkerTurnController (+1 more)

## Knowledge Gaps
- **157 isolated node(s):** `{ releaseRules }`, `lines`, `interactions`, `requests`, `server` (+152 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **22 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `lifecycle.py`, `configuration.py`, `test_jira_api_upload.py`, `run_next_delivery.py`, `records.py`, `validate_plan`, `expect_keys`, `test_performance_telemetry.py`, `cli/__init__.py`, `catalog.py`, `learning_summary.py`, `jira.py`, `core.py`, `benchmark.py`, `peer.py`, `orchestration/__init__.py`, `finalization.py`, `run_next_authority.py`, `mapper_discovery.py`, `test_orchestration_contract.py`, `verify_artifact_seal`, `candidates.py`, `orchestration_commands.py`, `github_attachments.py`, `mapper_execution.py`, `expect_string`, `browser_bindings.py`, `browser.py`, `orchestration/workflow.py`, `intake.py`, `validate_orchestration_state`, `run_next.py`, `HarnessError`, `storage.py`, `document_digest`, `action_review.py`, `diagnose_memory`, `expect_object`, `run_next_remediation.py`, `feedback_comparison.py`, `has_secret`, `build_agent_identity`, `command_argv`, `bootstrap.py`, `expect_enum`, `start_browser_call`, `ledger.py`, `compile_plan_assignments`, `build_result_handoff`, `host_executor.py`, `performance.py`, `persistence.py`, `run_next_bootstrap.py`, `planning/execution.py`, `build_run_next_batch`, `assert_session_cleanup`, `plan_impact.py`, `compile_reuse_input`, `learning_commands.py`, `test_observations_action_handoff.py`?**
  _High betweenness centrality (0.161) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `lifecycle.py`, `configuration.py`, `test_jira_api_upload.py`, `fail`, `plan_fixture`, `write_json`, `records.py`, `test_performance_benchmark.py`, `validate_plan`, `test_performance_telemetry.py`, `cli/__init__.py`, `learning_summary.py`, `core.py`, `MemoryStore`, `finalization.py`, `run_next_authority.py`, `mapper_discovery.py`, `test_orchestration_contract.py`, `verify_artifact_seal`, `OrchestrationStore`, `memory_run_finalization_fixtures.py`, `orchestration_commands.py`, `WorkerTurnController`, `mapper_execution.py`, `github_attachments.py`, `expect_string`, `JiraApi`, `browser_bindings.py`, `run_finalization_artifacts.py`, `intake.py`, `refresh_plan_intake`, `seal_artifact`, `action_review.py`, `diagnose_memory`, `JiraUploadRecoveryTests`, `expect_object`, `BrowserCapabilityCache`, `has_secret`, `bootstrap.py`, `MemorySanitizationCacheTests`, `run_cli`, `doctor_retention.py`, `ledger.py`, `compile_plan_assignments`, `test_skill_evals.py`, `_process_record`, `build_result_handoff`, `project_companions`, `host_executor.py`, `run_skill_evals.py`, `run_process`, `planning/execution.py`, `build_run_next_batch`, `assert_session_cleanup`, `run_trial`, `plan_impact.py`, `learning_commands.py`, `CompanionHostContractsTests`, `test_observations_action_handoff.py`, `.initialize`?**
  _High betweenness centrality (0.096) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `lifecycle.py`, `CaptureLocatorBindingTests`, `write_json`, `records.py`, `single_run_next_action`, `learning_summary.py`, `jira.py`, `ModelRoutingContractTests`, `MapperDiscoveryTests`, `mapper_discovery.py`, `memory_run_finalization_fixtures.py`, `github_attachments.py`, `PlaywrightCaptureTests`, `intake.py`, `refresh_plan_intake`, `learning_loop_e2e_fixtures.py`, `document_digest`, `._authority`, `feedback_comparison.py`, `scan_fixture`, `materialize_completed_run`, `start_browser_call`, `run_cli`, `compile_plan_assignments`, `HarnessSecurityFinalizationTests`, `reuse_summary`, `test_run_next_delivery_tail.py`, `planning/execution.py`, `GitHubScreenshotsTests`, `test_observations_action_handoff.py`, `.initialize`?**
  _High betweenness centrality (0.073) - this node is a cross-community bridge._
- **Are the 47 inferred relationships involving `HarnessError` (e.g. with `BrowserFixture` and `FingerprintCleanupError`) actually correct?**
  _`HarnessError` has 47 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `lines`, `interactions` to the rest of the system?**
  _157 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10422535211267606 - nodes in this community are weakly interconnected._
- **Should `lifecycle.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11530398322851153 - nodes in this community are weakly interconnected._