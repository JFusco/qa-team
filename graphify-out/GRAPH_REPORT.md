# Graph Report - qa-team  (2026-09-12)

## Corpus Check
- 282 files · ~271,142 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3718 nodes · 17508 edges · 134 communities (116 shown, 18 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 454 edges (avg confidence: 0.64)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `51b35d6b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- materialize_completed_run
- lifecycle.py
- learning_commands.py
- expect_bool
- write_json
- feedback_comparison.py
- handoff_fixture
- expect_object
- fail
- SetupScriptTests
- ledger.py
- refresh_plan_intake
- host_executor.py
- catalog.py
- finalize_run
- on-merge-sync.cjs
- test_worker_turn.py
- plan_fixture
- audit-plan-candidates.cjs
- playwright_capture.mjs
- read_json
- expect_list
- test_memory_delivery_v2.py
- worker_turn.py
- learning_summary.py
- peer.py
- plans.cjs
- wiki-graph.cjs
- single_run_next_action
- OrchestrationFixtures
- archive-plan.cjs
- viewer.js
- routing.cjs
- expect_stable_id
- test_browser_bootstrap.py
- common.cjs
- expect_keys
- scripts
- performance.py
- timestamp_value
- check.cjs
- lanes.py
- test_harness_architecture.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- digest
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- document_digest
- merge_run_fixture
- authority.py
- MemoryStore
- canonical_json
- RetestCaptureBindingTests
- storage.py
- setup.sh
- package.json
- attachment_lease.py
- run_next_delivery.py
- memory_commands.py
- seal_artifact
- DeliveryGateTests
- learning_loop_e2e_fixtures.py
- routing.js
- validate_skill.py
- orchestration_commands.py
- playwright_host.mjs
- project_mapper_memory_receipts
- test_learning_trace_roles.py
- validate_memory_artifact
- execution/__init__.py
- tickets/__init__.py
- configuration.py
- ._authority
- console.py
- observations.py
- run_next.py
- ActionSelectionRemediationTests
- intake.py
- orchestration/__init__.py
- run_next_execution.py
- browser_state_commands.py
- learning_identity.py
- cms_plan_fixture
- build_finding_readiness
- dates.cjs
- learning_plan
- ._prepared
- validate_orchestration_state
- HarnessError
- run_next_authority.py
- qa_harness.py
- test_browser_bindings.py
- manifest.py
- OrchestrationStore
- run_cli
- RunNextTailContractTests
- collect
- HarnessSecurityFinalizationTests
- semantic-release
- @semantic-release/npm
- core.py
- build_memory_plan_impact
- .initialize
- memory_effect_for_binding
- scheduler.py
- AssignmentCompilerTests
- planning/templates.py
- BrowserCapabilityCache
- test_orchestration_contract.py
- test_execution_queue_adversarial.py
- build_run_next_action
- ModelRoutingContractTests
- husky
- reduce_remediation_delivery
- build_parser
- doctor.py
- build_run_next_batch
- @playwright/test
- memory_run_finalization_fixtures.py
- persistence.py
- browser.py
- action_review.py
- HarnessContractFinalizationTests
- test_run_next_delivery_tail.py
- Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?
- run_next_bootstrap.py
- BrowserBindingStore
- materialize_cli_peer_run
- .test_recovery_lane_emits_and_accepts_one_same_binding_resume
- validate_ticket_results
- CrossRoleLearningProjectionTests

## God Nodes (most connected - your core abstractions)
1. `fail()` - 568 edges
2. `expect_object()` - 379 edges
3. `expect_stable_id()` - 291 edges
4. `expect_keys()` - 285 edges
5. `HarnessError` - 270 edges
6. `document_digest()` - 214 edges
7. `expect_enum()` - 209 edges
8. `seal_artifact()` - 202 edges
9. `canonical_json()` - 201 edges
10. `expect_string()` - 199 edges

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

## Communities (134 total, 18 thin omitted)

### Community 0 - "materialize_completed_run"
Cohesion: 0.11
Nodes (26): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation. (+18 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.17
Nodes (32): _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session(), _persist_immutable() (+24 more)

### Community 2 - "learning_commands.py"
Cohesion: 0.14
Nodes (38): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+30 more)

### Community 3 - "expect_bool"
Cohesion: 0.22
Nodes (21): expect_bool(), Any, Structured QA, product, environment, and provider blockers., Validate blocker domains without conflating product and harness failures., validate_blockers(), build_orchestration_summary(), derive_orchestration_verdicts(), Any (+13 more)

### Community 4 - "write_json"
Cohesion: 0.15
Nodes (21): MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), materialize_canonical_learning_run(), MemoryBindingTests, Any, Path, Complete one stable run after automatic plan recall and packet projection. (+13 more)

### Community 5 - "feedback_comparison.py"
Cohesion: 0.19
Nodes (25): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+17 more)

### Community 6 - "handoff_fixture"
Cohesion: 0.12
Nodes (19): cms_publish_trace_fixture(), remediation_plan_fixture(), bind_handoffs_to_packets_fixture(), capture_index_fixture(), checkpoint_result_fixture(), _handoff_binding(), handoff_fixture(), materialize_capture_index_files() (+11 more)

### Community 7 - "expect_object"
Cohesion: 0.07
Nodes (100): canonical_text(), expect_digest(), expect_object(), verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., _validate_candidates(), validate_case_selector() (+92 more)

### Community 8 - "fail"
Cohesion: 0.14
Nodes (38): validate_cms_case(), fail(), validate_expectation_source(), canonical_http_origin(), CaptureTargetBinding, Any, Path, Playwright capture, evidence, and finding identity validation. (+30 more)

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "ledger.py"
Cohesion: 0.08
Nodes (44): derive_disposition(), evidence_dimension(), finding_key(), unique_sorted(), AcceptedHandoffs, Revalidate and accept exactly one receipt-bound tip per lineage., List-compatible authority carrying receipts and orchestration proof., validated_handoff_tips() (+36 more)

### Community 11 - "refresh_plan_intake"
Cohesion: 0.06
Nodes (7): _bind_workflow_sources(), Bind workflow source descriptors into the sealed intake authority., Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), HarnessContractTests, LeadTakeoverHandoffTests, Execute the exact queue in one Lead-first degraded lineage.

### Community 12 - "host_executor.py"
Cohesion: 0.08
Nodes (20): RuntimeError, _load_skill_version(), Read the installable skill version from its single package authority., execute_browser_queue(), HostFailure, _now(), PlaywrightHost, Any (+12 more)

### Community 13 - "catalog.py"
Cohesion: 0.15
Nodes (33): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+25 more)

### Community 14 - "finalize_run"
Cohesion: 0.08
Nodes (31): _derive_outcome(), finalize_run(), Any, Path, _summarize_coverage(), _summarize_tickets_findings_cleanup(), derive_independent_verdicts(), Any (+23 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "test_worker_turn.py"
Cohesion: 0.17
Nodes (14): Barrier, datetime, _timestamp_instant(), validate_browser_binding_records(), _assignment(), _controller(), FailingOpenAdapter, FailingResumeAdapter (+6 more)

### Community 17 - "plan_fixture"
Cohesion: 0.20
Nodes (7): plan_fixture(), affected_targets(), install_open_intake(), intake_question(), IntakeContractTests, assignment_dependencies(), PlanKnowledgeWaveTests

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "read_json"
Cohesion: 0.12
Nodes (53): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), dispatch() (+45 more)

### Community 21 - "expect_list"
Cohesion: 0.06
Nodes (77): expect_int(), expect_list(), Validate one canonical expected or observed browser predicate/value., validate_action_observation(), execution_proof_index(), Any, Exact browser-result projections consumed by specialist handoffs., Validate one lossless projection of a persisted compiled-action result. (+69 more)

### Community 22 - "test_memory_delivery_v2.py"
Cohesion: 0.19
Nodes (11): build_memory_feedback(), Derive every feedback field from persisted delivery and run authority., AuthorityHandoffs, _lead_only_authority(), _completed_authority(), _match(), MemoryPacketDeliveryV2Tests, _plan() (+3 more)

### Community 23 - "worker_turn.py"
Cohesion: 0.14
Nodes (15): append_browser_binding_attestation(), Append one exact open/resume attestation to durable binding history., Any, datetime, Concrete assignment-local worker turns over the external browser runtime., Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume. (+7 more)

### Community 24 - "learning_summary.py"
Cohesion: 0.11
Nodes (29): memory_delivery_receipts_digest(), Bind the exact accepted specialist validation-receipt set., Any, Validate persisted learning authority and return its exact summary., resolve_memory_learning(), blocked_memory_learning_summary(), _counts(), disabled_memory_learning_summary() (+21 more)

### Community 25 - "peer.py"
Cohesion: 0.16
Nodes (24): _active_session(), build_peer_insights(), _checkpoint_action(), Validate the exact classifier digests embedded in a peer artifact., validate_peer_classification_projection(), _declared_handoff_assignment_id(), _derive_peer_insights(), _event() (+16 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.19
Nodes (18): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+10 more)

### Community 28 - "single_run_next_action"
Cohesion: 0.18
Nodes (16): Return the sole independently sealed action from a validated batch., single_run_next_action(), cli_json_bytes(), enable_learning_workspace(), initialize_run_for_plan(), MemoryCliSurfaceTests, Any, Path (+8 more)

### Community 29 - "OrchestrationFixtures"
Cohesion: 0.15
Nodes (4): ClaimAndCallTests, OrchestrationFixtures, RecoveryAndReducerTests, ResourceAndStorageTests

### Community 30 - "archive-plan.cjs"
Cohesion: 0.13
Nodes (24): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+16 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.11
Nodes (30): { collect, normalizeWikiRoot }, main(), parseArgs(), { repoRoot }, { route, formatRoute }, usage(), adjacency(), edgeCost() (+22 more)

### Community 33 - "expect_stable_id"
Cohesion: 0.06
Nodes (69): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), Stable schema, status, routing, and safety constants., expect_stable_id(), has_secret(), Require an exact, unambiguous logical identity from the fixed roster. (+61 more)

### Community 34 - "test_browser_bootstrap.py"
Cohesion: 0.29
Nodes (6): allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe()

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "expect_keys"
Cohesion: 0.14
Nodes (56): expect_enum(), expect_keys(), expect_shell_safe_argument(), expect_string(), expect_string_list(), expect_url(), Any, Reject strings that execute or escape when a downstream CLI uses double quotes. (+48 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+18 more)

### Community 38 - "performance.py"
Cohesion: 0.06
Nodes (72): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+64 more)

### Community 39 - "timestamp_value"
Cohesion: 0.10
Nodes (38): _approval_map(), forget_memory(), inspect_memory(), _merged_record(), plan_memory_promotion(), promote_memory(), prune_memory(), Any (+30 more)

### Community 40 - "check.cjs"
Cohesion: 0.15
Nodes (20): fromArgs(), fs, { key: githubRefKey }, { loadPolicy, policyProblems }, main(), path, { repoRoot, walk, slash, digest, hasSymlinkComponent }, { spawnSync } (+12 more)

### Community 41 - "lanes.py"
Cohesion: 0.13
Nodes (26): assignment_lane_authority_projection(), _assignment_rows(), build_assignment_lanes(), _optional_digest(), _optional_stable_id(), Any, Per-assignment orchestration lanes and deterministic ready-set scheduling., Create one pristine, digest-addressed lane per assignment. (+18 more)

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
Nodes (19): @commitlint/cli, dotenv, devDependencies, @commitlint/cli, dotenv, @semantic-release/changelog, @semantic-release/commit-analyzer, @semantic-release/git (+11 more)

### Community 46 - "digest"
Cohesion: 0.24
Nodes (25): digest(), _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates() (+17 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.19
Nodes (6): BaseHTTPRequestHandler, FixtureHandler, node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "document_digest"
Cohesion: 0.14
Nodes (45): _decision_queue(), Validation-only CLI command handling., _validate_remediation_artifact(), document_digest(), Run completion, orchestration, cleanup, and verdict reporting., _summarize_remediation(), Deterministic remediation, PR, retest, and resolution stages for ``run-next``., Stable remediation workflow and retest entry points. (+37 more)

### Community 50 - "merge_run_fixture"
Cohesion: 0.06
Nodes (8): merge_run_fixture(), action_selection_fixture(), provider_field_validation_fixture(), Build a digest-bound selection from the public typed input contract., scan_fixture(), HarnessMergeTicketingTests, HarnessTicketProviderTests, TicketActionPreflightTests

### Community 51 - "authority.py"
Cohesion: 0.14
Nodes (33): Namespace, canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority() (+25 more)

### Community 52 - "MemoryStore"
Cohesion: 0.13
Nodes (17): _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition., _review_candidate_ids() (+9 more)

### Community 53 - "canonical_json"
Cohesion: 0.11
Nodes (47): canonical_json(), build_console_annotations(), build_peer_insights(), Load the peer-wave reducer lazily to avoid planning import cycles., Load the console reducer lazily to avoid planning import cycles., Load the console validator lazily to avoid planning import cycles., validate_console_annotations(), _artifact_path() (+39 more)

### Community 55 - "storage.py"
Cohesion: 0.20
Nodes (19): build_reference_set_paths(), build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path, Version-neutral on-disk layout for QA run artifacts. (+11 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 58 - "attachment_lease.py"
Cohesion: 0.18
Nodes (24): append_browser_attachment_lease(), _assignment_map(), attachment_lease_input_path(), attachment_lease_status(), _build_lease(), _current_context(), _expected_executor(), next_attachment_lease_sequence() (+16 more)

### Community 59 - "run_next_delivery.py"
Cohesion: 0.35
Nodes (17): command_action(), input_action(), ledger_flags(), _load_review_selection(), Any, Authority, Path, Deterministic ticket preparation and delivery stages for ``run-next``. (+9 more)

### Community 60 - "memory_commands.py"
Cohesion: 0.18
Nodes (30): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor() (+22 more)

### Community 61 - "seal_artifact"
Cohesion: 0.25
Nodes (13): seal_artifact(), diagnose_memory(), Produce sealed, actionable health for project and optional run memory., MemoryDoctorAuthorityV2Tests, _approval(), _invoke(), MemoryReviewCliV2Tests, Any (+5 more)

### Community 63 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.15
Nodes (29): browser_binding_revocation(), Build the exact sealed provider revocation for an active binding., _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment() (+21 more)

### Community 66 - "orchestration_commands.py"
Cohesion: 0.23
Nodes (23): agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run() (+15 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.24
Nodes (12): allowedOrigins, attach(), { chromium }, consoleEvents, execute(), identity(), inScope(), lines (+4 more)

### Community 68 - "project_mapper_memory_receipts"
Cohesion: 0.28
Nodes (9): build_mapper_memory_probe_result(), _compile_record_probes(), _memory_status(), project_mapper_memory_receipts(), Any, Build one explicit result for a packet-compiled Mapper probe., Derive sealed per-record receipts solely from packet and explicit proof., Compile only read-only typed workflow operations from one record. (+1 more)

### Community 69 - "test_learning_trace_roles.py"
Cohesion: 0.39
Nodes (6): _discovery(), _mapper_intake(), MapperMemoryReceiptTests, _packet_with_records(), Path, _result()

### Community 70 - "validate_memory_artifact"
Cohesion: 0.16
Nodes (39): Validate exactly one canonical public memory artifact kind., validate_memory_artifact(), build_memory_review_queue(), Bind review-required held outcomes to exact post-promotion authority., _check(), _console_authority(), diagnose_retention(), _exists() (+31 more)

### Community 74 - "configuration.py"
Cohesion: 0.19
Nodes (27): build_learning_session(), build_memory_configuration(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration(), memory_configuration_path() (+19 more)

### Community 76 - "console.py"
Cohesion: 0.24
Nodes (15): _active_session(), _annotation(), build_console_annotations(), _candidate_records(), console_authority_digest(), _derive_console_annotations(), _exact_known_noise(), load_console_authorities() (+7 more)

### Community 77 - "observations.py"
Cohesion: 0.10
Nodes (42): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Run-wide, privacy-safe network anomaly capture and Lead reconciliation. The…, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations() (+34 more)

### Community 78 - "run_next.py"
Cohesion: 0.21
Nodes (23): _advance_referrals(), _all_handoff_authority(), _console_annotation_action(), command_argv(), _feedback_action(), _finalization_argv(), _observation_input_action(), Any (+15 more)

### Community 80 - "intake.py"
Cohesion: 0.08
Nodes (38): _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents(), _coverage(), FindingDisposition (+30 more)

### Community 81 - "orchestration/__init__.py"
Cohesion: 0.17
Nodes (28): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), Deterministic browser ownership, recovery, and run orchestration contracts. (+20 more)

### Community 82 - "run_next_execution.py"
Cohesion: 0.26
Nodes (26): assignment_lane_authority_digest(), is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., input_schema(), active_assignment_action(), _assignment_lane(), assignment_projection(), _binding_actor() (+18 more)

### Community 83 - "browser_state_commands.py"
Cohesion: 0.20
Nodes (29): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+21 more)

### Community 84 - "learning_identity.py"
Cohesion: 0.26
Nodes (14): build_learning_trace(), build_persisted_learning_trace(), _fixed_target(), load_persisted_mapper_validation(), project_target_agents(), Any, Roster-bound target identity projections for observable learning., Build cross-role source-to-evidence rows from persisted receipts. (+6 more)

### Community 85 - "cms_plan_fixture"
Cohesion: 0.18
Nodes (5): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, passing_cms_handoff(), profile_plan()

### Community 86 - "build_finding_readiness"
Cohesion: 0.33
Nodes (4): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, TicketReadinessTests

### Community 87 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 88 - "learning_plan"
Cohesion: 0.26
Nodes (7): ConsoleLearningV2Tests, observations(), selection(), learning_plan(), learning_session(), peer_authority(), PeerLearningV2Tests

### Community 89 - "._prepared"
Cohesion: 0.19
Nodes (4): MemoryPersistedRecallGateTests, Path, _read(), MemoryRunFinalizationV2Tests

### Community 90 - "validate_orchestration_state"
Cohesion: 0.23
Nodes (20): _deferred_recovery_assignment_ids(), Any, Private cross-artifact checks used by the orchestration state contract., Return assignments whose lane proves recovery/fallback is in flight., _validate_binding_lane_authority(), _validate_call_executor_bindings(), _validate_call_run_authority(), _validate_claim_assignment_authority() (+12 more)

### Community 91 - "HarnessError"
Cohesion: 0.09
Nodes (39): Exception, blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at() (+31 more)

### Community 92 - "run_next_authority.py"
Cohesion: 0.24
Nodes (20): attachment_lease_receipt_path(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer(), handoffs_by_assignment(), load_network_authority(), load_packet_map() (+12 more)

### Community 93 - "qa_harness.py"
Cohesion: 0.09
Nodes (42): attachment_lease_observation(), attest_fixture_browser_binding(), bootstrap_decision(), bootstrap_decision_for_setup(), bootstrap_observation(), browser_binding_attestation(), lead_attachment_lease_observation(), Shared exact browser-bootstrap observations for v12 CLI tests. (+34 more)

### Community 94 - "test_browser_bindings.py"
Cohesion: 0.23
Nodes (10): seal_browser_binding_attestation(), seal_browser_binding_revocation(), host_worker_digest(), lead_host_input(), Any, Path, Lead-only CDP authority is derived from real host observations and process…, attestation() (+2 more)

### Community 95 - "manifest.py"
Cohesion: 0.13
Nodes (39): cms_legacy_finding_identity(), required_provider_fields(), tracking_key(), build_manifest(), _build_manifest_entry(), _draft_match_gate(), _draft_ticket_operation(), gate_reasons() (+31 more)

### Community 96 - "OrchestrationStore"
Cohesion: 0.13
Nodes (18): Event, Queue, OrchestrationStore, Any, Path, PathLike, Create generation-zero state exactly once under the mutation lock., Apply a global transition if the complete inspected snapshot is current. (+10 more)

### Community 97 - "run_cli"
Cohesion: 0.09
Nodes (13): Path, Shared batch-aware run-next CLI assertions for split test modules., RunNextCliTestCase, Run the public Python CLI boundary and decode its JSON-line output., run_cli(), MemoryArtifactContractTests, OrchestrationCliPersistenceTests, Path (+5 more)

### Community 99 - "collect"
Cohesion: 0.47
Nodes (5): collect(), layer(), main(), Path, TestSuite

### Community 100 - "HarnessSecurityFinalizationTests"
Cohesion: 0.14
Nodes (3): Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), HarnessSecurityFinalizationTests

### Community 103 - "core.py"
Cohesion: 0.06
Nodes (51): build_assignment_identity(), canonical_ticket_target(), derive_checkpoint_disposition(), expect_id_list(), Shared constants, deterministic serialization, and validation primitives., Project a unique task identity for one fixed-roster assignment slot., Require an exact fixed-roster identity and deterministic task slot label., summarize_checkpoints() (+43 more)

### Community 104 - "build_memory_plan_impact"
Cohesion: 0.47
Nodes (6): derive_memory_effects(), build_memory_plan_impact(), _memory_ids(), Any, Project one plan selection into a compact deterministic lineage artifact., _validate_plan_impact_sources()

### Community 106 - "memory_effect_for_binding"
Cohesion: 0.53
Nodes (6): _assignment_for_case(), _execution_queue(), memory_effect_for_binding(), Any, Derive the only currently supported specialist plan effect. Delivery alone…, _record_payload()

### Community 107 - "scheduler.py"
Cohesion: 0.39
Nodes (7): _allocation_map(), derive_assignment_execution_modes(), derive_specialist_capacity(), Any, Global-CAS scheduling for deterministic, conflict-free assignment lanes., Derive a mode independently for every pending assignment. A retained bootstrap…, Return the sealed effective specialist capacity for this bootstrap. The current…

### Community 109 - "planning/templates.py"
Cohesion: 0.16
Nodes (18): build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document., build_intake_template(), Return a sealed, author-editable intake starting shape., build_plan_input_template(), build_plan_template() (+10 more)

### Community 110 - "BrowserCapabilityCache"
Cohesion: 0.15
Nodes (9): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+1 more)

### Community 111 - "test_orchestration_contract.py"
Cohesion: 0.13
Nodes (14): Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_sidecars(), Any, Validate the global claim chain and return historical/current claim state., _require_binding(), _transition_claim(), validate_claim_history(), Enforce one same-worker access probe, then freshly claimed Lead takeover. The… (+6 more)

### Community 112 - "test_execution_queue_adversarial.py"
Cohesion: 0.11
Nodes (19): advance_browser_claim(), Any, Advance one explicit claim/release handshake transition., Append the next immutable plan-compiled browser action. The caller supplies…, _seal_state(), start_browser_call(), ExecutionQueueAdversarialTests, _finish_queue() (+11 more)

### Community 113 - "build_run_next_action"
Cohesion: 0.16
Nodes (26): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., authority_row(), build_run_next_action(), Any, Path, Sealed public contract for canonical ``run-next`` actions., blocked_learning_action() (+18 more)

### Community 114 - "ModelRoutingContractTests"
Cohesion: 0.23
Nodes (3): capability_block(), escalate_first_assignment(), ModelRoutingContractTests

### Community 116 - "reduce_remediation_delivery"
Cohesion: 0.38
Nodes (17): _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target(), _pr_manifest_gate() (+9 more)

### Community 117 - "build_parser"
Cohesion: 0.34
Nodes (15): ArgumentParser, _add_action_authority_arguments(), _add_action_parsers(), add_common_input(), _add_finalization_authority_arguments(), _add_ledger_arguments(), _add_memory_parsers(), _add_orchestration_parsers() (+7 more)

### Community 118 - "doctor.py"
Cohesion: 0.42
Nodes (11): _canonical_read(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state(), _presence(), Any, Path (+3 more)

### Community 119 - "build_run_next_batch"
Cohesion: 0.27
Nodes (8): _action_order(), build_run_next_batch(), Any, Wrap independently sealed actions in one deterministic public envelope., _snapshot_digest(), action(), assignment(), RunNextBatchTests

### Community 121 - "memory_run_finalization_fixtures.py"
Cohesion: 0.26
Nodes (10): orchestration_state_fixture(), Reduce bound fixture handoffs through canonical risk-derived waves., canonical_delivery_authority(), finalize_prepared_run(), insert_record(), prepared_finalization_run(), Any, Path (+2 more)

### Community 122 - "persistence.py"
Cohesion: 0.35
Nodes (11): browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path, Immutable persistence boundary for browser-call before/after sidecars., Return the canonical, lineage-scoped path for one call sidecar. (+3 more)

### Community 123 - "browser.py"
Cohesion: 0.17
Nodes (26): validate_top(), assess_authorized_intermediate(), _call_timestamp(), _claim_for_call(), _intermediate_mismatch_reason(), _origin(), Any, Browser-call sidecars, authorized intermediate states, and live claim gates. (+18 more)

### Community 124 - "action_review.py"
Cohesion: 0.10
Nodes (40): build_action_selection_from_input(), build_developer_action_review(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build a digest-bound board whose typed selections cannot drift., Build one selection from an exact typed choice artifact. (+32 more)

### Community 126 - "test_run_next_delivery_tail.py"
Cohesion: 0.41
Nodes (8): _failed_handoff(), _fixed_handoff(), _ledger(), Path, _run_directory(), RunNextDeliveryTailTests, _selection(), _ticket_results()

### Community 127 - "Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?, Source Nodes

### Community 128 - "run_next_bootstrap.py"
Cohesion: 0.33
Nodes (10): Rebind a persisted decision to its observation and orchestration setup., validate_browser_bootstrap_authority(), orchestration_start_action(), _preflight_command(), _present(), Any, Path, Deterministic pre-orchestration bootstrap actions for ``run-next``. (+2 more)

### Community 129 - "BrowserBindingStore"
Cohesion: 0.41
Nodes (5): BrowserBindingStore, Any, Path, PathLike, Immutable, non-secret materialization of provider binding receipts.

### Community 130 - "materialize_cli_peer_run"
Cohesion: 0.51
Nodes (4): learning_session(), materialize_cli_peer_run(), OrchestrationKnowledgeGateCliTests, Path

### Community 131 - ".test_recovery_lane_emits_and_accepts_one_same_binding_resume"
Cohesion: 0.57
Nodes (5): _attestation(), BrowserBindingCliTests, Path, _reserved_specialist(), _schedule()

### Community 132 - "validate_ticket_results"
Cohesion: 0.60
Nodes (5): effective_ticket_operation(), Any, Resolve a selected scanned draft to create/reuse without mutating it., validate_ticket_record_against_manifest(), validate_ticket_results()

## Knowledge Gaps
- **137 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+132 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `run_next_bootstrap.py`, `lifecycle.py`, `learning_commands.py`, `expect_bool`, `validate_ticket_results`, `feedback_comparison.py`, `expect_object`, `ledger.py`, `host_executor.py`, `catalog.py`, `finalize_run`, `test_worker_turn.py`, `read_json`, `expect_list`, `worker_turn.py`, `learning_summary.py`, `peer.py`, `expect_stable_id`, `expect_keys`, `performance.py`, `lanes.py`, `digest`, `document_digest`, `authority.py`, `storage.py`, `attachment_lease.py`, `run_next_delivery.py`, `memory_commands.py`, `orchestration_commands.py`, `validate_memory_artifact`, `console.py`, `observations.py`, `run_next.py`, `intake.py`, `orchestration/__init__.py`, `run_next_execution.py`, `browser_state_commands.py`, `validate_orchestration_state`, `HarnessError`, `run_next_authority.py`, `test_browser_bindings.py`, `manifest.py`, `core.py`, `build_memory_plan_impact`, `memory_effect_for_binding`, `scheduler.py`, `test_orchestration_contract.py`, `test_execution_queue_adversarial.py`, `build_run_next_action`, `reduce_remediation_delivery`, `doctor.py`, `build_run_next_batch`, `persistence.py`, `browser.py`, `action_review.py`?**
  _High betweenness centrality (0.138) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `materialize_completed_run`, `lifecycle.py`, `write_json`, `feedback_comparison.py`, `handoff_fixture`, `ledger.py`, `refresh_plan_intake`, `host_executor.py`, `read_json`, `test_memory_delivery_v2.py`, `single_run_next_action`, `test_browser_bootstrap.py`, `merge_run_fixture`, `learning_loop_e2e_fixtures.py`, `test_learning_trace_roles.py`, `._authority`, `cms_plan_fixture`, `build_finding_readiness`, `learning_plan`, `qa_harness.py`, `run_cli`, `HarnessSecurityFinalizationTests`, `.initialize`, `AssignmentCompilerTests`, `test_execution_queue_adversarial.py`, `ModelRoutingContractTests`, `doctor.py`, `HarnessContractFinalizationTests`, `test_run_next_delivery_tail.py`?**
  _High betweenness centrality (0.082) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `lifecycle.py`, `learning_commands.py`, `BrowserBindingStore`, `validate_ticket_results`, `write_json`, `expect_object`, `fail`, `ledger.py`, `finalize_run`, `read_json`, `expect_list`, `worker_turn.py`, `learning_summary.py`, `OrchestrationFixtures`, `expect_stable_id`, `test_browser_bootstrap.py`, `expect_keys`, `performance.py`, `timestamp_value`, `document_digest`, `authority.py`, `MemoryStore`, `canonical_json`, `memory_commands.py`, `seal_artifact`, `orchestration_commands.py`, `validate_memory_artifact`, `configuration.py`, `observations.py`, `orchestration/__init__.py`, `learning_identity.py`, `._prepared`, `run_next_authority.py`, `qa_harness.py`, `test_browser_bindings.py`, `OrchestrationStore`, `run_cli`, `core.py`, `build_memory_plan_impact`, `.initialize`, `AssignmentCompilerTests`, `planning/templates.py`, `BrowserCapabilityCache`, `test_orchestration_contract.py`, `doctor.py`, `build_run_next_batch`, `memory_run_finalization_fixtures.py`, `action_review.py`?**
  _High betweenness centrality (0.077) - this node is a cross-community bridge._
- **Are the 30 inferred relationships involving `HarnessError` (e.g. with `AssignmentCompilerTests` and `BrowserBindingContractTests`) actually correct?**
  _`HarnessError` has 30 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _137 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `materialize_completed_run` be split into smaller, more focused modules?**
  _Cohesion score 0.10584415584415584 - nodes in this community are weakly interconnected._
- **Should `learning_commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13974358974358975 - nodes in this community are weakly interconnected._