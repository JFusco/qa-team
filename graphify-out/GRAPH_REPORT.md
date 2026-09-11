# Graph Report - qa-team  (2026-09-11)

## Corpus Check
- 234 files · ~239,729 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3114 nodes · 15054 edges · 103 communities (85 shown, 18 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 383 edges (avg confidence: 0.66)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `adc65289`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- materialize_completed_run
- lifecycle.py
- feedback.py
- run_next.py
- write_json
- feedback_comparison.py
- validation.py
- expect_string
- storage.py
- SetupScriptTests
- run_next_remediation.py
- merge_run_fixture
- build_agent_identity
- fail
- attachment_lease.py
- on-merge-sync.cjs
- test_memory_cli.py
- plan_fixture
- audit-plan-candidates.cjs
- playwright_capture.mjs
- orchestration_commands.py
- MemoryStore
- ._prepared
- peer.py
- expect_object
- commands.py
- plans.cjs
- wiki-graph.cjs
- expect_stable_id
- read_json
- archive-plan.cjs
- viewer.js
- routing.cjs
- validate_orchestration_state
- planning/templates.py
- common.cjs
- core.py
- scripts
- expect_keys
- run_next_delivery.py
- check.cjs
- cli/__init__.py
- HarnessArchitectureTests
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- learning_identity.py
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- seal_artifact
- dates.cjs
- learning_plan
- test_observations_action_handoff.py
- validate_memory_artifact
- RetestCaptureBindingTests
- qa_harness.py
- setup.sh
- package.json
- run_cli
- HarnessError
- memory_commands.py
- _completed_authority
- DeliveryGateTests
- learning_loop_e2e_fixtures.py
- routing.js
- validate_skill.py
- console.py
- run_next_authority.py
- refresh_plan_intake
- run_next_preplan.py
- @semantic-release/release-notes-generator
- execution/__init__.py
- tickets/__init__.py
- configuration.py
- ._authority
- ticket_action.py
- finalize_run
- test_orchestration_contract.py
- load_mapper_packet_authority
- husky
- test_learning_trace_roles.py
- finalize_memory_learning_summary
- ._claim
- @semantic-release/changelog
- CmsCatalogAndPlanTests
- orchestration/__init__.py
- document_digest
- ExecutionQueueAdversarialTests
- agent_summary.py
- CmsTraceAndCertificationTests
- finalization_learning.py
- test_run_next_delivery_tail.py
- merge_run
- candidates.py
- manifest_build.py
- doctor.py
- run_finalization_artifacts.py
- RunNextTailContractTests
- @playwright/test
- .initialize
- run_next_bootstrap.py
- @semantic-release/git

## God Nodes (most connected - your core abstractions)
1. `fail()` - 483 edges
2. `expect_object()` - 350 edges
3. `expect_keys()` - 269 edges
4. `expect_stable_id()` - 253 edges
5. `HarnessError` - 226 edges
6. `document_digest()` - 198 edges
7. `expect_string()` - 191 edges
8. `expect_enum()` - 189 edges
9. `expect_list()` - 185 edges
10. `canonical_json()` - 181 edges

## Surprising Connections (you probably didn't know these)
- `_manifest()` --calls--> `build_manifest()`  [INFERRED]
  scripts/qa_harness_lib/cli/commands.py → scripts/qa_harness_lib/tickets/manifest_build.py
- `_initial_review_lineage()` --calls--> `validate_memory_review_queue()`  [INFERRED]
  scripts/qa_harness_lib/cli/memory_commands.py → scripts/qa_harness_lib/memory/review_decisions.py
- `_memory_review()` --calls--> `validate_memory_review_approval()`  [INFERRED]
  scripts/qa_harness_lib/cli/memory_commands.py → scripts/qa_harness_lib/memory/review_decisions.py
- `_memory_review()` --calls--> `validate_memory_review_queue()`  [INFERRED]
  scripts/qa_harness_lib/cli/memory_commands.py → scripts/qa_harness_lib/memory/review_decisions.py
- `bind_browser_alias()` --calls--> `bind_browser_session_alias()`  [INFERRED]
  scripts/qa_harness_lib/cli/orchestration_commands.py → scripts/qa_harness_lib/orchestration/aliases.py

## Import Cycles
- None detected.

## Communities (103 total, 18 thin omitted)

### Community 0 - "materialize_completed_run"
Cohesion: 0.15
Nodes (22): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v10 run for memory derivation. (+14 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.10
Nodes (55): Deterministic, namespace-scoped QA learning-loop primitives. The JSON catalog…, _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session() (+47 more)

### Community 2 - "feedback.py"
Cohesion: 0.12
Nodes (28): console_authority_digest(), Bind the complete validated console source/annotation pair set., Public constants for the browser-QA learning-loop v2 contract., memory_delivery_bindings(), memory_delivery_receipts_digest(), packet_rows(), Any, Normalize the persisted specialist packet set without inventing rows. (+20 more)

### Community 3 - "run_next.py"
Cohesion: 0.13
Nodes (41): Stable schema, status, routing, and safety constants., AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., _all_handoff_authority(), _console_annotation_action(), authority_row(), build_run_next_action(), command_argv() (+33 more)

### Community 4 - "write_json"
Cohesion: 0.10
Nodes (26): console_observations_fixture(), ConsoleObservationContractTests, KnownConsoleNoiseLifecycleTests, Path, MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), materialize_canonical_learning_run() (+18 more)

### Community 5 - "feedback_comparison.py"
Cohesion: 0.20
Nodes (25): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+17 more)

### Community 6 - "validation.py"
Cohesion: 0.12
Nodes (49): Namespace, _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+41 more)

### Community 7 - "expect_string"
Cohesion: 0.08
Nodes (75): expect_bool(), expect_list(), expect_string(), expect_url(), has_secret(), validate_top(), canonical_http_origin(), CaptureTargetBinding (+67 more)

### Community 8 - "storage.py"
Cohesion: 0.24
Nodes (15): build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path, Version-neutral on-disk layout for QA run artifacts., Create one stable reference-set directory and its sealed root record. (+7 more)

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "run_next_remediation.py"
Cohesion: 0.22
Nodes (27): _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target(), _pr_manifest_gate() (+19 more)

### Community 11 - "merge_run_fixture"
Cohesion: 0.06
Nodes (9): Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), merge_run_fixture(), validation_receipts_fixture(), existing_screenshot_evidence(), scan_fixture(), HarnessMergeTicketingTests, HarnessSecurityFinalizationTests (+1 more)

### Community 12 - "build_agent_identity"
Cohesion: 0.27
Nodes (8): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe()

### Community 13 - "fail"
Cohesion: 0.13
Nodes (46): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, Path, CMS adapter catalog, identity resolution, and certification validation. (+38 more)

### Community 14 - "attachment_lease.py"
Cohesion: 0.22
Nodes (21): append_browser_attachment_lease(), _assignment_map(), attachment_lease_status(), _build_lease(), _current_context(), _expected_executor(), next_attachment_lease_sequence(), Any (+13 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "test_memory_cli.py"
Cohesion: 0.19
Nodes (14): cli_json_bytes(), enable_learning_workspace(), initialize_run_for_plan(), MemoryCliSurfaceTests, Any, Path, read_physical_packets(), _agent_packets() (+6 more)

### Community 17 - "plan_fixture"
Cohesion: 0.11
Nodes (10): plan_fixture(), affected_targets(), install_open_intake(), intake_question(), IntakeContractTests, capability_block(), escalate_first_assignment(), ModelRoutingContractTests (+2 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "orchestration_commands.py"
Cohesion: 0.15
Nodes (41): canonical_run_finalization_args(), Resolve the only finalization authority accepted for a stable run. ``run-next``…, advance_claim(), agent_packets(), bind_browser_alias(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight() (+33 more)

### Community 21 - "MemoryStore"
Cohesion: 0.14
Nodes (12): PathLike, init_memory_store(), MemoryStore, Any, Path, JSON-authoritative, CAS-safe catalog storage with a disposable SQLite index., Persist every distinct receipt as immutable source-keyed history., Read catalog and immutable promotion history under one lock. (+4 more)

### Community 22 - "._prepared"
Cohesion: 0.12
Nodes (11): finalize_prepared_run(), insert_record(), prepared_finalization_run(), Any, Path, read_json(), ExecutionProofPromotionTests, MemoryPersistedRecallGateTests (+3 more)

### Community 23 - "peer.py"
Cohesion: 0.10
Nodes (35): _active_session(), _checkpoint_action(), Validate the exact classifier digests embedded in a peer artifact., validate_peer_classification_projection(), _declared_handoff_assignment_id(), _derive_peer_insights(), _event(), _handoff_items() (+27 more)

### Community 24 - "expect_object"
Cohesion: 0.11
Nodes (57): expect_enum(), expect_object(), expect_shell_safe_argument(), expect_string_list(), Reject strings that execute or escape when a downstream CLI uses double quotes., Any, Model capability blocks and physical-agent assignment validation., validate_agent_assignments() (+49 more)

### Community 25 - "commands.py"
Cohesion: 0.12
Nodes (46): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), dispatch() (+38 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.14
Nodes (24): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+16 more)

### Community 28 - "expect_stable_id"
Cohesion: 0.17
Nodes (26): expect_stable_id(), Any, Structured QA, product, environment, and provider blockers., Validate blocker domains without conflating product and harness failures., validate_blockers(), _action(), build_orchestration_summary(), derive_orchestration_verdicts() (+18 more)

### Community 29 - "read_json"
Cohesion: 0.13
Nodes (41): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+33 more)

### Community 30 - "archive-plan.cjs"
Cohesion: 0.13
Nodes (24): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+16 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.15
Nodes (24): adjacency(), edgeCost(), edgeKey(), edgeType(), EVIDENCE_TYPE_PRIORITY, formatBytes(), formatGithubRef(), formatRoute() (+16 more)

### Community 33 - "validate_orchestration_state"
Cohesion: 0.14
Nodes (26): complete_browser_call(), Any, Close the current call and bind the result to its fenced executor., _seal_state(), Any, Validate the complete ownership/call/lineage state consumed by the reducer., _validate_call_executor_bindings(), validate_orchestration_state() (+18 more)

### Community 34 - "planning/templates.py"
Cohesion: 0.19
Nodes (14): build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document., build_intake_template(), Return a sealed, author-editable intake starting shape., build_plan_template(), Any (+6 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "core.py"
Cohesion: 0.06
Nodes (69): canonical_ticket_target(), derive_checkpoint_disposition(), derive_disposition(), evidence_dimension(), expect_id_list(), finding_key(), Any, Shared constants, deterministic serialization, and validation primitives. (+61 more)

### Community 37 - "scripts"
Cohesion: 0.09
Nodes (22): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+14 more)

### Community 38 - "expect_keys"
Cohesion: 0.11
Nodes (78): datetime, canonical_text(), expect_digest(), expect_int(), expect_keys(), verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation. (+70 more)

### Community 39 - "run_next_delivery.py"
Cohesion: 0.30
Nodes (19): build_scan_plan(), Any, command_action(), input_action(), ledger_flags(), _load_review_selection(), Any, Authority (+11 more)

### Community 40 - "check.cjs"
Cohesion: 0.15
Nodes (20): fromArgs(), fs, { key: githubRefKey }, { loadPolicy, policyProblems }, main(), path, { repoRoot, walk, slash, digest, hasSymlinkComponent }, { spawnSync } (+12 more)

### Community 41 - "cli/__init__.py"
Cohesion: 0.22
Nodes (18): ArgumentParser, main(), print_json(), Any, Stable command-line entry points., _add_action_authority_arguments(), _add_action_parsers(), add_common_input() (+10 more)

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
Nodes (17): @commitlint/cli, dotenv, devDependencies, @commitlint/cli, dotenv, semantic-release, @semantic-release/commit-analyzer, @semantic-release/github (+9 more)

### Community 46 - "learning_identity.py"
Cohesion: 0.26
Nodes (14): build_learning_trace(), build_persisted_learning_trace(), _fixed_target(), load_persisted_mapper_validation(), project_target_agents(), Any, Roster-bound target identity projections for observable learning., Build cross-role source-to-evidence rows from persisted receipts. (+6 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.19
Nodes (6): BaseHTTPRequestHandler, FixtureHandler, node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "seal_artifact"
Cohesion: 0.25
Nodes (13): seal_artifact(), diagnose_memory(), Produce sealed, actionable health for project and optional run memory., MemoryDoctorAuthorityV2Tests, _approval(), _invoke(), MemoryReviewCliV2Tests, Any (+5 more)

### Community 50 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 51 - "learning_plan"
Cohesion: 0.26
Nodes (7): ConsoleLearningV2Tests, observations(), selection(), learning_plan(), learning_session(), peer_authority(), PeerLearningV2Tests

### Community 52 - "test_observations_action_handoff.py"
Cohesion: 0.06
Nodes (64): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_log() (+56 more)

### Community 53 - "validate_memory_artifact"
Cohesion: 0.09
Nodes (46): Validate exactly one canonical public memory artifact kind., validate_memory_artifact(), _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition. (+38 more)

### Community 55 - "qa_harness.py"
Cohesion: 0.08
Nodes (30): cms_plan_fixture(), cms_publish_trace_fixture(), remediation_plan_fixture(), AuthorityHandoffs, bind_handoffs_to_packets_fixture(), capture_index_fixture(), checkpoint_result_fixture(), _handoff_binding() (+22 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 58 - "run_cli"
Cohesion: 0.06
Nodes (38): attachment_lease_input_path(), Path, Project the canonical append-only input path for the next live-tab probe., attachment_lease_observation(), bootstrap_decision(), bootstrap_decision_for_setup(), bootstrap_observation(), Shared exact browser-bootstrap observations for v10 CLI tests. (+30 more)

### Community 59 - "HarnessError"
Cohesion: 0.31
Nodes (19): Exception, HarnessError, Expected command failure with a stable machine-readable code., _check(), _console_authority(), diagnose_retention(), _exists(), _output_state() (+11 more)

### Community 60 - "memory_commands.py"
Cohesion: 0.10
Nodes (51): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_candidates(), _memory_doctor(), _memory_enable() (+43 more)

### Community 61 - "_completed_authority"
Cohesion: 0.20
Nodes (10): build_memory_feedback(), Derive every feedback field from persisted delivery and run authority., _lead_only_authority(), _completed_authority(), _match(), MemoryPacketDeliveryV2Tests, _plan(), Any (+2 more)

### Community 63 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.18
Nodes (25): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+17 more)

### Community 66 - "console.py"
Cohesion: 0.20
Nodes (22): _active_session(), _annotation(), build_console_annotations(), _candidate_records(), _derive_console_annotations(), _exact_known_noise(), _payload(), Any (+14 more)

### Community 67 - "run_next_authority.py"
Cohesion: 0.25
Nodes (21): build_peer_insights(), Build one sealed peer projection for an unstarted later-wave assignment., attachment_lease_receipt_path(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer(), handoffs_by_assignment() (+13 more)

### Community 68 - "refresh_plan_intake"
Cohesion: 0.04
Nodes (9): _bind_workflow_sources(), Bind workflow source descriptors into the sealed intake authority., Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), HarnessContractFinalizationTests, HarnessContractTests, LeadTakeoverHandoffTests, Execute the exact queue in one Lead-first degraded lineage. (+1 more)

### Community 69 - "run_next_preplan.py"
Cohesion: 0.37
Nodes (14): validate_mapper_plan_result(), _intake_required(), _load_mapper_packet(), _load_mapper_recall(), _mapper_generation_required(), _mapper_result_required(), _mapper_validation_argv(), _mapper_validation_required() (+6 more)

### Community 74 - "configuration.py"
Cohesion: 0.18
Nodes (29): build_learning_session(), build_memory_configuration(), build_memory_review_queue(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration() (+21 more)

### Community 76 - "ticket_action.py"
Cohesion: 0.17
Nodes (19): build_remediation_plan(), Validate an optional review/selection pair against current write authority., Resolve one canonical provider/remediation action from a validated selection., Reject provider filing unless FILE or FIX is selected under current authority., selected_action_for_tracking(), validate_action_authority(), validate_ticket_action_authorization(), build_ticket_action() (+11 more)

### Community 77 - "finalize_run"
Cohesion: 0.20
Nodes (14): _derive_outcome(), finalize_run(), Any, Path, _summarize_coverage(), _summarize_tickets_findings_cleanup(), derive_independent_verdicts(), Any (+6 more)

### Community 78 - "test_orchestration_contract.py"
Cohesion: 0.06
Nodes (35): Validate the pre-call sidecar and reject unfenced operational calls., Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_before(), validate_browser_call_sidecars(), Any, Validate the global claim chain and return historical/current claim state., _require_binding(), _transition_claim() (+27 more)

### Community 79 - "load_mapper_packet_authority"
Cohesion: 0.20
Nodes (18): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate Maya's result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), build_mapper_validation_receipt() (+10 more)

### Community 81 - "test_learning_trace_roles.py"
Cohesion: 0.37
Nodes (7): CrossRoleLearningProjectionTests, _discovery(), _mapper_intake(), MapperMemoryReceiptTests, _packet_with_records(), Path, _result()

### Community 82 - "finalize_memory_learning_summary"
Cohesion: 0.18
Nodes (12): finalize_memory_learning_summary(), _guarded_review_reason_codes(), Project review gates from typed provenance, never execution volume., Close learning from executable run state, never narrative claims., promotion_basis_requires_review(), Any, Deterministic guarded-hybrid candidate promotion classifications., Return every workflow fact source as one canonical, duplicate-free set. (+4 more)

### Community 83 - "._claim"
Cohesion: 0.50
Nodes (3): learning_session(), OrchestrationKnowledgeGateCliTests, Path

### Community 86 - "orchestration/__init__.py"
Cohesion: 0.06
Nodes (74): build_assignment_identity(), Require an exact, unambiguous logical identity from the fixed roster., Project a unique task identity for one fixed-roster assignment slot., Require an exact fixed-roster identity and deterministic task slot label., validate_agent_identity(), validate_assignment_identity(), bind_browser_session_alias(), Any (+66 more)

### Community 87 - "document_digest"
Cohesion: 0.06
Nodes (75): canonical_json(), digest(), document_digest(), project_memory_delivery(), Project one assignment's compact, binding-aware memory envelope., _assignment_for_case(), derive_memory_effects(), _execution_queue() (+67 more)

### Community 89 - "agent_summary.py"
Cohesion: 0.36
Nodes (8): _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents(), blocking_intake_questions(), Return deterministic open-question gates for routing and reporting.

### Community 91 - "finalization_learning.py"
Cohesion: 0.16
Nodes (27): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+19 more)

### Community 92 - "test_run_next_delivery_tail.py"
Cohesion: 0.44
Nodes (8): _failed_handoff(), _fixed_handoff(), _ledger(), Path, _run_directory(), RunNextDeliveryTailTests, _selection(), _ticket_results()

### Community 93 - "merge_run"
Cohesion: 0.70
Nodes (5): _merge_handoff_content(), merge_run(), _probable_duplicates(), Any, _validate_triage()

### Community 94 - "candidates.py"
Cohesion: 0.28
Nodes (22): _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates(), _finding_is_promotable() (+14 more)

### Community 95 - "manifest_build.py"
Cohesion: 0.08
Nodes (44): cms_legacy_finding_identity(), tracking_key(), _attachments(), build_manifest(), _build_manifest_entry(), _decision_card(), _draft_match_gate(), _draft_ticket_operation() (+36 more)

### Community 97 - "doctor.py"
Cohesion: 0.52
Nodes (11): _canonical_read(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state(), _presence(), Any, Path (+3 more)

### Community 98 - "run_finalization_artifacts.py"
Cohesion: 0.23
Nodes (22): build_memory_plan_impact(), _memory_ids(), Any, Project one plan selection into a compact deterministic lineage artifact., _artifact_path(), _encoded_json(), _fresh_evidence(), load_finalization_delivery() (+14 more)

### Community 108 - "run_next_bootstrap.py"
Cohesion: 0.42
Nodes (8): orchestration_start_action(), _preflight_command(), _present(), Any, Path, Deterministic pre-orchestration bootstrap actions for ``run-next``., Return the one exact setup, preflight, or initialization action., _setup_input_action()

## Knowledge Gaps
- **124 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+119 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `lifecycle.py`, `feedback.py`, `run_next.py`, `feedback_comparison.py`, `validation.py`, `expect_string`, `storage.py`, `run_next_remediation.py`, `attachment_lease.py`, `orchestration_commands.py`, `peer.py`, `expect_object`, `commands.py`, `expect_stable_id`, `read_json`, `validate_orchestration_state`, `core.py`, `expect_keys`, `run_next_delivery.py`, `test_observations_action_handoff.py`, `validate_memory_artifact`, `HarnessError`, `console.py`, `run_next_authority.py`, `run_next_preplan.py`, `ticket_action.py`, `test_orchestration_contract.py`, `load_mapper_packet_authority`, `finalize_memory_learning_summary`, `orchestration/__init__.py`, `document_digest`, `candidates.py`, `manifest_build.py`, `doctor.py`, `run_next_bootstrap.py`?**
  _High betweenness centrality (0.104) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `materialize_completed_run`, `lifecycle.py`, `write_json`, `feedback_comparison.py`, `merge_run_fixture`, `build_agent_identity`, `test_memory_cli.py`, `validate_orchestration_state`, `learning_plan`, `qa_harness.py`, `run_cli`, `_completed_authority`, `learning_loop_e2e_fixtures.py`, `refresh_plan_intake`, `._authority`, `test_learning_trace_roles.py`, `CmsCatalogAndPlanTests`, `ExecutionQueueAdversarialTests`, `test_run_next_delivery_tail.py`, `.initialize`?**
  _High betweenness centrality (0.064) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `lifecycle.py`, `feedback.py`, `write_json`, `validation.py`, `expect_string`, `run_next_remediation.py`, `build_agent_identity`, `fail`, `orchestration_commands.py`, `MemoryStore`, `._prepared`, `commands.py`, `read_json`, `planning/templates.py`, `core.py`, `expect_keys`, `run_next_delivery.py`, `cli/__init__.py`, `learning_identity.py`, `seal_artifact`, `test_observations_action_handoff.py`, `validate_memory_artifact`, `run_cli`, `memory_commands.py`, `run_next_authority.py`, `configuration.py`, `test_orchestration_contract.py`, `load_mapper_packet_authority`, `document_digest`, `finalization_learning.py`, `merge_run`, `doctor.py`, `run_finalization_artifacts.py`, `.initialize`?**
  _High betweenness centrality (0.063) - this node is a cross-community bridge._
- **Are the 20 inferred relationships involving `HarnessError` (e.g. with `BrowserBootstrapCliTests` and `BrowserBootstrapContractTests`) actually correct?**
  _`HarnessError` has 20 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _124 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `materialize_completed_run` be split into smaller, more focused modules?**
  _Cohesion score 0.1461794019933555 - nodes in this community are weakly interconnected._
- **Should `lifecycle.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09519230769230769 - nodes in this community are weakly interconnected._