# Graph Report - qa-team  (2026-09-12)

## Corpus Check
- 284 files · ~272,546 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3736 nodes · 17623 edges · 122 communities (104 shown, 18 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 466 edges (avg confidence: 0.64)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `867bdf83`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- materialize_completed_run
- lifecycle.py
- learning_commands.py
- validate_orchestration_summary
- write_json
- feedback_comparison.py
- handoff_fixture
- document_digest
- scan_fixture
- SetupScriptTests
- referrals.py
- HarnessContractTests
- attachment_lease.py
- catalog.py
- build_result_handoff
- on-merge-sync.cjs
- FakeAdapter
- plan_fixture
- audit-plan-candidates.cjs
- playwright_capture.mjs
- read_json
- core.py
- _completed_authority
- WorkerTurnController
- learning_summary.py
- peer.py
- plans.cjs
- wiki-graph.cjs
- single_run_next_action
- OrchestrationFixtures
- archive-plan.cjs
- viewer.js
- routing.cjs
- LeadTakeoverHandoffTests
- build_agent_identity
- common.cjs
- fail
- scripts
- performance.py
- record_binding.py
- check.cjs
- orchestration/__init__.py
- test_harness_architecture.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- candidates.py
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- finalization.py
- merge_run_fixture
- validation.py
- screenshots.py
- MemoryStore
- RetestCaptureBindingTests
- storage.py
- setup.sh
- package.json
- test_orchestration_state_store.py
- run_next_remediation.py
- Any
- test_memory_review_cli_v2.py
- DeliveryGateTests
- learning_loop_e2e_fixtures.py
- routing.js
- validate_skill.py
- orchestration_commands.py
- playwright_host.mjs
- initialize_run_learning
- test_learning_trace_roles.py
- memory_commands.py
- execution/__init__.py
- tickets/__init__.py
- configuration.py
- ._authority
- ticket_action.py
- test_observations_action_handoff.py
- workflow_promotion_basis
- ActionSelectionRemediationTests
- MemoryFinalityTests
- mapper_execution.py
- run_next.py
- browser_state_commands.py
- learning_identity.py
- cms_plan_fixture
- build_finding_readiness
- dates.cjs
- test_peer_learning_v2.py
- seal_artifact
- validate_orchestration_state
- HarnessError
- HarnessRemediationTests
- qa_harness.py
- @commitlint/cli
- manifest.py
- OrchestrationStore
- run_cli
- RunNextTailContractTests
- collect
- HarnessSecurityFinalizationTests
- semantic-release
- @semantic-release/npm
- expect_object
- run_finalization_artifacts.py
- .initialize
- compile_plan_assignments
- planning/templates.py
- BrowserCapabilityCache
- test_orchestration_contract.py
- orchestration/workflow.py
- verify_artifact_seal
- cli/__init__.py
- doctor.py
- build_run_next_batch
- @playwright/test
- persistence.py
- Any
- action_review.py
- Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?
- browser_bindings.py
- materialize_cli_peer_run

## God Nodes (most connected - your core abstractions)
1. `fail()` - 575 edges
2. `expect_object()` - 382 edges
3. `expect_stable_id()` - 293 edges
4. `expect_keys()` - 288 edges
5. `HarnessError` - 270 edges
6. `document_digest()` - 214 edges
7. `expect_enum()` - 211 edges
8. `canonical_json()` - 203 edges
9. `seal_artifact()` - 203 edges
10. `expect_string()` - 202 edges

## Surprising Connections (you probably didn't know these)
- `attach()` --indirect_call--> `candidate()`  [INFERRED]
  scripts/playwright_host.mjs → scripts/wiki/lib/plans.cjs
- `bind_browser_alias()` --calls--> `bind_browser_session_alias()`  [INFERRED]
  scripts/qa_harness_lib/cli/browser_state_commands.py → scripts/qa_harness_lib/orchestration/aliases.py
- `_execute_browser_queue()` --indirect_call--> `complete_call()`  [INFERRED]
  scripts/qa_harness_lib/cli/commands.py → scripts/qa_harness_lib/cli/browser_state_commands.py
- `_manifest()` --calls--> `build_manifest()`  [INFERRED]
  scripts/qa_harness_lib/cli/commands.py → scripts/qa_harness_lib/tickets/manifest_build.py
- `validate_artifact()` --indirect_call--> `validate_handoff()`  [INFERRED]
  scripts/qa_harness_lib/cli/validation.py → scripts/qa_harness_lib/execution/handoff.py

## Import Cycles
- None detected.

## Communities (122 total, 18 thin omitted)

### Community 0 - "materialize_completed_run"
Cohesion: 0.16
Nodes (20): derive_candidates(), init_memory(), materialize_completed_run(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v11 run for memory derivation., Use the candidate artifact's sealed decision time explicitly. (+12 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.28
Nodes (23): _build_mapper_query(), _encoded_json(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session(), _persist_immutable(), _plan_intake_lineage() (+15 more)

### Community 2 - "learning_commands.py"
Cohesion: 0.15
Nodes (36): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+28 more)

### Community 3 - "validate_orchestration_summary"
Cohesion: 0.17
Nodes (13): derive_independent_verdicts(), Any, Independent product, QA-orchestration, and completion verdict projection., Add one deterministic finalization blocker without weakening validation., Add deterministic finalization blockers without collapsing their domains., Project canonical ledger rows into the orchestration verdict reducer., with_orchestration_blocker(), with_orchestration_blockers() (+5 more)

### Community 4 - "write_json"
Cohesion: 0.13
Nodes (21): console_observations_fixture(), ConsoleObservationContractTests, KnownConsoleNoiseLifecycleTests, Path, MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), MemoryBindingTests (+13 more)

### Community 5 - "feedback_comparison.py"
Cohesion: 0.19
Nodes (25): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+17 more)

### Community 6 - "handoff_fixture"
Cohesion: 0.09
Nodes (35): cms_publish_trace_fixture(), remediation_plan_fixture(), AuthorityHandoffs, bind_handoffs_to_packets_fixture(), capture_index_fixture(), _handoff_binding(), handoff_fixture(), materialize_capture_index_files() (+27 more)

### Community 7 - "document_digest"
Cohesion: 0.04
Nodes (135): _memory_bind(), canonical_json(), digest(), document_digest(), merge_referral_candidates(), Any, Namespaced specialist findings retain source evidence and join ordinary Lead…, Any (+127 more)

### Community 8 - "scan_fixture"
Cohesion: 0.13
Nodes (8): action_selection_fixture(), attachment_results(), existing_screenshot_evidence(), provider_field_validation_fixture(), Build a digest-bound selection from the public typed input contract., scan_fixture(), HarnessTicketProviderTests, TicketActionPreflightTests

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "referrals.py"
Cohesion: 0.15
Nodes (23): AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., _merge_findings(), _merge_handoff_content(), merge_run(), _probable_duplicates(), Any, _validate_triage() (+15 more)

### Community 12 - "attachment_lease.py"
Cohesion: 0.06
Nodes (43): RuntimeError, _assignment_map(), attachment_lease_input_path(), attachment_lease_status(), _build_lease(), _current_context(), _expected_executor(), next_attachment_lease_sequence() (+35 more)

### Community 13 - "catalog.py"
Cohesion: 0.14
Nodes (36): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+28 more)

### Community 14 - "build_result_handoff"
Cohesion: 0.08
Nodes (32): build_assignment_identity(), Project a unique task identity for one fixed-roster assignment slot., _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents() (+24 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "FakeAdapter"
Cohesion: 0.20
Nodes (10): Barrier, _assignment(), _controller(), FailingOpenAdapter, FailingResumeAdapter, FakeAdapter, _resource(), _state() (+2 more)

### Community 17 - "plan_fixture"
Cohesion: 0.11
Nodes (12): _bind_workflow_sources(), plan_fixture(), Bind workflow source descriptors into the sealed intake authority., affected_targets(), install_open_intake(), intake_question(), IntakeContractTests, capability_block() (+4 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "read_json"
Cohesion: 0.12
Nodes (48): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _decision_queue(), _developer_action_review() (+40 more)

### Community 21 - "core.py"
Cohesion: 0.06
Nodes (74): canonical_ticket_target(), derive_checkpoint_disposition(), derive_disposition(), evidence_dimension(), expect_bool(), finding_key(), Any, Shared constants, deterministic serialization, and validation primitives. (+66 more)

### Community 22 - "_completed_authority"
Cohesion: 0.19
Nodes (10): build_memory_feedback(), Any, Derive every feedback field from persisted delivery and run authority., _completed_authority(), _match(), MemoryPacketDeliveryV2Tests, _plan(), Any (+2 more)

### Community 23 - "WorkerTurnController"
Cohesion: 0.17
Nodes (11): Any, Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., One durable browser binding used by an assignment-local action loop., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local., WorkerLoopResult (+3 more)

### Community 24 - "learning_summary.py"
Cohesion: 0.14
Nodes (25): memory_delivery_bindings(), memory_delivery_receipts_digest(), packet_rows(), Any, Normalize the persisted specialist packet set without inventing rows., Return the exact structured bindings physically carried by packet bytes., Bind the exact accepted specialist validation-receipt set., Validate persisted learning authority and return its exact summary. (+17 more)

### Community 25 - "peer.py"
Cohesion: 0.17
Nodes (22): _active_session(), _checkpoint_action(), Validate the exact classifier digests embedded in a peer artifact., validate_peer_classification_projection(), _declared_handoff_assignment_id(), _derive_peer_insights(), _event(), _handoff_items() (+14 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.14
Nodes (24): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+16 more)

### Community 28 - "single_run_next_action"
Cohesion: 0.12
Nodes (25): Any, Validate the one JSON-line envelope emitted by the run-next CLI., Return the sole independently sealed action from a validated batch., single_run_next_action(), validate_cli_run_next_batch(), materialize_canonical_learning_run(), Complete one stable run after automatic plan recall and packet projection., cli_json_bytes() (+17 more)

### Community 29 - "OrchestrationFixtures"
Cohesion: 0.14
Nodes (6): Validate the pre-call sidecar and reject unfenced operational calls., validate_browser_call_before(), ClaimAndCallTests, OrchestrationFixtures, RecoveryAndReducerTests, ResourceAndStorageTests

### Community 30 - "archive-plan.cjs"
Cohesion: 0.13
Nodes (24): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+16 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.15
Nodes (24): adjacency(), edgeCost(), edgeKey(), edgeType(), EVIDENCE_TYPE_PRIORITY, formatBytes(), formatGithubRef(), formatRoute() (+16 more)

### Community 33 - "LeadTakeoverHandoffTests"
Cohesion: 0.22
Nodes (5): bind_handoff_action_results(), Project the exact persisted browser results into a synthetic handoff., LeadTakeoverHandoffTests, Execute the exact queue in one Lead-first degraded lineage., Build one ordinary specialist segment from the compiled queue.

### Community 34 - "build_agent_identity"
Cohesion: 0.27
Nodes (8): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe()

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "fail"
Cohesion: 0.08
Nodes (106): _namespace(), validate_cms_case(), canonical_text(), expect_enum(), expect_keys(), expect_list(), expect_shell_safe_argument(), expect_string() (+98 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+18 more)

### Community 38 - "performance.py"
Cohesion: 0.06
Nodes (76): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+68 more)

### Community 39 - "record_binding.py"
Cohesion: 0.47
Nodes (9): _binding_case_selectors(), _binding_console_safe(), _binding_overlap(), _binding_payload(), _binding_project_match(), _binding_score(), _binding_variant_compatible(), Any (+1 more)

### Community 40 - "check.cjs"
Cohesion: 0.15
Nodes (20): fromArgs(), fs, { key: githubRefKey }, { loadPolicy, policyProblems }, main(), path, { repoRoot, walk, slash, digest, hasSymlinkComponent }, { spawnSync } (+12 more)

### Community 41 - "orchestration/__init__.py"
Cohesion: 0.09
Nodes (40): Deterministic browser ownership, recovery, and run orchestration contracts., assignment_lane_authority_digest(), assignment_lane_authority_projection(), _assignment_rows(), build_assignment_lanes(), _optional_digest(), _optional_stable_id(), Any (+32 more)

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
Nodes (19): dotenv, husky, devDependencies, dotenv, husky, @semantic-release/changelog, @semantic-release/commit-analyzer, @semantic-release/git (+11 more)

### Community 46 - "candidates.py"
Cohesion: 0.28
Nodes (22): _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates(), _finding_is_promotable() (+14 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.19
Nodes (6): BaseHTTPRequestHandler, FixtureHandler, node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "finalization.py"
Cohesion: 0.12
Nodes (41): has_secret(), validate_top(), Run completion, orchestration, cleanup, and verdict reporting., _summarize_remediation(), Stable remediation workflow and retest entry points., build_pr_manifest(), pr_url_matches_source(), Any (+33 more)

### Community 50 - "merge_run_fixture"
Cohesion: 0.06
Nodes (6): Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), merge_run_fixture(), validation_receipts_fixture(), HarnessContractFinalizationTests, HarnessMergeTicketingTests

### Community 51 - "validation.py"
Cohesion: 0.13
Nodes (45): Namespace, canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority() (+37 more)

### Community 52 - "screenshots.py"
Cohesion: 0.24
Nodes (12): build_screenshot_outcomes(), capture_mode(), manifest_screenshot_outcomes(), Any, _qualifying_screenshot_ids(), Screenshot policy outcomes shared by manifests, tickets, and handoff views., Derive success/off states and require a recorded reason for failures., resolve_screenshot_outcome() (+4 more)

### Community 53 - "MemoryStore"
Cohesion: 0.06
Nodes (62): _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition., _review_candidate_ids(), _check() (+54 more)

### Community 55 - "storage.py"
Cohesion: 0.20
Nodes (19): build_reference_set_paths(), build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path, Version-neutral on-disk layout for QA run artifacts. (+11 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 58 - "test_orchestration_state_store.py"
Cohesion: 0.33
Nodes (8): Event, Queue, _assignments(), _initial_state(), _mutate_worker(), OrchestrationStateStoreTests, _reserve_transform(), _validate_test_state()

### Community 59 - "run_next_remediation.py"
Cohesion: 0.20
Nodes (35): command_action(), input_action(), ledger_flags(), _load_review_selection(), Any, Authority, Path, Deterministic ticket preparation and delivery stages for ``run-next``. (+27 more)

### Community 60 - "Any"
Cohesion: 0.17
Nodes (23): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _load_observations(), _memory_candidates(), _memory_doctor(), _memory_forget(), _memory_init() (+15 more)

### Community 61 - "test_memory_review_cli_v2.py"
Cohesion: 0.32
Nodes (8): _approval(), _invoke(), MemoryReviewCliV2Tests, Any, Path, _read(), _review_mutation_bytes(), _review_ready()

### Community 63 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.17
Nodes (27): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+19 more)

### Community 66 - "orchestration_commands.py"
Cohesion: 0.21
Nodes (25): agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run() (+17 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.24
Nodes (12): allowedOrigins, attach(), { chromium }, consoleEvents, execute(), identity(), inScope(), lines (+4 more)

### Community 68 - "initialize_run_learning"
Cohesion: 0.41
Nodes (7): initialize_run_learning(), Freeze run authority and execute the one run-start expiry transition., MemoryLifecycleV2Tests, Path, _read(), _run(), _workspace()

### Community 69 - "test_learning_trace_roles.py"
Cohesion: 0.28
Nodes (8): CrossRoleLearningProjectionTests, _lead_only_authority(), _discovery(), _mapper_intake(), MapperMemoryReceiptTests, _packet_with_records(), Path, _result()

### Community 70 - "memory_commands.py"
Cohesion: 0.15
Nodes (35): _initial_review_lineage(), _memory_review(), CLI handlers for the opt-in cross-run QA memory sidecars., build_memory_review_queue(), Bind review-required held outcomes to exact post-promotion authority., validate_learning_session(), build_learning_report(), build_memory_review_receipt() (+27 more)

### Community 74 - "configuration.py"
Cohesion: 0.17
Nodes (27): _memory_enable(), Stable schema, status, routing, and safety constants., build_learning_session(), build_memory_configuration(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration() (+19 more)

### Community 76 - "ticket_action.py"
Cohesion: 0.27
Nodes (12): build_ticket_action(), _effective_provider_operation(), _provider_payload(), Any, Canonical per-finding authority emitted immediately before provider work., Build deterministic current-authority proof before a provider call., Rederive one preflight and reject skipped, stale, or substituted bytes., Return the only ticket-action digest valid for each selected key. (+4 more)

### Community 77 - "test_observations_action_handoff.py"
Cohesion: 0.10
Nodes (45): _record_observation(), append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Run-wide, privacy-safe network anomaly capture and Lead reconciliation. The…, Return the correlation-safe fingerprint shared by repeated occurrences. (+37 more)

### Community 78 - "workflow_promotion_basis"
Cohesion: 0.28
Nodes (8): promotion_basis_requires_review(), Any, Deterministic guarded-hybrid candidate promotion classifications., Return every workflow fact source as one canonical, duplicate-free set., Classify workflow authority from exact sealed-intake source membership., Return the exact review gate for one structured promotion basis., workflow_promotion_basis(), workflow_source_descriptors()

### Community 81 - "mapper_execution.py"
Cohesion: 0.19
Nodes (24): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), build_mapper_result() (+16 more)

### Community 82 - "run_next.py"
Cohesion: 0.06
Nodes (106): build_peer_insights(), Build one sealed peer projection for an unstarted later-wave assignment., build_browser_bootstrap_decision(), _derive_capability(), Any, Build a sealed pre-orchestration decision from bounded capability evidence., Validate and rederive a sealed bootstrap decision., Rebind a persisted decision to its observation and orchestration setup. (+98 more)

### Community 83 - "browser_state_commands.py"
Cohesion: 0.32
Nodes (21): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+13 more)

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

### Community 88 - "test_peer_learning_v2.py"
Cohesion: 0.25
Nodes (8): build_unconfigured_learning_session(), ConsoleLearningV2Tests, observations(), selection(), learning_plan(), learning_session(), peer_authority(), PeerLearningV2Tests

### Community 89 - "seal_artifact"
Cohesion: 0.16
Nodes (8): atomic_write_json(), seal_artifact(), ExecutionProofPromotionTests, MemoryDoctorAuthorityV2Tests, MemoryPersistedRecallGateTests, Path, _read(), MemoryRunFinalizationV2Tests

### Community 90 - "validate_orchestration_state"
Cohesion: 0.17
Nodes (25): Bind successful attach/create proof to setup coordinates and roster authority., validate_browser_bootstrap_bindings(), Validate sealed consequential-action authorizations by stable ID., validate_authorizations(), _deferred_recovery_assignment_ids(), Any, Private cross-artifact checks used by the orchestration state contract., Return assignments whose lane proves recovery/fallback is in flight. (+17 more)

### Community 91 - "HarnessError"
Cohesion: 0.14
Nodes (30): Exception, blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at() (+22 more)

### Community 93 - "qa_harness.py"
Cohesion: 0.09
Nodes (41): Real Lead CDP fallback: compiled intent through executed browser proof and…, attachment_lease_observation(), attest_fixture_browser_binding(), bootstrap_decision(), bootstrap_decision_for_setup(), bootstrap_observation(), browser_binding_attestation(), browser_binding_revocation() (+33 more)

### Community 95 - "manifest.py"
Cohesion: 0.12
Nodes (42): cms_legacy_finding_identity(), required_provider_fields(), tracking_key(), build_scan_plan(), Any, Deterministic tracker duplicate-scan planning., build_manifest(), _build_manifest_entry() (+34 more)

### Community 96 - "OrchestrationStore"
Cohesion: 0.19
Nodes (10): OrchestrationStore, Any, Path, PathLike, Create generation-zero state exactly once under the mutation lock., Apply a global transition if the complete inspected snapshot is current., Remove one lane's mutable rows so a lane CAS cannot edit peers/global authority., Merge one lane transition while accepting unrelated lane progress. (+2 more)

### Community 97 - "run_cli"
Cohesion: 0.07
Nodes (20): Path, Shared batch-aware run-next CLI assertions for split test modules., RunNextCliTestCase, _attestation(), BrowserBindingCliTests, Path, _reserved_specialist(), _schedule() (+12 more)

### Community 99 - "collect"
Cohesion: 0.47
Nodes (5): collect(), layer(), main(), Path, TestSuite

### Community 100 - "HarnessSecurityFinalizationTests"
Cohesion: 0.14
Nodes (5): Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), checkpoint_result_fixture(), Build one typed no-orchestration checkpoint projection for unit fixtures., HarnessSecurityFinalizationTests

### Community 103 - "expect_object"
Cohesion: 0.05
Nodes (87): expect_id_list(), expect_object(), expect_stable_id(), Require an exact, unambiguous logical identity from the fixed roster., Require an exact fixed-roster identity and deterministic task slot label., validate_agent_identity(), validate_assignment_identity(), bind_browser_session_alias() (+79 more)

### Community 104 - "run_finalization_artifacts.py"
Cohesion: 0.12
Nodes (40): Canonical classifier authority loading for peer-wave reducers., _assignment_for_case(), derive_memory_effects(), _execution_queue(), memory_effect_for_binding(), Any, Canonical structural effects for specialist memory bindings., Derive the only currently supported specialist plan effect. Delivery alone… (+32 more)

### Community 108 - "compile_plan_assignments"
Cohesion: 0.26
Nodes (6): compile_plan_assignments(), Any, Fill derived routing for intent-only plans; retain explicit historical inputs.…, fixture_plan(), AssignmentCompilerTests, Compiled assignments preserve expertise/independence without risk-based waits.

### Community 109 - "planning/templates.py"
Cohesion: 0.16
Nodes (18): build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document., build_intake_template(), Return a sealed, author-editable intake starting shape., build_plan_input_template(), build_plan_template() (+10 more)

### Community 110 - "BrowserCapabilityCache"
Cohesion: 0.14
Nodes (10): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+2 more)

### Community 111 - "test_orchestration_contract.py"
Cohesion: 0.19
Nodes (11): Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_sidecars(), Validate the global claim chain and return historical/current claim state., validate_claim_history(), Enforce one assignment, handoff tip, and cleanup identity per lineage., Enforce one same-worker access probe, then freshly claimed Lead takeover. The…, validate_attempt_lineages(), validate_recovery_policy() (+3 more)

### Community 112 - "orchestration/workflow.py"
Cohesion: 0.09
Nodes (36): append_browser_attachment_lease(), Seal a state update after a fresh exact live-tab attachment probe., complete_browser_call(), Any, Close packet-compiled browser calls with fenced executor proof., Close the current call and bind the result to its fenced executor., _seal_state(), _claim_event() (+28 more)

### Community 113 - "verify_artifact_seal"
Cohesion: 0.12
Nodes (51): expect_digest(), expect_int(), verify_artifact_seal(), validate_console_observations(), validate_match(), _validate_outcome(), _validate_promotion(), _validate_results() (+43 more)

### Community 117 - "cli/__init__.py"
Cohesion: 0.24
Nodes (19): ArgumentParser, main(), print_json(), Any, Stable command-line entry points., _add_action_authority_arguments(), _add_action_parsers(), add_common_input() (+11 more)

### Community 118 - "doctor.py"
Cohesion: 0.45
Nodes (13): _canonical_read(), diagnose_memory(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state(), _presence(), Any (+5 more)

### Community 119 - "build_run_next_batch"
Cohesion: 0.27
Nodes (8): _action_order(), build_run_next_batch(), Any, Wrap independently sealed actions in one deterministic public envelope., _snapshot_digest(), action(), assignment(), RunNextBatchTests

### Community 122 - "persistence.py"
Cohesion: 0.35
Nodes (11): browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path, Immutable persistence boundary for browser-call before/after sidecars., Return the canonical, lineage-scoped path for one call sidecar. (+3 more)

### Community 123 - "Any"
Cohesion: 0.36
Nodes (8): assess_authorized_intermediate(), _claim_for_call(), _intermediate_mismatch_reason(), Any, Return a deterministic continue/block assessment without expanding authority., Accept only an exact, already-authorized intermediate browser state., validate_authorized_intermediate(), validate_browser_call_after()

### Community 124 - "action_review.py"
Cohesion: 0.08
Nodes (51): _derive_outcome(), finalize_run(), Any, Path, _summarize_coverage(), _summarize_tickets_findings_cleanup(), build_action_selection_from_input(), build_developer_action_review() (+43 more)

### Community 127 - "Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?, Source Nodes

### Community 129 - "browser_bindings.py"
Cohesion: 0.15
Nodes (24): append_browser_binding_attestation(), append_browser_binding_revocation(), BrowserBindingStore, Any, datetime, Path, PathLike, Browser-binding attestations, revocations, and immutable receipt storage. (+16 more)

### Community 130 - "materialize_cli_peer_run"
Cohesion: 0.51
Nodes (4): learning_session(), materialize_cli_peer_run(), OrchestrationKnowledgeGateCliTests, Path

## Knowledge Gaps
- **137 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+132 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `browser_bindings.py`, `learning_commands.py`, `validate_orchestration_summary`, `feedback_comparison.py`, `document_digest`, `referrals.py`, `attachment_lease.py`, `catalog.py`, `build_result_handoff`, `read_json`, `core.py`, `learning_summary.py`, `peer.py`, `OrchestrationFixtures`, `performance.py`, `orchestration/__init__.py`, `candidates.py`, `finalization.py`, `validation.py`, `screenshots.py`, `storage.py`, `run_next_remediation.py`, `orchestration_commands.py`, `memory_commands.py`, `ticket_action.py`, `test_observations_action_handoff.py`, `mapper_execution.py`, `run_next.py`, `browser_state_commands.py`, `validate_orchestration_state`, `HarnessError`, `manifest.py`, `expect_object`, `run_finalization_artifacts.py`, `compile_plan_assignments`, `test_orchestration_contract.py`, `orchestration/workflow.py`, `verify_artifact_seal`, `doctor.py`, `build_run_next_batch`, `persistence.py`, `Any`, `action_review.py`?**
  _High betweenness centrality (0.119) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `lifecycle.py`, `learning_commands.py`, `browser_bindings.py`, `write_json`, `validate_orchestration_summary`, `document_digest`, `referrals.py`, `build_result_handoff`, `read_json`, `core.py`, `WorkerTurnController`, `learning_summary.py`, `OrchestrationFixtures`, `build_agent_identity`, `fail`, `performance.py`, `finalization.py`, `validation.py`, `screenshots.py`, `MemoryStore`, `test_orchestration_state_store.py`, `Any`, `test_memory_review_cli_v2.py`, `orchestration_commands.py`, `initialize_run_learning`, `memory_commands.py`, `configuration.py`, `test_observations_action_handoff.py`, `MemoryFinalityTests`, `mapper_execution.py`, `run_next.py`, `learning_identity.py`, `seal_artifact`, `validate_orchestration_state`, `qa_harness.py`, `manifest.py`, `OrchestrationStore`, `run_cli`, `expect_object`, `run_finalization_artifacts.py`, `.initialize`, `compile_plan_assignments`, `planning/templates.py`, `BrowserCapabilityCache`, `test_orchestration_contract.py`, `verify_artifact_seal`, `cli/__init__.py`, `doctor.py`, `build_run_next_batch`, `action_review.py`?**
  _High betweenness centrality (0.084) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `materialize_completed_run`, `write_json`, `feedback_comparison.py`, `handoff_fixture`, `scan_fixture`, `referrals.py`, `HarnessContractTests`, `_completed_authority`, `single_run_next_action`, `LeadTakeoverHandoffTests`, `build_agent_identity`, `merge_run_fixture`, `initialize_run_learning`, `test_learning_trace_roles.py`, `._authority`, `MemoryFinalityTests`, `cms_plan_fixture`, `build_finding_readiness`, `test_peer_learning_v2.py`, `qa_harness.py`, `run_cli`, `HarnessSecurityFinalizationTests`, `.initialize`, `compile_plan_assignments`, `orchestration/workflow.py`?**
  _High betweenness centrality (0.074) - this node is a cross-community bridge._
- **Are the 30 inferred relationships involving `HarnessError` (e.g. with `AssignmentCompilerTests` and `BrowserBindingContractTests`) actually correct?**
  _`HarnessError` has 30 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _137 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `learning_commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14564564564564564 - nodes in this community are weakly interconnected._
- **Should `write_json` be split into smaller, more focused modules?**
  _Cohesion score 0.1331168831168831 - nodes in this community are weakly interconnected._