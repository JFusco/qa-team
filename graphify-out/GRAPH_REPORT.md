# Graph Report - qa-team  (2026-09-25)

## Corpus Check
- 348 files · ~324,220 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4540 nodes · 20200 edges · 152 communities (131 shown, 21 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 550 edges (avg confidence: 0.63)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `f8436584`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- lifecycle.py
- configuration.py
- test_jira_attachments.py
- run_cli
- qa_harness.py
- host_executor.py
- verify_artifact_seal
- refresh_plan_intake
- SetupScriptTests
- load_mapper_packet_authority
- render_ticket
- cli/__init__.py
- catalog.py
- canonical_json
- on-merge-sync.cjs
- jira.py
- mapper_receipts.py
- audit-plan-candidates.cjs
- playwright_capture.mjs
- plan_fixture
- orchestration/__init__.py
- start_browser_call
- MemoryStore
- document_digest
- validate_browser_call_sidecars
- plans.cjs
- common.cjs
- attachment_lease.py
- OrchestrationFixtures
- archive-plan.cjs
- viewer.js
- routing.cjs
- run_next_authority.py
- OrchestrationStore
- repoRoot
- digest
- scripts
- run_next_execution.py
- _completed_authority
- timestamp_value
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
- run_finalization.py
- RetestCaptureBindingTests
- write_json
- setup.sh
- package.json
- storage.py
- validate_orchestration_state
- browser_state_commands.py
- doctor_retention.py
- DeliveryGateTests
- test_orchestration_knowledge_gate.py
- routing.js
- validate_package
- learning_loop_e2e_fixtures.py
- playwright_host.mjs
- learning_summary.py
- core.py
- memory_commands.py
- execution/__init__.py
- action_review.py
- seal_artifact
- ._authority
- JiraUploadRecoveryTests
- fail
- expect_stable_id
- passing_handoff
- peer.py
- test_model_policy.py
- orchestration_commands.py
- scan_fixture
- run_next.py
- ActionSelectionRemediationTests
- orchestration/workflow.py
- expect_id_list
- materialize_completed_run
- learning_plan
- MemorySanitizationCacheTests
- ._prepared
- FixtureHandler
- build_agent_identity
- SkillEvaluationTests
- finalization_learning.py
- worker_turn.py
- test_learning_trace_roles.py
- reconcile-merges.cjs
- run_next_preplan.py
- expect_object
- SandboxFingerprint
- test_skill_evals.py
- build_result_handoff
- run_skill_evals.py
- BrowserBindingStore
- performance.py
- test_orchestration_contract.py
- BrowserFixture
- run_trial
- cms_plan_fixture
- run_process
- manifest_build.py
- memory_run_finalization_fixtures.py
- finalize_run
- finalize_memory_learning_summary
- GitHubScreenshotsTests
- SecretScanCacheTests
- build_run_next_batch
- assert_session_cleanup
- refresh-issue-state.cjs
- doctor.py
- rendering.py
- compile_reuse_input
- learning_commands.py
- CompanionHostTests
- run_next_contract.py
- .initialize
- Q: How should the GitHub issue creator and Jira ticket creator be generalized for global use without QA Team, CEC, handoff, or screenshot coupling?
- CompanionIntegrityTests
- Path
- RunNextTailContractTests
- CaptureLocatorBindingTests
- run_next_delivery.py
- project_companions
- Q: CEC is just one project though - we shouldn't be targeting one project - those fields exist on bug tickets no matter what project
- Q: Adversarially review the canonical GitHub issue creator implementation before commit, push, PR, and merge.
- HarnessError
- Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?
- .test_packet_stores_one_record_with_explicit_case_bindings
- can_start_unbound_lead_claim
- validate_state_knowledge_bindings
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

## Communities (152 total, 21 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.11
Nodes (61): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), _execute_browser_queue() (+53 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.17
Nodes (33): _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session(), _persist_immutable() (+25 more)

### Community 2 - "configuration.py"
Cohesion: 0.18
Nodes (27): _memory_enable(), build_learning_session(), build_memory_configuration(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration() (+19 more)

### Community 3 - "test_jira_attachments.py"
Cohesion: 0.10
Nodes (29): Ticket targets, validation, rendering, and tracking internals., attachment_name(), evidence_description(), main(), Any, Path, No match permits an initial upload; an uncertain upload always requires a new…, Append deterministic filename/caption bullets without changing other rich nodes. (+21 more)

### Community 4 - "run_cli"
Cohesion: 0.06
Nodes (33): materialize_lead_run(), Path, Small fixtures for the Lead-only attachment-lease execution path., Return the sole independently sealed action from a validated batch., single_run_next_action(), Compiled assignments preserve expertise/independence without risk-based waits., materialize_canonical_learning_run(), Complete one stable run after automatic plan recall and packet projection. (+25 more)

### Community 5 - "qa_harness.py"
Cohesion: 0.05
Nodes (38): cms_publish_trace_fixture(), Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), remediation_plan_fixture(), bind_handoffs_to_packets_fixture(), capture_index_fixture(), checkpoint_result_fixture(), _handoff_binding() (+30 more)

### Community 6 - "host_executor.py"
Cohesion: 0.10
Nodes (23): host_worker_digest(), lead_host_input(), Any, Path, AgentBrowserHost, BrowserHost, execute_browser_queue(), _has_unredacted_credential_field() (+15 more)

### Community 7 - "verify_artifact_seal"
Cohesion: 0.07
Nodes (102): canonical_text(), expect_digest(), verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., Validate exactly one canonical public memory artifact kind., Bind a process-local validation result to sealed bytes and exact context., _remember_validated_artifact() (+94 more)

### Community 8 - "refresh_plan_intake"
Cohesion: 0.09
Nodes (8): _bind_workflow_sources(), Bind workflow source descriptors into the sealed intake authority., Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), HarnessContractFinalizationTests, LeadTakeoverHandoffTests, Execute the exact queue in one Lead-first degraded lineage., Build one ordinary specialist segment from the compiled queue.

### Community 9 - "SetupScriptTests"
Cohesion: 0.13
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "load_mapper_packet_authority"
Cohesion: 0.17
Nodes (21): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), build_mapper_result() (+13 more)

### Community 11 - "render_ticket"
Cohesion: 0.22
Nodes (21): descendants(), JiraFormattingTests, Any, _blocks(), document(), heading(), _inline(), items() (+13 more)

### Community 12 - "cli/__init__.py"
Cohesion: 0.21
Nodes (16): advance_run(), _local_arguments(), Any, Path, Amortize CLI startup across canonical, local Lead bookkeeping commands. Every…, Allow only native-emitted local commands, with all paths in this run., dispatch(), main() (+8 more)

### Community 13 - "catalog.py"
Cohesion: 0.15
Nodes (32): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+24 more)

### Community 14 - "canonical_json"
Cohesion: 0.06
Nodes (67): _load_skill_version(), Stable schema, status, routing, and safety constants., Read the installable skill version from its single package authority., canonical_json(), console_authority_digest(), Bind the complete validated console source/annotation pair set., memory_delivery_bindings(), packet_rows() (+59 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (37): fs, { key: githubRefKey }, { loadPolicy, policyProblems }, main(), path, {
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
} (+29 more)

### Community 16 - "jira.py"
Cohesion: 0.11
Nodes (27): jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract., field_format(), jira_issue_identity(), jira_readback_fields(), jira_required_fields() (+19 more)

### Community 17 - "mapper_receipts.py"
Cohesion: 0.21
Nodes (16): build_mapper_memory_probe_result(), build_mapper_memory_projection(), _compile_record_probes(), _delivery(), _memory_status(), _packet_probes(), project_mapper_memory_receipts(), Any (+8 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "plan_fixture"
Cohesion: 0.11
Nodes (10): plan_fixture(), affected_targets(), install_open_intake(), intake_question(), IntakeContractTests, capability_block(), escalate_first_assignment(), ModelRoutingContractTests (+2 more)

### Community 21 - "orchestration/__init__.py"
Cohesion: 0.10
Nodes (36): Deterministic browser ownership, recovery, and run orchestration contracts., assignment_lane_authority_digest(), assignment_lane_authority_projection(), _assignment_rows(), build_assignment_lanes(), _optional_digest(), _optional_stable_id(), Any (+28 more)

### Community 22 - "start_browser_call"
Cohesion: 0.15
Nodes (9): Any, Append the next immutable plan-compiled browser action. The caller supplies…, _seal_state(), start_browser_call(), ExecutionQueueAdversarialTests, _finish_queue(), _finish_readiness(), _plan_packet_state() (+1 more)

### Community 23 - "MemoryStore"
Cohesion: 0.16
Nodes (12): init_memory_store(), MemoryStore, Any, Path, PathLike, One JSON catalog authority with CAS-safe writes and promotion history., Persist every distinct receipt as immutable source-keyed history., Read catalog and immutable promotion history under one lock. (+4 more)

### Community 24 - "document_digest"
Cohesion: 0.11
Nodes (57): document_digest(), Run completion, orchestration, cleanup, and verdict reporting., _summarize_remediation(), _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests() (+49 more)

### Community 25 - "validate_browser_call_sidecars"
Cohesion: 0.13
Nodes (14): Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_sidecars(), Any, Enforce one assignment, handoff tip, and cleanup identity per lineage., Enforce one same-worker access probe, then freshly claimed Lead takeover. The…, _requires_lead_fallback(), _segment_for_call(), validate_attempt_lineages() (+6 more)

### Community 26 - "plans.cjs"
Cohesion: 0.17
Nodes (22): fromArgs(), digest(), walk(), titleFromBody(), association(), auditedDigests(), candidate(), cleanCursor() (+14 more)

### Community 27 - "common.cjs"
Cohesion: 0.14
Nodes (27): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, atomicWrite(), crypto (+19 more)

### Community 28 - "attachment_lease.py"
Cohesion: 0.17
Nodes (25): append_browser_attachment_lease(), _assignment_map(), attachment_lease_input_path(), attachment_lease_status(), _build_lease(), _current_context(), _expected_executor(), next_attachment_lease_sequence() (+17 more)

### Community 29 - "OrchestrationFixtures"
Cohesion: 0.14
Nodes (6): Validate the pre-call sidecar and reject unfenced operational calls., validate_browser_call_before(), ClaimAndCallTests, OrchestrationFixtures, RecoveryAndReducerTests, ResourceAndStorageTests

### Community 30 - "archive-plan.cjs"
Cohesion: 0.09
Nodes (38): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+30 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.12
Nodes (31): { collect, normalizeWikiRoot }, main(), parseArgs(), { repoRoot }, { route, formatRoute }, usage(), adjacency(), edgeCost() (+23 more)

### Community 33 - "run_next_authority.py"
Cohesion: 0.27
Nodes (19): attachment_lease_receipt_path(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer(), handoffs_by_assignment(), load_network_authority(), load_packet_map() (+11 more)

### Community 34 - "OrchestrationStore"
Cohesion: 0.13
Nodes (18): Event, Queue, OrchestrationStore, Any, Path, PathLike, Create generation-zero state exactly once under the mutation lock., Apply a global transition if the complete inspected snapshot is current. (+10 more)

### Community 35 - "repoRoot"
Cohesion: 0.10
Nodes (22): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, repoRoot(), substantive() (+14 more)

### Community 36 - "digest"
Cohesion: 0.28
Nodes (23): digest(), _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates() (+15 more)

### Community 37 - "scripts"
Cohesion: 0.07
Nodes (27): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+19 more)

### Community 38 - "run_next_execution.py"
Cohesion: 0.28
Nodes (25): is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., input_schema(), active_assignment_action(), _assignment_lane(), assignment_projection(), _binding_actor(), browser_binding_open_action() (+17 more)

### Community 39 - "_completed_authority"
Cohesion: 0.25
Nodes (5): build_memory_feedback(), Derive every feedback field from persisted delivery and run authority., _lead_only_authority(), _completed_authority(), MemoryPacketDeliveryV2Tests

### Community 40 - "timestamp_value"
Cohesion: 0.16
Nodes (24): _binding_case_selectors(), _binding_console_safe(), _binding_overlap(), _binding_payload(), _binding_project_match(), _binding_score(), _binding_variant_compatible(), project_memory_selection() (+16 more)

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
Cohesion: 0.10
Nodes (21): agent-browser, chrome-devtools-mcp, @commitlint/cli, devDependencies, agent-browser, chrome-devtools-mcp, @commitlint/cli, @playwright/test (+13 more)

### Community 46 - "test_browser_binding_cli.py"
Cohesion: 0.21
Nodes (12): seal_browser_binding_revocation(), _attestation(), BrowserBindingCliTests, _complete_assignment(), Path, _reserved_specialist(), _schedule(), CanonicalRunNextTests (+4 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.32
Nodes (4): node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "WorkerTurnController"
Cohesion: 0.16
Nodes (12): Any, Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., One durable browser binding used by an assignment-local action loop., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local., WorkerLoopResult (+4 more)

### Community 50 - "test_jira_api_upload.py"
Cohesion: 0.11
Nodes (24): issue_destination(), JiraApi, JiraApiError, NoRedirect, numeric_id(), Any, Exception, QA-owned Jira Cloud attachment client; credentials stay in environment and… (+16 more)

### Community 51 - "BrowserCapabilityCache"
Cohesion: 0.17
Nodes (9): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+1 more)

### Community 52 - "build_parser"
Cohesion: 0.19
Nodes (19): ArgumentParser, _add_action_authority_arguments(), _add_action_parsers(), add_common_input(), _add_finalization_authority_arguments(), add_github_parsers(), add_jira_parsers(), _add_ledger_arguments() (+11 more)

### Community 53 - "run_finalization.py"
Cohesion: 0.11
Nodes (39): _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition., _review_candidate_ids() (+31 more)

### Community 55 - "write_json"
Cohesion: 0.12
Nodes (22): Real Lead CDP fallback: compiled intent through executed browser proof and…, console_observations_fixture(), ConsoleObservationContractTests, KnownConsoleNoiseLifecycleTests, Path, MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake() (+14 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.17
Nodes (11): description, engines, node, name, packageManager, pnpm, ignoredBuiltDependencies, private (+3 more)

### Community 58 - "storage.py"
Cohesion: 0.08
Nodes (46): _merge_findings(), _merge_handoff_content(), merge_run(), _probable_duplicates(), Any, merge_referral_candidates(), Any, Namespaced specialist findings retain source evidence and join ordinary Lead… (+38 more)

### Community 59 - "validate_orchestration_state"
Cohesion: 0.21
Nodes (22): Validate sealed consequential-action authorizations by stable ID., validate_authorizations(), _deferred_recovery_assignment_ids(), Any, Private cross-artifact checks used by the orchestration state contract., Return assignments whose lane proves recovery/fallback is in flight., _validate_binding_lane_authority(), _validate_call_executor_bindings() (+14 more)

### Community 60 - "browser_state_commands.py"
Cohesion: 0.20
Nodes (29): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+21 more)

### Community 61 - "doctor_retention.py"
Cohesion: 0.43
Nodes (16): _check(), _console_authority(), diagnose_retention(), _exists(), _output_state(), Any, Path, Artifact-derived retention and review state for ``memory-doctor``. (+8 more)

### Community 62 - "DeliveryGateTests"
Cohesion: 0.17
Nodes (8): collect(), layer(), main(), Path, Partition one stable flat suite without overlap or omission., shard(), DeliveryGateTests, TestSuite

### Community 63 - "test_orchestration_knowledge_gate.py"
Cohesion: 0.05
Nodes (63): advance_browser_claim(), Advance one explicit claim/release handshake transition., attachment_lease_observation(), attest_fixture_browser_binding(), bootstrap_decision(), bootstrap_decision_for_setup(), bootstrap_observation(), browser_binding_attestation() (+55 more)

### Community 65 - "validate_package"
Cohesion: 0.22
Nodes (12): Path, SkillPackageValidationTests, frontmatter(), main(), openai_interface(), Path, qualify(), Return structural errors and warnings for one skill package. (+4 more)

### Community 66 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.18
Nodes (26): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+18 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.06
Nodes (53): AgentBrowserDriver, exec, executable, packagePath, require, actions, CREDENTIAL_FIELD_REFERENCE, CREDENTIAL_NAME (+45 more)

### Community 68 - "learning_summary.py"
Cohesion: 0.11
Nodes (33): memory_delivery_receipts_digest(), Bind the exact accepted specialist validation-receipt set., Any, Validate persisted learning authority and return its exact summary., resolve_memory_learning(), build_learning_trace(), build_persisted_learning_trace(), _fixed_target() (+25 more)

### Community 69 - "core.py"
Cohesion: 0.05
Nodes (90): canonical_ticket_target(), derive_checkpoint_disposition(), derive_disposition(), evidence_dimension(), expect_bool(), expect_int(), has_secret(), Shared constants, deterministic serialization, and validation primitives. (+82 more)

### Community 70 - "memory_commands.py"
Cohesion: 0.10
Nodes (53): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor() (+45 more)

### Community 72 - "action_review.py"
Cohesion: 0.10
Nodes (42): build_action_selection_from_input(), build_developer_action_review(), build_intake_action_selection(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build a digest-bound board whose typed selections cannot drift. (+34 more)

### Community 74 - "seal_artifact"
Cohesion: 0.25
Nodes (13): seal_artifact(), diagnose_memory(), Produce sealed, actionable health for project and optional run memory., MemoryDoctorAuthorityV2Tests, _approval(), _invoke(), MemoryReviewCliV2Tests, Any (+5 more)

### Community 77 - "fail"
Cohesion: 0.08
Nodes (113): validate_cms_case(), expect_enum(), expect_keys(), expect_list(), expect_shell_safe_argument(), expect_string(), expect_string_list(), expect_url() (+105 more)

### Community 78 - "expect_stable_id"
Cohesion: 0.08
Nodes (57): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), expect_stable_id(), validate_top(), Any, Structured QA, product, environment, and provider blockers. (+49 more)

### Community 79 - "passing_handoff"
Cohesion: 0.21
Nodes (22): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+14 more)

### Community 80 - "peer.py"
Cohesion: 0.15
Nodes (28): finding_key(), _active_session(), build_peer_insights(), _checkpoint_action(), _checkpoint_action(), _classified_event(), _console_events(), _execution_evidence() (+20 more)

### Community 81 - "test_model_policy.py"
Cohesion: 0.35
Nodes (5): build_model_policy(), model_for_role(), ModelPolicyTests, Current policy, provenance boundaries, and bounded retry behavior., retry_input()

### Community 82 - "orchestration_commands.py"
Cohesion: 0.13
Nodes (32): agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run() (+24 more)

### Community 83 - "scan_fixture"
Cohesion: 0.04
Nodes (8): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, scan_fixture(), HarnessContractTests, HarnessMergeTicketingTests, HarnessTicketProviderTests, TicketReadinessTests

### Community 84 - "run_next.py"
Cohesion: 0.12
Nodes (35): AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., _advance_referrals(), _all_handoff_authority(), Any, _setup_input_action(), _console_annotation_action(), build_run_next_action() (+27 more)

### Community 86 - "orchestration/workflow.py"
Cohesion: 0.07
Nodes (59): build_assignment_identity(), Require an exact, unambiguous logical identity from the fixed roster., Project a unique task identity for one fixed-roster assignment slot., Require an exact fixed-roster identity and deterministic task slot label., validate_agent_identity(), validate_assignment_identity(), bind_browser_session_alias(), Any (+51 more)

### Community 87 - "expect_id_list"
Cohesion: 0.09
Nodes (32): expect_id_list(), _fresh_evidence(), Deterministic knowledge-wave claim gating and state lineage validation., Bind a fully validated peer projection to the exact pre-claim state., validate_peer_claim_authority(), _validate_peer_insight_row(), Compile deterministic physical assignments from typed coverage intent., case_dependency_waves() (+24 more)

### Community 88 - "materialize_completed_run"
Cohesion: 0.15
Nodes (22): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation. (+14 more)

### Community 89 - "learning_plan"
Cohesion: 0.26
Nodes (7): ConsoleLearningV2Tests, observations(), selection(), learning_plan(), learning_session(), peer_authority(), PeerLearningV2Tests

### Community 91 - "._prepared"
Cohesion: 0.20
Nodes (4): MemoryPersistedRecallGateTests, Path, _read(), MemoryRunFinalizationV2Tests

### Community 93 - "build_agent_identity"
Cohesion: 0.19
Nodes (14): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents() (+6 more)

### Community 94 - "SkillEvaluationTests"
Cohesion: 0.11
Nodes (3): aggregate(), load_cases(), SkillEvaluationTests

### Community 95 - "finalization_learning.py"
Cohesion: 0.12
Nodes (42): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+34 more)

### Community 96 - "worker_turn.py"
Cohesion: 0.14
Nodes (14): Barrier, append_browser_binding_attestation(), Append one exact open/resume attestation to durable binding history., validate_browser_binding_records(), Concrete assignment-local worker turns over the external browser runtime., _assignment(), _controller(), FailingOpenAdapter (+6 more)

### Community 97 - "test_learning_trace_roles.py"
Cohesion: 0.36
Nodes (7): CrossRoleLearningProjectionTests, _discovery(), _mapper_intake(), MapperMemoryReceiptTests, _packet_with_records(), Path, _result()

### Community 98 - "reconcile-merges.cjs"
Cohesion: 0.18
Nodes (16): collectPulls(), copyWikiForDryRun(), { execFileSync }, flattenPages(), fs, githubRequest(), isWikiBotPull(), main() (+8 more)

### Community 99 - "run_next_preplan.py"
Cohesion: 0.37
Nodes (14): validate_mapper_plan_result(), _intake_required(), _load_mapper_packet(), _load_mapper_recall(), _mapper_generation_required(), _mapper_result_required(), _mapper_validation_argv(), _mapper_validation_required() (+6 more)

### Community 100 - "expect_object"
Cohesion: 0.20
Nodes (24): expect_object(), aggregate_memory_payload(), Any, Strict validation for catalog records and their safe payloads., Derive the only valid aggregate from provenance-bound observations., _validate_case_variants(), _validate_edge(), _validate_finding() (+16 more)

### Community 101 - "SandboxFingerprint"
Cohesion: 0.20
Nodes (20): _fingerprint_decisions(), _fingerprinted_processes(), _freeze_fingerprint(), _ProcBSDInfo, _process_record(), ProcessIdentity, ProcessRecord, Return a PID-reuse-safe kernel identity, or None after confirmed exit. (+12 more)

### Community 102 - "test_skill_evals.py"
Cohesion: 0.16
Nodes (14): child_environment(), cleanup_fingerprinted_processes(), create_sandbox_fingerprint(), FingerprintCleanupError, CompletedProcess, Keep host authentication; local fixture runs do not need tracker secrets., The runner could not prove teardown of a fingerprinted launch., Run a fingerprinted host probe and always prove descendant teardown. (+6 more)

### Community 103 - "build_result_handoff"
Cohesion: 0.10
Nodes (25): append_referral_coverage(), merge_referral_outcomes(), Any, Project accepted referral completion without hiding child coverage or cleanup., Parent findings already include child candidates through canonical merge., A required child's unresolved or noncritical result cannot become a pass., referral_gaps(), build_result_handoff() (+17 more)

### Community 104 - "run_skill_evals.py"
Cohesion: 0.15
Nodes (24): affected_skills(), _bounded_pid_list(), _create_git_object_probe(), _darwin_libproc(), _darwin_sandbox(), _direct_child_pids(), git_isolation_layout(), _git_output() (+16 more)

### Community 105 - "BrowserBindingStore"
Cohesion: 0.18
Nodes (10): BrowserBindingStore, Any, Path, PathLike, Immutable, non-secret materialization of provider binding receipts., seal_browser_binding_attestation(), attestation(), BrowserBindingContractTests (+2 more)

### Community 106 - "performance.py"
Cohesion: 0.06
Nodes (73): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+65 more)

### Community 107 - "test_orchestration_contract.py"
Cohesion: 0.28
Nodes (13): Validate the global claim chain and return historical/current claim state., validate_claim_history(), browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path (+5 more)

### Community 108 - "BrowserFixture"
Cohesion: 0.06
Nodes (36): author(), main(), Path, Path, reuse_summary(), PlaywrightHost, Default pinned Playwright executor., build_handoff_template() (+28 more)

### Community 109 - "run_trial"
Cohesion: 0.13
Nodes (13): case_operations(), operation(), prepare(), Synthetic inputs for live trials; only the shipped harness produces receipts., Bootstrap real reducer authority up to the first browser assignment., BrowserFixture, grade(), host_command() (+5 more)

### Community 110 - "cms_plan_fixture"
Cohesion: 0.17
Nodes (4): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, profile_plan()

### Community 111 - "run_process"
Cohesion: 0.16
Nodes (14): Terminate every member and require an ESRCH-style absence confirmation., terminate_process_group(), _cleanup_tracked_processes(), cleanup_trial_processes(), launch_tracked_process(), Popen, Fast-path ancestry tracker; Seatbelt fingerprinting is authoritative., Arm trusted descendant tracking before any evaluated code can run. (+6 more)

### Community 112 - "manifest_build.py"
Cohesion: 0.33
Nodes (15): cms_legacy_finding_identity(), tracking_key(), finding_screenshots(), render_jira_fields(), build_manifest(), _build_manifest_entry(), _draft_match_gate(), _draft_ticket_operation() (+7 more)

### Community 113 - "memory_run_finalization_fixtures.py"
Cohesion: 0.23
Nodes (11): AuthorityHandoffs, orchestration_state_fixture(), Reduce bound fixture handoffs through canonical risk-derived waves., canonical_delivery_authority(), finalize_prepared_run(), insert_record(), prepared_finalization_run(), Any (+3 more)

### Community 114 - "finalize_run"
Cohesion: 0.20
Nodes (14): _derive_outcome(), finalize_run(), Any, Path, _summarize_coverage(), _summarize_tickets_findings_cleanup(), derive_independent_verdicts(), Any (+6 more)

### Community 115 - "finalize_memory_learning_summary"
Cohesion: 0.18
Nodes (12): finalize_memory_learning_summary(), _guarded_review_reason_codes(), Project review gates from typed provenance, never execution volume., Close learning from executable run state, never narrative claims., promotion_basis_requires_review(), Any, Deterministic guarded-hybrid candidate promotion classifications., Return every workflow fact source as one canonical, duplicate-free set. (+4 more)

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
Cohesion: 0.20
Nodes (12): { advanceFence, githubRefs, key }, { execFileSync }, fs, issueRefs(), main(), markClosed(), openThreadLineIndexes(), parseArgs() (+4 more)

### Community 121 - "doctor.py"
Cohesion: 0.52
Nodes (11): _canonical_read(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state(), _presence(), Any, Path (+3 more)

### Community 122 - "rendering.py"
Cohesion: 0.24
Nodes (16): Provider-independent draft readiness; delivery never controls QA results., display_json_value(), _fix_source(), md_bullets(), md_escape(), md_numbered(), Any, Provider-safe Markdown ticket rendering. (+8 more)

### Community 123 - "compile_reuse_input"
Cohesion: 0.31
Nodes (3): compile_reuse_input(), Resolve whole workflows or individual steps; leave all coverage untouched., WorkflowReuseTests

### Community 124 - "learning_commands.py"
Cohesion: 0.07
Nodes (65): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+57 more)

### Community 125 - "CompanionHostTests"
Cohesion: 0.36
Nodes (3): CompanionHostTests, operation(), Real alternate execution, exact diagnostic targeting, and run-local recovery.

### Community 126 - "run_next_contract.py"
Cohesion: 0.30
Nodes (9): Sealed batch envelope for one or more canonical ``run-next`` actions., Validate one exact run-next batch and every nested action., validate_run_next_batch(), authority_row(), Any, Path, Sealed public contract for canonical ``run-next`` actions., _validate_learning_diagnosis() (+1 more)

### Community 128 - "Q: How should the GitHub issue creator and Jira ticket creator be generalized for global use without QA Team, CEC, handoff, or screenshot coupling?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: How should the GitHub issue creator and Jira ticket creator be generalized for global use without QA Team, CEC, handoff, or screenshot coupling?, Source Nodes

### Community 129 - "CompanionIntegrityTests"
Cohesion: 0.22
Nodes (3): CompanionIntegrityTests, CompletedProcess, Behavioral checks for companion integrity validation without launching browsers.

### Community 130 - "Path"
Cohesion: 0.49
Nodes (3): learning_session(), OrchestrationKnowledgeGateCliTests, Path

### Community 133 - "run_next_delivery.py"
Cohesion: 0.14
Nodes (33): required_provider_fields(), build_scan_plan(), Any, Deterministic tracker duplicate-scan planning., command_action(), input_action(), ledger_flags(), _load_review_selection() (+25 more)

### Community 134 - "project_companions"
Cohesion: 0.22
Nodes (4): project_companions(), Any, Include explicit scoped expertise and tools needed by selected operations., CompanionContractTests

### Community 135 - "Q: CEC is just one project though - we shouldn't be targeting one project - those fields exist on bug tickets no matter what project"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: CEC is just one project though - we shouldn't be targeting one project - those fields exist on bug tickets no matter what project, Source Nodes

### Community 136 - "Q: Adversarially review the canonical GitHub issue creator implementation before commit, push, PR, and merge."
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Adversarially review the canonical GitHub issue creator implementation before commit, push, PR, and merge., Source Nodes

### Community 137 - "HarnessError"
Cohesion: 0.12
Nodes (48): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+40 more)

### Community 138 - "Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?, Source Nodes

### Community 139 - ".test_packet_stores_one_record_with_explicit_case_bindings"
Cohesion: 0.54
Nodes (5): _match(), _plan(), Any, _selection(), _two_case_functional_assignment()

### Community 140 - "can_start_unbound_lead_claim"
Cohesion: 0.38
Nodes (6): can_start_unbound_lead_claim(), is_unbound_lead_execution(), Any, Eligibility for serialized Lead execution using attachment leases only., Exclude durable bindings and any specialist execution or takeover history., Only a fresh reserved assignment may enter the lease-only path.

### Community 141 - "validate_state_knowledge_bindings"
Cohesion: 0.60
Nodes (5): _claim_requested_event(), _completed_dependency_release_sequence(), Any, Cross-check plan-derived locks, claim events, and immutable lineage bindings., validate_state_knowledge_bindings()

### Community 142 - "Q: Where should the GitHub issue creator be canonicalized and which QA Team validation and delivery contracts must it align with?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Where should the GitHub issue creator be canonicalized and which QA Team validation and delivery contracts must it align with?, Source Nodes

### Community 144 - "browser_fixture.mjs"
Cohesion: 0.40
Nodes (4): interactions, lines, requests, server

## Knowledge Gaps
- **173 isolated node(s):** `{ releaseRules }`, `lines`, `interactions`, `requests`, `server` (+168 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Work-memory lessons

**Preferred sources** — corroborated by past sessions; start here.
- `ticket_action.py` (2× useful, score=1.525673864)

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `test_jira_attachments.py`, `run_next_delivery.py`, `host_executor.py`, `verify_artifact_seal`, `HarnessError`, `load_mapper_packet_authority`, `cli/__init__.py`, `catalog.py`, `canonical_json`, `validate_state_knowledge_bindings`, `jira.py`, `mapper_receipts.py`, `orchestration/__init__.py`, `start_browser_call`, `document_digest`, `validate_browser_call_sidecars`, `attachment_lease.py`, `OrchestrationFixtures`, `run_next_authority.py`, `digest`, `run_next_execution.py`, `timestamp_value`, `github_attachments.py`, `storage.py`, `validate_orchestration_state`, `browser_state_commands.py`, `test_orchestration_knowledge_gate.py`, `learning_summary.py`, `core.py`, `action_review.py`, `expect_stable_id`, `passing_handoff`, `peer.py`, `orchestration_commands.py`, `run_next.py`, `orchestration/workflow.py`, `expect_id_list`, `worker_turn.py`, `run_next_preplan.py`, `expect_object`, `build_result_handoff`, `performance.py`, `test_orchestration_contract.py`, `manifest_build.py`, `finalize_memory_learning_summary`, `build_run_next_batch`, `assert_session_cleanup`, `doctor.py`, `compile_reuse_input`, `learning_commands.py`, `run_next_contract.py`?**
  _High betweenness centrality (0.155) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `lifecycle.py`, `configuration.py`, `run_cli`, `run_next_delivery.py`, `project_companions`, `verify_artifact_seal`, `host_executor.py`, `load_mapper_packet_authority`, `cli/__init__.py`, `canonical_json`, `orchestration/__init__.py`, `MemoryStore`, `document_digest`, `validate_browser_call_sidecars`, `OrchestrationFixtures`, `run_next_authority.py`, `OrchestrationStore`, `github_attachments.py`, `WorkerTurnController`, `test_jira_api_upload.py`, `BrowserCapabilityCache`, `run_finalization.py`, `storage.py`, `doctor_retention.py`, `test_orchestration_knowledge_gate.py`, `learning_summary.py`, `core.py`, `memory_commands.py`, `action_review.py`, `seal_artifact`, `JiraUploadRecoveryTests`, `fail`, `test_model_policy.py`, `orchestration_commands.py`, `orchestration/workflow.py`, `expect_id_list`, `MemorySanitizationCacheTests`, `._prepared`, `build_agent_identity`, `finalization_learning.py`, `worker_turn.py`, `SandboxFingerprint`, `test_skill_evals.py`, `build_result_handoff`, `run_skill_evals.py`, `BrowserBindingStore`, `performance.py`, `test_orchestration_contract.py`, `BrowserFixture`, `run_trial`, `run_process`, `memory_run_finalization_fixtures.py`, `build_run_next_batch`, `assert_session_cleanup`, `doctor.py`, `learning_commands.py`, `run_next_contract.py`, `.initialize`?**
  _High betweenness centrality (0.105) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `lifecycle.py`, `run_cli`, `qa_harness.py`, `project_companions`, `refresh_plan_intake`, `.test_packet_stores_one_record_with_explicit_case_bindings`, `canonical_json`, `jira.py`, `start_browser_call`, `PlaywrightCaptureTests`, `write_json`, `storage.py`, `test_orchestration_knowledge_gate.py`, `learning_loop_e2e_fixtures.py`, `._authority`, `passing_handoff`, `orchestration_commands.py`, `scan_fixture`, `materialize_completed_run`, `learning_plan`, `build_agent_identity`, `test_learning_trace_roles.py`, `BrowserFixture`, `cms_plan_fixture`, `GitHubScreenshotsTests`, `.initialize`?**
  _High betweenness centrality (0.051) - this node is a cross-community bridge._
- **Are the 47 inferred relationships involving `HarnessError` (e.g. with `BrowserFixture` and `FingerprintCleanupError`) actually correct?**
  _`HarnessError` has 47 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `lines`, `interactions` to the rest of the system?**
  _173 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10673076923076923 - nodes in this community are weakly interconnected._
- **Should `test_jira_attachments.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10017730496453901 - nodes in this community are weakly interconnected._