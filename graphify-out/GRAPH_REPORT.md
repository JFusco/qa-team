# Graph Report - qa-team  (2026-09-16)

## Corpus Check
- 321 files · ~299,212 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4174 nodes · 19158 edges · 136 communities (116 shown, 20 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 513 edges (avg confidence: 0.64)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `ad76c56b`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- lifecycle.py
- materialize_completed_run
- test_jira_attachments.py
- write_json
- expect_enum
- scan_fixture
- verify_artifact_seal
- plan_fixture
- SetupScriptTests
- validate_plan
- render_ticket
- cli/__init__.py
- catalog.py
- start_browser_call
- on-merge-sync.cjs
- ModelRoutingContractTests
- worker_turn.py
- audit-plan-candidates.cjs
- playwright_capture.mjs
- expect_stable_id
- seal_artifact
- refresh_plan_intake
- HarnessError
- expect_object
- learning_commands.py
- plans.cjs
- wiki-graph.cjs
- test_performance_telemetry.py
- test_orchestration_contract.py
- archive-plan.cjs
- viewer.js
- routing.cjs
- MemoryStore
- browser_state_commands.py
- common.cjs
- core.py
- scripts
- performance.py
- candidates.py
- check.cjs
- github_attachments.py
- test_harness_architecture.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- expect_keys
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- finalization.py
- test_jira_api_upload.py
- storage.py
- build_parser
- run_finalization_artifacts.py
- RetestCaptureBindingTests
- expect_id_list
- setup.sh
- package.json
- JiraUploadRecoveryTests
- benchmark.py
- validate_orchestration_state
- enable_learning_workspace
- DeliveryGateTests
- run_cli
- routing.js
- validate_package
- learning_loop_e2e_fixtures.py
- playwright_host.mjs
- test_peer_learning_v2.py
- ledger.py
- memory_commands.py
- execution/__init__.py
- action_review.py
- configuration.py
- ._authority
- manifest_build.py
- lineage.py
- fail
- feedback_comparison.py
- authority.py
- document_digest
- schedule_ready_assignments
- orchestration_commands.py
- doctor_retention.py
- ActionSelectionRemediationTests
- BrowserCapabilityCache
- dates.cjs
- ._prepared
- doctor.py
- MemorySanitizationCacheTests
- .test_supported_cli_builds_claim_call_release_and_handoff_lineage
- FixtureHandler
- build_agent_identity
- report_context.py
- @commitlint/cli
- OrchestrationStore
- intake.py
- MidQueueFixture
- persistence.py
- learning_identity.py
- semantic-release
- @semantic-release/npm
- build_result_handoff
- MemoryArtifactContractTests
- peer_classification.py
- record_performance_span
- RunNextAdvanceTests
- host_executor.py
- memory_run_finalization_fixtures.py
- cms_plan_fixture
- summary.py
- timestamp_value
- RunNextTailContractTests
- jira.py
- Any
- GitHubScreenshotsTests
- SecretScanCacheTests
- validate_run_next_batch
- IntakeContractTests
- Exception
- Path
- run_next.py
- Namespace
- test_observations_action_handoff.py
- rendering.py
- compile_reuse_input
- Q: How should the GitHub issue creator and Jira ticket creator be generalized for global use without QA Team, CEC, handoff, or screenshot coupling?
- canonical_json
- peer.py
- CaptureLocatorBindingTests
- expect_list
- Q: Adversarially review the canonical GitHub issue creator implementation before commit, push, PR, and merge.
- Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?
- @playwright/test
- Q: Where should the GitHub issue creator be canonicalized and which QA Team validation and delivery contracts must it align with?

## God Nodes (most connected - your core abstractions)
1. `fail()` - 614 edges
2. `expect_object()` - 394 edges
3. `expect_keys()` - 296 edges
4. `expect_stable_id()` - 291 edges
5. `HarnessError` - 273 edges
6. `document_digest()` - 234 edges
7. `expect_string()` - 212 edges
8. `canonical_json()` - 211 edges
9. `seal_artifact()` - 210 edges
10. `expect_enum()` - 209 edges

## Surprising Connections (you probably didn't know these)
- `JiraUploadRecoveryTests` --uses--> `JiraApiError`  [INFERRED]
  scripts/tests/unit/test_jira_api_upload.py → scripts/qa_harness_lib/tickets/jira_attachment_api.py
- `JiraUploadRecoveryTests` --uses--> `NoRedirect`  [INFERRED]
  scripts/tests/unit/test_jira_api_upload.py → scripts/qa_harness_lib/tickets/jira_attachment_api.py
- `JiraUploadRecoveryTests` --uses--> `JiraApi`  [INFERRED]
  scripts/tests/unit/test_jira_api_upload.py → scripts/qa_harness_lib/tickets/jira_attachment_api.py
- `materialized_action()` --calls--> `action_selection_fixture()`  [INFERRED]
  scripts/tests/unit/test_jira_attachments.py → scripts/tests/unit/harness_ticket_fixtures.py
- `attach()` --indirect_call--> `candidate()`  [INFERRED]
  scripts/playwright_host.mjs → scripts/wiki/lib/plans.cjs

## Import Cycles
- None detected.

## Communities (136 total, 20 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.12
Nodes (57): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _decision_queue(), _developer_action_review() (+49 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.14
Nodes (38): _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session(), _persist_immutable() (+30 more)

### Community 2 - "materialize_completed_run"
Cohesion: 0.15
Nodes (22): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation. (+14 more)

### Community 3 - "test_jira_attachments.py"
Cohesion: 0.09
Nodes (29): Ticket targets, validation, rendering, and tracking internals., attachment_name(), evidence_description(), main(), Any, Path, No match permits an initial upload; an uncertain upload always requires a new…, Append deterministic filename/caption bullets without changing other rich nodes. (+21 more)

### Community 4 - "write_json"
Cohesion: 0.10
Nodes (27): Real Lead CDP fallback: compiled intent through executed browser proof and…, console_observations_fixture(), ConsoleObservationContractTests, KnownConsoleNoiseLifecycleTests, Path, MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake() (+19 more)

### Community 5 - "expect_enum"
Cohesion: 0.08
Nodes (53): expect_enum(), Require an exact, unambiguous logical identity from the fixed roster., Require an exact fixed-roster identity and deterministic task slot label., validate_agent_identity(), validate_assignment_identity(), _assignment_map(), _build_lease(), _current_context() (+45 more)

### Community 6 - "scan_fixture"
Cohesion: 0.05
Nodes (4): scan_fixture(), HarnessContractTests, HarnessMergeTicketingTests, HarnessTicketProviderTests

### Community 7 - "verify_artifact_seal"
Cohesion: 0.08
Nodes (77): canonical_text(), expect_digest(), verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., _validate_candidates(), validate_case_selector(), validate_console_observations() (+69 more)

### Community 8 - "plan_fixture"
Cohesion: 0.05
Nodes (37): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, _bind_workflow_sources(), cms_publish_trace_fixture(), plan_fixture(), Bind workflow source descriptors into the sealed intake authority., Overwrite fixture knowledge edges with the harness risk/scope projection. (+29 more)

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "validate_plan"
Cohesion: 0.16
Nodes (30): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+22 more)

### Community 11 - "render_ticket"
Cohesion: 0.15
Nodes (26): jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract., descendants(), JiraFormattingTests, Verify deterministic rich-text structure, fact preservation and shared delivery., Any (+18 more)

### Community 12 - "cli/__init__.py"
Cohesion: 0.21
Nodes (16): advance_run(), _local_arguments(), Any, Path, Amortize CLI startup across canonical, local Lead bookkeeping commands. Every…, Allow only native-emitted local commands, with all paths in this run., dispatch(), main() (+8 more)

### Community 13 - "catalog.py"
Cohesion: 0.14
Nodes (34): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+26 more)

### Community 14 - "start_browser_call"
Cohesion: 0.12
Nodes (17): can_start_unbound_lead_claim(), is_unbound_lead_execution(), Any, Eligibility for serialized Lead execution using attachment leases only., Exclude durable bindings and any specialist execution or takeover history., Only a fresh reserved assignment may enter the lease-only path., advance_browser_claim(), Any (+9 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "ModelRoutingContractTests"
Cohesion: 0.21
Nodes (3): capability_block(), escalate_first_assignment(), ModelRoutingContractTests

### Community 17 - "worker_turn.py"
Cohesion: 0.08
Nodes (32): Barrier, BrowserBindingStore, Immutable, non-secret materialization of provider binding receipts., seal_browser_binding_attestation(), validate_browser_binding_records(), Any, datetime, Concrete assignment-local worker turns over the external browser runtime. (+24 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "expect_stable_id"
Cohesion: 0.14
Nodes (30): _validate_cohort(), _validate_pair(), expect_stable_id(), bind_browser_session_alias(), Any, Canonical executor-local browser alias binding., Append one proven executor-local alias to a stable browser identity., Any (+22 more)

### Community 21 - "seal_artifact"
Cohesion: 0.07
Nodes (64): Stable schema, status, routing, and safety constants., seal_artifact(), append_browser_attachment_lease(), attachment_lease_status(), Return missing, expired, or current for the active claim's latest lease., Seal a state update after a fresh exact live-tab attachment probe., Bind successful attach/create proof to setup coordinates and roster authority., Validate and rederive a sealed bootstrap decision. (+56 more)

### Community 22 - "refresh_plan_intake"
Cohesion: 0.09
Nodes (6): Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), HarnessContractFinalizationTests, LeadTakeoverHandoffTests, Execute the exact queue in one Lead-first degraded lineage., Build one ordinary specialist segment from the compiled queue.

### Community 23 - "HarnessError"
Cohesion: 0.14
Nodes (32): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+24 more)

### Community 24 - "expect_object"
Cohesion: 0.15
Nodes (44): canonical_ticket_target(), expect_object(), expect_shell_safe_argument(), expect_string(), expect_string_list(), Any, Reject strings that execute or escape when a downstream CLI uses double quotes., summarize_checkpoints() (+36 more)

### Community 25 - "learning_commands.py"
Cohesion: 0.10
Nodes (49): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+41 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.14
Nodes (24): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+16 more)

### Community 28 - "test_performance_telemetry.py"
Cohesion: 0.17
Nodes (13): build_performance_span(), measure_performance_span(), Build a completed span whose duration comes only from a monotonic clock., Measure and persist a complete span while preserving caller exceptions., benchmark_plan(), benchmark_spans(), multi_role_spans(), pair_fixture() (+5 more)

### Community 29 - "test_orchestration_contract.py"
Cohesion: 0.08
Nodes (18): Validate the pre-call sidecar and reject unfenced operational calls., Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_before(), validate_browser_call_sidecars(), Validate the global claim chain and return historical/current claim state., validate_claim_history(), Enforce one assignment, handoff tip, and cleanup identity per lineage., Enforce one same-worker access probe, then freshly claimed Lead takeover. The… (+10 more)

### Community 30 - "archive-plan.cjs"
Cohesion: 0.13
Nodes (24): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+16 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.15
Nodes (24): adjacency(), edgeCost(), edgeKey(), edgeType(), EVIDENCE_TYPE_PRIORITY, formatBytes(), formatGithubRef(), formatRoute() (+16 more)

### Community 33 - "MemoryStore"
Cohesion: 0.16
Nodes (12): init_memory_store(), MemoryStore, Any, Path, PathLike, One JSON catalog authority with CAS-safe writes and promotion history., Persist every distinct receipt as immutable source-keyed history., Read catalog and immutable promotion history under one lock. (+4 more)

### Community 34 - "browser_state_commands.py"
Cohesion: 0.25
Nodes (25): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+17 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "core.py"
Cohesion: 0.08
Nodes (60): Validate a benchmark design without granting it QA authority., validate_performance_benchmark_plan(), Validation-only CLI command handling., expect_bool(), expect_int(), expect_url(), has_secret(), Shared constants, deterministic serialization, and validation primitives. (+52 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+18 more)

### Community 38 - "performance.py"
Cohesion: 0.20
Nodes (26): _assignment_concurrency(), _coordination_rates(), _critical_path(), _delegation_wait(), _distribution(), _execution_mode(), _expect_number(), _expect_rfc3339() (+18 more)

### Community 39 - "candidates.py"
Cohesion: 0.06
Nodes (65): _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates(), _finding_is_promotable() (+57 more)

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
Cohesion: 0.11
Nodes (19): dotenv, husky, devDependencies, dotenv, husky, @semantic-release/changelog, @semantic-release/commit-analyzer, @semantic-release/git (+11 more)

### Community 46 - "expect_keys"
Cohesion: 0.17
Nodes (29): expect_keys(), Validate one canonical expected or observed browser predicate/value., validate_action_observation(), validate_expectation_source(), _packet_probes(), Deterministic Mapper-memory delivery, probe, and receipt projections. Mapper…, Validate explicit probe execution against packet actions and fresh evidence., validate_mapper_memory_probe_results() (+21 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.32
Nodes (4): node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "finalization.py"
Cohesion: 0.12
Nodes (29): _derive_outcome(), finalize_run(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting., _summarize_coverage(), _summarize_remediation(), _summarize_tickets_findings_cleanup() (+21 more)

### Community 50 - "test_jira_api_upload.py"
Cohesion: 0.11
Nodes (24): Exception, Namespace, issue_destination(), JiraApi, JiraApiError, NoRedirect, numeric_id(), Any (+16 more)

### Community 51 - "storage.py"
Cohesion: 0.20
Nodes (19): build_reference_set_paths(), build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path, Version-neutral on-disk layout for QA run artifacts. (+11 more)

### Community 52 - "build_parser"
Cohesion: 0.32
Nodes (17): ArgumentParser, _add_action_authority_arguments(), _add_action_parsers(), add_common_input(), _add_finalization_authority_arguments(), add_github_parsers(), add_jira_parsers(), _add_ledger_arguments() (+9 more)

### Community 53 - "run_finalization_artifacts.py"
Cohesion: 0.09
Nodes (57): console_authority_digest(), Bind the complete validated console source/annotation pair set., _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition. (+49 more)

### Community 55 - "expect_id_list"
Cohesion: 0.09
Nodes (41): derive_checkpoint_disposition(), expect_id_list(), execution_proof_index(), Any, Exact browser-result projections consumed by specialist handoffs., Validate one lossless projection of a persisted compiled-action result., Index one validated proof by planned checkpoint and executable case., Require a checkpoint to equal its ordered persisted browser results. (+33 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 59 - "benchmark.py"
Cohesion: 0.29
Nodes (17): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+9 more)

### Community 60 - "validate_orchestration_state"
Cohesion: 0.13
Nodes (32): _deferred_recovery_assignment_ids(), Any, Private cross-artifact checks used by the orchestration state contract., Return assignments whose lane proves recovery/fallback is in flight., _validate_binding_lane_authority(), _validate_call_executor_bindings(), _validate_call_run_authority(), _validate_claim_assignment_authority() (+24 more)

### Community 61 - "enable_learning_workspace"
Cohesion: 0.18
Nodes (14): cli_json_bytes(), enable_learning_workspace(), initialize_run_for_plan(), MemoryCliSurfaceTests, Any, Path, read_physical_packets(), _agent_packets() (+6 more)

### Community 62 - "DeliveryGateTests"
Cohesion: 0.17
Nodes (8): collect(), layer(), main(), Path, Partition one stable flat suite without overlap or omission., shard(), DeliveryGateTests, TestSuite

### Community 63 - "run_cli"
Cohesion: 0.05
Nodes (80): seal_browser_binding_revocation(), attachment_lease_observation(), attest_fixture_browser_binding(), bootstrap_decision(), bootstrap_decision_for_setup(), bootstrap_observation(), browser_binding_attestation(), browser_binding_revocation() (+72 more)

### Community 65 - "validate_package"
Cohesion: 0.22
Nodes (12): Path, SkillPackageValidationTests, frontmatter(), main(), openai_interface(), Path, qualify(), Return structural errors and warnings for one skill package. (+4 more)

### Community 66 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.18
Nodes (26): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+18 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.24
Nodes (12): allowedOrigins, attach(), { chromium }, consoleEvents, execute(), identity(), inScope(), lines (+4 more)

### Community 68 - "test_peer_learning_v2.py"
Cohesion: 0.26
Nodes (7): ConsoleLearningV2Tests, observations(), selection(), learning_plan(), learning_session(), peer_authority(), PeerLearningV2Tests

### Community 69 - "ledger.py"
Cohesion: 0.10
Nodes (37): derive_disposition(), evidence_dimension(), unique_sorted(), AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., _merge_coverage(), _merge_findings(), _merge_handoff_content() (+29 more)

### Community 70 - "memory_commands.py"
Cohesion: 0.12
Nodes (43): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor() (+35 more)

### Community 72 - "action_review.py"
Cohesion: 0.13
Nodes (31): build_action_selection_from_input(), build_developer_action_review(), build_intake_action_selection(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build a digest-bound board whose typed selections cannot drift. (+23 more)

### Community 74 - "configuration.py"
Cohesion: 0.18
Nodes (29): build_learning_session(), build_memory_configuration(), build_memory_review_queue(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration() (+21 more)

### Community 76 - "manifest_build.py"
Cohesion: 0.21
Nodes (22): cms_legacy_finding_identity(), finding_key(), required_provider_fields(), tracking_key(), build_scan_plan(), Any, Deterministic tracker duplicate-scan planning., finding_screenshots() (+14 more)

### Community 77 - "lineage.py"
Cohesion: 0.15
Nodes (18): Any, Validation of canonical ledger source and takeover attribution., Validate packet assignment separately from the actual handoff executor., validate_ledger_sources(), Any, Observed Lead runtime provenance, independent of specialist routing policy., Retain reported host values, or explicit ``unreported`` for unavailable fields.…, validate_lead_runtime_provenance() (+10 more)

### Community 78 - "fail"
Cohesion: 0.10
Nodes (51): fail(), canonical_http_origin(), CaptureTargetBinding, Any, Path, Playwright capture, evidence, and finding identity validation., Exact build and origin authority for one capture phase., Return a deterministic http(s) origin or fail closed. (+43 more)

### Community 79 - "feedback_comparison.py"
Cohesion: 0.15
Nodes (32): _assignment_for_case(), derive_memory_effects(), _execution_queue(), memory_effect_for_binding(), Any, Derive the only currently supported specialist plan effect. Delivery alone…, _record_payload(), _binding_action_results() (+24 more)

### Community 80 - "authority.py"
Cohesion: 0.21
Nodes (15): load_ticket_action_authority(), Canonical authority loading and retest-path resolution for the CLI., Resolve required current-authority approval for one provider write., Project one validated selection into its tracking-key action map., selected_actions_by_tracking(), build_ticket_action(), _effective_provider_operation(), _provider_payload() (+7 more)

### Community 81 - "document_digest"
Cohesion: 0.10
Nodes (43): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), document_digest() (+35 more)

### Community 82 - "schedule_ready_assignments"
Cohesion: 0.21
Nodes (13): _allocation_map(), derive_assignment_execution_modes(), derive_specialist_capacity(), Any, Global-CAS scheduling for deterministic, conflict-free assignment lanes., Reserve one deterministic maximal independent set in a snapshot copy. The…, Derive a mode independently for every pending assignment. A retained bootstrap…, Return the sealed effective specialist capacity for this bootstrap. The current… (+5 more)

### Community 83 - "orchestration_commands.py"
Cohesion: 0.22
Nodes (24): agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run() (+16 more)

### Community 84 - "doctor_retention.py"
Cohesion: 0.43
Nodes (16): _check(), _console_authority(), diagnose_retention(), _exists(), _output_state(), Any, Path, Artifact-derived retention and review state for ``memory-doctor``. (+8 more)

### Community 86 - "BrowserCapabilityCache"
Cohesion: 0.19
Nodes (8): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.…

### Community 87 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 88 - "._prepared"
Cohesion: 0.11
Nodes (15): ExecutionProofPromotionTests, MemoryDoctorAuthorityV2Tests, MemoryPersistedRecallGateTests, Path, _read(), _approval(), _invoke(), MemoryReviewCliV2Tests (+7 more)

### Community 89 - "doctor.py"
Cohesion: 0.33
Nodes (16): load_console_authorities(), Path, Load exact run-local console pairs, returning the first missing source., _canonical_read(), diagnose_memory(), _doctor_check(), _encoded_json(), _feedback_state() (+8 more)

### Community 91 - ".test_supported_cli_builds_claim_call_release_and_handoff_lineage"
Cohesion: 0.18
Nodes (7): attachment_lease_input_path(), Path, Project the canonical append-only input path for the next live-tab probe., CrossAgentBrowserIdentityCliTests, Path, OrchestrationCliPersistenceTests, Path

### Community 93 - "build_agent_identity"
Cohesion: 0.17
Nodes (16): build_agent_identity(), build_assignment_identity(), Project one logical harness actor from the fixed role-based roster., Project a unique task identity for one fixed-roster assignment slot., _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization. (+8 more)

### Community 94 - "report_context.py"
Cohesion: 0.29
Nodes (13): _action_item(), append_runtime_observation_action_board(), _observation_blocker(), Any, Final-report projection for runtime network observations., Place unresolved network work beside, but outside, FILE/FIX authority., Keep the exact, sanitized state needed to reproduce a network symptom., Require occurrence evidence plus exact finding identity/reproduction proof. (+5 more)

### Community 96 - "OrchestrationStore"
Cohesion: 0.13
Nodes (17): Event, Queue, OrchestrationStore, Any, Path, PathLike, Create generation-zero state exactly once under the mutation lock., Apply a global transition if the complete inspected snapshot is current. (+9 more)

### Community 97 - "intake.py"
Cohesion: 0.08
Nodes (38): build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document., Lead intake, planning, templates, and specialist routing., bind_intake(), blocking_intake_questions(), build_intake_template() (+30 more)

### Community 98 - "MidQueueFixture"
Cohesion: 0.25
Nodes (4): _orchestration_authority_fixture(), Build matching completed state, setup, and bootstrap observation., MidQueueFixture, LeadMidQueueFallbackTests

### Community 99 - "persistence.py"
Cohesion: 0.35
Nodes (11): browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path, Immutable persistence boundary for browser-call before/after sidecars., Return the canonical, lineage-scoped path for one call sidecar. (+3 more)

### Community 100 - "learning_identity.py"
Cohesion: 0.26
Nodes (14): build_learning_trace(), build_persisted_learning_trace(), _fixed_target(), load_persisted_mapper_validation(), project_target_agents(), Any, Roster-bound target identity projections for observable learning., Build cross-role source-to-evidence rows from persisted receipts. (+6 more)

### Community 103 - "build_result_handoff"
Cohesion: 0.11
Nodes (23): append_referral_coverage(), merge_referral_outcomes(), Any, Project accepted referral completion without hiding child coverage or cleanup., Parent findings already include child candidates through canonical merge., A required child's unresolved or noncritical result cannot become a pass., referral_gaps(), build_result_handoff() (+15 more)

### Community 105 - "peer_classification.py"
Cohesion: 0.36
Nodes (11): _checkpoint_action(), _classified_event(), _console_events(), _execution_evidence(), _network_events(), prepare_peer_classification_authority(), Any, Machine-classified console and network inputs for peer-wave learning. (+3 more)

### Community 106 - "record_performance_span"
Cohesion: 0.20
Nodes (17): _benchmark(), Any, Emit, CLI handlers for explicitly non-authoritative performance telemetry., _record_span(), _reuse_summary(), _summary(), load_performance_spans() (+9 more)

### Community 108 - "host_executor.py"
Cohesion: 0.06
Nodes (33): RuntimeError, author(), main(), Path, _load_skill_version(), Read the installable skill version from its single package authority., Path, reuse_summary() (+25 more)

### Community 109 - "memory_run_finalization_fixtures.py"
Cohesion: 0.33
Nodes (9): orchestration_state_fixture(), Reduce bound fixture handoffs through canonical risk-derived waves., canonical_delivery_authority(), finalize_prepared_run(), insert_record(), prepared_finalization_run(), Any, Path (+1 more)

### Community 110 - "cms_plan_fixture"
Cohesion: 0.17
Nodes (4): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, profile_plan()

### Community 111 - "summary.py"
Cohesion: 0.35
Nodes (11): _draft_next_action(), _next_action(), Any, Ticket publication result recording and Lead handoff summary., Return deterministic ticket counts and only selected incomplete work., record_ticket_result(), _summarize_finding(), summarize_ticket_completion() (+3 more)

### Community 112 - "timestamp_value"
Cohesion: 0.08
Nodes (50): Public constants for the browser-QA learning-loop v3 contract., _approval_map(), forget_memory(), inspect_memory(), _merged_record(), plan_memory_promotion(), promote_memory(), prune_memory() (+42 more)

### Community 114 - "jira.py"
Cohesion: 0.13
Nodes (22): field_format(), jira_issue_identity(), jira_readback_fields(), jira_required_fields(), jira_site(), _numeric_id(), parse_jira_url(), Any (+14 more)

### Community 115 - "Any"
Cohesion: 0.42
Nodes (3): Any, Path, PathLike

### Community 116 - "GitHubScreenshotsTests"
Cohesion: 0.15
Nodes (4): FakeGitHub, GitHubScreenshotsTests, Path, A saved remote model: writes replace local refs exactly as gh does.

### Community 118 - "validate_run_next_batch"
Cohesion: 0.26
Nodes (10): _action_order(), build_run_next_batch(), Any, Validate one exact run-next batch and every nested action., Wrap independently sealed actions in one deterministic public envelope., _snapshot_digest(), validate_run_next_batch(), action() (+2 more)

### Community 119 - "IntakeContractTests"
Cohesion: 0.27
Nodes (4): affected_targets(), install_open_intake(), intake_question(), IntakeContractTests

### Community 121 - "Path"
Cohesion: 0.49
Nodes (3): learning_session(), OrchestrationKnowledgeGateCliTests, Path

### Community 122 - "run_next.py"
Cohesion: 0.05
Nodes (138): is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., _advance_referrals(), _all_handoff_authority(), attachment_lease_receipt_path(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities() (+130 more)

### Community 124 - "test_observations_action_handoff.py"
Cohesion: 0.23
Nodes (15): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_log() (+7 more)

### Community 125 - "rendering.py"
Cohesion: 0.24
Nodes (16): Provider-independent draft readiness; delivery never controls QA results., display_json_value(), _fix_source(), md_bullets(), md_escape(), md_numbered(), Any, Provider-safe Markdown ticket rendering. (+8 more)

### Community 127 - "compile_reuse_input"
Cohesion: 0.22
Nodes (5): compile_reuse_input(), Bind exact path parameters; never rewrite selectors, assertions or effects., Resolve whole workflows or individual steps; leave all coverage untouched., _route_bind(), WorkflowReuseTests

### Community 128 - "Q: How should the GitHub issue creator and Jira ticket creator be generalized for global use without QA Team, CEC, handoff, or screenshot coupling?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: How should the GitHub issue creator and Jira ticket creator be generalized for global use without QA Team, CEC, handoff, or screenshot coupling?, Source Nodes

### Community 130 - "canonical_json"
Cohesion: 0.09
Nodes (38): canonical_json(), digest(), Validate exactly one canonical public memory artifact kind., _remember_validated_artifact(), validate_memory_artifact(), _active_session(), _annotation(), build_console_annotations() (+30 more)

### Community 131 - "peer.py"
Cohesion: 0.11
Nodes (32): _active_session(), build_peer_insights(), _checkpoint_action(), Validate the exact classifier digests embedded in a peer artifact., validate_peer_classification_projection(), _declared_handoff_assignment_id(), _derive_peer_insights(), _event() (+24 more)

### Community 133 - "expect_list"
Cohesion: 0.18
Nodes (26): expect_list(), memory_delivery_receipts_digest(), packet_rows(), Any, Deterministic specialist memory delivery projection and validation., Normalize the persisted specialist packet set without inventing rows., Validate one specialist's normalized, byte-bounded memory envelope., Bind the exact accepted specialist validation-receipt set. (+18 more)

### Community 136 - "Q: Adversarially review the canonical GitHub issue creator implementation before commit, push, PR, and merge."
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Adversarially review the canonical GitHub issue creator implementation before commit, push, PR, and merge., Source Nodes

### Community 138 - "Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?, Source Nodes

### Community 142 - "Q: Where should the GitHub issue creator be canonicalized and which QA Team validation and delivery contracts must it align with?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Where should the GitHub issue creator be canonicalized and which QA Team validation and delivery contracts must it align with?, Source Nodes

## Knowledge Gaps
- **146 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+141 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **20 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `lifecycle.py`, `canonical_json`, `peer.py`, `test_jira_attachments.py`, `expect_enum`, `expect_list`, `verify_artifact_seal`, `validate_plan`, `cli/__init__.py`, `catalog.py`, `start_browser_call`, `worker_turn.py`, `expect_stable_id`, `seal_artifact`, `HarnessError`, `expect_object`, `learning_commands.py`, `test_orchestration_contract.py`, `browser_state_commands.py`, `core.py`, `performance.py`, `candidates.py`, `github_attachments.py`, `expect_keys`, `finalization.py`, `storage.py`, `expect_id_list`, `benchmark.py`, `validate_orchestration_state`, `ledger.py`, `memory_commands.py`, `action_review.py`, `manifest_build.py`, `lineage.py`, `feedback_comparison.py`, `authority.py`, `document_digest`, `schedule_ready_assignments`, `orchestration_commands.py`, `doctor.py`, `report_context.py`, `intake.py`, `persistence.py`, `build_result_handoff`, `peer_classification.py`, `record_performance_span`, `host_executor.py`, `timestamp_value`, `jira.py`, `validate_run_next_batch`, `run_next.py`, `test_observations_action_handoff.py`, `compile_reuse_input`?**
  _High betweenness centrality (0.159) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `lifecycle.py`, `materialize_completed_run`, `canonical_json`, `write_json`, `CaptureLocatorBindingTests`, `scan_fixture`, `start_browser_call`, `ModelRoutingContractTests`, `refresh_plan_intake`, `candidates.py`, `github_attachments.py`, `PlaywrightCaptureTests`, `enable_learning_workspace`, `run_cli`, `learning_loop_e2e_fixtures.py`, `test_peer_learning_v2.py`, `ledger.py`, `._authority`, `feedback_comparison.py`, `.test_supported_cli_builds_claim_call_release_and_handoff_lineage`, `build_agent_identity`, `MemoryArtifactContractTests`, `host_executor.py`, `cms_plan_fixture`, `jira.py`, `GitHubScreenshotsTests`, `IntakeContractTests`, `run_next.py`, `compile_reuse_input`?**
  _High betweenness centrality (0.073) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `lifecycle.py`, `canonical_json`, `write_json`, `expect_enum`, `verify_artifact_seal`, `validate_plan`, `cli/__init__.py`, `worker_turn.py`, `seal_artifact`, `learning_commands.py`, `test_performance_telemetry.py`, `test_orchestration_contract.py`, `MemoryStore`, `core.py`, `candidates.py`, `github_attachments.py`, `finalization.py`, `run_finalization_artifacts.py`, `run_cli`, `ledger.py`, `memory_commands.py`, `action_review.py`, `configuration.py`, `manifest_build.py`, `fail`, `authority.py`, `document_digest`, `orchestration_commands.py`, `doctor_retention.py`, `BrowserCapabilityCache`, `._prepared`, `doctor.py`, `MemorySanitizationCacheTests`, `.test_supported_cli_builds_claim_call_release_and_handoff_lineage`, `build_agent_identity`, `OrchestrationStore`, `intake.py`, `learning_identity.py`, `build_result_handoff`, `host_executor.py`, `memory_run_finalization_fixtures.py`, `summary.py`, `timestamp_value`, `Any`, `validate_run_next_batch`, `run_next.py`, `test_observations_action_handoff.py`?**
  _High betweenness centrality (0.071) - this node is a cross-community bridge._
- **Are the 31 inferred relationships involving `HarnessError` (e.g. with `AssignmentCompilerTests` and `BrowserBindingContractTests`) actually correct?**
  _`HarnessError` has 31 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _146 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12039742840444184 - nodes in this community are weakly interconnected._
- **Should `lifecycle.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1391304347826087 - nodes in this community are weakly interconnected._