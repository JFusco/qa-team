# Graph Report - qa-team  (2026-09-28)

## Corpus Check
- 352 files · ~325,779 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4572 nodes · 20257 edges · 151 communities (128 shown, 23 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 556 edges (avg confidence: 0.63)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `33a1d081`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- lifecycle.py
- configuration.py
- test_jira_api_upload.py
- fail
- plan_fixture
- host_executor.py
- verify_artifact_seal
- enable_learning_workspace
- SetupScriptTests
- mapper_execution.py
- render_ticket
- cli/__init__.py
- catalog.py
- learning_summary.py
- on-merge-sync.cjs
- jira.py
- intake.py
- audit-plan-candidates.cjs
- playwright_capture.mjs
- run_skill_evals.py
- lanes.py
- start_browser_call
- MemoryStore
- finalization.py
- host_authority.py
- plans.cjs
- wiki-graph.cjs
- attachment_lease.py
- browser.py
- archive-plan.cjs
- viewer.js
- routing.cjs
- HarnessTicketProviderTests
- OrchestrationStore
- common.cjs
- digest
- scripts
- build_agent_identity
- test_memory_delivery_v2.py
- record_binding.py
- github_attachments.py
- test_harness_architecture.py
- Path
- check-release-commit.selftest.cjs
- devDependencies
- run_cli
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- WorkerTurnController
- JiraApi
- BrowserCapabilityCache
- build_parser
- canonical_json
- RetestCaptureBindingTests
- write_json
- setup.sh
- package.json
- document_digest
- validate_orchestration_state
- browser_state_commands.py
- HarnessError
- DeliveryGateTests
- test_memory_cli.py
- routing.js
- validate_package
- learning_loop_e2e_fixtures.py
- playwright_host.mjs
- learning_identity.py
- expect_keys
- seal_artifact
- execution/__init__.py
- action_review.py
- ._prepared
- ._authority
- JiraUploadRecoveryTests
- expect_object
- orchestration/__init__.py
- feedback_comparison.py
- result_handoff.py
- model_policy.py
- tool_id
- refresh_plan_intake
- run_next.py
- ActionSelectionRemediationTests
- bootstrap.py
- @commitlint/config-conventional
- materialize_completed_run
- Path
- MemorySanitizationCacheTests
- FixtureHandler
- .initialize_run
- SkillEvaluationTests
- finalization_learning.py
- test_worker_turn.py
- test_learning_trace_roles.py
- reconcile-merges.cjs
- test_skill_evals.py
- isolation_prefix
- build_result_handoff
- prepare
- BrowserBindingStore
- performance.py
- test_execution_simplification_e2e.py
- run_trial
- cms_plan_fixture
- run_process
- ledger.py
- GitHubScreenshotsTests
- SecretScanCacheTests
- core.py
- assert_session_cleanup
- refresh-issue-state.cjs
- doctor.py
- compile_reuse_input
- learning_commands.py
- CompanionHostTests
- peer.py
- .initialize
- Q: How should the GitHub issue creator and Jira ticket creator be generalized for global use without QA Team, CEC, handoff, or screenshot coupling?
- CompanionIntegrityTests
- materialize_cli_peer_run
- CaptureLocatorBindingTests
- run_next_delivery.py
- validate_agent_packet
- Q: CEC is just one project though - we shouldn't be targeting one project - those fields exist on bug tickets no matter what project
- Q: Adversarially review the canonical GitHub issue creator implementation before commit, push, PR, and merge.
- validate_plan
- Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?
- test_performance_telemetry.py
- planning/templates.py
- Q: Where should the GitHub issue creator be canonicalized and which QA Team validation and delivery contracts must it align with?
- browser_fixture.mjs
- PlaywrightHostTests
- IntakeContractTests
- test_orchestration_state_store.py
- benchmark.py
- merge_referral_outcomes
- authenticated-session.sh
- capture-workflow.sh
- form-automation.sh
- test_performance_benchmark.py
- RunNextAdvanceTests
- validate_pr_body.cjs
- performance_commands.py
- compile_plan_assignments
- semantic-release-notes.cjs
- PullRequestBodyTests
- ReleaseNotesTests
- chrome-devtools-mcp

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

## Communities (151 total, 23 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.10
Nodes (72): load_ticket_action_authority(), parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., Resolve required current-authority approval for one provider write., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check() (+64 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.10
Nodes (53): _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session(), _persist_immutable() (+45 more)

### Community 2 - "configuration.py"
Cohesion: 0.18
Nodes (29): build_learning_session(), build_memory_configuration(), build_memory_review_queue(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration() (+21 more)

### Community 3 - "test_jira_api_upload.py"
Cohesion: 0.10
Nodes (31): Ticket targets, validation, rendering, and tracking internals., attachment_name(), evidence_description(), main(), Any, Path, No match permits an initial upload; an uncertain upload always requires a new…, Append deterministic filename/caption bullets without changing other rich nodes. (+23 more)

### Community 4 - "fail"
Cohesion: 0.12
Nodes (41): expect_url(), fail(), canonical_http_origin(), CaptureTargetBinding, Any, Path, Playwright capture, evidence, and finding identity validation., Exact build and origin authority for one capture phase. (+33 more)

### Community 5 - "plan_fixture"
Cohesion: 0.04
Nodes (50): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, _bind_workflow_sources(), cms_publish_trace_fixture(), plan_fixture(), Bind workflow source descriptors into the sealed intake authority., Overwrite fixture knowledge edges with the harness risk/scope projection. (+42 more)

### Community 6 - "host_executor.py"
Cohesion: 0.10
Nodes (23): AgentBrowserHost, BrowserHost, execute_browser_queue(), _has_unredacted_credential_field(), HostFailure, make_browser_host(), _now(), process_group_exists() (+15 more)

### Community 7 - "verify_artifact_seal"
Cohesion: 0.08
Nodes (73): canonical_text(), verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., Validate exactly one canonical public memory artifact kind., Bind a process-local validation result to sealed bytes and exact context., _remember_validated_artifact(), _validate_candidates() (+65 more)

### Community 8 - "enable_learning_workspace"
Cohesion: 0.18
Nodes (14): cli_json_bytes(), enable_learning_workspace(), initialize_run_for_plan(), MemoryCliSurfaceTests, Any, Path, read_physical_packets(), _agent_packets() (+6 more)

### Community 9 - "SetupScriptTests"
Cohesion: 0.13
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "mapper_execution.py"
Cohesion: 0.19
Nodes (25): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), build_mapper_result() (+17 more)

### Community 11 - "render_ticket"
Cohesion: 0.15
Nodes (26): jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract., descendants(), JiraFormattingTests, Verify deterministic rich-text structure, fact preservation and shared delivery., Any (+18 more)

### Community 12 - "cli/__init__.py"
Cohesion: 0.21
Nodes (16): advance_run(), _local_arguments(), Any, Path, Amortize CLI startup across canonical, local Lead bookkeeping commands. Every…, Allow only native-emitted local commands, with all paths in this run., dispatch(), main() (+8 more)

### Community 13 - "catalog.py"
Cohesion: 0.13
Nodes (37): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+29 more)

### Community 14 - "learning_summary.py"
Cohesion: 0.15
Nodes (23): memory_delivery_bindings(), memory_delivery_receipts_digest(), packet_rows(), Any, Normalize the persisted specialist packet set without inventing rows., Return the exact structured bindings physically carried by packet bytes., Bind the exact accepted specialist validation-receipt set., blocked_memory_learning_summary() (+15 more)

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
Cohesion: 0.13
Nodes (22): field_format(), jira_issue_identity(), jira_readback_fields(), jira_required_fields(), jira_site(), jira_summary_query(), _numeric_id(), parse_jira_url() (+14 more)

### Community 17 - "intake.py"
Cohesion: 0.18
Nodes (18): bind_intake(), blocking_intake_questions(), build_mapper_packet(), Any, Bind one revision to its exact predecessor and preserve prior decisions., validate_intake_lineage(), _project_mapper_memory(), Any (+10 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "run_skill_evals.py"
Cohesion: 0.17
Nodes (17): _bounded_pid_list(), child_environment(), _darwin_libproc(), _direct_child_pids(), _fingerprinted_processes(), _ProcBSDInfo, _process_record(), Keep host authentication; local fixture runs do not need tracker secrets. (+9 more)

### Community 21 - "lanes.py"
Cohesion: 0.11
Nodes (29): assignment_lane_authority_digest(), assignment_lane_authority_projection(), _assignment_rows(), build_assignment_lanes(), _optional_digest(), _optional_stable_id(), Any, Per-assignment orchestration lanes and deterministic ready-set scheduling. (+21 more)

### Community 22 - "start_browser_call"
Cohesion: 0.16
Nodes (9): Append the next immutable plan-compiled browser action. The caller supplies…, start_browser_call(), ExecutionQueueAdversarialTests, _finish_queue(), _finish_readiness(), _plan_packet_state(), Close the specialist call, revoke it, bind Lead, and transfer lineage., _reseal_action() (+1 more)

### Community 23 - "MemoryStore"
Cohesion: 0.18
Nodes (11): init_memory_store(), MemoryStore, Any, Path, PathLike, Persist every distinct receipt as immutable source-keyed history., Read catalog and immutable promotion history under one lock., Create an empty generation-zero catalog, or verify an exact existing one. (+3 more)

### Community 24 - "finalization.py"
Cohesion: 0.07
Nodes (81): _decision_queue(), has_secret(), _derive_outcome(), finalize_run(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting., _summarize_coverage() (+73 more)

### Community 25 - "host_authority.py"
Cohesion: 0.21
Nodes (9): seal_browser_binding_attestation(), host_worker_digest(), lead_host_input(), Any, Path, Lead-only CDP authority is derived from real host observations and process…, attestation(), BrowserBindingContractTests (+1 more)

### Community 26 - "plans.cjs"
Cohesion: 0.12
Nodes (28): fromArgs(), { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, digest() (+20 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.13
Nodes (25): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, atomicWrite(), slash() (+17 more)

### Community 28 - "attachment_lease.py"
Cohesion: 0.19
Nodes (25): append_browser_attachment_lease(), _assignment_map(), attachment_lease_input_path(), attachment_lease_status(), _build_lease(), _current_context(), _expected_executor(), next_attachment_lease_sequence() (+17 more)

### Community 29 - "browser.py"
Cohesion: 0.05
Nodes (54): validate_top(), Any, Validate exact after/before binding and state-specific proof., validate_browser_call_after(), assess_authorized_intermediate(), _call_timestamp(), _claim_for_call(), _intermediate_mismatch_reason() (+46 more)

### Community 30 - "archive-plan.cjs"
Cohesion: 0.09
Nodes (38): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+30 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.15
Nodes (25): adjacency(), edgeCost(), edgeKey(), edgeType(), EVIDENCE_TYPE_PRIORITY, formatBytes(), formatGithubRef(), formatRoute() (+17 more)

### Community 34 - "OrchestrationStore"
Cohesion: 0.19
Nodes (10): OrchestrationStore, Any, Path, PathLike, Create generation-zero state exactly once under the mutation lock., Apply a global transition if the complete inspected snapshot is current., Remove one lane's mutable rows so a lane CAS cannot edit peers/global authority., Merge one lane transition while accepting unrelated lane progress. (+2 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "digest"
Cohesion: 0.11
Nodes (46): digest(), _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates() (+38 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, lint:commit, lint:commits:last, lint:pr (+18 more)

### Community 38 - "build_agent_identity"
Cohesion: 0.39
Nodes (8): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents()

### Community 39 - "test_memory_delivery_v2.py"
Cohesion: 0.20
Nodes (9): orchestration_state_fixture(), Reduce bound fixture handoffs through canonical risk-derived waves., _completed_authority(), _match(), MemoryPacketDeliveryV2Tests, _plan(), Any, _selection() (+1 more)

### Community 40 - "record_binding.py"
Cohesion: 0.38
Nodes (11): _binding_case_selectors(), _binding_console_safe(), _binding_overlap(), _binding_payload(), _binding_project_match(), _binding_score(), _binding_variant_compatible(), project_memory_selection() (+3 more)

### Community 41 - "github_attachments.py"
Cohesion: 0.19
Nodes (23): append_screenshots(), image_receipts(), image_reference(), marker(), Any, Path, Exact GitHub screenshot references, staging, and saved-body receipts., saved_assets() (+15 more)

### Community 42 - "test_harness_architecture.py"
Cohesion: 0.18
Nodes (11): AST, AsyncFunctionDef, FunctionDef, ImportFrom, HarnessArchitectureTests, _implementation_files(), _is_declarative_builder(), _module_name() (+3 more)

### Community 43 - "Path"
Cohesion: 0.30
Nodes (6): Path, clean_git_environment(), HuskyHookParityTests, make_executable(), PrePushHookTests, CompletedProcess

### Community 44 - "check-release-commit.selftest.cjs"
Cohesion: 0.14
Nodes (14): { releaseRules }, git(), releaseCommits(), { analyzeCommits }, analyzedRelease(), assert, { classifyCommit, releaseRules }, main() (+6 more)

### Community 45 - "devDependencies"
Cohesion: 0.10
Nodes (21): agent-browser, @commitlint/cli, husky, devDependencies, agent-browser, @commitlint/cli, husky, @playwright/test (+13 more)

### Community 46 - "run_cli"
Cohesion: 0.09
Nodes (18): seal_browser_binding_revocation(), _attestation(), BrowserBindingCliTests, Path, _reserved_specialist(), _schedule(), Run the public Python CLI boundary and decode its JSON-line output., run_cli() (+10 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.32
Nodes (4): node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "WorkerTurnController"
Cohesion: 0.18
Nodes (9): Any, Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local., WorkerLoopResult, WorkerRecoveryResult (+1 more)

### Community 50 - "JiraApi"
Cohesion: 0.13
Nodes (12): issue_destination(), JiraApi, JiraApiError, NoRedirect, numeric_id(), Any, Exception, QA-owned Jira Cloud attachment client; credentials stay in environment and… (+4 more)

### Community 51 - "BrowserCapabilityCache"
Cohesion: 0.14
Nodes (10): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+2 more)

### Community 52 - "build_parser"
Cohesion: 0.32
Nodes (17): ArgumentParser, _add_action_authority_arguments(), _add_action_parsers(), add_common_input(), _add_finalization_authority_arguments(), add_github_parsers(), add_jira_parsers(), _add_ledger_arguments() (+9 more)

### Community 53 - "canonical_json"
Cohesion: 0.09
Nodes (60): canonical_json(), _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition. (+52 more)

### Community 55 - "write_json"
Cohesion: 0.12
Nodes (23): MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), materialize_canonical_learning_run(), MemoryBindingTests, Any, Path, Complete one stable run after automatic plan recall and packet projection. (+15 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.17
Nodes (11): description, engines, node, name, packageManager, pnpm, ignoredBuiltDependencies, private (+3 more)

### Community 58 - "document_digest"
Cohesion: 0.09
Nodes (43): document_digest(), AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., _merge_handoff_content(), merge_referral_candidates(), Any, Namespaced specialist findings retain source evidence and join ordinary Lead…, _child_metadata() (+35 more)

### Community 59 - "validate_orchestration_state"
Cohesion: 0.07
Nodes (60): Validate one canonical expected or observed browser predicate/value., validate_action_observation(), complete_browser_call(), Any, Close packet-compiled browser calls with fenced executor proof., Close the current call and bind the result to its fenced executor., _seal_state(), _deferred_recovery_assignment_ids() (+52 more)

### Community 60 - "browser_state_commands.py"
Cohesion: 0.32
Nodes (21): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+13 more)

### Community 61 - "HarnessError"
Cohesion: 0.18
Nodes (32): HarnessError, Exception, Expected command failure with a stable machine-readable code., _check(), _console_authority(), diagnose_retention(), _exists(), _output_state() (+24 more)

### Community 62 - "DeliveryGateTests"
Cohesion: 0.17
Nodes (8): collect(), layer(), main(), Path, Partition one stable flat suite without overlap or omission., shard(), DeliveryGateTests, TestSuite

### Community 63 - "test_memory_cli.py"
Cohesion: 0.04
Nodes (71): attachment_lease_observation(), attest_fixture_browser_binding(), bootstrap_decision(), bootstrap_decision_for_setup(), bootstrap_observation(), browser_binding_attestation(), browser_binding_revocation(), lead_attachment_lease_observation() (+63 more)

### Community 65 - "validate_package"
Cohesion: 0.22
Nodes (12): Path, SkillPackageValidationTests, frontmatter(), main(), openai_interface(), Path, qualify(), Return structural errors and warnings for one skill package. (+4 more)

### Community 66 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.15
Nodes (30): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+22 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.06
Nodes (53): AgentBrowserDriver, exec, executable, packagePath, require, actions, CREDENTIAL_FIELD_REFERENCE, CREDENTIAL_NAME (+45 more)

### Community 68 - "learning_identity.py"
Cohesion: 0.26
Nodes (14): build_learning_trace(), build_persisted_learning_trace(), _fixed_target(), load_persisted_mapper_validation(), project_target_agents(), Any, Roster-bound target identity projections for observable learning., Build cross-role source-to-evidence rows from persisted receipts. (+6 more)

### Community 69 - "expect_keys"
Cohesion: 0.07
Nodes (90): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), expect_digest(), expect_id_list(), expect_int(), expect_keys() (+82 more)

### Community 70 - "seal_artifact"
Cohesion: 0.09
Nodes (58): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor() (+50 more)

### Community 72 - "action_review.py"
Cohesion: 0.12
Nodes (36): build_action_selection_from_input(), build_developer_action_review(), build_intake_action_selection(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build a digest-bound board whose typed selections cannot drift. (+28 more)

### Community 74 - "._prepared"
Cohesion: 0.12
Nodes (13): ExecutionProofPromotionTests, MemoryPersistedRecallGateTests, Path, _read(), _approval(), _invoke(), MemoryReviewCliV2Tests, Any (+5 more)

### Community 76 - "JiraUploadRecoveryTests"
Cohesion: 0.18
Nodes (11): artifact_paths(), binding(), main(), Any, Namespace, Path, upload(), upload_state() (+3 more)

### Community 77 - "expect_object"
Cohesion: 0.08
Nodes (89): expect_enum(), expect_list(), expect_object(), expect_shell_safe_argument(), expect_string(), expect_string_list(), Reject strings that execute or escape when a downstream CLI uses double quotes., validate_expectation_source() (+81 more)

### Community 78 - "orchestration/__init__.py"
Cohesion: 0.08
Nodes (48): _load_skill_version(), Stable schema, status, routing, and safety constants., Read the installable skill version from its single package authority., expect_bool(), Any, Structured QA, product, environment, and provider blockers., Validate blocker domains without conflating product and harness failures., validate_blockers() (+40 more)

### Community 79 - "feedback_comparison.py"
Cohesion: 0.14
Nodes (32): _assignment_for_case(), derive_memory_effects(), _execution_queue(), memory_effect_for_binding(), Any, Canonical structural effects for specialist memory bindings., Derive the only currently supported specialist plan effect. Delivery alone…, _record_payload() (+24 more)

### Community 80 - "result_handoff.py"
Cohesion: 0.39
Nodes (8): _coverage(), FindingDisposition, Any, Deterministic, complete human handoff projected from accepted run artifacts., render_result_handoff(), _screenshot_delivery(), _text(), TypedDict

### Community 81 - "model_policy.py"
Cohesion: 0.25
Nodes (11): build_model_policy(), build_model_retry(), model_for_role(), Any, Current model routing and bounded runtime-attempt contracts. These records…, Do not convert a requested model or desktop declaration into observation., Bind one retry to a stopped routine attempt and an explicit scoped grant., validate_model_runtime() (+3 more)

### Community 83 - "refresh_plan_intake"
Cohesion: 0.04
Nodes (8): Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), Compiled assignments preserve expertise/independence without risk-based waits., HarnessContractFinalizationTests, HarnessContractTests, capability_block(), escalate_first_assignment(), ModelRoutingContractTests

### Community 84 - "run_next.py"
Cohesion: 0.07
Nodes (98): is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., can_start_unbound_lead_claim(), is_unbound_lead_execution(), Any, Eligibility for serialized Lead execution using attachment leases only., Exclude durable bindings and any specialist execution or takeover history., Only a fresh reserved assignment may enter the lease-only path. (+90 more)

### Community 86 - "bootstrap.py"
Cohesion: 0.08
Nodes (43): bind_browser_session_alias(), Any, Canonical executor-local browser alias binding., Append one proven executor-local alias to a stable browser identity., build_browser_bootstrap_decision(), _derive_capability(), Any, Bounded browser-allocation preflight and deterministic execution-mode policy. (+35 more)

### Community 88 - "materialize_completed_run"
Cohesion: 0.12
Nodes (22): derive_candidates(), init_memory(), materialize_completed_run(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation., Use the candidate artifact's sealed decision time explicitly. (+14 more)

### Community 93 - ".initialize_run"
Cohesion: 0.29
Nodes (6): allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe()

### Community 94 - "SkillEvaluationTests"
Cohesion: 0.12
Nodes (3): aggregate(), load_cases(), SkillEvaluationTests

### Community 95 - "finalization_learning.py"
Cohesion: 0.19
Nodes (24): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+16 more)

### Community 96 - "test_worker_turn.py"
Cohesion: 0.18
Nodes (13): Barrier, One durable browser binding used by an assignment-local action loop., WorkerTurn, _assignment(), _controller(), FailingOpenAdapter, FailingResumeAdapter, FakeAdapter (+5 more)

### Community 97 - "test_learning_trace_roles.py"
Cohesion: 0.30
Nodes (8): CrossRoleLearningProjectionTests, _lead_only_authority(), _discovery(), _mapper_intake(), MapperMemoryReceiptTests, _packet_with_records(), Path, _result()

### Community 98 - "reconcile-merges.cjs"
Cohesion: 0.18
Nodes (17): remoteSlug(), collectPulls(), copyWikiForDryRun(), { execFileSync }, flattenPages(), fs, githubRequest(), isWikiBotPull() (+9 more)

### Community 101 - "test_skill_evals.py"
Cohesion: 0.17
Nodes (20): cleanup_fingerprinted_processes(), _fingerprint_decisions(), FingerprintCleanupError, _freeze_fingerprint(), ProcessIdentity, ProcessRecord, CompletedProcess, The runner could not prove teardown of a fingerprinted launch. (+12 more)

### Community 102 - "isolation_prefix"
Cohesion: 0.20
Nodes (15): _create_git_object_probe(), create_sandbox_fingerprint(), _darwin_sandbox(), git_isolation_layout(), _git_output(), isolation_prefix(), Any, Path (+7 more)

### Community 103 - "build_result_handoff"
Cohesion: 0.27
Nodes (6): build_result_handoff(), Require a one-to-one disposition for every accepted finding. Readiness is…, Child outcomes and nested coverage remain visible in the parent handoff., inputs(), Result delivery invariants without file-layout or narrative assertions., ResultHandoffTests

### Community 104 - "prepare"
Cohesion: 0.32
Nodes (7): case_operations(), operation(), prepare(), Synthetic inputs for live trials; only the shipped harness produces receipts., Bootstrap real reducer authority up to the first browser assignment., grade(), Grade already-validated native state against independently observed effects.

### Community 105 - "BrowserBindingStore"
Cohesion: 0.41
Nodes (5): BrowserBindingStore, Any, Path, PathLike, Immutable, non-secret materialization of provider binding receipts.

### Community 106 - "performance.py"
Cohesion: 0.20
Nodes (26): _assignment_concurrency(), _coordination_rates(), _critical_path(), _delegation_wait(), _distribution(), _execution_mode(), _expect_number(), _expect_rfc3339() (+18 more)

### Community 108 - "test_execution_simplification_e2e.py"
Cohesion: 0.18
Nodes (14): author(), main(), Path, Path, reuse_summary(), fixture_plan(), now(), Real Lead CDP fallback: compiled intent through executed browser proof and… (+6 more)

### Community 109 - "run_trial"
Cohesion: 0.11
Nodes (12): affected_skills(), BrowserFixture, host_command(), main(), Map the canonical validator to the evaluator's zero-tolerance gate., Small explicit mapping; shared authority/execution changes select all., run_trial(), runtime_blocker() (+4 more)

### Community 110 - "cms_plan_fixture"
Cohesion: 0.17
Nodes (4): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, profile_plan()

### Community 111 - "run_process"
Cohesion: 0.16
Nodes (14): _cleanup_tracked_processes(), cleanup_trial_processes(), confirm_trial_cleanup(), launch_tracked_process(), Popen, Fast-path ancestry tracker; Seatbelt fingerprinting is authoritative., Arm trusted descendant tracking before any evaluated code can run., Portable fallback for unit probes that do not run under Seatbelt. (+6 more)

### Community 112 - "ledger.py"
Cohesion: 0.09
Nodes (50): cms_legacy_finding_identity(), derive_disposition(), evidence_dimension(), finding_key(), required_provider_fields(), summarize_checkpoints(), tracking_key(), unique_sorted() (+42 more)

### Community 116 - "GitHubScreenshotsTests"
Cohesion: 0.15
Nodes (4): FakeGitHub, GitHubScreenshotsTests, Path, A saved remote model: writes replace local refs exactly as gh does.

### Community 118 - "core.py"
Cohesion: 0.09
Nodes (36): build_assignment_identity(), canonical_ticket_target(), derive_checkpoint_disposition(), Any, Shared constants, deterministic serialization, and validation primitives., Require an exact, unambiguous logical identity from the fixed roster., Project a unique task identity for one fixed-roster assignment slot., Require an exact fixed-roster identity and deterministic task slot label. (+28 more)

### Community 119 - "assert_session_cleanup"
Cohesion: 0.22
Nodes (5): assert_session_cleanup(), Path, Authentication recovery state must be gone before a run is finalized., Encrypt real recovery artifacts and reject mismatched scopes or unsafe paths., SessionRecoveryTests

### Community 120 - "refresh-issue-state.cjs"
Cohesion: 0.18
Nodes (21): advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery(), normalizeRepository(), parseGithubQuery(), ref() (+13 more)

### Community 121 - "doctor.py"
Cohesion: 0.10
Nodes (43): _active_session(), _annotation(), build_console_annotations(), _candidate_records(), console_authority_digest(), _derive_console_annotations(), _exact_known_noise(), load_console_authorities() (+35 more)

### Community 123 - "compile_reuse_input"
Cohesion: 0.22
Nodes (5): compile_reuse_input(), Bind exact path parameters; never rewrite selectors, assertions or effects., Resolve whole workflows or individual steps; leave all coverage untouched., _route_bind(), WorkflowReuseTests

### Community 124 - "learning_commands.py"
Cohesion: 0.12
Nodes (43): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+35 more)

### Community 126 - "peer.py"
Cohesion: 0.05
Nodes (70): _record_observation(), append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Run-wide, privacy-safe network anomaly capture and Lead reconciliation. The…, Return the correlation-safe fingerprint shared by repeated occurrences. (+62 more)

### Community 128 - "Q: How should the GitHub issue creator and Jira ticket creator be generalized for global use without QA Team, CEC, handoff, or screenshot coupling?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: How should the GitHub issue creator and Jira ticket creator be generalized for global use without QA Team, CEC, handoff, or screenshot coupling?, Source Nodes

### Community 129 - "CompanionIntegrityTests"
Cohesion: 0.22
Nodes (3): CompanionIntegrityTests, CompletedProcess, Behavioral checks for companion integrity validation without launching browsers.

### Community 130 - "materialize_cli_peer_run"
Cohesion: 0.51
Nodes (4): learning_session(), materialize_cli_peer_run(), OrchestrationKnowledgeGateCliTests, Path

### Community 133 - "run_next_delivery.py"
Cohesion: 0.16
Nodes (31): command_action(), input_action(), ledger_flags(), _load_review_selection(), Any, Authority, Path, Deterministic ticket preparation and delivery stages for ``run-next``. (+23 more)

### Community 134 - "validate_agent_packet"
Cohesion: 0.13
Nodes (15): project_memory_delivery(), Project one assignment's compact, binding-aware memory envelope., project_companions(), Any, Include explicit scoped expertise and tools needed by selected operations., assignment_intake_projection(), _attempt_lineage_id(), build_agent_packets() (+7 more)

### Community 135 - "Q: CEC is just one project though - we shouldn't be targeting one project - those fields exist on bug tickets no matter what project"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: CEC is just one project though - we shouldn't be targeting one project - those fields exist on bug tickets no matter what project, Source Nodes

### Community 136 - "Q: Adversarially review the canonical GitHub issue creator implementation before commit, push, PR, and merge."
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Adversarially review the canonical GitHub issue creator implementation before commit, push, PR, and merge., Source Nodes

### Community 137 - "validate_plan"
Cohesion: 0.14
Nodes (42): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+34 more)

### Community 138 - "Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?, Source Nodes

### Community 139 - "test_performance_telemetry.py"
Cohesion: 0.17
Nodes (17): build_performance_span(), load_performance_spans(), measure_performance_span(), performance_span_path(), _prepare_spans_dir(), Path, Build a completed span whose duration comes only from a monotonic clock., Return the fixed non-authoritative path for one immutable span. (+9 more)

### Community 141 - "planning/templates.py"
Cohesion: 0.14
Nodes (20): build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document., build_intake_template(), Return a sealed, author-editable intake starting shape., build_plan_input_template(), build_plan_template() (+12 more)

### Community 142 - "Q: Where should the GitHub issue creator be canonicalized and which QA Team validation and delivery contracts must it align with?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Where should the GitHub issue creator be canonicalized and which QA Team validation and delivery contracts must it align with?, Source Nodes

### Community 144 - "browser_fixture.mjs"
Cohesion: 0.40
Nodes (4): interactions, lines, requests, server

### Community 145 - "PlaywrightHostTests"
Cohesion: 0.18
Nodes (3): PlaywrightHost, Default pinned Playwright executor., PlaywrightHostTests

### Community 147 - "IntakeContractTests"
Cohesion: 0.27
Nodes (4): affected_targets(), install_open_intake(), intake_question(), IntakeContractTests

### Community 148 - "test_orchestration_state_store.py"
Cohesion: 0.33
Nodes (8): Event, Queue, _assignments(), _initial_state(), _mutate_worker(), OrchestrationStateStoreTests, _reserve_transform(), _validate_test_state()

### Community 149 - "benchmark.py"
Cohesion: 0.29
Nodes (17): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+9 more)

### Community 150 - "merge_referral_outcomes"
Cohesion: 0.38
Nodes (4): merge_referral_outcomes(), A required child's unresolved or noncritical result cannot become a pass., completed_child(), ReferralReportTests

### Community 160 - "test_performance_benchmark.py"
Cohesion: 0.36
Nodes (6): benchmark_plan(), benchmark_spans(), multi_role_spans(), pair_fixture(), PerformanceBenchmarkTests, single_role_spans()

### Community 162 - "validate_pr_body.cjs"
Cohesion: 0.36
Nodes (8): fs, main(), readableText(), REQUIRED_CHECKS, REQUIRED_SECTIONS, sections(), validatePullRequestBody(), withoutComments()

### Community 163 - "performance_commands.py"
Cohesion: 0.43
Nodes (7): _benchmark(), Any, Emit, CLI handlers for explicitly non-authoritative performance telemetry., _record_span(), _reuse_summary(), _summary()

### Community 165 - "compile_plan_assignments"
Cohesion: 0.43
Nodes (4): compile_plan_assignments(), Any, Fill derived routing for intent-only plans; retain explicit historical inputs.…, AssignmentCompilerTests

### Community 166 - "semantic-release-notes.cjs"
Cohesion: 0.46
Nodes (7): classify(), clean(), compareText(), generateNotes(), GROUPS, plural(), renderEntry()

## Knowledge Gaps
- **174 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+169 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **23 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Work-memory lessons

**Preferred sources** — corroborated by past sessions; start here.
- `ticket_action.py` (2× useful, score=1.434952587)

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `lifecycle.py`, `test_jira_api_upload.py`, `run_next_delivery.py`, `validate_agent_packet`, `verify_artifact_seal`, `host_executor.py`, `validate_plan`, `mapper_execution.py`, `test_performance_telemetry.py`, `cli/__init__.py`, `catalog.py`, `learning_summary.py`, `jira.py`, `intake.py`, `benchmark.py`, `lanes.py`, `start_browser_call`, `finalization.py`, `host_authority.py`, `attachment_lease.py`, `browser.py`, `digest`, `compile_plan_assignments`, `github_attachments.py`, `canonical_json`, `document_digest`, `validate_orchestration_state`, `browser_state_commands.py`, `HarnessError`, `expect_keys`, `seal_artifact`, `action_review.py`, `expect_object`, `orchestration/__init__.py`, `feedback_comparison.py`, `result_handoff.py`, `model_policy.py`, `run_next.py`, `bootstrap.py`, `build_result_handoff`, `performance.py`, `ledger.py`, `core.py`, `assert_session_cleanup`, `doctor.py`, `compile_reuse_input`, `learning_commands.py`, `peer.py`?**
  _High betweenness centrality (0.156) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `lifecycle.py`, `configuration.py`, `test_jira_api_upload.py`, `fail`, `validate_agent_packet`, `verify_artifact_seal`, `host_executor.py`, `validate_plan`, `mapper_execution.py`, `test_performance_telemetry.py`, `cli/__init__.py`, `planning/templates.py`, `learning_summary.py`, `run_skill_evals.py`, `lanes.py`, `test_orchestration_state_store.py`, `MemoryStore`, `finalization.py`, `host_authority.py`, `browser.py`, `test_performance_benchmark.py`, `OrchestrationStore`, `compile_plan_assignments`, `github_attachments.py`, `run_cli`, `WorkerTurnController`, `JiraApi`, `BrowserCapabilityCache`, `canonical_json`, `write_json`, `document_digest`, `test_memory_cli.py`, `learning_identity.py`, `expect_keys`, `seal_artifact`, `action_review.py`, `._prepared`, `JiraUploadRecoveryTests`, `expect_object`, `orchestration/__init__.py`, `model_policy.py`, `refresh_plan_intake`, `run_next.py`, `bootstrap.py`, `MemorySanitizationCacheTests`, `.initialize_run`, `finalization_learning.py`, `test_skill_evals.py`, `build_result_handoff`, `BrowserBindingStore`, `run_trial`, `run_process`, `ledger.py`, `core.py`, `assert_session_cleanup`, `doctor.py`, `learning_commands.py`, `peer.py`, `.initialize`?**
  _High betweenness centrality (0.106) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `lifecycle.py`, `CaptureLocatorBindingTests`, `validate_agent_packet`, `enable_learning_workspace`, `jira.py`, `IntakeContractTests`, `start_browser_call`, `compile_plan_assignments`, `test_memory_delivery_v2.py`, `github_attachments.py`, `run_cli`, `PlaywrightCaptureTests`, `write_json`, `document_digest`, `test_memory_cli.py`, `learning_loop_e2e_fixtures.py`, `expect_keys`, `._authority`, `feedback_comparison.py`, `refresh_plan_intake`, `materialize_completed_run`, `.initialize_run`, `test_learning_trace_roles.py`, `test_execution_simplification_e2e.py`, `cms_plan_fixture`, `GitHubScreenshotsTests`, `compile_reuse_input`, `peer.py`, `.initialize`?**
  _High betweenness centrality (0.063) - this node is a cross-community bridge._
- **Are the 47 inferred relationships involving `HarnessError` (e.g. with `BrowserFixture` and `FingerprintCleanupError`) actually correct?**
  _`HarnessError` has 47 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _174 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10035087719298245 - nodes in this community are weakly interconnected._
- **Should `lifecycle.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0967741935483871 - nodes in this community are weakly interconnected._