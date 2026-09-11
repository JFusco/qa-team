# Graph Report - qa-team  (2026-09-11)

## Corpus Check
- 258 files · ~264,164 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3538 nodes · 16956 edges · 134 communities (115 shown, 19 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 481 edges (avg confidence: 0.65)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a961160b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- materialize_completed_run
- lifecycle.py
- validate_plan
- refresh_plan_intake
- write_json
- feedback_comparison.py
- orchestration/workflow.py
- expect_stable_id
- digest
- SetupScriptTests
- browser_state_commands.py
- merge_run_fixture
- expect_string
- expect_enum
- run_next_remediation.py
- on-merge-sync.cjs
- test_browser_binding_cli.py
- plan_fixture
- audit-plan-candidates.cjs
- playwright_capture.mjs
- orchestration_commands.py
- MemoryStore
- memory_run_finalization_fixtures.py
- single_run_next_action
- finalization.py
- peer.py
- plans.cjs
- wiki-graph.cjs
- expect_bool
- run_next_delivery.py
- archive-plan.cjs
- viewer.js
- routing.cjs
- attachment_lease.py
- WorkerTurnController
- common.cjs
- expect_object
- scripts
- test_orchestration_cli.py
- FakeAdapter
- check.cjs
- parser.py
- HarnessArchitectureTests
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- run_next.py
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- test_performance_telemetry.py
- dates.cjs
- commands.py
- validation.py
- run_finalization.py
- RetestCaptureBindingTests
- build_run_next_action
- setup.sh
- package.json
- mapper_receipts.py
- record_performance_span
- memory_commands.py
- doctor.py
- DeliveryGateTests
- learning_loop_e2e_fixtures.py
- routing.js
- validate_skill.py
- validate_browser_call_sidecars
- benchmark.py
- learning_summary.py
- @semantic-release/git
- doctor_retention.py
- execution/__init__.py
- tickets/__init__.py
- configuration.py
- ._authority
- test_learning_trace_roles.py
- test_observations_action_handoff.py
- OrchestrationFixtures
- materialize_cli_peer_run
- validate_state_knowledge_bindings
- mapper_execution.py
- canonical_json
- run_next_authority.py
- @semantic-release/changelog
- qa_harness.py
- browser.py
- orchestration/__init__.py
- fail
- storage.py
- run_finalization_artifacts.py
- HarnessError
- performance.py
- RunNextTailContractTests
- seal_artifact
- manifest_build.py
- OrchestrationStore
- LeadTakeoverHandoffTests
- run_cli
- HarnessSecurityFinalizationTests
- candidates.py
- test_orchestration_state_store.py
- console.py
- core.py
- test_browser_bootstrap.py
- validate_orchestration_state
- .initialize
- orchestration_start_action
- ActionSelectionRemediationTests
- planning/templates.py
- BrowserCapabilityCache
- validate_run_next_batch
- learning_identity.py
- materialize_browser_binding_input
- agent_summary.py
- build_mapper_memory_projection
- console_observations_fixture
- run_next_preplan.py
- test_orchestration_contract.py
- document_digest
- @playwright/test
- memory/__init__.py
- CmsCatalogAndPlanTests
- test_run_next_delivery_tail.py
- action_review.py
- summarize_performance_spans
- reduce_next_action
- @commitlint/cli
- ticket_action.py
- workflow_promotion_basis
- CmsTraceAndCertificationTests
- cli/__init__.py
- @semantic-release/release-notes-generator
- Emit

## God Nodes (most connected - your core abstractions)
1. `fail()` - 552 edges
2. `expect_object()` - 376 edges
3. `expect_stable_id()` - 294 edges
4. `expect_keys()` - 284 edges
5. `HarnessError` - 261 edges
6. `expect_enum()` - 210 edges
7. `document_digest()` - 206 edges
8. `seal_artifact()` - 202 edges
9. `expect_string()` - 201 edges
10. `expect_list()` - 198 edges

## Surprising Connections (you probably didn't know these)
- `validated_run_dir()` --calls--> `validate_run_layout()`  [INFERRED]
  scripts/qa_harness_lib/cli/orchestration_commands.py → scripts/qa_harness_lib/orchestration/storage.py
- `agent_packets()` --calls--> `load_plan_mapper_memory_recall()`  [INFERRED]
  scripts/qa_harness_lib/cli/orchestration_commands.py → scripts/qa_harness_lib/memory/lifecycle.py
- `agent_packets()` --calls--> `load_run_learning_session()`  [INFERRED]
  scripts/qa_harness_lib/cli/orchestration_commands.py → scripts/qa_harness_lib/memory/lifecycle.py
- `agent_packets()` --calls--> `recall_plan_memory()`  [INFERRED]
  scripts/qa_harness_lib/cli/orchestration_commands.py → scripts/qa_harness_lib/memory/lifecycle.py
- `init_reference_set()` --calls--> `initialize_reference_set_layout()`  [INFERRED]
  scripts/qa_harness_lib/cli/orchestration_commands.py → scripts/qa_harness_lib/orchestration/storage.py

## Import Cycles
- None detected.

## Communities (134 total, 19 thin omitted)

### Community 0 - "materialize_completed_run"
Cohesion: 0.15
Nodes (22): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v11 run for memory derivation. (+14 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.19
Nodes (30): _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session(), _persist_immutable() (+22 more)

### Community 2 - "validate_plan"
Cohesion: 0.12
Nodes (44): _validate(), _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan() (+36 more)

### Community 3 - "refresh_plan_intake"
Cohesion: 0.05
Nodes (6): _bind_workflow_sources(), Bind workflow source descriptors into the sealed intake authority., Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), HarnessContractFinalizationTests, HarnessContractTests

### Community 4 - "write_json"
Cohesion: 0.18
Nodes (17): MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), MemoryBindingTests, Any, Path, write_json(), initialize_catalog() (+9 more)

### Community 5 - "feedback_comparison.py"
Cohesion: 0.20
Nodes (25): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+17 more)

### Community 6 - "orchestration/workflow.py"
Cohesion: 0.07
Nodes (54): build_assignment_identity(), Require an exact, unambiguous logical identity from the fixed roster., Project a unique task identity for one fixed-roster assignment slot., Require an exact fixed-roster identity and deterministic task slot label., validate_agent_identity(), validate_assignment_identity(), bind_browser_session_alias(), Any (+46 more)

### Community 7 - "expect_stable_id"
Cohesion: 0.08
Nodes (91): expect_digest(), expect_id_list(), expect_int(), expect_stable_id(), verify_artifact_seal(), Deterministic handoff validation receipts and Lead acceptance., Verify specialist proof against the exact handoff and current authority., Revalidate and accept exactly one receipt-bound tip per lineage. (+83 more)

### Community 8 - "digest"
Cohesion: 0.08
Nodes (52): project_cms_contract(), digest(), memory_delivery_bindings(), memory_delivery_receipts_digest(), packet_rows(), project_memory_delivery(), Any, Deterministic specialist memory delivery projection and validation. (+44 more)

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "browser_state_commands.py"
Cohesion: 0.23
Nodes (27): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+19 more)

### Community 11 - "merge_run_fixture"
Cohesion: 0.07
Nodes (11): merge_run_fixture(), validation_receipts_fixture(), action_selection_fixture(), attachment_results(), existing_screenshot_evidence(), provider_field_validation_fixture(), Build a digest-bound selection from the public typed input contract., scan_fixture() (+3 more)

### Community 12 - "expect_string"
Cohesion: 0.17
Nodes (22): expect_string(), Run-wide, privacy-safe network anomaly capture and Lead reconciliation. The…, Bind a defect disposition to the exact occurrence and later ledger proof., _validate_finding_binding(), validate_network_occurrence(), _validate_observation_decision(), _validate_route(), _validate_decision_details() (+14 more)

### Community 13 - "expect_enum"
Cohesion: 0.14
Nodes (37): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+29 more)

### Community 14 - "run_next_remediation.py"
Cohesion: 0.26
Nodes (25): _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target(), _pr_manifest_gate() (+17 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "test_browser_binding_cli.py"
Cohesion: 0.16
Nodes (15): RunNextCliTestCase, _attestation(), BrowserBindingCliTests, _complete_assignment(), Path, _reserved_specialist(), _schedule(), learning_plan() (+7 more)

### Community 17 - "plan_fixture"
Cohesion: 0.12
Nodes (10): plan_fixture(), affected_targets(), install_open_intake(), intake_question(), IntakeContractTests, capability_block(), escalate_first_assignment(), ModelRoutingContractTests (+2 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "orchestration_commands.py"
Cohesion: 0.22
Nodes (24): Emit, agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set() (+16 more)

### Community 21 - "MemoryStore"
Cohesion: 0.14
Nodes (12): init_memory_store(), MemoryStore, Any, Path, PathLike, JSON-authoritative, CAS-safe catalog storage with a disposable SQLite index., Persist every distinct receipt as immutable source-keyed history., Read catalog and immutable promotion history under one lock. (+4 more)

### Community 22 - "memory_run_finalization_fixtures.py"
Cohesion: 0.16
Nodes (15): build_memory_feedback(), Any, Derive every feedback field from persisted delivery and run authority., AuthorityHandoffs, orchestration_state_fixture(), Reduce bound fixture handoffs through canonical risk-derived waves., canonical_delivery_authority(), _lead_only_authority() (+7 more)

### Community 23 - "single_run_next_action"
Cohesion: 0.09
Nodes (29): Return the sole independently sealed action from a validated batch., single_run_next_action(), materialize_canonical_learning_run(), Complete one stable run after automatic plan recall and packet projection., cli_json_bytes(), enable_learning_workspace(), initialize_run_for_plan(), MemoryCliSurfaceTests (+21 more)

### Community 24 - "finalization.py"
Cohesion: 0.17
Nodes (20): _derive_outcome(), finalize_run(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting., _summarize_coverage(), _summarize_remediation(), _summarize_tickets_findings_cleanup() (+12 more)

### Community 25 - "peer.py"
Cohesion: 0.17
Nodes (22): _active_session(), _checkpoint_action(), Validate the exact classifier digests embedded in a peer artifact., validate_peer_classification_projection(), _declared_handoff_assignment_id(), _derive_peer_insights(), _event(), _handoff_items() (+14 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.14
Nodes (24): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+16 more)

### Community 28 - "expect_bool"
Cohesion: 0.21
Nodes (22): expect_bool(), Any, Structured QA, product, environment, and provider blockers., Validate blocker domains without conflating product and harness failures., validate_blockers(), _action(), build_orchestration_summary(), derive_orchestration_verdicts() (+14 more)

### Community 29 - "run_next_delivery.py"
Cohesion: 0.30
Nodes (19): command_action(), input_action(), ledger_flags(), _load_review_selection(), Any, Authority, Path, Deterministic ticket preparation and delivery stages for ``run-next``. (+11 more)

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
Cohesion: 0.17
Nodes (11): Any, Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., One durable browser binding used by an assignment-local action loop., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local., WorkerLoopResult (+3 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "expect_object"
Cohesion: 0.08
Nodes (67): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), expect_keys(), expect_object(), expect_shell_safe_argument(), Reject strings that execute or escape when a downstream CLI uses double quotes. (+59 more)

### Community 37 - "scripts"
Cohesion: 0.09
Nodes (22): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+14 more)

### Community 38 - "test_orchestration_cli.py"
Cohesion: 0.07
Nodes (48): advance_browser_claim(), Any, Advance one explicit claim/release handshake transition., Append the next immutable plan-compiled browser action. The caller supplies…, _seal_state(), start_browser_call(), attachment_lease_observation(), attest_fixture_browser_binding() (+40 more)

### Community 39 - "FakeAdapter"
Cohesion: 0.18
Nodes (10): Barrier, _assignment(), _controller(), FailingOpenAdapter, FailingResumeAdapter, FakeAdapter, _resource(), _state() (+2 more)

### Community 40 - "check.cjs"
Cohesion: 0.15
Nodes (20): fromArgs(), fs, { key: githubRefKey }, { loadPolicy, policyProblems }, main(), path, { repoRoot, walk, slash, digest, hasSymlinkComponent }, { spawnSync } (+12 more)

### Community 41 - "parser.py"
Cohesion: 0.31
Nodes (15): ArgumentParser, _add_action_authority_arguments(), _add_action_parsers(), add_common_input(), _add_finalization_authority_arguments(), _add_ledger_arguments(), _add_memory_parsers(), _add_orchestration_parsers() (+7 more)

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
Cohesion: 0.20
Nodes (22): AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., _all_handoff_authority(), _console_annotation_action(), command_argv(), _feedback_action(), _finalization_argv(), blocked_learning_action() (+14 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.19
Nodes (6): BaseHTTPRequestHandler, FixtureHandler, node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "test_performance_telemetry.py"
Cohesion: 0.23
Nodes (11): build_performance_span(), measure_performance_span(), Build a completed span whose duration comes only from a monotonic clock., Measure and persist a complete span while preserving caller exceptions., benchmark_plan(), benchmark_spans(), multi_role_spans(), pair_fixture() (+3 more)

### Community 50 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 51 - "commands.py"
Cohesion: 0.13
Nodes (48): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), dispatch() (+40 more)

### Community 52 - "validation.py"
Cohesion: 0.12
Nodes (49): Namespace, canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority() (+41 more)

### Community 53 - "run_finalization.py"
Cohesion: 0.11
Nodes (40): _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition., _review_candidate_ids() (+32 more)

### Community 55 - "build_run_next_action"
Cohesion: 0.23
Nodes (31): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., authority_row(), build_run_next_action(), input_schema(), Any (+23 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 58 - "mapper_receipts.py"
Cohesion: 0.22
Nodes (11): Validate one canonical expected or observed browser predicate/value., validate_action_observation(), _packet_probes(), Deterministic Mapper-memory delivery, probe, and receipt projections. Mapper…, Validate explicit probe execution against packet actions and fresh evidence., validate_mapper_memory_probe_results(), complete_browser_call(), Any (+3 more)

### Community 59 - "record_performance_span"
Cohesion: 0.21
Nodes (16): _benchmark(), Any, Emit, CLI handlers for explicitly non-authoritative performance telemetry., _record_span(), _summary(), load_performance_spans(), performance_span_path() (+8 more)

### Community 60 - "memory_commands.py"
Cohesion: 0.11
Nodes (44): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor(), _memory_enable() (+36 more)

### Community 61 - "doctor.py"
Cohesion: 0.07
Nodes (35): _canonical_read(), diagnose_memory(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state(), _presence(), Any (+27 more)

### Community 63 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.26
Nodes (21): bootstrap_observation(), _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action() (+13 more)

### Community 66 - "validate_browser_call_sidecars"
Cohesion: 0.21
Nodes (10): Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_sidecars(), Any, Enforce one assignment, handoff tip, and cleanup identity per lineage., Enforce one same-worker access probe, then freshly claimed Lead takeover. The…, _requires_lead_fallback(), _segment_for_call(), validate_attempt_lineages() (+2 more)

### Community 67 - "benchmark.py"
Cohesion: 0.29
Nodes (17): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+9 more)

### Community 68 - "learning_summary.py"
Cohesion: 0.16
Nodes (19): blocked_memory_learning_summary(), _counts(), disabled_memory_learning_summary(), finalize_memory_learning_summary(), _fixed_target(), _guarded_review_reason_codes(), _mapper_required(), Any (+11 more)

### Community 70 - "doctor_retention.py"
Cohesion: 0.43
Nodes (16): _check(), _console_authority(), diagnose_retention(), _exists(), _output_state(), Any, Path, Artifact-derived retention and review state for ``memory-doctor``. (+8 more)

### Community 74 - "configuration.py"
Cohesion: 0.19
Nodes (26): build_learning_session(), build_memory_configuration(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration(), memory_configuration_path() (+18 more)

### Community 76 - "test_learning_trace_roles.py"
Cohesion: 0.37
Nodes (7): CrossRoleLearningProjectionTests, _discovery(), _mapper_intake(), MapperMemoryReceiptTests, _packet_with_records(), Path, _result()

### Community 77 - "test_observations_action_handoff.py"
Cohesion: 0.12
Nodes (30): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_log() (+22 more)

### Community 78 - "OrchestrationFixtures"
Cohesion: 0.16
Nodes (4): ClaimAndCallTests, OrchestrationFixtures, RecoveryAndReducerTests, ResourceAndStorageTests

### Community 79 - "materialize_cli_peer_run"
Cohesion: 0.51
Nodes (4): learning_session(), materialize_cli_peer_run(), OrchestrationKnowledgeGateCliTests, Path

### Community 80 - "validate_state_knowledge_bindings"
Cohesion: 0.60
Nodes (5): _claim_requested_event(), _completed_dependency_release_sequence(), Any, Cross-check plan-derived locks, claim events, and immutable lineage bindings., validate_state_knowledge_bindings()

### Community 81 - "mapper_execution.py"
Cohesion: 0.17
Nodes (26): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), build_mapper_result() (+18 more)

### Community 82 - "canonical_json"
Cohesion: 0.18
Nodes (34): _initial_review_lineage(), _memory_review(), canonical_json(), Validate exactly one canonical public memory artifact kind., validate_memory_artifact(), validate_memory_catalog(), build_memory_review_queue(), Bind review-required held outcomes to exact post-promotion authority. (+26 more)

### Community 83 - "run_next_authority.py"
Cohesion: 0.24
Nodes (21): build_peer_insights(), Build one sealed peer projection for an unstarted later-wave assignment., attachment_lease_receipt_path(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer(), handoffs_by_assignment() (+13 more)

### Community 85 - "qa_harness.py"
Cohesion: 0.13
Nodes (19): cms_plan_fixture(), cms_publish_trace_fixture(), remediation_plan_fixture(), bind_handoffs_to_packets_fixture(), capture_index_fixture(), checkpoint_result_fixture(), _handoff_binding(), handoff_fixture() (+11 more)

### Community 86 - "browser.py"
Cohesion: 0.21
Nodes (21): Any, Validate exact after/before binding and state-specific proof., validate_browser_call_after(), assess_authorized_intermediate(), _call_timestamp(), _claim_for_call(), _intermediate_mismatch_reason(), _origin() (+13 more)

### Community 87 - "orchestration/__init__.py"
Cohesion: 0.08
Nodes (45): Stable schema, status, routing, and safety constants., append_browser_binding_attestation(), append_browser_binding_revocation(), Append one exact open/resume attestation to durable binding history., Close one exact active binding with a confirmed provider revocation., validate_browser_binding_records(), Deterministic browser ownership, recovery, and run orchestration contracts., assignment_lane_authority_projection() (+37 more)

### Community 88 - "fail"
Cohesion: 0.11
Nodes (45): derive_checkpoint_disposition(), fail(), canonical_http_origin(), CaptureTargetBinding, Any, Playwright capture, evidence, and finding identity validation., Exact build and origin authority for one capture phase., Return a deterministic http(s) origin or fail closed. (+37 more)

### Community 89 - "storage.py"
Cohesion: 0.20
Nodes (19): build_reference_set_paths(), build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path, Version-neutral on-disk layout for QA run artifacts. (+11 more)

### Community 90 - "run_finalization_artifacts.py"
Cohesion: 0.27
Nodes (20): build_memory_plan_impact(), Project one plan selection into a compact deterministic lineage artifact., _artifact_path(), _encoded_json(), _fresh_evidence(), load_finalization_delivery(), load_finalization_recall(), persist_finalization_artifacts() (+12 more)

### Community 91 - "HarnessError"
Cohesion: 0.14
Nodes (32): Exception, blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at() (+24 more)

### Community 92 - "performance.py"
Cohesion: 0.21
Nodes (24): _assignment_concurrency(), _coordination_rates(), _critical_path(), _delegation_wait(), _distribution(), _execution_mode(), _expect_number(), _expect_rfc3339() (+16 more)

### Community 94 - "seal_artifact"
Cohesion: 0.18
Nodes (12): seal_artifact(), BrowserBindingStore, Any, Path, PathLike, Immutable, non-secret materialization of provider binding receipts., seal_browser_binding_attestation(), seal_browser_binding_revocation() (+4 more)

### Community 95 - "manifest_build.py"
Cohesion: 0.12
Nodes (42): cms_legacy_finding_identity(), _attachments(), build_manifest(), _build_manifest_entry(), _decision_card(), _draft_match_gate(), _draft_ticket_operation(), gate_reasons() (+34 more)

### Community 96 - "OrchestrationStore"
Cohesion: 0.19
Nodes (10): OrchestrationStore, Any, Path, PathLike, Create generation-zero state exactly once under the mutation lock., Apply a global transition if the complete inspected snapshot is current., Remove one lane's mutable rows so a lane CAS cannot edit peers/global authority., Merge one lane transition while accepting unrelated lane progress. (+2 more)

### Community 97 - "LeadTakeoverHandoffTests"
Cohesion: 0.27
Nodes (3): LeadTakeoverHandoffTests, Execute the exact queue in one Lead-first degraded lineage., Build one ordinary specialist segment from the compiled queue.

### Community 98 - "run_cli"
Cohesion: 0.14
Nodes (6): Run the public Python CLI boundary and decode its JSON-line output., run_cli(), MemoryArtifactContractTests, OrchestrationCliPersistenceTests, Path, ScreenshotOutcomesCliTests

### Community 99 - "HarnessSecurityFinalizationTests"
Cohesion: 0.14
Nodes (3): Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), HarnessSecurityFinalizationTests

### Community 100 - "candidates.py"
Cohesion: 0.28
Nodes (22): _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates(), _finding_is_promotable() (+14 more)

### Community 101 - "test_orchestration_state_store.py"
Cohesion: 0.32
Nodes (9): Event, Queue, assignment_lane_authority_digest(), _assignments(), _initial_state(), _mutate_worker(), OrchestrationStateStoreTests, _reserve_transform() (+1 more)

### Community 102 - "console.py"
Cohesion: 0.22
Nodes (17): _active_session(), _annotation(), build_console_annotations(), _candidate_records(), console_authority_digest(), _derive_console_annotations(), _exact_known_noise(), load_console_authorities() (+9 more)

### Community 103 - "core.py"
Cohesion: 0.08
Nodes (76): canonical_text(), canonical_ticket_target(), derive_disposition(), evidence_dimension(), expect_list(), expect_string_list(), expect_url(), finding_key() (+68 more)

### Community 104 - "test_browser_bootstrap.py"
Cohesion: 0.29
Nodes (6): allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe()

### Community 105 - "validate_orchestration_state"
Cohesion: 0.23
Nodes (20): _deferred_recovery_assignment_ids(), Any, Private cross-artifact checks used by the orchestration state contract., Return assignments whose lane proves recovery/fallback is in flight., _validate_binding_lane_authority(), _validate_call_executor_bindings(), _validate_call_run_authority(), _validate_claim_assignment_authority() (+12 more)

### Community 107 - "orchestration_start_action"
Cohesion: 0.42
Nodes (8): orchestration_start_action(), _preflight_command(), _present(), Any, Path, Deterministic pre-orchestration bootstrap actions for ``run-next``., Return the one exact setup, preflight, or initialization action., _setup_input_action()

### Community 109 - "planning/templates.py"
Cohesion: 0.17
Nodes (15): build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document., build_intake_template(), Return a sealed, author-editable intake starting shape., build_plan_template(), Any (+7 more)

### Community 110 - "BrowserCapabilityCache"
Cohesion: 0.17
Nodes (9): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+1 more)

### Community 111 - "validate_run_next_batch"
Cohesion: 0.26
Nodes (10): _action_order(), build_run_next_batch(), Any, Validate one exact run-next batch and every nested action., Wrap independently sealed actions in one deterministic public envelope., _snapshot_digest(), validate_run_next_batch(), action() (+2 more)

### Community 112 - "learning_identity.py"
Cohesion: 0.26
Nodes (14): build_learning_trace(), build_persisted_learning_trace(), _fixed_target(), load_persisted_mapper_validation(), project_target_agents(), Any, Roster-bound target identity projections for observable learning., Build cross-role source-to-evidence rows from persisted receipts. (+6 more)

### Community 113 - "materialize_browser_binding_input"
Cohesion: 0.18
Nodes (11): finish_ux_assignment(), materialize_browser_binding_input(), Any, Path, Write the exact sealed binding input requested by a run-next action., Shared batch-aware run-next CLI assertions for split test modules., Validate the one JSON-line envelope emitted by the run-next CLI., RunNextCliTestCase (+3 more)

### Community 114 - "agent_summary.py"
Cohesion: 0.36
Nodes (8): _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents(), blocking_intake_questions(), Return deterministic open-question gates for routing and reporting.

### Community 115 - "build_mapper_memory_projection"
Cohesion: 0.23
Nodes (12): build_mapper_memory_probe_result(), build_mapper_memory_projection(), _compile_record_probes(), _delivery(), _memory_status(), project_mapper_memory_receipts(), Any, Project a bounded packet surface with exact deliveries and safe probes. (+4 more)

### Community 116 - "console_observations_fixture"
Cohesion: 0.36
Nodes (4): console_observations_fixture(), ConsoleObservationContractTests, KnownConsoleNoiseLifecycleTests, Path

### Community 117 - "run_next_preplan.py"
Cohesion: 0.41
Nodes (13): _intake_required(), _load_mapper_packet(), _load_mapper_recall(), _mapper_generation_required(), _mapper_result_required(), _mapper_validation_argv(), _mapper_validation_required(), _plan_required() (+5 more)

### Community 118 - "test_orchestration_contract.py"
Cohesion: 0.23
Nodes (15): Validate the pre-call sidecar and reject unfenced operational calls., validate_browser_call_before(), Validate the global claim chain and return historical/current claim state., validate_claim_history(), browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before() (+7 more)

### Community 119 - "document_digest"
Cohesion: 0.36
Nodes (12): document_digest(), _checkpoint_action(), _classified_event(), _console_events(), _execution_evidence(), _network_events(), prepare_peer_classification_authority(), Any (+4 more)

### Community 121 - "memory/__init__.py"
Cohesion: 0.08
Nodes (45): Public constants for the browser-QA learning-loop v3 contract., build_console_annotations(), build_peer_insights(), Deterministic, namespace-scoped QA learning-loop primitives. The JSON catalog…, Load the peer-wave reducer lazily to avoid planning import cycles., Load the peer-wave validator lazily to avoid planning import cycles., Load the console reducer lazily to avoid planning import cycles., Load the console validator lazily to avoid planning import cycles. (+37 more)

### Community 123 - "test_run_next_delivery_tail.py"
Cohesion: 0.44
Nodes (8): _failed_handoff(), _fixed_handoff(), _ledger(), Path, _run_directory(), RunNextDeliveryTailTests, _selection(), _ticket_results()

### Community 124 - "action_review.py"
Cohesion: 0.11
Nodes (38): build_action_selection_from_input(), build_developer_action_review(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build a digest-bound board whose typed selections cannot drift., Build one selection from an exact typed choice artifact. (+30 more)

### Community 125 - "summarize_performance_spans"
Cohesion: 0.35
Nodes (4): Derive benchmark metrics without influencing run authority., summarize_performance_spans(), PerformanceTelemetryTests, Path

### Community 126 - "reduce_next_action"
Cohesion: 0.22
Nodes (3): Reduce current run state to exactly one ordered, executable next action., reduce_next_action(), AggregateAndFallbackTests

### Community 128 - "ticket_action.py"
Cohesion: 0.39
Nodes (8): build_ticket_action(), _effective_provider_operation(), _provider_payload(), Any, Canonical per-finding authority emitted immediately before provider work., Build deterministic current-authority proof before a provider call., Rederive one preflight and reject skipped, stale, or substituted bytes., validate_ticket_action()

### Community 129 - "workflow_promotion_basis"
Cohesion: 0.38
Nodes (6): Any, Deterministic guarded-hybrid candidate promotion classifications., Return every workflow fact source as one canonical, duplicate-free set., Classify workflow authority from exact sealed-intake source membership., workflow_promotion_basis(), workflow_source_descriptors()

### Community 131 - "cli/__init__.py"
Cohesion: 0.50
Nodes (4): main(), print_json(), Any, Stable command-line entry points.

## Knowledge Gaps
- **124 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+119 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `ticket_action.py`, `validate_plan`, `feedback_comparison.py`, `orchestration/workflow.py`, `expect_stable_id`, `digest`, `browser_state_commands.py`, `expect_string`, `expect_enum`, `run_next_remediation.py`, `orchestration_commands.py`, `finalization.py`, `peer.py`, `expect_bool`, `run_next_delivery.py`, `attachment_lease.py`, `expect_object`, `test_orchestration_cli.py`, `run_next.py`, `commands.py`, `validation.py`, `build_run_next_action`, `mapper_receipts.py`, `record_performance_span`, `doctor.py`, `validate_browser_call_sidecars`, `benchmark.py`, `learning_summary.py`, `test_observations_action_handoff.py`, `validate_state_knowledge_bindings`, `mapper_execution.py`, `canonical_json`, `run_next_authority.py`, `browser.py`, `orchestration/__init__.py`, `storage.py`, `HarnessError`, `performance.py`, `manifest_build.py`, `candidates.py`, `console.py`, `core.py`, `validate_orchestration_state`, `validate_run_next_batch`, `build_mapper_memory_projection`, `run_next_preplan.py`, `test_orchestration_contract.py`, `document_digest`, `memory/__init__.py`, `action_review.py`, `summarize_performance_spans`, `reduce_next_action`?**
  _High betweenness centrality (0.115) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `lifecycle.py`, `validate_plan`, `cli/__init__.py`, `write_json`, `expect_stable_id`, `expect_string`, `run_next_remediation.py`, `orchestration_commands.py`, `MemoryStore`, `single_run_next_action`, `WorkerTurnController`, `test_orchestration_cli.py`, `parser.py`, `test_performance_telemetry.py`, `commands.py`, `validation.py`, `run_finalization.py`, `memory_commands.py`, `doctor.py`, `validate_browser_call_sidecars`, `learning_summary.py`, `doctor_retention.py`, `configuration.py`, `test_observations_action_handoff.py`, `OrchestrationFixtures`, `mapper_execution.py`, `canonical_json`, `run_next_authority.py`, `orchestration/__init__.py`, `fail`, `run_finalization_artifacts.py`, `seal_artifact`, `OrchestrationStore`, `run_cli`, `test_orchestration_state_store.py`, `core.py`, `.initialize`, `planning/templates.py`, `BrowserCapabilityCache`, `validate_run_next_batch`, `learning_identity.py`, `test_orchestration_contract.py`, `action_review.py`, `summarize_performance_spans`, `reduce_next_action`?**
  _High betweenness centrality (0.099) - this node is a cross-community bridge._
- **Why does `run_cli()` connect `run_cli` to `materialize_completed_run`, `cli/__init__.py`, `write_json`, `merge_run_fixture`, `test_browser_binding_cli.py`, `plan_fixture`, `MemoryStore`, `single_run_next_action`, `test_orchestration_cli.py`, `test_performance_telemetry.py`, `doctor.py`, `learning_loop_e2e_fixtures.py`, `._authority`, `test_observations_action_handoff.py`, `materialize_cli_peer_run`, `qa_harness.py`, `RunNextTailContractTests`, `LeadTakeoverHandoffTests`, `test_browser_bootstrap.py`, `.initialize`, `materialize_browser_binding_input`, `console_observations_fixture`, `summarize_performance_spans`?**
  _High betweenness centrality (0.065) - this node is a cross-community bridge._
- **Are the 24 inferred relationships involving `HarnessError` (e.g. with `BrowserBindingContractTests` and `BrowserCapabilityCacheTests`) actually correct?**
  _`HarnessError` has 24 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _124 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `materialize_completed_run` be split into smaller, more focused modules?**
  _Cohesion score 0.1461794019933555 - nodes in this community are weakly interconnected._
- **Should `validate_plan` be split into smaller, more focused modules?**
  _Cohesion score 0.11933395004625347 - nodes in this community are weakly interconnected._