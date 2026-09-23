# Graph Report - qa-agentic-skills  (2026-09-23)

## Corpus Check
- 342 files · ~321,504 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4490 nodes · 20115 edges · 147 communities (124 shown, 23 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 538 edges (avg confidence: 0.63)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `8ea79958`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- build_run_next_action
- configuration.py
- test_jira_attachments.py
- digest
- expect_keys
- qa_harness.py
- document_digest
- validate_plan
- SetupScriptTests
- blocked_learning_action
- run_trial
- build_parser
- run_finalization_artifacts.py
- run_next_remediation.py
- on-merge-sync.cjs
- plan_fixture
- expect_bool
- audit-plan-candidates.cjs
- playwright_capture.mjs
- browser.py
- validate_assignment_lane
- expect_enum
- refresh_plan_intake
- finalization.py
- BrowserBindingStore
- plans.cjs
- wiki-graph.cjs
- materialize_completed_run
- test_orchestration_contract.py
- archive-plan.cjs
- viewer.js
- routing.cjs
- WorkerTurnController
- BrowserCapabilityCache
- common.cjs
- catalog.py
- scripts
- performance.py
- ledger.py
- check.cjs
- github_attachments.py
- test_harness_architecture.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- run_cli
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- model_policy.py
- test_jira_api_upload.py
- mapper_execution.py
- worker_turn.py
- run_finalization.py
- assignment_lane_authority_digest
- SkillEvaluationTests
- setup.sh
- package.json
- seal_artifact
- learning_commands.py
- expect_string
- cli/__init__.py
- DeliveryGateTests
- test_orchestration_knowledge_gate.py
- routing.js
- validate_package
- test_browser_binding_cli.py
- playwright_host.mjs
- intake.py
- expect_digest
- HarnessError
- execution/__init__.py
- manifest.py
- diagnose_memory
- ._authority
- isolation_prefix
- SandboxFingerprint
- expect_object
- feedback.py
- action_review.py
- feedback_comparison.py
- orchestration_commands.py
- run_next_delivery.py
- build_result_handoff
- ActionSelectionRemediationTests
- learning_loop_e2e_fixtures.py
- _completed_authority
- canonical_json
- mapper_receipts.py
- MemorySanitizationCacheTests
- dates.cjs
- browser_bindings.py
- ticket_action.py
- run_next_preplan.py
- finalization_learning.py
- OrchestrationStore
- CompanionHostTests
- test_skill_evals.py
- CompanionIntegrityTests
- browser_state_commands.py
- .test_supported_cli_builds_claim_call_release_and_handoff_lineage
- assert_session_cleanup
- .initialize_run
- host_authority.py
- PlaywrightHostTests
- scan_fixture
- can_start_unbound_lead_claim
- BrowserFixture
- FixtureHandler
- project_companions
- run_next.py
- jira.py
- browser_fixture.mjs
- GitHubScreenshotsTests
- SecretScanCacheTests
- build_run_next_batch
- dotenv
- test_performance_telemetry.py
- test_observations_action_handoff.py
- run_process
- @semantic-release/changelog
- RunNextTailContractTests
- render_ticket
- @semantic-release/git
- @verndale/ai-commit
- authenticated-session.sh
- CaptureLocatorBindingTests
- compile_reuse_input
- capture-workflow.sh
- cms_plan_fixture
- form-automation.sh
- peer.py
- host_executor.py
- husky
- .initialize
- benchmark.py
- start_browser_call
- fail
- record_binding.py
- JiraUploadRecoveryTests
- core.py
- orchestration_start_action
- test_performance_benchmark.py
- RunNextAdvanceTests
- run_skill_evals.py
- performance_commands.py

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

## Communities (147 total, 23 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.15
Nodes (49): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), _execute_browser_queue() (+41 more)

### Community 1 - "build_run_next_action"
Cohesion: 0.22
Nodes (33): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., _advance_referrals(), authority_row(), build_run_next_action(), command_argv() (+25 more)

### Community 2 - "configuration.py"
Cohesion: 0.18
Nodes (27): build_learning_session(), build_memory_configuration(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration(), memory_configuration_path() (+19 more)

### Community 3 - "test_jira_attachments.py"
Cohesion: 0.10
Nodes (29): Ticket targets, validation, rendering, and tracking internals., attachment_name(), evidence_description(), main(), Any, Path, No match permits an initial upload; an uncertain upload always requires a new…, Append deterministic filename/caption bullets without changing other rich nodes. (+21 more)

### Community 4 - "digest"
Cohesion: 0.16
Nodes (33): digest(), _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates() (+25 more)

### Community 5 - "expect_keys"
Cohesion: 0.08
Nodes (58): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), expect_int(), expect_keys(), execution_proof_index(), Any (+50 more)

### Community 6 - "qa_harness.py"
Cohesion: 0.05
Nodes (40): cms_publish_trace_fixture(), Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), remediation_plan_fixture(), AuthorityHandoffs, bind_handoffs_to_packets_fixture(), capture_index_fixture(), checkpoint_result_fixture() (+32 more)

### Community 7 - "document_digest"
Cohesion: 0.06
Nodes (92): document_digest(), verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., Validate exactly one canonical public memory artifact kind., Bind a process-local validation result to sealed bytes and exact context., _remember_validated_artifact(), _validate_candidates() (+84 more)

### Community 8 - "validate_plan"
Cohesion: 0.11
Nodes (57): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+49 more)

### Community 9 - "SetupScriptTests"
Cohesion: 0.13
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "blocked_learning_action"
Cohesion: 0.33
Nodes (5): blocked_learning_action(), Any, Path, Terminal learning-failure projection for the canonical run reducer., Settle a product-complete run with the exact current learning diagnosis.

### Community 11 - "run_trial"
Cohesion: 0.17
Nodes (8): BrowserFixture, host_command(), Map the canonical validator to the evaluator's zero-tolerance gate., run_trial(), runtime_blocker(), session_cleanup_errors(), EvaluationFixtureTests, The evaluation oracle records real input and derives its browser source.

### Community 12 - "build_parser"
Cohesion: 0.32
Nodes (17): ArgumentParser, _add_action_authority_arguments(), _add_action_parsers(), add_common_input(), _add_finalization_authority_arguments(), add_github_parsers(), add_jira_parsers(), _add_ledger_arguments() (+9 more)

### Community 13 - "run_finalization_artifacts.py"
Cohesion: 0.16
Nodes (29): Canonical classifier authority loading for peer-wave reducers., derive_memory_effects(), Load the peer-wave validator lazily to avoid planning import cycles., validate_peer_insights(), build_memory_plan_impact(), _memory_ids(), Any, Validate plan-memory lineage and optionally its exact source artifacts. (+21 more)

### Community 14 - "run_next_remediation.py"
Cohesion: 0.22
Nodes (27): _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target(), _pr_manifest_gate() (+19 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "plan_fixture"
Cohesion: 0.11
Nodes (10): plan_fixture(), affected_targets(), install_open_intake(), intake_question(), IntakeContractTests, capability_block(), escalate_first_assignment(), ModelRoutingContractTests (+2 more)

### Community 17 - "expect_bool"
Cohesion: 0.24
Nodes (19): expect_bool(), Any, Validate blocker domains without conflating product and harness failures., validate_blockers(), _action(), derive_orchestration_verdicts(), Any, Structured blockers, deterministic next actions, and independent verdict axes. (+11 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "browser.py"
Cohesion: 0.14
Nodes (29): Any, Validate exact after/before binding and state-specific proof., validate_browser_call_after(), assess_authorized_intermediate(), _call_timestamp(), _claim_for_call(), _intermediate_mismatch_reason(), _origin() (+21 more)

### Community 21 - "validate_assignment_lane"
Cohesion: 0.14
Nodes (21): _assignment_rows(), _optional_digest(), _optional_stable_id(), Any, Validate exact, sorted one-to-one coverage of assignment locks., Select a deterministic maximal ready set under locks and actor capacity., Reserve every selected lane with deterministic dispatch fences., Fence one specialist lane after confirmed provider-side revocation. (+13 more)

### Community 22 - "expect_enum"
Cohesion: 0.15
Nodes (45): expect_enum(), expect_list(), expect_shell_safe_argument(), expect_string_list(), Reject strings that execute or escape when a downstream CLI uses double quotes., validate_cleanup(), validate_evidence(), _validate_findings() (+37 more)

### Community 23 - "refresh_plan_intake"
Cohesion: 0.09
Nodes (8): _bind_workflow_sources(), Bind workflow source descriptors into the sealed intake authority., Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), HarnessContractFinalizationTests, LeadTakeoverHandoffTests, Execute the exact queue in one Lead-first degraded lineage., Build one ordinary specialist segment from the compiled queue.

### Community 24 - "finalization.py"
Cohesion: 0.12
Nodes (32): _derive_outcome(), finalize_run(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting., _summarize_coverage(), _summarize_remediation(), _summarize_tickets_findings_cleanup() (+24 more)

### Community 25 - "BrowserBindingStore"
Cohesion: 0.16
Nodes (12): append_browser_binding_attestation(), BrowserBindingStore, Any, Path, PathLike, Append one exact open/resume attestation to durable binding history., Immutable, non-secret materialization of provider binding receipts., validate_browser_binding_records() (+4 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.14
Nodes (24): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+16 more)

### Community 28 - "materialize_completed_run"
Cohesion: 0.11
Nodes (26): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation. (+18 more)

### Community 29 - "test_orchestration_contract.py"
Cohesion: 0.07
Nodes (25): Validate the pre-call sidecar and reject unfenced operational calls., Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_before(), validate_browser_call_sidecars(), Validate the global claim chain and return historical/current claim state., validate_claim_history(), Enforce one same-worker access probe, then freshly claimed Lead takeover. The…, validate_recovery_policy() (+17 more)

### Community 30 - "archive-plan.cjs"
Cohesion: 0.13
Nodes (24): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+16 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.15
Nodes (24): adjacency(), edgeCost(), edgeKey(), edgeType(), EVIDENCE_TYPE_PRIORITY, formatBytes(), formatGithubRef(), formatRoute() (+16 more)

### Community 33 - "WorkerTurnController"
Cohesion: 0.17
Nodes (11): Any, Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., One durable browser binding used by an assignment-local action loop., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local., WorkerLoopResult (+3 more)

### Community 34 - "BrowserCapabilityCache"
Cohesion: 0.17
Nodes (9): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+1 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "catalog.py"
Cohesion: 0.13
Nodes (37): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+29 more)

### Community 37 - "scripts"
Cohesion: 0.07
Nodes (27): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+19 more)

### Community 38 - "performance.py"
Cohesion: 0.22
Nodes (23): _assignment_concurrency(), _coordination_rates(), _critical_path(), _delegation_wait(), _distribution(), _execution_mode(), _expect_number(), _observed_envelope() (+15 more)

### Community 39 - "ledger.py"
Cohesion: 0.08
Nodes (49): evidence_dimension(), unique_sorted(), AcceptedHandoffs, build_handoff_validation_receipt(), handoff_assignment_id(), load_handoff_validation_receipts(), Any, Path (+41 more)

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
Cohesion: 0.10
Nodes (21): agent-browser, chrome-devtools-mcp, @commitlint/cli, devDependencies, agent-browser, chrome-devtools-mcp, @commitlint/cli, @playwright/test (+13 more)

### Community 46 - "run_cli"
Cohesion: 0.06
Nodes (47): Real Lead CDP fallback: compiled intent through executed browser proof and…, Return the sole independently sealed action from a validated batch., single_run_next_action(), Compiled assignments preserve expertise/independence without risk-based waits., MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), materialize_canonical_learning_run() (+39 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.32
Nodes (4): node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "model_policy.py"
Cohesion: 0.25
Nodes (11): build_model_policy(), build_model_retry(), model_for_role(), Any, Current model routing and bounded runtime-attempt contracts. These records…, Do not convert a requested model or desktop declaration into observation., Bind one retry to a stopped routine attempt and an explicit scoped grant., validate_model_runtime() (+3 more)

### Community 50 - "test_jira_api_upload.py"
Cohesion: 0.11
Nodes (24): issue_destination(), JiraApi, JiraApiError, NoRedirect, numeric_id(), Any, Exception, QA-owned Jira Cloud attachment client; credentials stay in environment and… (+16 more)

### Community 51 - "mapper_execution.py"
Cohesion: 0.19
Nodes (25): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), build_mapper_result() (+17 more)

### Community 52 - "worker_turn.py"
Cohesion: 0.16
Nodes (12): Barrier, Concrete assignment-local worker turns over the external browser runtime., _assignment(), _controller(), FailingOpenAdapter, FailingResumeAdapter, FakeAdapter, _resource() (+4 more)

### Community 53 - "run_finalization.py"
Cohesion: 0.09
Nodes (46): _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition., _review_candidate_ids() (+38 more)

### Community 54 - "assignment_lane_authority_digest"
Cohesion: 0.27
Nodes (10): Event, Queue, assignment_lane_authority_digest(), Locked compare-and-swap storage for the authoritative orchestration snapshot., _assignments(), _initial_state(), _mutate_worker(), OrchestrationStateStoreTests (+2 more)

### Community 55 - "SkillEvaluationTests"
Cohesion: 0.12
Nodes (3): aggregate(), load_cases(), SkillEvaluationTests

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.17
Nodes (11): description, engines, node, name, packageManager, pnpm, ignoredBuiltDependencies, private (+3 more)

### Community 58 - "seal_artifact"
Cohesion: 0.11
Nodes (47): agent_packets(), Write only isolated specialist packets into a validated stable run., seal_artifact(), _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall() (+39 more)

### Community 59 - "learning_commands.py"
Cohesion: 0.23
Nodes (25): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+17 more)

### Community 60 - "expect_string"
Cohesion: 0.09
Nodes (52): expect_string(), expect_url(), has_secret(), validate_top(), canonical_http_origin(), CaptureTargetBinding, Any, Path (+44 more)

### Community 61 - "cli/__init__.py"
Cohesion: 0.19
Nodes (18): advance_run(), _local_arguments(), Any, Path, Amortize CLI startup across canonical, local Lead bookkeeping commands. Every…, Allow only native-emitted local commands, with all paths in this run., dispatch(), main() (+10 more)

### Community 62 - "DeliveryGateTests"
Cohesion: 0.17
Nodes (8): collect(), layer(), main(), Path, Partition one stable flat suite without overlap or omission., shard(), DeliveryGateTests, TestSuite

### Community 63 - "test_orchestration_knowledge_gate.py"
Cohesion: 0.05
Nodes (63): attachment_lease_observation(), attest_fixture_browser_binding(), bootstrap_decision(), bootstrap_decision_for_setup(), bootstrap_observation(), browser_binding_attestation(), browser_binding_revocation(), lead_attachment_lease_observation() (+55 more)

### Community 65 - "validate_package"
Cohesion: 0.22
Nodes (12): Path, SkillPackageValidationTests, frontmatter(), main(), openai_interface(), Path, qualify(), Return structural errors and warnings for one skill package. (+4 more)

### Community 66 - "test_browser_binding_cli.py"
Cohesion: 0.19
Nodes (12): seal_browser_binding_revocation(), _attestation(), BrowserBindingCliTests, _complete_assignment(), Path, _reserved_specialist(), _schedule(), CanonicalRunNextTests (+4 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.06
Nodes (53): AgentBrowserDriver, exec, executable, packagePath, require, actions, CREDENTIAL_FIELD_REFERENCE, CREDENTIAL_NAME (+45 more)

### Community 68 - "intake.py"
Cohesion: 0.07
Nodes (44): finding_key(), _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents(), build_handoff_template() (+36 more)

### Community 69 - "expect_digest"
Cohesion: 0.08
Nodes (48): expect_digest(), Validate one canonical expected or observed browser predicate/value., validate_action_observation(), _prepare_handoff(), Any, Specialist handoff, triage, tracker, and result validation., Any, Validation of canonical ledger source and takeover attribution. (+40 more)

### Community 70 - "HarnessError"
Cohesion: 0.07
Nodes (58): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor(), _memory_enable() (+50 more)

### Community 72 - "manifest.py"
Cohesion: 0.13
Nodes (37): cms_legacy_finding_identity(), canonical_text(), required_provider_fields(), tracking_key(), build_scan_plan(), Any, Deterministic tracker duplicate-scan planning., finding_screenshots() (+29 more)

### Community 74 - "diagnose_memory"
Cohesion: 0.09
Nodes (27): _canonical_read(), diagnose_memory(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state(), _presence(), Any (+19 more)

### Community 76 - "isolation_prefix"
Cohesion: 0.23
Nodes (13): _create_git_object_probe(), create_sandbox_fingerprint(), git_isolation_layout(), _git_output(), isolation_prefix(), Path, RuntimeError, Create a balanced, trial-unique Seatbelt decision vector. (+5 more)

### Community 77 - "SandboxFingerprint"
Cohesion: 0.21
Nodes (20): _fingerprint_decisions(), _fingerprinted_processes(), _freeze_fingerprint(), _ProcBSDInfo, _process_record(), ProcessIdentity, ProcessRecord, Return a PID-reuse-safe kernel identity, or None after confirmed exit. (+12 more)

### Community 78 - "expect_object"
Cohesion: 0.06
Nodes (77): expect_id_list(), expect_object(), expect_stable_id(), validate_expectation_source(), Run-wide, privacy-safe network anomaly capture and Lead reconciliation. The…, Bind a defect disposition to the exact occurrence and later ledger proof., _validate_finding_binding(), validate_network_occurrence() (+69 more)

### Community 79 - "feedback.py"
Cohesion: 0.09
Nodes (46): console_authority_digest(), Bind the complete validated console source/annotation pair set., memory_delivery_bindings(), memory_delivery_receipts_digest(), packet_rows(), Normalize the persisted specialist packet set without inventing rows., Return the exact structured bindings physically carried by packet bytes., Bind the exact accepted specialist validation-receipt set. (+38 more)

### Community 80 - "action_review.py"
Cohesion: 0.14
Nodes (28): build_action_selection_from_input(), build_developer_action_review(), build_intake_action_selection(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build a digest-bound board whose typed selections cannot drift. (+20 more)

### Community 81 - "feedback_comparison.py"
Cohesion: 0.19
Nodes (25): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+17 more)

### Community 82 - "orchestration_commands.py"
Cohesion: 0.12
Nodes (40): _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run(), _load_packets() (+32 more)

### Community 83 - "run_next_delivery.py"
Cohesion: 0.35
Nodes (17): command_action(), input_action(), ledger_flags(), _load_review_selection(), Any, Authority, Path, Deterministic ticket preparation and delivery stages for ``run-next``. (+9 more)

### Community 84 - "build_result_handoff"
Cohesion: 0.11
Nodes (23): append_referral_coverage(), merge_referral_outcomes(), Any, Project accepted referral completion without hiding child coverage or cleanup., Parent findings already include child candidates through canonical merge., A required child's unresolved or noncritical result cannot become a pass., referral_gaps(), build_result_handoff() (+15 more)

### Community 86 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.19
Nodes (25): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+17 more)

### Community 87 - "_completed_authority"
Cohesion: 0.12
Nodes (17): finalize_memory_learning_summary(), Close learning from executable run state, never narrative claims., CrossRoleLearningProjectionTests, _lead_only_authority(), _discovery(), _mapper_intake(), MapperMemoryReceiptTests, _packet_with_records() (+9 more)

### Community 88 - "canonical_json"
Cohesion: 0.14
Nodes (48): _initial_review_lineage(), _memory_review(), canonical_json(), build_memory_review_queue(), Bind review-required held outcomes to exact post-promotion authority., validate_learning_session(), _check(), _console_authority() (+40 more)

### Community 89 - "mapper_receipts.py"
Cohesion: 0.28
Nodes (12): build_mapper_memory_projection(), _compile_record_probes(), _delivery(), _memory_status(), _packet_probes(), project_mapper_memory_receipts(), Any, Deterministic Mapper-memory delivery, probe, and receipt projections. Mapper… (+4 more)

### Community 91 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 92 - "browser_bindings.py"
Cohesion: 0.26
Nodes (13): datetime, Browser-binding attestations, revocations, and immutable receipt storage., _timestamp_instant(), validate_browser_binding_attestation(), validate_browser_binding_revocation(), _validate_role_title(), _validate_timestamp(), browser_capability_cache_key() (+5 more)

### Community 93 - "ticket_action.py"
Cohesion: 0.23
Nodes (14): Resolve one canonical provider/remediation action from a validated selection., selected_action_for_tracking(), build_ticket_action(), _effective_provider_operation(), _provider_payload(), Any, Canonical per-finding authority emitted immediately before provider work., Build deterministic current-authority proof before a provider call. (+6 more)

### Community 94 - "run_next_preplan.py"
Cohesion: 0.41
Nodes (13): _intake_required(), _load_mapper_packet(), _load_mapper_recall(), _mapper_generation_required(), _mapper_result_required(), _mapper_validation_argv(), _mapper_validation_required(), _plan_required() (+5 more)

### Community 95 - "finalization_learning.py"
Cohesion: 0.15
Nodes (29): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+21 more)

### Community 96 - "OrchestrationStore"
Cohesion: 0.19
Nodes (10): OrchestrationStore, Any, Path, PathLike, Create generation-zero state exactly once under the mutation lock., Apply a global transition if the complete inspected snapshot is current., Remove one lane's mutable rows so a lane CAS cannot edit peers/global authority., Merge one lane transition while accepting unrelated lane progress. (+2 more)

### Community 98 - "test_skill_evals.py"
Cohesion: 0.19
Nodes (11): child_environment(), cleanup_fingerprinted_processes(), FingerprintCleanupError, CompletedProcess, Keep host authentication; local fixture runs do not need tracker secrets., The runner could not prove teardown of a fingerprinted launch., Run a fingerprinted host probe and always prove descendant teardown., Quiesce, terminate and prove absence of all processes with this policy. (+3 more)

### Community 99 - "CompanionIntegrityTests"
Cohesion: 0.22
Nodes (3): CompanionIntegrityTests, CompletedProcess, Behavioral checks for companion integrity validation without launching browsers.

### Community 100 - "browser_state_commands.py"
Cohesion: 0.19
Nodes (30): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+22 more)

### Community 102 - "assert_session_cleanup"
Cohesion: 0.22
Nodes (5): assert_session_cleanup(), Path, Authentication recovery state must be gone before a run is finalized., Encrypt real recovery artifacts and reject mismatched scopes or unsafe paths., SessionRecoveryTests

### Community 103 - ".initialize_run"
Cohesion: 0.29
Nodes (6): allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe()

### Community 104 - "host_authority.py"
Cohesion: 0.36
Nodes (6): seal_browser_binding_attestation(), host_worker_digest(), lead_host_input(), Any, Path, Lead-only CDP authority is derived from real host observations and process…

### Community 105 - "PlaywrightHostTests"
Cohesion: 0.16
Nodes (3): PlaywrightHost, Default pinned Playwright executor., PlaywrightHostTests

### Community 106 - "scan_fixture"
Cohesion: 0.04
Nodes (11): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, action_selection_fixture(), Build a digest-bound selection from the public typed input contract., scan_fixture(), HarnessContractTests, HarnessMergeTicketingTests (+3 more)

### Community 107 - "can_start_unbound_lead_claim"
Cohesion: 0.38
Nodes (6): can_start_unbound_lead_claim(), is_unbound_lead_execution(), Any, Eligibility for serialized Lead execution using attachment leases only., Exclude durable bindings and any specialist execution or takeover history., Only a fresh reserved assignment may enter the lease-only path.

### Community 108 - "BrowserFixture"
Cohesion: 0.20
Nodes (13): author(), main(), Path, Path, reuse_summary(), fixture_plan(), now(), RealExecutionSimplificationTests (+5 more)

### Community 112 - "project_companions"
Cohesion: 0.24
Nodes (4): project_companions(), Any, Include explicit scoped expertise and tools needed by selected operations., CompanionContractTests

### Community 113 - "run_next.py"
Cohesion: 0.14
Nodes (39): _all_handoff_authority(), attachment_lease_receipt_path(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer(), handoffs_by_assignment(), load_network_authority() (+31 more)

### Community 114 - "jira.py"
Cohesion: 0.13
Nodes (23): field_format(), jira_issue_identity(), jira_readback_fields(), jira_required_fields(), jira_site(), jira_summary_query(), _numeric_id(), parse_jira_url() (+15 more)

### Community 115 - "browser_fixture.mjs"
Cohesion: 0.40
Nodes (4): interactions, lines, requests, server

### Community 116 - "GitHubScreenshotsTests"
Cohesion: 0.16
Nodes (4): FakeGitHub, GitHubScreenshotsTests, Path, A saved remote model: writes replace local refs exactly as gh does.

### Community 118 - "build_run_next_batch"
Cohesion: 0.36
Nodes (5): build_run_next_batch(), Wrap independently sealed actions in one deterministic public envelope., action(), assignment(), RunNextBatchTests

### Community 122 - "test_performance_telemetry.py"
Cohesion: 0.19
Nodes (15): load_performance_spans(), measure_performance_span(), performance_span_path(), _prepare_spans_dir(), Path, Return the fixed non-authoritative path for one immutable span., Create one span exactly once without changing canonical run artifacts., Measure and persist a complete span while preserving caller exceptions. (+7 more)

### Community 124 - "test_observations_action_handoff.py"
Cohesion: 0.09
Nodes (35): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_log() (+27 more)

### Community 125 - "run_process"
Cohesion: 0.16
Nodes (12): _cleanup_tracked_processes(), cleanup_trial_processes(), launch_tracked_process(), Popen, Fast-path ancestry tracker; Seatbelt fingerprinting is authoritative., Arm trusted descendant tracking before any evaluated code can run., Portable fallback for unit probes that do not run under Seatbelt., Use inherited kernel policy as production cleanup ownership. (+4 more)

### Community 128 - "render_ticket"
Cohesion: 0.16
Nodes (25): _blocks(), document(), heading(), _inline(), items(), labeled_items(), main(), markdown() (+17 more)

### Community 133 - "compile_reuse_input"
Cohesion: 0.31
Nodes (3): compile_reuse_input(), Resolve whole workflows or individual steps; leave all coverage untouched., WorkflowReuseTests

### Community 135 - "cms_plan_fixture"
Cohesion: 0.17
Nodes (4): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, profile_plan()

### Community 139 - "peer.py"
Cohesion: 0.09
Nodes (36): _active_session(), build_peer_insights(), _checkpoint_action(), _checkpoint_action(), _classified_event(), _console_events(), _execution_evidence(), _network_events() (+28 more)

### Community 141 - "host_executor.py"
Cohesion: 0.11
Nodes (23): AgentBrowserHost, BrowserHost, execute_browser_queue(), _has_unredacted_credential_field(), HostFailure, make_browser_host(), _now(), process_group_exists() (+15 more)

### Community 145 - "benchmark.py"
Cohesion: 0.29
Nodes (17): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+9 more)

### Community 146 - "start_browser_call"
Cohesion: 0.12
Nodes (17): complete_browser_call(), Any, Close the current call and bind the result to its fenced executor., _seal_state(), advance_browser_claim(), Any, Advance one explicit claim/release handshake transition., Append the next immutable plan-compiled browser action. The caller supplies… (+9 more)

### Community 147 - "fail"
Cohesion: 0.05
Nodes (105): _load_skill_version(), Stable schema, status, routing, and safety constants., Read the installable skill version from its single package authority., fail(), Require an exact, unambiguous logical identity from the fixed roster., validate_agent_identity(), bind_browser_session_alias(), Any (+97 more)

### Community 150 - "record_binding.py"
Cohesion: 0.38
Nodes (11): _binding_case_selectors(), _binding_console_safe(), _binding_overlap(), _binding_payload(), _binding_project_match(), _binding_score(), _binding_variant_compatible(), project_memory_selection() (+3 more)

### Community 154 - "core.py"
Cohesion: 0.13
Nodes (22): build_assignment_identity(), canonical_ticket_target(), derive_checkpoint_disposition(), derive_disposition(), Any, Shared constants, deterministic serialization, and validation primitives., Project a unique task identity for one fixed-roster assignment slot., Require an exact fixed-roster identity and deterministic task slot label. (+14 more)

### Community 155 - "orchestration_start_action"
Cohesion: 0.48
Nodes (7): orchestration_start_action(), _preflight_command(), _present(), Any, Path, Return the one exact setup, preflight, or initialization action., _setup_input_action()

### Community 157 - "test_performance_benchmark.py"
Cohesion: 0.36
Nodes (6): benchmark_plan(), benchmark_spans(), multi_role_spans(), pair_fixture(), PerformanceBenchmarkTests, single_role_spans()

### Community 160 - "run_skill_evals.py"
Cohesion: 0.13
Nodes (21): case_operations(), operation(), prepare(), Synthetic inputs for live trials; only the shipped harness produces receipts., Bootstrap real reducer authority up to the first browser assignment., affected_skills(), _bounded_pid_list(), _darwin_libproc() (+13 more)

### Community 161 - "performance_commands.py"
Cohesion: 0.43
Nodes (7): _benchmark(), Any, Emit, CLI handlers for explicitly non-authoritative performance telemetry., _record_span(), _reuse_summary(), _summary()

## Knowledge Gaps
- **152 isolated node(s):** `{ releaseRules }`, `lines`, `interactions`, `requests`, `server` (+147 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **23 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `build_run_next_action`, `configuration.py`, `test_jira_attachments.py`, `digest`, `expect_keys`, `compile_reuse_input`, `document_digest`, `validate_plan`, `peer.py`, `run_finalization_artifacts.py`, `host_executor.py`, `run_next_remediation.py`, `benchmark.py`, `expect_bool`, `start_browser_call`, `browser.py`, `validate_assignment_lane`, `expect_enum`, `finalization.py`, `BrowserBindingStore`, `core.py`, `test_orchestration_contract.py`, `catalog.py`, `performance.py`, `ledger.py`, `github_attachments.py`, `model_policy.py`, `mapper_execution.py`, `seal_artifact`, `learning_commands.py`, `expect_string`, `cli/__init__.py`, `intake.py`, `expect_digest`, `HarnessError`, `manifest.py`, `diagnose_memory`, `expect_object`, `feedback.py`, `action_review.py`, `feedback_comparison.py`, `orchestration_commands.py`, `run_next_delivery.py`, `build_result_handoff`, `_completed_authority`, `canonical_json`, `mapper_receipts.py`, `browser_bindings.py`, `ticket_action.py`, `run_next_preplan.py`, `browser_state_commands.py`, `assert_session_cleanup`, `host_authority.py`, `run_next.py`, `jira.py`, `build_run_next_batch`, `test_performance_telemetry.py`, `test_observations_action_handoff.py`?**
  _High betweenness centrality (0.151) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `configuration.py`, `document_digest`, `validate_plan`, `run_trial`, `peer.py`, `run_finalization_artifacts.py`, `run_next_remediation.py`, `host_executor.py`, `.initialize`, `fail`, `finalization.py`, `BrowserBindingStore`, `core.py`, `JiraUploadRecoveryTests`, `test_orchestration_contract.py`, `test_performance_benchmark.py`, `run_skill_evals.py`, `WorkerTurnController`, `BrowserCapabilityCache`, `ledger.py`, `github_attachments.py`, `run_cli`, `model_policy.py`, `test_jira_api_upload.py`, `mapper_execution.py`, `worker_turn.py`, `run_finalization.py`, `assignment_lane_authority_digest`, `seal_artifact`, `expect_string`, `cli/__init__.py`, `test_orchestration_knowledge_gate.py`, `intake.py`, `expect_digest`, `manifest.py`, `diagnose_memory`, `SandboxFingerprint`, `feedback.py`, `action_review.py`, `orchestration_commands.py`, `build_result_handoff`, `canonical_json`, `MemorySanitizationCacheTests`, `browser_bindings.py`, `finalization_learning.py`, `OrchestrationStore`, `test_skill_evals.py`, `.test_supported_cli_builds_claim_call_release_and_handoff_lineage`, `assert_session_cleanup`, `.initialize_run`, `project_companions`, `run_next.py`, `build_run_next_batch`, `test_performance_telemetry.py`, `test_observations_action_handoff.py`, `run_process`?**
  _High betweenness centrality (0.104) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `CaptureLocatorBindingTests`, `qa_harness.py`, `cms_plan_fixture`, `document_digest`, `peer.py`, `.initialize`, `start_browser_call`, `refresh_plan_intake`, `materialize_completed_run`, `ledger.py`, `github_attachments.py`, `run_cli`, `PlaywrightCaptureTests`, `seal_artifact`, `test_orchestration_knowledge_gate.py`, `expect_digest`, `._authority`, `feedback_comparison.py`, `_completed_authority`, `.test_supported_cli_builds_claim_call_release_and_handoff_lineage`, `.initialize_run`, `scan_fixture`, `BrowserFixture`, `jira.py`, `GitHubScreenshotsTests`, `test_observations_action_handoff.py`?**
  _High betweenness centrality (0.059) - this node is a cross-community bridge._
- **Are the 47 inferred relationships involving `HarnessError` (e.g. with `BrowserFixture` and `FingerprintCleanupError`) actually correct?**
  _`HarnessError` has 47 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `lines`, `interactions` to the rest of the system?**
  _152 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14856711915535445 - nodes in this community are weakly interconnected._
- **Should `test_jira_attachments.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1036077705827937 - nodes in this community are weakly interconnected._