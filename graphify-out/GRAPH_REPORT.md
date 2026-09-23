# Graph Report - qa-team-86  (2026-09-22)

## Corpus Check
- 319 files · ~300,543 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4181 nodes · 19294 edges · 144 communities (124 shown, 20 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 519 edges (avg confidence: 0.64)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `8a932e17`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- lifecycle.py
- configuration.py
- stage_screenshots
- write_json
- qa_harness.py
- merge_run_fixture
- artifacts.py
- validate_plan
- SetupScriptTests
- run_next_remediation.py
- render_ticket
- cli/__init__.py
- execution/handoff.py
- HarnessContractTests
- on-merge-sync.cjs
- plan_fixture
- WorkerTurnController
- audit-plan-candidates.cjs
- playwright_capture.mjs
- browser.py
- seal_artifact
- expect_string
- browser_bindings.py
- expect_bool
- learning_commands.py
- plans.cjs
- wiki-graph.cjs
- test_performance_benchmark.py
- test_orchestration_contract.py
- archive-plan.cjs
- viewer.js
- routing.cjs
- fail
- browser_state_commands.py
- common.cjs
- console.py
- scripts
- performance.py
- storage.py
- check.cjs
- github_attachments.py
- test_harness_architecture.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- run_cli
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- has_secret
- JiraApi
- BrowserCapabilityCache
- build_parser
- run_finalization_artifacts.py
- RetestCaptureBindingTests
- test_performance_telemetry.py
- setup.sh
- package.json
- ledger.py
- benchmark.py
- validate_orchestration_state
- canonical_json
- DeliveryGateTests
- refresh_plan_intake
- routing.js
- validate_package
- finalization_learning.py
- playwright_host.mjs
- digest
- expect_digest
- memory_commands.py
- execution/__init__.py
- DeveloperActionTests
- materialize_completed_run
- ._authority
- manifest_build.py
- orchestration/workflow.py
- expect_object
- feedback.py
- core.py
- feedback_comparison.py
- orchestration_commands.py
- test_lead_cua_execution.py
- run_next_authority.py
- ActionSelectionRemediationTests
- learning_loop_e2e_fixtures.py
- run_next.py
- console_observations_fixture
- document_digest
- MemorySanitizationCacheTests
- dates.cjs
- expect_keys
- test_browser_bootstrap.py
- single_run_next_action
- HarnessError
- OrchestrationStore
- intake.py
- mapper_execution.py
- run_next_bootstrap.py
- run_next_delivery.py
- semantic-release
- @semantic-release/npm
- build_result_handoff
- JiraUploadRecoveryTests
- PlaywrightHostTests
- performance_commands.py
- RunNextAdvanceTests
- test_execution_simplification_e2e.py
- memory_run_finalization_fixtures.py
- cms_plan_fixture
- test_learning_trace_roles.py
- rendering.py
- finalization.py
- action_selection_fixture
- planning/templates.py
- GitHubScreenshotsTests
- SecretScanCacheTests
- run_next_batch.py
- doctor_retention.py
- ticket_action.py
- JiraScreenshotFilesTests
- run_next_execution.py
- compile_reuse_input
- test_observations_action_handoff.py
- persistence.py
- MidQueueFixture
- test_orchestration_cli.py
- test_jira_formatting.py
- test_jira_api_upload.py
- run_next_preplan.py
- MemoryArtifactContractTests
- CaptureLocatorBindingTests
- test_run_next_delivery_tail.py
- RuntimeError
- knowledge.py
- compile_plan_assignments
- materialize_cli_peer_run
- test_memory_learning_loop_e2e.py
- @commitlint/cli
- RunNextTailContractTests
- host_executor.py
- execution_templates.py
- @playwright/test

## God Nodes (most connected - your core abstractions)
1. `fail()` - 621 edges
2. `expect_object()` - 397 edges
3. `expect_keys()` - 299 edges
4. `expect_stable_id()` - 293 edges
5. `HarnessError` - 281 edges
6. `document_digest()` - 234 edges
7. `expect_string()` - 215 edges
8. `expect_enum()` - 213 edges
9. `seal_artifact()` - 212 edges
10. `canonical_json()` - 211 edges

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

## Communities (144 total, 20 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.15
Nodes (48): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), _execute_browser_queue() (+40 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.12
Nodes (45): _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session(), _persist_immutable() (+37 more)

### Community 2 - "configuration.py"
Cohesion: 0.14
Nodes (39): build_learning_session(), build_memory_configuration(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration(), memory_configuration_path(), memory_directory() (+31 more)

### Community 3 - "stage_screenshots"
Cohesion: 0.15
Nodes (23): Ticket targets, validation, rendering, and tracking internals., attachment_name(), evidence_description(), main(), Any, Path, No match permits an initial upload; an uncertain upload always requires a new…, Append deterministic filename/caption bullets without changing other rich nodes. (+15 more)

### Community 4 - "write_json"
Cohesion: 0.14
Nodes (21): MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), materialize_canonical_learning_run(), MemoryBindingTests, Any, Path, Complete one stable run after automatic plan recall and packet projection. (+13 more)

### Community 5 - "qa_harness.py"
Cohesion: 0.10
Nodes (27): cms_publish_trace_fixture(), remediation_plan_fixture(), bind_handoffs_to_packets_fixture(), capture_index_fixture(), checkpoint_result_fixture(), _handoff_binding(), handoff_fixture(), materialize_capture_index_files() (+19 more)

### Community 6 - "merge_run_fixture"
Cohesion: 0.05
Nodes (9): Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), merge_run_fixture(), validation_receipts_fixture(), scan_fixture(), HarnessContractFinalizationTests, HarnessMergeTicketingTests, HarnessSecurityFinalizationTests (+1 more)

### Community 7 - "artifacts.py"
Cohesion: 0.05
Nodes (82): canonical_text(), Strict run-sidecar and catalog artifact validation., _remember_validated_artifact(), validate_case_selector(), validate_console_observations(), _validate_outcome(), Public constants for the browser-QA learning-loop v3 contract., Deterministic specialist memory delivery projection and validation. (+74 more)

### Community 8 - "validate_plan"
Cohesion: 0.13
Nodes (43): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+35 more)

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "run_next_remediation.py"
Cohesion: 0.39
Nodes (18): _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target(), _pr_manifest_gate() (+10 more)

### Community 11 - "render_ticket"
Cohesion: 0.23
Nodes (20): _blocks(), document(), heading(), _inline(), items(), labeled_items(), main(), markdown() (+12 more)

### Community 12 - "cli/__init__.py"
Cohesion: 0.19
Nodes (18): advance_run(), _local_arguments(), Any, Path, Amortize CLI startup across canonical, local Lead bookkeeping commands. Every…, Allow only native-emitted local commands, with all paths in this run., dispatch(), main() (+10 more)

### Community 13 - "execution/handoff.py"
Cohesion: 0.09
Nodes (46): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+38 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "plan_fixture"
Cohesion: 0.10
Nodes (12): _bind_workflow_sources(), plan_fixture(), Bind workflow source descriptors into the sealed intake authority., affected_targets(), install_open_intake(), intake_question(), IntakeContractTests, capability_block() (+4 more)

### Community 17 - "WorkerTurnController"
Cohesion: 0.10
Nodes (21): Barrier, Any, Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., One durable browser binding used by an assignment-local action loop., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local. (+13 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "browser.py"
Cohesion: 0.15
Nodes (27): Any, Validate exact after/before binding and state-specific proof., validate_browser_call_after(), assess_authorized_intermediate(), _call_timestamp(), _claim_for_call(), _intermediate_mismatch_reason(), _origin() (+19 more)

### Community 21 - "seal_artifact"
Cohesion: 0.08
Nodes (49): Stable schema, status, routing, and safety constants., seal_artifact(), Close packet-compiled browser calls with fenced executor proof., Fenced specialist-to-Lead browser fallback transitions., Transfer a closed specialist interruption after revocation and Lead attach., transition_to_lead_fallback(), Deterministic browser ownership, recovery, and run orchestration contracts., assignment_lane_authority_digest() (+41 more)

### Community 22 - "expect_string"
Cohesion: 0.11
Nodes (49): expect_shell_safe_argument(), expect_string(), Reject strings that execute or escape when a downstream CLI uses double quotes., required_provider_fields(), validate_top(), _target_url(), _validate_report(), validate_attachment_receipts() (+41 more)

### Community 23 - "browser_bindings.py"
Cohesion: 0.12
Nodes (26): append_browser_binding_attestation(), append_browser_binding_revocation(), BrowserBindingStore, Any, datetime, Path, PathLike, Browser-binding attestations, revocations, and immutable receipt storage. (+18 more)

### Community 24 - "expect_bool"
Cohesion: 0.17
Nodes (23): expect_bool(), Run-wide, privacy-safe network anomaly capture and Lead reconciliation. The…, Bind a defect disposition to the exact occurrence and later ledger proof., _validate_finding_binding(), validate_network_occurrence(), _validate_observation_decision(), _validate_route(), Any (+15 more)

### Community 25 - "learning_commands.py"
Cohesion: 0.37
Nodes (18): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+10 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.14
Nodes (24): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+16 more)

### Community 28 - "test_performance_benchmark.py"
Cohesion: 0.36
Nodes (6): benchmark_plan(), benchmark_spans(), multi_role_spans(), pair_fixture(), PerformanceBenchmarkTests, single_role_spans()

### Community 29 - "test_orchestration_contract.py"
Cohesion: 0.06
Nodes (37): derive_independent_verdicts(), Any, Independent product, QA-orchestration, and completion verdict projection., Add one deterministic finalization blocker without weakening validation., Add deterministic finalization blockers without collapsing their domains., Project canonical ledger rows into the orchestration verdict reducer., with_orchestration_blocker(), with_orchestration_blockers() (+29 more)

### Community 30 - "archive-plan.cjs"
Cohesion: 0.13
Nodes (24): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+16 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.15
Nodes (24): adjacency(), edgeCost(), edgeKey(), edgeType(), EVIDENCE_TYPE_PRIORITY, formatBytes(), formatGithubRef(), formatRoute() (+16 more)

### Community 33 - "fail"
Cohesion: 0.17
Nodes (33): expect_url(), fail(), canonical_http_origin(), CaptureTargetBinding, Any, Path, Playwright capture, evidence, and finding identity validation., Exact build and origin authority for one capture phase. (+25 more)

### Community 34 - "browser_state_commands.py"
Cohesion: 0.32
Nodes (21): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+13 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "console.py"
Cohesion: 0.24
Nodes (15): _active_session(), _annotation(), build_console_annotations(), _candidate_records(), console_authority_digest(), _derive_console_annotations(), _exact_known_noise(), load_console_authorities() (+7 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+18 more)

### Community 38 - "performance.py"
Cohesion: 0.22
Nodes (23): _assignment_concurrency(), _coordination_rates(), _critical_path(), _delegation_wait(), _distribution(), _execution_mode(), _expect_number(), _observed_envelope() (+15 more)

### Community 39 - "storage.py"
Cohesion: 0.20
Nodes (18): build_reference_set_paths(), build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path, Version-neutral on-disk layout for QA run artifacts. (+10 more)

### Community 40 - "check.cjs"
Cohesion: 0.15
Nodes (20): fromArgs(), fs, { key: githubRefKey }, { loadPolicy, policyProblems }, main(), path, { repoRoot, walk, slash, digest, hasSymlinkComponent }, { spawnSync } (+12 more)

### Community 41 - "github_attachments.py"
Cohesion: 0.21
Nodes (20): append_screenshots(), image_receipts(), image_reference(), marker(), Any, Path, Exact GitHub screenshot references, staging, and saved-body receipts., saved_assets() (+12 more)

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

### Community 46 - "run_cli"
Cohesion: 0.10
Nodes (28): bootstrap_observation(), Path, finish_ux_assignment(), Execution helpers kept outside the bounded run-next test module., Validate the one JSON-line envelope emitted by the run-next CLI., validate_cli_run_next_batch(), _attestation(), BrowserBindingCliTests (+20 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.20
Nodes (6): BaseHTTPRequestHandler, FixtureHandler, node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "has_secret"
Cohesion: 0.10
Nodes (25): has_secret(), browser_capability_cache_key(), Runtime capability probing contract and disposable monotonic cache., Validate a non-authoritative, monotonic runtime capability cache row., Derive a cache key that cannot survive runtime or adapter replacement., validate_browser_capability_record(), _expect_rfc3339(), Validate telemetry without granting it authority over run behavior. (+17 more)

### Community 50 - "JiraApi"
Cohesion: 0.13
Nodes (13): issue_destination(), JiraApi, JiraApiError, NoRedirect, numeric_id(), Any, Exception, QA-owned Jira Cloud attachment client; credentials stay in environment and… (+5 more)

### Community 51 - "BrowserCapabilityCache"
Cohesion: 0.17
Nodes (9): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+1 more)

### Community 52 - "build_parser"
Cohesion: 0.32
Nodes (17): ArgumentParser, _add_action_authority_arguments(), _add_action_parsers(), add_common_input(), _add_finalization_authority_arguments(), add_github_parsers(), add_jira_parsers(), _add_ledger_arguments() (+9 more)

### Community 53 - "run_finalization_artifacts.py"
Cohesion: 0.17
Nodes (30): derive_memory_effects(), build_memory_plan_impact(), _memory_ids(), Any, Project one plan selection into a compact deterministic lineage artifact., _validate_plan_impact_sources(), _artifact_path(), _encoded_json() (+22 more)

### Community 55 - "test_performance_telemetry.py"
Cohesion: 0.19
Nodes (15): load_performance_spans(), measure_performance_span(), performance_span_path(), _prepare_spans_dir(), Path, Return the fixed non-authoritative path for one immutable span., Create one span exactly once without changing canonical run artifacts., Measure and persist a complete span while preserving caller exceptions. (+7 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 58 - "ledger.py"
Cohesion: 0.08
Nodes (44): load_claim_peer_authority(), load_peer_classification_authority(), Any, Path, Canonical classifier authority loading for peer-wave reducers., Load the exact predecessor evidence required to claim one knowledge lane., Load exact console annotations and terminal network triage from a run., _regular_json_files() (+36 more)

### Community 59 - "benchmark.py"
Cohesion: 0.29
Nodes (17): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+9 more)

### Community 60 - "validate_orchestration_state"
Cohesion: 0.12
Nodes (33): complete_browser_call(), Any, Close the current call and bind the result to its fenced executor., _seal_state(), Validate sealed consequential-action authorizations by stable ID., validate_authorizations(), _deferred_recovery_assignment_ids(), Any (+25 more)

### Community 61 - "canonical_json"
Cohesion: 0.09
Nodes (65): canonical_json(), verify_artifact_seal(), Any, Validate exactly one canonical public memory artifact kind., Bind a process-local validation result to sealed bytes and exact context., _validate_candidates(), validate_memory_artifact(), validate_memory_candidate() (+57 more)

### Community 62 - "DeliveryGateTests"
Cohesion: 0.17
Nodes (8): collect(), layer(), main(), Path, Partition one stable flat suite without overlap or omission., shard(), DeliveryGateTests, TestSuite

### Community 63 - "refresh_plan_intake"
Cohesion: 0.08
Nodes (32): advance_browser_claim(), Advance one explicit claim/release handshake transition., attest_fixture_browser_binding(), bootstrap_decision(), Apply the canonical attestation state transition in direct fixtures., Apply the canonical binding-revocation transition in direct fixtures., Build exact ready live-tab authority for a canonical test setup., revoke_fixture_browser_binding() (+24 more)

### Community 65 - "validate_package"
Cohesion: 0.22
Nodes (12): Path, SkillPackageValidationTests, frontmatter(), main(), openai_interface(), Path, qualify(), Return structural errors and warnings for one skill package. (+4 more)

### Community 66 - "finalization_learning.py"
Cohesion: 0.14
Nodes (30): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+22 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.19
Nodes (16): allowedOrigins, attach(), { chromium }, consoleEvents, controlledPages, drain(), execute(), identity() (+8 more)

### Community 68 - "digest"
Cohesion: 0.09
Nodes (54): digest(), finding_key(), _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry() (+46 more)

### Community 69 - "expect_digest"
Cohesion: 0.10
Nodes (41): expect_digest(), expect_int(), Validate one canonical expected or observed browser predicate/value., Require an exact fixed-roster identity and deterministic task slot label., validate_action_observation(), validate_assignment_identity(), Validate one lossless projection of a persisted compiled-action result., validate_action_result_projection() (+33 more)

### Community 70 - "memory_commands.py"
Cohesion: 0.18
Nodes (31): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_candidates(), _memory_doctor(), _memory_enable() (+23 more)

### Community 74 - "materialize_completed_run"
Cohesion: 0.07
Nodes (32): derive_candidates(), init_memory(), materialize_completed_run(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation., Use the candidate artifact's sealed decision time explicitly. (+24 more)

### Community 76 - "manifest_build.py"
Cohesion: 0.24
Nodes (18): cms_legacy_finding_identity(), tracking_key(), build_scan_plan(), Any, Deterministic tracker duplicate-scan planning., finding_screenshots(), render_jira_fields(), build_manifest() (+10 more)

### Community 77 - "orchestration/workflow.py"
Cohesion: 0.07
Nodes (67): build_assignment_identity(), Require an exact, unambiguous logical identity from the fixed roster., Project a unique task identity for one fixed-roster assignment slot., validate_agent_identity(), bind_browser_session_alias(), Any, Canonical executor-local browser alias binding., Append one proven executor-local alias to a stable browser identity. (+59 more)

### Community 78 - "expect_object"
Cohesion: 0.08
Nodes (72): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), expect_id_list(), expect_list(), expect_object(), expect_stable_id() (+64 more)

### Community 79 - "feedback.py"
Cohesion: 0.08
Nodes (51): memory_delivery_bindings(), memory_delivery_receipts_digest(), packet_rows(), Any, Normalize the persisted specialist packet set without inventing rows., Return the exact structured bindings physically carried by packet bytes., Bind the exact accepted specialist validation-receipt set., build_memory_feedback() (+43 more)

### Community 80 - "core.py"
Cohesion: 0.10
Nodes (35): canonical_ticket_target(), derive_checkpoint_disposition(), derive_disposition(), Any, Shared constants, deterministic serialization, and validation primitives., summarize_checkpoints(), validate_capture_binding(), validate_cleanup() (+27 more)

### Community 81 - "feedback_comparison.py"
Cohesion: 0.15
Nodes (31): _assignment_for_case(), _execution_queue(), memory_effect_for_binding(), Any, Derive the only currently supported specialist plan effect. Delivery alone…, _record_payload(), _binding_action_results(), _binding_attempts() (+23 more)

### Community 82 - "orchestration_commands.py"
Cohesion: 0.23
Nodes (23): agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run() (+15 more)

### Community 83 - "test_lead_cua_execution.py"
Cohesion: 0.13
Nodes (14): can_start_unbound_lead_claim(), is_unbound_lead_execution(), Any, Eligibility for serialized Lead execution using attachment leases only., Exclude durable bindings and any specialist execution or takeover history., Only a fresh reserved assignment may enter the lease-only path., materialize_lead_run(), Path (+6 more)

### Community 84 - "run_next_authority.py"
Cohesion: 0.20
Nodes (24): attachment_lease_receipt_path(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer(), handoffs_by_assignment(), load_network_authority(), load_packet_map() (+16 more)

### Community 86 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.20
Nodes (24): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+16 more)

### Community 87 - "run_next.py"
Cohesion: 0.14
Nodes (31): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., _advance_referrals(), _all_handoff_authority(), _console_annotation_action(), authority_row(), build_run_next_action(), command_argv() (+23 more)

### Community 88 - "console_observations_fixture"
Cohesion: 0.36
Nodes (4): console_observations_fixture(), ConsoleObservationContractTests, KnownConsoleNoiseLifecycleTests, Path

### Community 89 - "document_digest"
Cohesion: 0.13
Nodes (33): document_digest(), project_memory_delivery(), Project one assignment's compact, binding-aware memory envelope., _child_metadata(), _child_plan(), load_referral_authority(), load_referral_summary(), Any (+25 more)

### Community 91 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 92 - "expect_keys"
Cohesion: 0.19
Nodes (38): _validate_exact_coordinates(), _cross_validate_coordinates(), Any, CMS authoring contract and specialist-packet projection., _validate_actors(), validate_cms_case(), validate_cms_contract(), _validate_corroboration() (+30 more)

### Community 93 - "test_browser_bootstrap.py"
Cohesion: 0.29
Nodes (6): allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe()

### Community 94 - "single_run_next_action"
Cohesion: 0.17
Nodes (16): Return the sole independently sealed action from a validated batch., single_run_next_action(), cli_json_bytes(), enable_learning_workspace(), initialize_run_for_plan(), MemoryCliSurfaceTests, Any, Path (+8 more)

### Community 95 - "HarnessError"
Cohesion: 0.09
Nodes (38): HarnessError, Exception, Expected command failure with a stable machine-readable code., validate_memory_catalog(), _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory() (+30 more)

### Community 96 - "OrchestrationStore"
Cohesion: 0.13
Nodes (17): Event, Queue, OrchestrationStore, Any, Path, PathLike, Create generation-zero state exactly once under the mutation lock., Apply a global transition if the complete inspected snapshot is current. (+9 more)

### Community 97 - "intake.py"
Cohesion: 0.14
Nodes (22): _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents(), bind_intake(), blocking_intake_questions() (+14 more)

### Community 98 - "mapper_execution.py"
Cohesion: 0.17
Nodes (27): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), build_mapper_result() (+19 more)

### Community 99 - "run_next_bootstrap.py"
Cohesion: 0.42
Nodes (8): orchestration_start_action(), _preflight_command(), _present(), Any, Path, Deterministic pre-orchestration bootstrap actions for ``run-next``., Return the one exact setup, preflight, or initialization action., _setup_input_action()

### Community 100 - "run_next_delivery.py"
Cohesion: 0.35
Nodes (17): command_action(), input_action(), ledger_flags(), _load_review_selection(), Any, Authority, Path, Deterministic ticket preparation and delivery stages for ``run-next``. (+9 more)

### Community 103 - "build_result_handoff"
Cohesion: 0.11
Nodes (23): append_referral_coverage(), merge_referral_outcomes(), Any, Project accepted referral completion without hiding child coverage or cleanup., Parent findings already include child candidates through canonical merge., A required child's unresolved or noncritical result cannot become a pass., referral_gaps(), build_result_handoff() (+15 more)

### Community 105 - "PlaywrightHostTests"
Cohesion: 0.14
Nodes (3): PlaywrightHost, One concrete JSON-lines process; credentials remain in process memory., PlaywrightHostTests

### Community 106 - "performance_commands.py"
Cohesion: 0.43
Nodes (7): _benchmark(), Any, Emit, CLI handlers for explicitly non-authoritative performance telemetry., _record_span(), _reuse_summary(), _summary()

### Community 108 - "test_execution_simplification_e2e.py"
Cohesion: 0.23
Nodes (12): main(), Path, reuse_summary(), fixture_plan(), now(), Real Lead CDP fallback: compiled intent through executed browser proof and…, RealExecutionSimplificationTests, BrowserFixture (+4 more)

### Community 109 - "memory_run_finalization_fixtures.py"
Cohesion: 0.16
Nodes (11): AuthorityHandoffs, orchestration_state_fixture(), Reduce bound fixture handoffs through canonical risk-derived waves., canonical_delivery_authority(), _completed_authority(), _match(), MemoryPacketDeliveryV2Tests, _plan() (+3 more)

### Community 110 - "cms_plan_fixture"
Cohesion: 0.18
Nodes (4): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, profile_plan()

### Community 111 - "test_learning_trace_roles.py"
Cohesion: 0.30
Nodes (8): CrossRoleLearningProjectionTests, _lead_only_authority(), _discovery(), _mapper_intake(), MapperMemoryReceiptTests, _packet_with_records(), Path, _result()

### Community 112 - "rendering.py"
Cohesion: 0.30
Nodes (14): _fix_source(), md_bullets(), md_escape(), md_numbered(), Any, Provider-safe Markdown ticket rendering., Render the deterministic action board and its exact ticket drafts., Resolve provider-readable environment, variant, anchor, and retest details. (+6 more)

### Community 113 - "finalization.py"
Cohesion: 0.09
Nodes (53): _decision_queue(), _derive_outcome(), finalize_run(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting., _summarize_coverage(), _summarize_remediation() (+45 more)

### Community 114 - "action_selection_fixture"
Cohesion: 0.08
Nodes (12): jira_summary_query(), Escape the Lucene phrase, then the enclosing JQL string literal., build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, action_selection_fixture(), Build a digest-bound selection from the public typed input contract., jira_fixture() (+4 more)

### Community 115 - "planning/templates.py"
Cohesion: 0.18
Nodes (16): build_intake_template(), Return a sealed, author-editable intake starting shape., build_plan_input_template(), build_plan_template(), Any, Declarative intake and plan starter documents., New-run coverage intent: physical workers and waits are compiler outputs., build_result_template() (+8 more)

### Community 116 - "GitHubScreenshotsTests"
Cohesion: 0.15
Nodes (4): FakeGitHub, GitHubScreenshotsTests, Path, A saved remote model: writes replace local refs exactly as gh does.

### Community 118 - "run_next_batch.py"
Cohesion: 0.24
Nodes (11): _action_order(), build_run_next_batch(), Any, Sealed batch envelope for one or more canonical ``run-next`` actions., Validate one exact run-next batch and every nested action., Wrap independently sealed actions in one deterministic public envelope., _snapshot_digest(), validate_run_next_batch() (+3 more)

### Community 119 - "doctor_retention.py"
Cohesion: 0.43
Nodes (16): _check(), _console_authority(), diagnose_retention(), _exists(), _output_state(), Any, Path, Artifact-derived retention and review state for ``memory-doctor``. (+8 more)

### Community 120 - "ticket_action.py"
Cohesion: 0.23
Nodes (14): Resolve one canonical provider/remediation action from a validated selection., selected_action_for_tracking(), build_ticket_action(), _effective_provider_operation(), _provider_payload(), Any, Canonical per-finding authority emitted immediately before provider work., Build deterministic current-authority proof before a provider call. (+6 more)

### Community 121 - "JiraScreenshotFilesTests"
Cohesion: 0.21
Nodes (4): issue_attachments(), JiraScreenshotDeliveryTests, JiraScreenshotFilesTests, Path

### Community 122 - "run_next_execution.py"
Cohesion: 0.28
Nodes (25): is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., input_schema(), active_assignment_action(), _assignment_lane(), assignment_projection(), _binding_actor(), browser_binding_open_action() (+17 more)

### Community 123 - "compile_reuse_input"
Cohesion: 0.23
Nodes (4): compile_reuse_input(), Resolve whole workflows or individual steps; leave all coverage untouched., Procedure compilation preserves current QA authority and coverage., WorkflowReuseTests

### Community 124 - "test_observations_action_handoff.py"
Cohesion: 0.07
Nodes (46): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_triage() (+38 more)

### Community 125 - "persistence.py"
Cohesion: 0.35
Nodes (11): browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path, Immutable persistence boundary for browser-call before/after sidecars., Return the canonical, lineage-scoped path for one call sidecar. (+3 more)

### Community 127 - "test_orchestration_cli.py"
Cohesion: 0.09
Nodes (25): attachment_lease_input_path(), Path, Project the canonical append-only input path for the next live-tab probe., attachment_lease_observation(), bootstrap_decision_for_setup(), browser_binding_attestation(), browser_binding_revocation(), lead_attachment_lease_observation() (+17 more)

### Community 128 - "test_jira_formatting.py"
Cohesion: 0.22
Nodes (7): jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract., display_json_value(), JiraFormattingTests, Verify deterministic rich-text structure, fact preservation and shared delivery.

### Community 129 - "test_jira_api_upload.py"
Cohesion: 0.40
Nodes (11): artifact_paths(), binding(), main(), Any, Namespace, Path, upload(), upload_state() (+3 more)

### Community 130 - "run_next_preplan.py"
Cohesion: 0.41
Nodes (13): _intake_required(), _load_mapper_packet(), _load_mapper_recall(), _mapper_generation_required(), _mapper_result_required(), _mapper_validation_argv(), _mapper_validation_required(), _plan_required() (+5 more)

### Community 133 - "test_run_next_delivery_tail.py"
Cohesion: 0.41
Nodes (8): _failed_handoff(), _fixed_handoff(), _ledger(), Path, _run_directory(), RunNextDeliveryTailTests, _selection(), _ticket_results()

### Community 134 - "RuntimeError"
Cohesion: 0.17
Nodes (8): RuntimeError, author(), Path, _load_skill_version(), Read the installable skill version from its single package authority., HostFailure, Any, A host failure never authorizes replay of an already-started operation.

### Community 135 - "knowledge.py"
Cohesion: 0.30
Nodes (11): _claim_requested_event(), _completed_dependency_release_sequence(), Any, Deterministic knowledge-wave claim gating and state lineage validation., Bind a fully validated peer projection to the exact pre-claim state., Match every state lock to the canonical plan-derived knowledge DAG., Cross-check plan-derived locks, claim events, and immutable lineage bindings., validate_peer_claim_authority() (+3 more)

### Community 136 - "compile_plan_assignments"
Cohesion: 0.27
Nodes (6): compile_plan_assignments(), Any, Compile deterministic physical assignments from typed coverage intent., Fill derived routing for intent-only plans; retain explicit historical inputs.…, AssignmentCompilerTests, Compiled assignments preserve expertise/independence without risk-based waits.

### Community 137 - "materialize_cli_peer_run"
Cohesion: 0.51
Nodes (4): learning_session(), materialize_cli_peer_run(), OrchestrationKnowledgeGateCliTests, Path

### Community 138 - "test_memory_learning_loop_e2e.py"
Cohesion: 0.42
Nodes (6): _plan_for_run(), _action(), _authority(), _learning_plan(), MemoryThreeRunLearningLoopTests, _scenario_plan()

### Community 141 - "host_executor.py"
Cohesion: 0.38
Nodes (6): host_worker_digest(), Any, execute_browser_queue(), _now(), Execute canonical browser work through the shipped exact-tab Playwright host., Drive one already-reserved lane until input, mismatch, failure, or budget.…

### Community 142 - "execution_templates.py"
Cohesion: 0.60
Nodes (4): build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document.

## Knowledge Gaps
- **135 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+130 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **20 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `lifecycle.py`, `configuration.py`, `run_next_preplan.py`, `stage_screenshots`, `artifacts.py`, `validate_plan`, `knowledge.py`, `run_next_remediation.py`, `compile_plan_assignments`, `cli/__init__.py`, `execution/handoff.py`, `host_executor.py`, `browser.py`, `seal_artifact`, `expect_string`, `browser_bindings.py`, `expect_bool`, `learning_commands.py`, `test_orchestration_contract.py`, `browser_state_commands.py`, `console.py`, `performance.py`, `storage.py`, `github_attachments.py`, `has_secret`, `run_finalization_artifacts.py`, `test_performance_telemetry.py`, `ledger.py`, `benchmark.py`, `validate_orchestration_state`, `canonical_json`, `refresh_plan_intake`, `digest`, `expect_digest`, `manifest_build.py`, `orchestration/workflow.py`, `expect_object`, `feedback.py`, `core.py`, `feedback_comparison.py`, `orchestration_commands.py`, `run_next_authority.py`, `run_next.py`, `document_digest`, `expect_keys`, `HarnessError`, `intake.py`, `mapper_execution.py`, `run_next_delivery.py`, `build_result_handoff`, `finalization.py`, `run_next_batch.py`, `ticket_action.py`, `run_next_execution.py`, `compile_reuse_input`, `test_observations_action_handoff.py`, `persistence.py`?**
  _High betweenness centrality (0.147) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `commands.py`, `lifecycle.py`, `MemoryArtifactContractTests`, `CaptureLocatorBindingTests`, `qa_harness.py`, `merge_run_fixture`, `write_json`, `compile_plan_assignments`, `test_run_next_delivery_tail.py`, `test_memory_learning_loop_e2e.py`, `HarnessContractTests`, `run_cli`, `PlaywrightCaptureTests`, `ledger.py`, `refresh_plan_intake`, `materialize_completed_run`, `._authority`, `feedback_comparison.py`, `learning_loop_e2e_fixtures.py`, `console_observations_fixture`, `test_browser_bootstrap.py`, `single_run_next_action`, `test_execution_simplification_e2e.py`, `memory_run_finalization_fixtures.py`, `cms_plan_fixture`, `test_learning_trace_roles.py`, `action_selection_fixture`, `GitHubScreenshotsTests`, `compile_reuse_input`, `test_observations_action_handoff.py`, `test_orchestration_cli.py`?**
  _High betweenness centrality (0.099) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `lifecycle.py`, `configuration.py`, `test_jira_api_upload.py`, `write_json`, `artifacts.py`, `validate_plan`, `compile_plan_assignments`, `render_ticket`, `cli/__init__.py`, `WorkerTurnController`, `seal_artifact`, `expect_string`, `browser_bindings.py`, `test_performance_benchmark.py`, `test_orchestration_contract.py`, `fail`, `github_attachments.py`, `has_secret`, `JiraApi`, `BrowserCapabilityCache`, `run_finalization_artifacts.py`, `test_performance_telemetry.py`, `ledger.py`, `canonical_json`, `finalization_learning.py`, `memory_commands.py`, `DeveloperActionTests`, `materialize_completed_run`, `manifest_build.py`, `expect_object`, `feedback.py`, `core.py`, `orchestration_commands.py`, `run_next_authority.py`, `MemorySanitizationCacheTests`, `test_browser_bootstrap.py`, `OrchestrationStore`, `mapper_execution.py`, `build_result_handoff`, `JiraUploadRecoveryTests`, `finalization.py`, `planning/templates.py`, `run_next_batch.py`, `doctor_retention.py`, `test_observations_action_handoff.py`, `test_orchestration_cli.py`?**
  _High betweenness centrality (0.098) - this node is a cross-community bridge._
- **Are the 37 inferred relationships involving `HarnessError` (e.g. with `AssignmentCompilerTests` and `BrowserBindingContractTests`) actually correct?**
  _`HarnessError` has 37 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _135 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `lifecycle.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11538461538461539 - nodes in this community are weakly interconnected._
- **Should `configuration.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1386066763425254 - nodes in this community are weakly interconnected._