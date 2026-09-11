# Graph Report - qa-team  (2026-09-11)

## Corpus Check
- 258 files · ~264,156 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3537 nodes · 16730 edges · 126 communities (107 shown, 19 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 671 edges (avg confidence: 0.71)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `feb33085`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- materialize_completed_run
- lifecycle.py
- learning_commands.py
- HarnessContractTests
- write_json
- feedback_comparison.py
- expect_stable_id
- validate_memory_artifact
- merge_run_fixture
- SetupScriptTests
- handoff_fixture
- scan_fixture
- document_digest
- catalog.py
- run_next_remediation.py
- on-merge-sync.cjs
- run_cli
- plan_fixture
- audit-plan-candidates.cjs
- playwright_capture.mjs
- orchestration_commands.py
- MemoryStore
- _completed_authority
- single_run_next_action
- summary.py
- HarnessContractFinalizationTests
- plans.cjs
- wiki-graph.cjs
- reducer.py
- run_next_delivery.py
- archive-plan.cjs
- viewer.js
- routing.cjs
- attachment_lease.py
- WorkerTurnController
- common.cjs
- expect_list
- scripts
- validate_plan
- FakeAdapter
- check.cjs
- cli/__init__.py
- HarnessArchitectureTests
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- run_next.py
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- schedule_ready_assignments
- dates.cjs
- manifest_build.py
- authority.py
- run_finalization.py
- RetestCaptureBindingTests
- build_run_next_action
- setup.sh
- package.json
- test_orchestration_knowledge_gate.py
- HarnessSecurityFinalizationTests
- memory_commands.py
- ._prepared
- DeliveryGateTests
- learning_loop_e2e_fixtures.py
- routing.js
- validate_skill.py
- run_finalization_artifacts.py
- passing_handoff
- feedback.py
- @semantic-release/git
- @semantic-release/release-notes-generator
- execution/__init__.py
- tickets/__init__.py
- configuration.py
- ._authority
- test_run_next_delivery_tail.py
- test_observations_action_handoff.py
- validate_browser_call_sidecars
- materialize_cli_peer_run
- expect_int
- mapper_execution.py
- canonical_json
- learning_plan
- @semantic-release/changelog
- cms_plan_fixture
- test_browser_bindings.py
- seal_artifact
- expect_object
- storage.py
- core.py
- HarnessError
- performance.py
- RunNextTailContractTests
- orchestration/__init__.py
- rendering.py
- OrchestrationStore
- refresh_plan_intake
- finalize_run
- HarnessRemediationTests
- timestamp_value
- _validate_test_state
- blocked_learning_action
- fail
- build_agent_identity
- validate_orchestration_state
- .initialize
- command_argv
- ActionSelectionRemediationTests
- planning/templates.py
- BrowserCapabilityCache
- validate_run_next_batch
- learning_identity.py
- RunNextCliTestCase
- commands.py
- intake.py
- report_context.py
- run_next_preplan.py
- persistence.py
- peer.py
- @playwright/test
- record_binding.py
- resolve_screenshot_outcome
- action_review.py
- build_orchestration_summary
- @commitlint/cli

## God Nodes (most connected - your core abstractions)
1. `fail()` - 554 edges
2. `expect_object()` - 378 edges
3. `expect_stable_id()` - 295 edges
4. `expect_keys()` - 286 edges
5. `HarnessError` - 235 edges
6. `expect_enum()` - 210 edges
7. `document_digest()` - 202 edges
8. `expect_string()` - 201 edges
9. `expect_list()` - 200 edges
10. `canonical_json()` - 196 edges

## Surprising Connections (you probably didn't know these)
- `reserve_ready_assignment()` --calls--> `schedule_ready_assignments()`  [INFERRED]
  scripts/tests/unit/harness_execution_fixtures.py → scripts/qa_harness_lib/orchestration/scheduler.py
- `_validate_emitted_action()` --calls--> `validate_run_next_action()`  [INFERRED]
  scripts/tests/unit/learning_loop_e2e_fixtures.py → scripts/qa_harness_lib/orchestration/run_next_contract.py
- `_validate_emitted_batch()` --calls--> `validate_run_next_batch()`  [INFERRED]
  scripts/tests/unit/learning_loop_e2e_fixtures.py → scripts/qa_harness_lib/orchestration/run_next_batch.py
- `materialize_canonical_learning_run()` --calls--> `materialize_completed_run()`  [INFERRED]
  scripts/tests/unit/test_memory_binding.py → scripts/tests/unit/memory_promotion_fixtures.py
- `CanonicalRunNextTests` --uses--> `RunNextCliTestCase`  [INFERRED]
  scripts/tests/unit/test_run_next.py → scripts/tests/unit/run_next_test_fixtures.py

## Import Cycles
- None detected.

## Communities (126 total, 19 thin omitted)

### Community 0 - "materialize_completed_run"
Cohesion: 0.15
Nodes (22): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v11 run for memory derivation. (+14 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.12
Nodes (44): _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session(), _persist_immutable() (+36 more)

### Community 2 - "learning_commands.py"
Cohesion: 0.13
Nodes (39): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+31 more)

### Community 4 - "write_json"
Cohesion: 0.14
Nodes (18): MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), MemoryBindingTests, Any, Path, write_json(), MemoryFinalizationFailureTests (+10 more)

### Community 5 - "feedback_comparison.py"
Cohesion: 0.34
Nodes (17): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+9 more)

### Community 6 - "expect_stable_id"
Cohesion: 0.06
Nodes (81): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), expect_bool(), expect_stable_id(), Require an exact, unambiguous logical identity from the fixed roster., validate_agent_identity() (+73 more)

### Community 7 - "validate_memory_artifact"
Cohesion: 0.08
Nodes (67): Any, Strict run-sidecar and catalog artifact validation., Validate exactly one canonical public memory artifact kind., _validate_candidates(), validate_case_selector(), validate_console_observations(), validate_memory_artifact(), validate_memory_candidate() (+59 more)

### Community 8 - "merge_run_fixture"
Cohesion: 0.12
Nodes (3): merge_run_fixture(), validation_receipts_fixture(), HarnessMergeTicketingTests

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "handoff_fixture"
Cohesion: 0.16
Nodes (18): cms_publish_trace_fixture(), remediation_plan_fixture(), bind_handoffs_to_packets_fixture(), capture_index_fixture(), checkpoint_result_fixture(), handoff_fixture(), materialize_capture_index_files(), materialize_handoff_authority_fixture() (+10 more)

### Community 11 - "scan_fixture"
Cohesion: 0.13
Nodes (8): action_selection_fixture(), attachment_results(), existing_screenshot_evidence(), provider_field_validation_fixture(), Build a digest-bound selection from the public typed input contract., scan_fixture(), HarnessTicketProviderTests, TicketActionPreflightTests

### Community 12 - "document_digest"
Cohesion: 0.06
Nodes (85): Stable schema, status, routing, and safety constants., digest(), document_digest(), expect_digest(), Validate one canonical expected or observed browser predicate/value., validate_action_observation(), verify_artifact_seal(), _prepare_handoff() (+77 more)

### Community 13 - "catalog.py"
Cohesion: 0.13
Nodes (37): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+29 more)

### Community 14 - "run_next_remediation.py"
Cohesion: 0.38
Nodes (19): input_action(), _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target() (+11 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "run_cli"
Cohesion: 0.08
Nodes (15): console_observations_fixture(), ConsoleObservationContractTests, KnownConsoleNoiseLifecycleTests, Path, Run the public Python CLI boundary and decode its JSON-line output., run_cli(), MemoryArtifactContractTests, OrchestrationCliPersistenceTests (+7 more)

### Community 17 - "plan_fixture"
Cohesion: 0.09
Nodes (17): plan_fixture(), affected_targets(), install_open_intake(), intake_question(), IntakeContractTests, CrossRoleLearningProjectionTests, _discovery(), _mapper_intake() (+9 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "orchestration_commands.py"
Cohesion: 0.22
Nodes (24): agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run() (+16 more)

### Community 21 - "MemoryStore"
Cohesion: 0.16
Nodes (11): init_memory_store(), MemoryStore, Any, Path, PathLike, Persist every distinct receipt as immutable source-keyed history., Read catalog and immutable promotion history under one lock., One explicitly selected namespace beneath an absolute memory root. (+3 more)

### Community 22 - "_completed_authority"
Cohesion: 0.17
Nodes (11): build_memory_feedback(), Derive every feedback field from persisted delivery and run authority., AuthorityHandoffs, _lead_only_authority(), _completed_authority(), _match(), MemoryPacketDeliveryV2Tests, _plan() (+3 more)

### Community 23 - "single_run_next_action"
Cohesion: 0.11
Nodes (23): Return the sole independently sealed action from a validated batch., single_run_next_action(), materialize_canonical_learning_run(), Complete one stable run after automatic plan recall and packet projection., cli_json_bytes(), enable_learning_workspace(), initialize_run_for_plan(), MemoryCliSurfaceTests (+15 more)

### Community 24 - "summary.py"
Cohesion: 0.32
Nodes (12): manifest_screenshot_outcomes(), _draft_next_action(), _next_action(), Any, Ticket publication result recording and Lead handoff summary., Return deterministic ticket counts and only selected incomplete work., record_ticket_result(), _result_screenshot() (+4 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.14
Nodes (24): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+16 more)

### Community 28 - "reducer.py"
Cohesion: 0.21
Nodes (19): Any, Structured QA, product, environment, and provider blockers., Validate blocker domains without conflating product and harness failures., validate_blockers(), _action(), derive_orchestration_verdicts(), Any, Structured blockers, deterministic next actions, and independent verdict axes. (+11 more)

### Community 29 - "run_next_delivery.py"
Cohesion: 0.35
Nodes (16): command_action(), ledger_flags(), _load_review_selection(), Any, Authority, Path, Deterministic ticket preparation and delivery stages for ``run-next``., Require an exact, complete tracker scan before an auto manifest. (+8 more)

### Community 30 - "archive-plan.cjs"
Cohesion: 0.13
Nodes (24): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+16 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.15
Nodes (24): adjacency(), edgeCost(), edgeKey(), edgeType(), EVIDENCE_TYPE_PRIORITY, formatBytes(), formatGithubRef(), formatRoute() (+16 more)

### Community 33 - "attachment_lease.py"
Cohesion: 0.18
Nodes (24): append_browser_attachment_lease(), _assignment_map(), attachment_lease_input_path(), attachment_lease_status(), _build_lease(), _current_context(), _expected_executor(), next_attachment_lease_sequence() (+16 more)

### Community 34 - "WorkerTurnController"
Cohesion: 0.20
Nodes (10): assignment_lane_authority_digest(), Any, Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., One durable browser binding used by an assignment-local action loop., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local., WorkerRecoveryResult (+2 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "expect_list"
Cohesion: 0.11
Nodes (31): expect_list(), validate_expectation_source(), Exact predecessor authority embedded in same-run peer projections., Validate a sorted, complete-looking predecessor proof projection., validate_predecessor_authority(), Any, Workflow graph and coverage-row validation for run plans., _validate_case() (+23 more)

### Community 37 - "scripts"
Cohesion: 0.09
Nodes (22): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+14 more)

### Community 38 - "validate_plan"
Cohesion: 0.29
Nodes (23): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+15 more)

### Community 39 - "FakeAdapter"
Cohesion: 0.17
Nodes (12): Barrier, _assignment(), _controller(), FailingOpenAdapter, FailingResumeAdapter, FakeAdapter, _resource(), _state() (+4 more)

### Community 40 - "check.cjs"
Cohesion: 0.15
Nodes (20): fromArgs(), fs, { key: githubRefKey }, { loadPolicy, policyProblems }, main(), path, { repoRoot, walk, slash, digest, hasSymlinkComponent }, { spawnSync } (+12 more)

### Community 41 - "cli/__init__.py"
Cohesion: 0.21
Nodes (20): ArgumentParser, dispatch(), main(), print_json(), Any, Stable command-line entry points., _add_action_authority_arguments(), _add_action_parsers() (+12 more)

### Community 42 - "HarnessArchitectureTests"
Cohesion: 0.14
Nodes (11): AST, AsyncFunctionDef, FunctionDef, ImportFrom, HarnessArchitectureTests, _implementation_files(), _is_declarative_builder(), _module_name() (+3 more)

### Community 43 - ".make_repo"
Cohesion: 0.30
Nodes (6): clean_git_environment(), HuskyHookParityTests, make_executable(), PrePushHookTests, CompletedProcess, Path

### Community 44 - "check-release-commit.selftest.cjs"
Cohesion: 0.17
Nodes (14): { releaseRules }, git(), releaseCommits(), { analyzeCommits }, analyzedRelease(), assert, { classifyCommit, releaseRules }, main() (+6 more)

### Community 45 - "devDependencies"
Cohesion: 0.12
Nodes (17): dotenv, husky, devDependencies, dotenv, husky, semantic-release, @semantic-release/commit-analyzer, @semantic-release/github (+9 more)

### Community 46 - "run_next.py"
Cohesion: 0.27
Nodes (20): attachment_lease_receipt_path(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer(), handoffs_by_assignment(), load_network_authority(), load_packet_map() (+12 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.19
Nodes (6): BaseHTTPRequestHandler, FixtureHandler, node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "schedule_ready_assignments"
Cohesion: 0.17
Nodes (14): _allocation_map(), derive_assignment_execution_modes(), derive_specialist_capacity(), Any, Global-CAS scheduling for deterministic, conflict-free assignment lanes., Reserve one deterministic maximal independent set in a snapshot copy. The…, Derive a mode independently for every pending assignment. A retained bootstrap…, Return the sealed effective specialist capacity for this bootstrap. The current… (+6 more)

### Community 50 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 51 - "manifest_build.py"
Cohesion: 0.36
Nodes (13): _attachments(), build_manifest(), _build_manifest_entry(), _decision_card(), _draft_match_gate(), _draft_ticket_operation(), gate_reasons(), _provider_payload() (+5 more)

### Community 52 - "authority.py"
Cohesion: 0.11
Nodes (43): Namespace, canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority() (+35 more)

### Community 53 - "run_finalization.py"
Cohesion: 0.09
Nodes (47): _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition., _review_candidate_ids(), build_console_annotations() (+39 more)

### Community 55 - "build_run_next_action"
Cohesion: 0.27
Nodes (27): authority_row(), build_run_next_action(), input_schema(), Any, Path, active_assignment_action(), _assignment_lane(), assignment_projection() (+19 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 58 - "test_orchestration_knowledge_gate.py"
Cohesion: 0.06
Nodes (61): complete_browser_call(), Any, Close the current call and bind the result to its fenced executor., _seal_state(), attachment_lease_observation(), attest_fixture_browser_binding(), bootstrap_decision(), bootstrap_observation() (+53 more)

### Community 59 - "HarnessSecurityFinalizationTests"
Cohesion: 0.14
Nodes (3): Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), HarnessSecurityFinalizationTests

### Community 60 - "memory_commands.py"
Cohesion: 0.16
Nodes (33): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor() (+25 more)

### Community 61 - "._prepared"
Cohesion: 0.11
Nodes (15): ExecutionProofPromotionTests, MemoryDoctorAuthorityV2Tests, MemoryPersistedRecallGateTests, Path, _read(), _approval(), _invoke(), MemoryReviewCliV2Tests (+7 more)

### Community 63 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.19
Nodes (25): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+17 more)

### Community 66 - "run_finalization_artifacts.py"
Cohesion: 0.31
Nodes (18): _artifact_path(), _encoded_json(), _fresh_evidence(), load_finalization_delivery(), load_finalization_recall(), persist_finalization_artifacts(), Any, Path (+10 more)

### Community 67 - "passing_handoff"
Cohesion: 0.35
Nodes (9): Reject any authored outcome or witness that differs from the reducer., require_derived_feedback_evaluation(), _handoff_binding(), passing_handoff(), _ledger(), MemoryFeedbackComparisonTests, _packets(), _plan() (+1 more)

### Community 68 - "feedback.py"
Cohesion: 0.12
Nodes (31): console_authority_digest(), Bind the complete validated console source/annotation pair set., memory_delivery_bindings(), memory_delivery_receipts_digest(), packet_rows(), Any, Normalize the persisted specialist packet set without inventing rows., Return the exact structured bindings physically carried by packet bytes. (+23 more)

### Community 74 - "configuration.py"
Cohesion: 0.13
Nodes (43): build_learning_session(), build_memory_configuration(), build_memory_review_queue(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration() (+35 more)

### Community 76 - "test_run_next_delivery_tail.py"
Cohesion: 0.44
Nodes (8): _failed_handoff(), _fixed_handoff(), _ledger(), Path, _run_directory(), RunNextDeliveryTailTests, _selection(), _ticket_results()

### Community 77 - "test_observations_action_handoff.py"
Cohesion: 0.24
Nodes (16): _record_observation(), append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations() (+8 more)

### Community 78 - "validate_browser_call_sidecars"
Cohesion: 0.09
Nodes (18): Validate the pre-call sidecar and reject unfenced operational calls., Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_before(), validate_browser_call_sidecars(), Any, Validate the global claim chain and return historical/current claim state., _require_binding(), _transition_claim() (+10 more)

### Community 79 - "materialize_cli_peer_run"
Cohesion: 0.60
Nodes (3): materialize_cli_peer_run(), OrchestrationKnowledgeGateCliTests, Path

### Community 80 - "expect_int"
Cohesion: 0.10
Nodes (45): derive_checkpoint_disposition(), expect_id_list(), expect_int(), execution_proof_index(), Any, Exact browser-result projections consumed by specialist handoffs., Validate one lossless projection of a persisted compiled-action result., Index one validated proof by planned checkpoint and executable case. (+37 more)

### Community 81 - "mapper_execution.py"
Cohesion: 0.17
Nodes (27): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), project_mapper_memory_receipts() (+19 more)

### Community 82 - "canonical_json"
Cohesion: 0.14
Nodes (44): canonical_json(), _check(), _console_authority(), diagnose_retention(), _exists(), _output_state(), Any, Path (+36 more)

### Community 83 - "learning_plan"
Cohesion: 0.26
Nodes (7): ConsoleLearningV2Tests, observations(), selection(), learning_plan(), learning_session(), peer_authority(), PeerLearningV2Tests

### Community 85 - "cms_plan_fixture"
Cohesion: 0.18
Nodes (5): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, passing_cms_handoff(), profile_plan()

### Community 86 - "test_browser_bindings.py"
Cohesion: 0.27
Nodes (4): attestation(), BrowserBindingContractTests, BrowserCapabilityCacheTests, revocation()

### Community 87 - "seal_artifact"
Cohesion: 0.10
Nodes (39): seal_artifact(), Transfer a closed specialist interruption after revocation and Lead attach., transition_to_lead_fallback(), assignment_lane_authority_projection(), _assignment_rows(), build_assignment_lanes(), is_pending_binding_recovery(), _optional_digest() (+31 more)

### Community 88 - "expect_object"
Cohesion: 0.12
Nodes (69): expect_enum(), expect_keys(), expect_object(), expect_shell_safe_argument(), expect_string(), expect_string_list(), Any, Require an exact fixed-roster identity and deterministic task slot label. (+61 more)

### Community 89 - "storage.py"
Cohesion: 0.20
Nodes (19): build_reference_set_paths(), build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path, Version-neutral on-disk layout for QA run artifacts. (+11 more)

### Community 90 - "core.py"
Cohesion: 0.09
Nodes (52): cms_legacy_finding_identity(), canonical_text(), canonical_ticket_target(), derive_disposition(), evidence_dimension(), finding_key(), has_secret(), Shared constants, deterministic serialization, and validation primitives. (+44 more)

### Community 91 - "HarnessError"
Cohesion: 0.13
Nodes (32): Exception, blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at() (+24 more)

### Community 92 - "performance.py"
Cohesion: 0.06
Nodes (72): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+64 more)

### Community 94 - "orchestration/__init__.py"
Cohesion: 0.19
Nodes (22): append_browser_binding_attestation(), append_browser_binding_revocation(), BrowserBindingStore, Any, datetime, Path, PathLike, Browser-binding attestations, revocations, and immutable receipt storage. (+14 more)

### Community 95 - "rendering.py"
Cohesion: 0.20
Nodes (23): display_json_value(), _fix_source(), html_list(), html_text(), md_bullets(), md_escape(), md_numbered(), Any (+15 more)

### Community 96 - "OrchestrationStore"
Cohesion: 0.19
Nodes (10): OrchestrationStore, Any, Path, PathLike, Create generation-zero state exactly once under the mutation lock., Apply a global transition if the complete inspected snapshot is current., Remove one lane's mutable rows so a lane CAS cannot edit peers/global authority., Merge one lane transition while accepting unrelated lane progress. (+2 more)

### Community 97 - "refresh_plan_intake"
Cohesion: 0.22
Nodes (7): _bind_workflow_sources(), Bind workflow source descriptors into the sealed intake authority., Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), LeadTakeoverHandoffTests, Execute the exact queue in one Lead-first degraded lineage., Build one ordinary specialist segment from the compiled queue.

### Community 98 - "finalize_run"
Cohesion: 0.53
Nodes (6): _derive_outcome(), finalize_run(), Any, Path, _summarize_coverage(), _summarize_tickets_findings_cleanup()

### Community 100 - "timestamp_value"
Cohesion: 0.17
Nodes (31): _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates(), _finding_is_promotable() (+23 more)

### Community 101 - "_validate_test_state"
Cohesion: 0.36
Nodes (7): Event, Queue, _assignments(), _initial_state(), _mutate_worker(), OrchestrationStateStoreTests, _validate_test_state()

### Community 102 - "blocked_learning_action"
Cohesion: 0.50
Nodes (4): blocked_learning_action(), Any, Path, Settle a product-complete run with the exact current learning diagnosis.

### Community 103 - "fail"
Cohesion: 0.10
Nodes (67): Validation-only CLI command handling., validate_artifact(), validate_generated_envelope(), _validate_remediation_artifact(), expect_url(), fail(), validate_top(), canonical_http_origin() (+59 more)

### Community 104 - "build_agent_identity"
Cohesion: 0.26
Nodes (8): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe()

### Community 105 - "validate_orchestration_state"
Cohesion: 0.18
Nodes (23): Validate sealed consequential-action authorizations by stable ID., validate_authorizations(), _deferred_recovery_assignment_ids(), Any, Private cross-artifact checks used by the orchestration state contract., Return assignments whose lane proves recovery/fallback is in flight., _validate_binding_lane_authority(), _validate_call_executor_bindings() (+15 more)

### Community 107 - "command_argv"
Cohesion: 0.17
Nodes (24): AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., _all_handoff_authority(), orchestration_start_action(), _preflight_command(), _present(), Any, Path (+16 more)

### Community 109 - "planning/templates.py"
Cohesion: 0.19
Nodes (14): build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document., build_intake_template(), Return a sealed, author-editable intake starting shape., build_plan_template(), Any (+6 more)

### Community 110 - "BrowserCapabilityCache"
Cohesion: 0.17
Nodes (9): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+1 more)

### Community 111 - "validate_run_next_batch"
Cohesion: 0.24
Nodes (10): _action_order(), build_run_next_batch(), Any, Validate one exact run-next batch and every nested action., Wrap independently sealed actions in one deterministic public envelope., _snapshot_digest(), validate_run_next_batch(), action() (+2 more)

### Community 112 - "learning_identity.py"
Cohesion: 0.23
Nodes (14): build_learning_trace(), build_persisted_learning_trace(), _fixed_target(), load_persisted_mapper_validation(), project_target_agents(), Any, Roster-bound target identity projections for observable learning., Build cross-role source-to-evidence rows from persisted receipts. (+6 more)

### Community 113 - "RunNextCliTestCase"
Cohesion: 0.26
Nodes (6): finish_ux_assignment(), Path, Shared batch-aware run-next CLI assertions for split test modules., RunNextCliTestCase, CanonicalRunNextCoordinationTests, materialize_peer_run()

### Community 114 - "commands.py"
Cohesion: 0.23
Nodes (32): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _decision_queue(), _developer_action_review() (+24 more)

### Community 115 - "intake.py"
Cohesion: 0.08
Nodes (39): build_assignment_identity(), Project a unique task identity for one fixed-roster assignment slot., _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents() (+31 more)

### Community 116 - "report_context.py"
Cohesion: 0.35
Nodes (11): _action_item(), _observation_blocker(), Any, Final-report projection for runtime network observations., Keep the exact, sanitized state needed to reproduce a network symptom., Require occurrence evidence plus exact finding identity/reproduction proof., Validate anomaly disposition and return report rows plus blockers., _reproduction_state() (+3 more)

### Community 117 - "run_next_preplan.py"
Cohesion: 0.41
Nodes (13): _intake_required(), _load_mapper_packet(), _load_mapper_recall(), _mapper_generation_required(), _mapper_result_required(), _mapper_validation_argv(), _mapper_validation_required(), _plan_required() (+5 more)

### Community 118 - "persistence.py"
Cohesion: 0.35
Nodes (11): browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path, Immutable persistence boundary for browser-call before/after sidecars., Return the canonical, lineage-scoped path for one call sidecar. (+3 more)

### Community 119 - "peer.py"
Cohesion: 0.14
Nodes (31): _active_session(), build_peer_insights(), _checkpoint_action(), _checkpoint_action(), _classified_event(), _console_events(), _execution_evidence(), _network_events() (+23 more)

### Community 121 - "record_binding.py"
Cohesion: 0.38
Nodes (11): _binding_case_selectors(), _binding_console_safe(), _binding_overlap(), _binding_payload(), _binding_project_match(), _binding_score(), _binding_variant_compatible(), project_memory_selection() (+3 more)

### Community 123 - "resolve_screenshot_outcome"
Cohesion: 0.23
Nodes (8): build_screenshot_outcomes(), capture_mode(), Any, _qualifying_screenshot_ids(), Derive success/off states and require a recorded reason for failures., resolve_screenshot_outcome(), screenshot_outcome_map(), ScreenshotPolicyTests

### Community 124 - "action_review.py"
Cohesion: 0.13
Nodes (29): build_action_selection_from_input(), build_developer_action_review(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build a digest-bound board whose typed selections cannot drift., Build one selection from an exact typed choice artifact. (+21 more)

### Community 126 - "build_orchestration_summary"
Cohesion: 0.13
Nodes (13): derive_independent_verdicts(), Any, Independent product, QA-orchestration, and completion verdict projection., Add one deterministic finalization blocker without weakening validation., Add deterministic finalization blockers without collapsing their domains., Project canonical ledger rows into the orchestration verdict reducer., with_orchestration_blocker(), with_orchestration_blockers() (+5 more)

## Knowledge Gaps
- **124 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+119 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `lifecycle.py`, `learning_commands.py`, `feedback_comparison.py`, `expect_stable_id`, `validate_memory_artifact`, `document_digest`, `catalog.py`, `run_next_remediation.py`, `orchestration_commands.py`, `reducer.py`, `run_next_delivery.py`, `attachment_lease.py`, `expect_list`, `validate_plan`, `run_next.py`, `schedule_ready_assignments`, `manifest_build.py`, `authority.py`, `build_run_next_action`, `test_orchestration_knowledge_gate.py`, `passing_handoff`, `feedback.py`, `configuration.py`, `test_observations_action_handoff.py`, `validate_browser_call_sidecars`, `expect_int`, `mapper_execution.py`, `canonical_json`, `seal_artifact`, `expect_object`, `storage.py`, `core.py`, `HarnessError`, `performance.py`, `orchestration/__init__.py`, `timestamp_value`, `validate_orchestration_state`, `command_argv`, `validate_run_next_batch`, `commands.py`, `intake.py`, `report_context.py`, `run_next_preplan.py`, `persistence.py`, `peer.py`, `resolve_screenshot_outcome`, `action_review.py`, `build_orchestration_summary`?**
  _High betweenness centrality (0.134) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `materialize_completed_run`, `lifecycle.py`, `HarnessContractTests`, `write_json`, `merge_run_fixture`, `handoff_fixture`, `scan_fixture`, `run_cli`, `_completed_authority`, `single_run_next_action`, `HarnessContractFinalizationTests`, `test_orchestration_knowledge_gate.py`, `HarnessSecurityFinalizationTests`, `passing_handoff`, `._authority`, `test_run_next_delivery_tail.py`, `learning_plan`, `cms_plan_fixture`, `refresh_plan_intake`, `build_agent_identity`, `.initialize`?**
  _High betweenness centrality (0.077) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `lifecycle.py`, `learning_commands.py`, `write_json`, `expect_stable_id`, `validate_memory_artifact`, `document_digest`, `orchestration_commands.py`, `MemoryStore`, `single_run_next_action`, `summary.py`, `WorkerTurnController`, `cli/__init__.py`, `run_next.py`, `authority.py`, `run_finalization.py`, `memory_commands.py`, `._prepared`, `run_finalization_artifacts.py`, `feedback.py`, `configuration.py`, `test_observations_action_handoff.py`, `mapper_execution.py`, `canonical_json`, `expect_object`, `core.py`, `orchestration/__init__.py`, `OrchestrationStore`, `fail`, `validate_orchestration_state`, `planning/templates.py`, `BrowserCapabilityCache`, `learning_identity.py`, `commands.py`, `resolve_screenshot_outcome`, `action_review.py`?**
  _High betweenness centrality (0.066) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `HarnessError` (e.g. with `MemoryConfigurationV2Tests` and `MemoryFinalityTests`) actually correct?**
  _`HarnessError` has 8 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _124 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `materialize_completed_run` be split into smaller, more focused modules?**
  _Cohesion score 0.1461794019933555 - nodes in this community are weakly interconnected._
- **Should `lifecycle.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11689291101055807 - nodes in this community are weakly interconnected._