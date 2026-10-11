# Graph Report - qa-team-iab-repair  (2026-10-11)

## Corpus Check
- 363 files · ~337,245 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4686 nodes · 20943 edges · 148 communities (128 shown, 20 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 547 edges (avg confidence: 0.62)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `95786730`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- HarnessError
- single_run_next_action
- test_jira_attachments.py
- fail
- qa_harness.py
- write_json
- document_digest
- MidQueueFixture
- SetupScriptTests
- core.py
- jira_format.py
- cli/__init__.py
- has_secret
- run_cli
- on-merge-sync.cjs
- jira.py
- round_path
- audit-plan-candidates.cjs
- playwright_capture.mjs
- run_skill_evals.py
- mapper_execution.py
- peer.py
- Any
- initialize_run_for_plan
- validate_orchestration_state
- plans.cjs
- wiki-graph.cjs
- mapper_discovery.py
- validate_browser_resources
- archive-plan.cjs
- viewer.js
- routing.cjs
- expect_object
- orchestration_commands.py
- common.cjs
- digest
- scripts
- PlaywrightHostTests
- _completed_authority
- HarnessContractTests
- github_attachments.py
- test_performance_telemetry.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- MemoryStore
- deployment_identity
- RemediationRetryLifecycleTests
- test_worker_turn.py
- test_jira_api_upload.py
- browser_bindings.py
- attachment_lease_observation
- run_finalization.py
- RetestCaptureBindingTests
- HarnessSecurityFinalizationTests
- setup.sh
- package.json
- storage.py
- run_next_remediation.py
- run_next.py
- finalization_learning.py
- DeliveryGateTests
- test_orchestration_knowledge_gate.py
- routing.js
- validate_package
- learning_loop_e2e_fixtures.py
- playwright_host.mjs
- merge_referral_outcomes
- feedback.py
- memory_commands.py
- execution/__init__.py
- action_review.py
- seal_artifact
- ._authority
- _validate_test_state
- merge_run_fixture
- finalization.py
- passing_handoff
- BrowserCapabilityCache
- build_initial_orchestration_state
- benchmark.py
- console_observations_fixture
- test_run_next_delivery_tail.py
- ActionSelectionRemediationTests
- orchestration/workflow.py
- @commitlint/config-conventional
- materialize_completed_run
- mapper_receipts.py
- MemorySanitizationCacheTests
- build_finding_readiness
- BrowserBindingStore
- RunNextTailContractTests
- SkillEvaluationTests
- CompanionHostTests
- with_orchestration_blockers
- manifest_build.py
- reconcile-merges.cjs
- orchestration/__init__.py
- run_next_authority.py
- test_skill_evals.py
- _process_record
- build_result_handoff
- intake.py
- host_executor.py
- performance.py
- test_model_policy.py
- BrowserFixture
- planning/templates.py
- cms_plan_fixture
- run_process
- rendering.py
- compile_plan_assignments
- ArchivalVersionTests
- validate_agent_packet
- GitHubScreenshotsTests
- SecretScanCacheTests
- run_next_delivery.py
- assert_session_cleanup
- refresh-issue-state.cjs
- run_trial
- ReleaseNotesTests
- compile_reuse_input
- learning_commands.py
- knowledge.py
- observations.py
- test_cross_agent_browser_identity.py
- browser_queue_fixture.py
- CompanionIntegrityTests
- Path
- agent_summary.py
- CaptureLocatorBindingTests
- validate_decision_results
- record_performance_span
- RunNextAdvanceTests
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
1. `fail()` - 652 edges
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

## Communities (148 total, 20 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.11
Nodes (64): _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), _execute_browser_queue(), _github_action_file(), _github_publish() (+56 more)

### Community 1 - "HarnessError"
Cohesion: 0.16
Nodes (32): HarnessError, Exception, Expected command failure with a stable machine-readable code., _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall() (+24 more)

### Community 2 - "single_run_next_action"
Cohesion: 0.12
Nodes (19): seal_browser_binding_revocation(), Any, Path, Shared batch-aware run-next CLI assertions for split test modules., Validate the one JSON-line envelope emitted by the run-next CLI., Return the sole independently sealed action from a validated batch., RunNextCliTestCase, single_run_next_action() (+11 more)

### Community 3 - "test_jira_attachments.py"
Cohesion: 0.10
Nodes (28): Ticket targets, validation, rendering, and tracking internals., attachment_name(), evidence_description(), main(), Any, Path, No match permits an initial upload; an uncertain upload always requires a new…, Append deterministic filename/caption bullets without changing other rich nodes. (+20 more)

### Community 4 - "fail"
Cohesion: 0.10
Nodes (71): expect_keys(), expect_shell_safe_argument(), expect_string_list(), expect_url(), fail(), Reject strings that execute or escape when a downstream CLI uses double quotes., deployment_git_sha(), Any (+63 more)

### Community 5 - "qa_harness.py"
Cohesion: 0.09
Nodes (33): cms_publish_trace_fixture(), remediation_plan_fixture(), AuthorityHandoffs, bind_handoffs_to_packets_fixture(), capture_index_fixture(), _handoff_binding(), handoff_fixture(), materialize_capture_index_files() (+25 more)

### Community 6 - "write_json"
Cohesion: 0.11
Nodes (25): MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), materialize_canonical_learning_run(), MemoryBindingTests, Any, Path, Complete one stable run after automatic plan recall and packet projection. (+17 more)

### Community 7 - "document_digest"
Cohesion: 0.04
Nodes (202): canonical_json(), canonical_text(), document_digest(), expect_digest(), verify_artifact_seal(), Bind a defect disposition to the exact occurrence and later ledger proof., _validate_finding_binding(), Any (+194 more)

### Community 8 - "MidQueueFixture"
Cohesion: 0.21
Nodes (3): MidQueueFixture, Path, LeadMidQueueFallbackTests

### Community 9 - "SetupScriptTests"
Cohesion: 0.13
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "core.py"
Cohesion: 0.05
Nodes (106): canonical_ticket_target(), derive_checkpoint_disposition(), derive_disposition(), evidence_dimension(), expect_int(), expect_list(), finding_key(), Any (+98 more)

### Community 11 - "jira_format.py"
Cohesion: 0.25
Nodes (21): _blocks(), document(), heading(), _inline(), items(), labeled_items(), main(), markdown() (+13 more)

### Community 12 - "cli/__init__.py"
Cohesion: 0.18
Nodes (18): Explicit process-scoped historical validation; never an execution adapter.…, require_current_execution(), advance_run(), _local_arguments(), Any, Path, Amortize CLI startup across canonical, local Lead bookkeeping commands. Every…, Allow only native-emitted local commands, with all paths in this run. (+10 more)

### Community 13 - "has_secret"
Cohesion: 0.14
Nodes (36): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+28 more)

### Community 14 - "run_cli"
Cohesion: 0.10
Nodes (12): Compiled assignments preserve expertise/independence without risk-based waits., allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe(), Run the public Python CLI boundary and decode its JSON-line output. (+4 more)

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
Cohesion: 0.12
Nodes (24): field_format(), jira_issue_identity(), jira_readback_fields(), jira_required_fields(), jira_site(), jira_summary_query(), metadata_index(), _numeric_id() (+16 more)

### Community 17 - "round_path"
Cohesion: 0.15
Nodes (14): apply_mapper_draft(), Any, validate_discovery_resource_command(), packet_context(), Publish complete bytes once; identical deterministic retries reuse them., round_path(), write_native(), execute_round() (+6 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (30): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+22 more)

### Community 20 - "run_skill_evals.py"
Cohesion: 0.13
Nodes (21): case_operations(), operation(), prepare(), Synthetic inputs for live trials; only the shipped harness produces receipts., Bootstrap real reducer authority up to the first browser assignment., affected_skills(), _bounded_pid_list(), _darwin_libproc() (+13 more)

### Community 21 - "mapper_execution.py"
Cohesion: 0.20
Nodes (25): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), build_mapper_result() (+17 more)

### Community 22 - "peer.py"
Cohesion: 0.16
Nodes (24): _active_session(), build_peer_insights(), _checkpoint_action(), Validate the exact classifier digests embedded in a peer artifact., validate_peer_classification_projection(), _declared_handoff_assignment_id(), _derive_peer_insights(), _event() (+16 more)

### Community 23 - "Any"
Cohesion: 0.62
Nodes (7): Any, _validate_case_variants(), _validate_edge(), _validate_flake(), validate_memory_payload(), _validate_source(), _validate_workflow()

### Community 24 - "initialize_run_for_plan"
Cohesion: 0.11
Nodes (23): materialize_mapper_discovery(), disabled_run(), MapperMemoryReceiptTests, cli_json_bytes(), enable_learning_workspace(), initialize_run_for_plan(), MemoryCliSurfaceTests, Any (+15 more)

### Community 25 - "validate_orchestration_state"
Cohesion: 0.13
Nodes (32): bind_browser_session_alias(), Any, Append one proven executor-local alias to a stable browser identity., _deferred_recovery_assignment_ids(), Any, Private cross-artifact checks used by the orchestration state contract., Return assignments whose lane proves recovery/fallback is in flight., _validate_binding_lane_authority() (+24 more)

### Community 26 - "plans.cjs"
Cohesion: 0.12
Nodes (28): fromArgs(), { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, digest() (+20 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.13
Nodes (25): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, atomicWrite(), slash() (+17 more)

### Community 28 - "mapper_discovery.py"
Cohesion: 0.22
Nodes (26): Native resource sealing and deterministic application of worker Mapper drafts., allowed_destinations(), build_actions(), discovery_projection(), execute_mapper_discovery(), now(), Any, Path (+18 more)

### Community 29 - "validate_browser_resources"
Cohesion: 0.06
Nodes (33): Validate the pre-call sidecar and reject unfenced operational calls., Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_before(), validate_browser_call_sidecars(), Validate the global claim chain and return historical/current claim state., validate_claim_history(), Enforce one assignment, handoff tip, and cleanup identity per lineage., Enforce one same-worker access probe, then freshly claimed Lead takeover. The… (+25 more)

### Community 30 - "archive-plan.cjs"
Cohesion: 0.09
Nodes (38): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+30 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.15
Nodes (25): adjacency(), edgeCost(), edgeKey(), edgeType(), EVIDENCE_TYPE_PRIORITY, formatBytes(), formatGithubRef(), formatRoute() (+17 more)

### Community 33 - "expect_object"
Cohesion: 0.05
Nodes (148): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), validate_cms_case(), _validate_workflow(), expect_bool(), expect_enum() (+140 more)

### Community 34 - "orchestration_commands.py"
Cohesion: 0.13
Nodes (32): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+24 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "digest"
Cohesion: 0.28
Nodes (23): digest(), _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates() (+15 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, lint:commit, lint:commits:last, lint:pr (+18 more)

### Community 38 - "PlaywrightHostTests"
Cohesion: 0.16
Nodes (3): PlaywrightHost, Default pinned Playwright executor., PlaywrightHostTests

### Community 39 - "_completed_authority"
Cohesion: 0.16
Nodes (9): CrossRoleLearningProjectionTests, _lead_only_authority(), _completed_authority(), _match(), MemoryPacketDeliveryV2Tests, _plan(), Any, _selection() (+1 more)

### Community 41 - "github_attachments.py"
Cohesion: 0.20
Nodes (22): append_screenshots(), image_receipts(), image_reference(), marker(), Any, Path, Exact GitHub screenshot references, staging, and saved-body receipts., saved_assets() (+14 more)

### Community 42 - "test_performance_telemetry.py"
Cohesion: 0.17
Nodes (13): build_performance_span(), measure_performance_span(), Build a completed span whose duration comes only from a monotonic clock., Measure and persist a complete span while preserving caller exceptions., benchmark_plan(), benchmark_spans(), multi_role_spans(), pair_fixture() (+5 more)

### Community 43 - ".make_repo"
Cohesion: 0.30
Nodes (6): clean_git_environment(), HuskyHookParityTests, make_executable(), PrePushHookTests, CompletedProcess, Path

### Community 44 - "check-release-commit.selftest.cjs"
Cohesion: 0.17
Nodes (14): { releaseRules }, git(), releaseCommits(), { analyzeCommits }, analyzedRelease(), assert, { classifyCommit, releaseRules }, main() (+6 more)

### Community 45 - "devDependencies"
Cohesion: 0.10
Nodes (21): agent-browser, @commitlint/cli, husky, devDependencies, agent-browser, @commitlint/cli, husky, @playwright/test (+13 more)

### Community 46 - "MemoryStore"
Cohesion: 0.18
Nodes (11): init_memory_store(), MemoryStore, Any, Path, PathLike, Persist every distinct receipt as immutable source-keyed history., Read catalog and immutable promotion history under one lock., Create an empty generation-zero catalog, or verify an exact existing one. (+3 more)

### Community 47 - "deployment_identity"
Cohesion: 0.18
Nodes (8): BaseHTTPRequestHandler, deployment_identity(), Explicit synthetic deployment observations for native contract tests., FixtureHandler, node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "test_worker_turn.py"
Cohesion: 0.18
Nodes (11): Barrier, _assignment(), _controller(), FailingOpenAdapter, FailingResumeAdapter, FakeAdapter, _resource(), _state() (+3 more)

### Community 50 - "test_jira_api_upload.py"
Cohesion: 0.08
Nodes (25): issue_destination(), JiraApi, JiraApiError, NoRedirect, numeric_id(), Any, Exception, QA-owned Jira Cloud attachment client; credentials stay in environment and… (+17 more)

### Community 51 - "browser_bindings.py"
Cohesion: 0.22
Nodes (17): append_browser_binding_attestation(), append_browser_binding_revocation(), Any, datetime, Browser-binding attestations, revocations, and immutable receipt storage., Append one exact open/resume attestation to durable binding history., Close one exact active binding with a confirmed provider revocation., seal_browser_binding_attestation() (+9 more)

### Community 52 - "attachment_lease_observation"
Cohesion: 0.18
Nodes (8): attachment_lease_observation(), Build a fresh exact adapter live-handle observation for an active claim., materialize_lead_run(), Path, BrowserAttachmentLeaseTests, claimed_context(), LeadCuaExecutionTests, Path

### Community 53 - "run_finalization.py"
Cohesion: 0.07
Nodes (68): _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition., _review_candidate_ids(), _check() (+60 more)

### Community 55 - "HarnessSecurityFinalizationTests"
Cohesion: 0.13
Nodes (5): Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), checkpoint_result_fixture(), Build one typed no-orchestration checkpoint projection for unit fixtures., HarnessSecurityFinalizationTests

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.17
Nodes (11): description, engines, node, name, packageManager, pnpm, ignoredBuiltDependencies, private (+3 more)

### Community 58 - "storage.py"
Cohesion: 0.09
Nodes (42): AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., _merge_handoff_content(), merge_run(), _probable_duplicates(), Any, _validate_triage(), _child_metadata() (+34 more)

### Community 59 - "run_next_remediation.py"
Cohesion: 0.39
Nodes (18): _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target(), _pr_manifest_gate() (+10 more)

### Community 60 - "run_next.py"
Cohesion: 0.08
Nodes (78): run_next(), build_agent_identity(), Project one logical harness actor from the fixed role-based roster., is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., discovery_action(), Path, Pre-plan discovery action selection; no assignment lane or browser lease. (+70 more)

### Community 61 - "finalization_learning.py"
Cohesion: 0.16
Nodes (29): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+21 more)

### Community 62 - "DeliveryGateTests"
Cohesion: 0.16
Nodes (8): collect(), layer(), main(), Path, Partition one stable flat suite without overlap or omission., shard(), DeliveryGateTests, TestSuite

### Community 63 - "test_orchestration_knowledge_gate.py"
Cohesion: 0.06
Nodes (49): complete_browser_call(), Any, Close the current call and bind the result to its fenced executor., _seal_state(), Append the next immutable plan-compiled browser action. The caller supplies…, start_browser_call(), attest_fixture_browser_binding(), bootstrap_decision() (+41 more)

### Community 65 - "validate_package"
Cohesion: 0.08
Nodes (29): AST, AsyncFunctionDef, FunctionDef, ImportFrom, main(), Path, Validate the standalone formatter's vendored source and provenance., verify_formatter() (+21 more)

### Community 66 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.26
Nodes (21): _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup(), Any (+13 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.06
Nodes (53): AgentBrowserDriver, exec, executable, packagePath, require, actions, CREDENTIAL_FIELD_REFERENCE, CREDENTIAL_NAME (+45 more)

### Community 68 - "merge_referral_outcomes"
Cohesion: 0.23
Nodes (9): append_referral_coverage(), merge_referral_outcomes(), Any, Project accepted referral completion without hiding child coverage or cleanup., Parent findings already include child candidates through canonical merge., A required child's unresolved or noncritical result cannot become a pass., referral_gaps(), completed_child() (+1 more)

### Community 69 - "feedback.py"
Cohesion: 0.12
Nodes (34): memory_delivery_bindings(), memory_delivery_receipts_digest(), packet_rows(), Any, Normalize the persisted specialist packet set without inventing rows., Return the exact structured bindings physically carried by packet bytes., Bind the exact accepted specialist validation-receipt set., build_memory_feedback() (+26 more)

### Community 70 - "memory_commands.py"
Cohesion: 0.13
Nodes (39): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor() (+31 more)

### Community 72 - "action_review.py"
Cohesion: 0.08
Nodes (50): build_action_selection_from_input(), build_developer_action_review(), build_intake_action_selection(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build a digest-bound board whose typed selections cannot drift. (+42 more)

### Community 74 - "seal_artifact"
Cohesion: 0.05
Nodes (76): seal_artifact(), build_learning_session(), build_memory_configuration(), build_memory_review_queue(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git() (+68 more)

### Community 76 - "_validate_test_state"
Cohesion: 0.36
Nodes (7): Event, Queue, _assignments(), _initial_state(), _mutate_worker(), OrchestrationStateStoreTests, _validate_test_state()

### Community 77 - "merge_run_fixture"
Cohesion: 0.05
Nodes (12): merge_run_fixture(), Author a fresh synthetic handoff against a changed fixture target., rebind_capture_identity(), validation_receipts_fixture(), action_selection_fixture(), provider_field_validation_fixture(), Build a digest-bound selection from the public typed input contract., scan_fixture() (+4 more)

### Community 78 - "finalization.py"
Cohesion: 0.11
Nodes (37): _derive_outcome(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting., _summarize_coverage(), _summarize_remediation(), _summarize_tickets_findings_cleanup(), Stable remediation workflow and retest entry points. (+29 more)

### Community 79 - "passing_handoff"
Cohesion: 0.21
Nodes (22): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+14 more)

### Community 80 - "BrowserCapabilityCache"
Cohesion: 0.14
Nodes (10): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+2 more)

### Community 81 - "build_initial_orchestration_state"
Cohesion: 0.11
Nodes (27): build_assignment_identity(), Project a unique task identity for one fixed-roster assignment slot., build_browser_bootstrap_decision(), _derive_capability(), Any, Bind successful attach/create proof to setup coordinates and roster authority., Build a sealed pre-orchestration decision from bounded capability evidence., Validate and rederive a sealed bootstrap decision. (+19 more)

### Community 82 - "benchmark.py"
Cohesion: 0.29
Nodes (17): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+9 more)

### Community 83 - "console_observations_fixture"
Cohesion: 0.36
Nodes (4): console_observations_fixture(), ConsoleObservationContractTests, KnownConsoleNoiseLifecycleTests, Path

### Community 84 - "test_run_next_delivery_tail.py"
Cohesion: 0.41
Nodes (8): _failed_handoff(), _fixed_handoff(), _ledger(), Path, _run_directory(), RunNextDeliveryTailTests, _selection(), _ticket_results()

### Community 86 - "orchestration/workflow.py"
Cohesion: 0.09
Nodes (43): append_browser_attachment_lease(), _assignment_map(), attachment_lease_covers_call(), attachment_lease_input_path(), attachment_lease_status(), _build_lease(), _current_context(), _expected_executor() (+35 more)

### Community 88 - "materialize_completed_run"
Cohesion: 0.10
Nodes (23): _bind_handoff_to_run(), derive_candidates(), init_memory(), materialize_completed_run(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation. (+15 more)

### Community 89 - "mapper_receipts.py"
Cohesion: 0.21
Nodes (16): build_mapper_memory_probe_result(), build_mapper_memory_projection(), _compile_record_probes(), _delivery(), _memory_status(), _packet_probes(), project_mapper_memory_receipts(), Any (+8 more)

### Community 91 - "build_finding_readiness"
Cohesion: 0.33
Nodes (4): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, TicketReadinessTests

### Community 92 - "BrowserBindingStore"
Cohesion: 0.40
Nodes (4): BrowserBindingStore, Path, PathLike, Immutable, non-secret materialization of provider binding receipts.

### Community 94 - "SkillEvaluationTests"
Cohesion: 0.12
Nodes (3): aggregate(), load_cases(), SkillEvaluationTests

### Community 95 - "CompanionHostTests"
Cohesion: 0.36
Nodes (3): CompanionHostTests, operation(), Real alternate execution, exact diagnostic targeting, and run-local recovery.

### Community 96 - "with_orchestration_blockers"
Cohesion: 0.31
Nodes (8): derive_independent_verdicts(), Any, Independent product, QA-orchestration, and completion verdict projection., Add one deterministic finalization blocker without weakening validation., Add deterministic finalization blockers without collapsing their domains., Project canonical ledger rows into the orchestration verdict reducer., with_orchestration_blocker(), with_orchestration_blockers()

### Community 97 - "manifest_build.py"
Cohesion: 0.24
Nodes (19): cms_legacy_finding_identity(), required_provider_fields(), tracking_key(), build_scan_plan(), Any, Deterministic tracker duplicate-scan planning., finding_screenshots(), render_jira_fields() (+11 more)

### Community 98 - "reconcile-merges.cjs"
Cohesion: 0.18
Nodes (17): remoteSlug(), collectPulls(), copyWikiForDryRun(), { execFileSync }, flattenPages(), fs, githubRequest(), isWikiBotPull() (+9 more)

### Community 99 - "orchestration/__init__.py"
Cohesion: 0.07
Nodes (53): _load_skill_version(), Stable schema, status, routing, and safety constants., Read the installable skill version from its single package authority., Deterministic browser ownership, recovery, and run orchestration contracts., assignment_lane_authority_digest(), assignment_lane_authority_projection(), _assignment_rows(), build_assignment_lanes() (+45 more)

### Community 100 - "run_next_authority.py"
Cohesion: 0.27
Nodes (19): attachment_lease_receipt_path(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer(), handoffs_by_assignment(), load_network_authority(), load_packet_map() (+11 more)

### Community 101 - "test_skill_evals.py"
Cohesion: 0.14
Nodes (28): child_environment(), cleanup_fingerprinted_processes(), _fingerprint_decisions(), FingerprintCleanupError, _fingerprinted_processes(), _freeze_fingerprint(), ProcessIdentity, ProcessRecord (+20 more)

### Community 102 - "_process_record"
Cohesion: 0.18
Nodes (16): _create_git_object_probe(), create_sandbox_fingerprint(), git_isolation_layout(), _git_output(), isolation_prefix(), _ProcBSDInfo, _process_record(), Path (+8 more)

### Community 103 - "build_result_handoff"
Cohesion: 0.16
Nodes (16): build_result_handoff(), _coverage(), FindingDisposition, Any, Deterministic, complete human handoff projected from accepted run artifacts., Project the sealed run outcome and existing five-section handoff for people., Require a one-to-one disposition for every accepted finding. Readiness is…, render_final_report() (+8 more)

### Community 104 - "intake.py"
Cohesion: 0.16
Nodes (18): unverified_template(), bind_intake(), blocking_intake_questions(), build_intake_template(), build_mapper_packet(), Any, Bind one revision to its exact predecessor and preserve prior decisions., validate_intake_lineage() (+10 more)

### Community 105 - "host_executor.py"
Cohesion: 0.08
Nodes (28): host_worker_digest(), lead_host_input(), Any, Path, Lead-only CDP authority is derived from real host observations and process…, AgentBrowserHost, BrowserHost, execute_browser_queue() (+20 more)

### Community 106 - "performance.py"
Cohesion: 0.20
Nodes (26): _assignment_concurrency(), _coordination_rates(), _critical_path(), _delegation_wait(), _distribution(), _execution_mode(), _expect_number(), _expect_rfc3339() (+18 more)

### Community 107 - "test_model_policy.py"
Cohesion: 0.35
Nodes (5): build_model_policy(), model_for_role(), ModelPolicyTests, Current policy, provenance boundaries, and bounded retry behavior., retry_input()

### Community 108 - "BrowserFixture"
Cohesion: 0.19
Nodes (14): author(), main(), Path, Path, reuse_summary(), fixture_plan(), now(), Real Lead CDP fallback: compiled intent through executed browser proof and… (+6 more)

### Community 109 - "planning/templates.py"
Cohesion: 0.18
Nodes (15): build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document., build_plan_input_template(), build_plan_template(), Any, New-run coverage intent: physical workers and waits are compiler outputs. (+7 more)

### Community 110 - "cms_plan_fixture"
Cohesion: 0.18
Nodes (4): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, profile_plan()

### Community 111 - "run_process"
Cohesion: 0.15
Nodes (14): _cleanup_tracked_processes(), cleanup_trial_processes(), confirm_trial_cleanup(), launch_tracked_process(), Popen, Fast-path ancestry tracker; Seatbelt fingerprinting is authoritative., Arm trusted descendant tracking before any evaluated code can run., Portable fallback for unit probes that do not run under Seatbelt. (+6 more)

### Community 112 - "rendering.py"
Cohesion: 0.18
Nodes (20): jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract., Provider-independent draft readiness; delivery never controls QA results., display_json_value(), _fix_source(), md_bullets() (+12 more)

### Community 113 - "compile_plan_assignments"
Cohesion: 0.43
Nodes (4): compile_plan_assignments(), Any, Fill derived routing for intent-only plans; retain explicit historical inputs.…, AssignmentCompilerTests

### Community 115 - "validate_agent_packet"
Cohesion: 0.13
Nodes (14): project_companions(), Any, Include explicit scoped expertise and tools needed by selected operations., assignment_intake_projection(), _attempt_lineage_id(), build_agent_packets(), Any, Validate the immutable physical packet used to authorize one handoff. (+6 more)

### Community 116 - "GitHubScreenshotsTests"
Cohesion: 0.15
Nodes (4): FakeGitHub, GitHubScreenshotsTests, Path, A saved remote model: writes replace local refs exactly as gh does.

### Community 118 - "run_next_delivery.py"
Cohesion: 0.35
Nodes (17): command_action(), input_action(), ledger_flags(), _load_review_selection(), Any, Authority, Path, Deterministic ticket preparation and delivery stages for ``run-next``. (+9 more)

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
Cohesion: 0.24
Nodes (3): compile_reuse_input(), Resolve whole workflows or individual steps; leave all coverage untouched., WorkflowReuseTests

### Community 124 - "learning_commands.py"
Cohesion: 0.14
Nodes (38): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+30 more)

### Community 125 - "knowledge.py"
Cohesion: 0.38
Nodes (9): _claim_requested_event(), _completed_dependency_release_sequence(), Any, Deterministic knowledge-wave claim gating and state lineage validation., Bind a fully validated peer projection to the exact pre-claim state., Cross-check plan-derived locks, claim events, and immutable lineage bindings., validate_peer_claim_authority(), _validate_peer_insight_row() (+1 more)

### Community 126 - "observations.py"
Cohesion: 0.10
Nodes (42): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Run-wide, privacy-safe network anomaly capture and Lead reconciliation. The…, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations() (+34 more)

### Community 127 - "test_cross_agent_browser_identity.py"
Cohesion: 0.18
Nodes (9): browser_binding_attestation(), browser_binding_revocation(), Build the exact sealed provider revocation for an active binding., Build the exact sealed provider-open receipt for one reserved lane., readable_probe(), materialize_browser_binding_input(), Write the exact sealed binding input requested by a run-next action., CrossAgentBrowserIdentityCliTests (+1 more)

### Community 128 - "browser_queue_fixture.py"
Cohesion: 0.29
Nodes (4): discover_browser_workflows(), prepare_browser_run(), Author synthetic inputs only; native commands and the real host own all…, Local real Chromium discovery with controlled schema-bound drafts; no provider.

### Community 129 - "CompanionIntegrityTests"
Cohesion: 0.22
Nodes (3): CompanionIntegrityTests, CompletedProcess, Behavioral checks for companion integrity validation without launching browsers.

### Community 130 - "Path"
Cohesion: 0.49
Nodes (3): learning_session(), OrchestrationKnowledgeGateCliTests, Path

### Community 131 - "agent_summary.py"
Cohesion: 0.48
Nodes (6): _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents()

### Community 133 - "validate_decision_results"
Cohesion: 0.40
Nodes (5): Any, Path, Re-read every retest PNG and sidecar from its evidence-bound output directory., validate_decision_results(), validate_retest_capture_files()

### Community 134 - "record_performance_span"
Cohesion: 0.20
Nodes (17): _benchmark(), Any, Emit, CLI handlers for explicitly non-authoritative performance telemetry., _record_span(), _reuse_summary(), _summary(), load_performance_spans() (+9 more)

### Community 137 - "validate_plan"
Cohesion: 0.13
Nodes (48): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+40 more)

### Community 144 - "browser_fixture.mjs"
Cohesion: 0.40
Nodes (4): interactions, lines, requests, server

### Community 147 - "plan_fixture"
Cohesion: 0.07
Nodes (17): _bind_workflow_sources(), plan_fixture(), Bind workflow source descriptors into the sealed intake authority., Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), lead_context(), Small fixtures for the Lead-only attachment-lease execution path., DeploymentIdentityTests (+9 more)

### Community 161 - "build_parser"
Cohesion: 0.31
Nodes (18): ArgumentParser, _add_action_authority_arguments(), _add_action_parsers(), add_common_input(), _add_finalization_authority_arguments(), add_github_parsers(), add_jira_parsers(), _add_ledger_arguments() (+10 more)

### Community 162 - "validate_pr_body.cjs"
Cohesion: 0.39
Nodes (8): fs, main(), readableText(), REQUIRED_CHECKS, REQUIRED_SECTIONS, sections(), validatePullRequestBody(), withoutComments()

### Community 166 - "semantic-release-notes.cjs"
Cohesion: 0.46
Nodes (7): classify(), clean(), compareText(), generateNotes(), GROUPS, plural(), renderEntry()

### Community 169 - "WorkerTurnController"
Cohesion: 0.18
Nodes (10): Any, Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., One durable browser binding used by an assignment-local action loop., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local., WorkerRecoveryResult (+2 more)

## Knowledge Gaps
- **157 isolated node(s):** `{ releaseRules }`, `lines`, `interactions`, `requests`, `server` (+152 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **20 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `HarnessError`, `test_jira_attachments.py`, `validate_decision_results`, `record_performance_span`, `document_digest`, `validate_plan`, `core.py`, `cli/__init__.py`, `has_secret`, `jira.py`, `round_path`, `mapper_execution.py`, `peer.py`, `Any`, `validate_orchestration_state`, `mapper_discovery.py`, `validate_browser_resources`, `expect_object`, `orchestration_commands.py`, `digest`, `github_attachments.py`, `browser_bindings.py`, `storage.py`, `run_next_remediation.py`, `run_next.py`, `test_orchestration_knowledge_gate.py`, `feedback.py`, `memory_commands.py`, `action_review.py`, `seal_artifact`, `finalization.py`, `passing_handoff`, `build_initial_orchestration_state`, `benchmark.py`, `orchestration/workflow.py`, `mapper_receipts.py`, `manifest_build.py`, `orchestration/__init__.py`, `run_next_authority.py`, `build_result_handoff`, `intake.py`, `host_executor.py`, `performance.py`, `compile_plan_assignments`, `validate_agent_packet`, `run_next_delivery.py`, `assert_session_cleanup`, `compile_reuse_input`, `learning_commands.py`, `knowledge.py`, `observations.py`?**
  _High betweenness centrality (0.163) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `fail`, `write_json`, `document_digest`, `validate_plan`, `core.py`, `cli/__init__.py`, `run_cli`, `run_skill_evals.py`, `mapper_execution.py`, `mapper_discovery.py`, `validate_browser_resources`, `expect_object`, `orchestration_commands.py`, `WorkerTurnController`, `github_attachments.py`, `test_performance_telemetry.py`, `MemoryStore`, `test_jira_api_upload.py`, `browser_bindings.py`, `run_finalization.py`, `storage.py`, `finalization_learning.py`, `test_orchestration_knowledge_gate.py`, `feedback.py`, `memory_commands.py`, `action_review.py`, `seal_artifact`, `_validate_test_state`, `finalization.py`, `BrowserCapabilityCache`, `materialize_completed_run`, `MemorySanitizationCacheTests`, `BrowserBindingStore`, `manifest_build.py`, `orchestration/__init__.py`, `run_next_authority.py`, `test_skill_evals.py`, `_process_record`, `build_result_handoff`, `host_executor.py`, `test_model_policy.py`, `planning/templates.py`, `run_process`, `compile_plan_assignments`, `validate_agent_packet`, `assert_session_cleanup`, `run_trial`, `learning_commands.py`, `observations.py`, `test_cross_agent_browser_identity.py`?**
  _High betweenness centrality (0.087) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `HarnessError`, `CaptureLocatorBindingTests`, `qa_harness.py`, `write_json`, `run_cli`, `jira.py`, `round_path`, `initialize_run_for_plan`, `_completed_authority`, `deployment_identity`, `attachment_lease_observation`, `HarnessSecurityFinalizationTests`, `storage.py`, `test_orchestration_knowledge_gate.py`, `seal_artifact`, `._authority`, `merge_run_fixture`, `passing_handoff`, `console_observations_fixture`, `test_run_next_delivery_tail.py`, `materialize_completed_run`, `build_finding_readiness`, `BrowserFixture`, `cms_plan_fixture`, `compile_plan_assignments`, `validate_agent_packet`, `GitHubScreenshotsTests`, `compile_reuse_input`, `test_cross_agent_browser_identity.py`?**
  _High betweenness centrality (0.071) - this node is a cross-community bridge._
- **Are the 47 inferred relationships involving `HarnessError` (e.g. with `BrowserFixture` and `FingerprintCleanupError`) actually correct?**
  _`HarnessError` has 47 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `lines`, `interactions` to the rest of the system?**
  _157 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10974539069359086 - nodes in this community are weakly interconnected._
- **Should `single_run_next_action` be split into smaller, more focused modules?**
  _Cohesion score 0.1173054587688734 - nodes in this community are weakly interconnected._