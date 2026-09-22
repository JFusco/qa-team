# Graph Report - qa-team-agent-platform  (2026-09-22)

## Corpus Check
- 319 files · ~299,955 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4174 nodes · 19281 edges · 130 communities (114 shown, 16 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 519 edges (avg confidence: 0.64)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a08d13e0`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- lifecycle.py
- configuration.py
- test_jira_api_upload.py
- write_json
- handoff_fixture
- scan_fixture
- verify_artifact_seal
- validate_plan
- SetupScriptTests
- run_next_remediation.py
- render_ticket
- cli/__init__.py
- catalog.py
- peer.py
- on-merge-sync.cjs
- plan_fixture
- WorkerTurnController
- audit-plan-candidates.cjs
- playwright_capture.mjs
- browser.py
- orchestration/__init__.py
- expect_object
- seal_artifact
- expect_bool
- learning_commands.py
- plans.cjs
- wiki-graph.cjs
- test_performance_benchmark.py
- test_orchestration_contract.py
- archive-plan.cjs
- viewer.js
- routing.cjs
- expect_enum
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
- test_browser_binding_cli.py
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- model_policy.py
- JiraApi
- BrowserCapabilityCache
- build_parser
- run_finalization_artifacts.py
- RetestCaptureBindingTests
- record_performance_span
- setup.sh
- package.json
- referrals.py
- benchmark.py
- validate_orchestration_state
- canonical_json
- DeliveryGateTests
- test_orchestration_knowledge_gate.py
- routing.js
- validate_package
- refresh_plan_intake
- playwright_host.mjs
- candidates.py
- expect_digest
- memory_commands.py
- execution/__init__.py
- action_review.py
- diagnose_memory
- ._authority
- manifest_build.py
- attachment_lease.py
- expect_stable_id
- feedback.py
- core.py
- expect_keys
- orchestration_commands.py
- timestamp_value
- run_next_authority.py
- ActionSelectionRemediationTests
- plan_impact.py
- run_next.py
- materialize_completed_run
- document_digest
- MemorySanitizationCacheTests
- dates.cjs
- fail
- .initialize_run
- run_cli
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
- report_context.py
- performance_commands.py
- RunNextAdvanceTests
- execute_browser_queue
- memory_run_finalization_fixtures.py
- cms_plan_fixture
- peer_classification.py
- rendering.py
- summary.py
- jira.py
- CmsTraceAndCertificationTests
- GitHubScreenshotsTests
- SecretScanCacheTests
- run_next_batch.py
- finalization.py
- ticket_action.py
- run_next_execution.py
- compile_reuse_input
- test_observations_action_handoff.py
- resources.py
- .initialize
- build_run_next_action
- CaptureLocatorBindingTests
- @commitlint/cli
- @playwright/test

## God Nodes (most connected - your core abstractions)
1. `fail()` - 620 edges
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
- `validate_artifact()` --indirect_call--> `validate_handoff()`  [INFERRED]
  scripts/qa_harness_lib/cli/validation.py → scripts/qa_harness_lib/execution/handoff.py

## Import Cycles
- None detected.

## Communities (130 total, 16 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.16
Nodes (47): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), _execute_browser_queue() (+39 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.14
Nodes (39): _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session(), _persist_immutable() (+31 more)

### Community 2 - "configuration.py"
Cohesion: 0.18
Nodes (28): build_learning_session(), build_memory_configuration(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration(), memory_configuration_path() (+20 more)

### Community 3 - "test_jira_api_upload.py"
Cohesion: 0.09
Nodes (32): Ticket targets, validation, rendering, and tracking internals., attachment_name(), evidence_description(), main(), Any, Path, No match permits an initial upload; an uncertain upload always requires a new…, Append deterministic filename/caption bullets without changing other rich nodes. (+24 more)

### Community 4 - "write_json"
Cohesion: 0.11
Nodes (22): BaseHTTPRequestHandler, Small fixtures for the Lead-only attachment-lease execution path., Compiled assignments preserve expertise/independence without risk-based waits., MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), MemoryBindingTests, Any (+14 more)

### Community 5 - "handoff_fixture"
Cohesion: 0.05
Nodes (54): Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), remediation_plan_fixture(), bind_handoffs_to_packets_fixture(), capture_index_fixture(), checkpoint_result_fixture(), _handoff_binding(), handoff_fixture() (+46 more)

### Community 6 - "scan_fixture"
Cohesion: 0.04
Nodes (12): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, action_selection_fixture(), provider_field_validation_fixture(), Build a digest-bound selection from the public typed input contract., scan_fixture(), HarnessContractTests (+4 more)

### Community 7 - "verify_artifact_seal"
Cohesion: 0.09
Nodes (58): verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., Validate exactly one canonical public memory artifact kind., Bind a process-local validation result to sealed bytes and exact context., _remember_validated_artifact(), _validate_candidates(), validate_case_selector() (+50 more)

### Community 8 - "validate_plan"
Cohesion: 0.10
Nodes (57): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+49 more)

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "run_next_remediation.py"
Cohesion: 0.22
Nodes (27): _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target(), _pr_manifest_gate() (+19 more)

### Community 11 - "render_ticket"
Cohesion: 0.19
Nodes (21): _blocks(), document(), heading(), _inline(), items(), labeled_items(), main(), markdown() (+13 more)

### Community 12 - "cli/__init__.py"
Cohesion: 0.19
Nodes (18): advance_run(), _local_arguments(), Any, Path, Amortize CLI startup across canonical, local Lead bookkeeping commands. Every…, Allow only native-emitted local commands, with all paths in this run., dispatch(), main() (+10 more)

### Community 13 - "catalog.py"
Cohesion: 0.13
Nodes (37): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+29 more)

### Community 14 - "peer.py"
Cohesion: 0.16
Nodes (24): _active_session(), build_peer_insights(), _checkpoint_action(), Validate the exact classifier digests embedded in a peer artifact., validate_peer_classification_projection(), _declared_handoff_assignment_id(), _derive_peer_insights(), _event() (+16 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "plan_fixture"
Cohesion: 0.12
Nodes (10): plan_fixture(), affected_targets(), install_open_intake(), intake_question(), IntakeContractTests, capability_block(), escalate_first_assignment(), ModelRoutingContractTests (+2 more)

### Community 17 - "WorkerTurnController"
Cohesion: 0.10
Nodes (22): Barrier, Any, Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., One durable browser binding used by an assignment-local action loop., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local. (+14 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "browser.py"
Cohesion: 0.14
Nodes (27): Any, State-specific validation for immutable browser after-sidecars., Validate exact after/before binding and state-specific proof., validate_browser_call_after(), assess_authorized_intermediate(), _call_timestamp(), _claim_for_call(), _intermediate_mismatch_reason() (+19 more)

### Community 21 - "orchestration/__init__.py"
Cohesion: 0.10
Nodes (40): Deterministic browser ownership, recovery, and run orchestration contracts., assignment_lane_authority_digest(), assignment_lane_authority_projection(), _assignment_rows(), build_assignment_lanes(), _optional_digest(), _optional_stable_id(), Any (+32 more)

### Community 22 - "expect_object"
Cohesion: 0.11
Nodes (44): expect_object(), expect_string(), Run-wide, privacy-safe network anomaly capture and Lead reconciliation. The…, Bind a defect disposition to the exact occurrence and later ledger proof., _validate_finding_binding(), validate_network_occurrence(), _validate_route(), _validate_outcome() (+36 more)

### Community 23 - "seal_artifact"
Cohesion: 0.11
Nodes (27): Stable schema, status, routing, and safety constants., seal_artifact(), append_browser_binding_attestation(), append_browser_binding_revocation(), BrowserBindingStore, Any, datetime, Path (+19 more)

### Community 24 - "expect_bool"
Cohesion: 0.16
Nodes (26): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), expect_bool(), Any, Structured QA, product, environment, and provider blockers., Validate blocker domains without conflating product and harness failures. (+18 more)

### Community 25 - "learning_commands.py"
Cohesion: 0.23
Nodes (26): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+18 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.14
Nodes (24): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+16 more)

### Community 28 - "test_performance_benchmark.py"
Cohesion: 0.31
Nodes (7): benchmark_plan(), benchmark_spans(), multi_role_spans(), pair_fixture(), PerformanceBenchmarkTests, single_role_spans(), span_fixture()

### Community 29 - "test_orchestration_contract.py"
Cohesion: 0.08
Nodes (16): Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_sidecars(), Validate the global claim chain and return historical/current claim state., validate_claim_history(), Enforce one assignment, handoff tip, and cleanup identity per lineage., Enforce one same-worker access probe, then freshly claimed Lead takeover. The…, validate_attempt_lineages(), validate_recovery_policy() (+8 more)

### Community 30 - "archive-plan.cjs"
Cohesion: 0.13
Nodes (24): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+16 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.15
Nodes (24): adjacency(), edgeCost(), edgeKey(), edgeType(), EVIDENCE_TYPE_PRIORITY, formatBytes(), formatGithubRef(), formatRoute() (+16 more)

### Community 33 - "expect_enum"
Cohesion: 0.18
Nodes (30): expect_enum(), expect_url(), canonical_http_origin(), CaptureTargetBinding, Any, Path, Playwright capture, evidence, and finding identity validation., Exact build and origin authority for one capture phase. (+22 more)

### Community 34 - "browser_state_commands.py"
Cohesion: 0.28
Nodes (23): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+15 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "console.py"
Cohesion: 0.14
Nodes (25): load_claim_peer_authority(), load_peer_classification_authority(), Any, Path, Canonical classifier authority loading for peer-wave reducers., Load the exact predecessor evidence required to claim one knowledge lane., Load exact console annotations and terminal network triage from a run., _regular_json_files() (+17 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+18 more)

### Community 38 - "performance.py"
Cohesion: 0.20
Nodes (24): _assignment_concurrency(), _coordination_rates(), _critical_path(), _delegation_wait(), _distribution(), _execution_mode(), _expect_number(), _expect_rfc3339() (+16 more)

### Community 39 - "storage.py"
Cohesion: 0.19
Nodes (19): build_reference_set_paths(), build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path, Version-neutral on-disk layout for QA run artifacts. (+11 more)

### Community 40 - "check.cjs"
Cohesion: 0.15
Nodes (20): fromArgs(), fs, { key: githubRefKey }, { loadPolicy, policyProblems }, main(), path, { repoRoot, walk, slash, digest, hasSymlinkComponent }, { spawnSync } (+12 more)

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
Cohesion: 0.11
Nodes (19): dotenv, husky, devDependencies, dotenv, husky, @semantic-release/changelog, @semantic-release/commit-analyzer, @semantic-release/git (+11 more)

### Community 46 - "test_browser_binding_cli.py"
Cohesion: 0.21
Nodes (11): _attestation(), BrowserBindingCliTests, _complete_assignment(), Path, _reserved_specialist(), _schedule(), CanonicalRunNextTests, mapper_discovery() (+3 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.32
Nodes (4): node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "model_policy.py"
Cohesion: 0.25
Nodes (12): build_model_policy(), build_model_retry(), model_for_role(), Any, Current model routing and bounded runtime-attempt contracts. These records…, Do not convert a requested model or desktop declaration into observation., Bind one retry to a stopped routine attempt and an explicit scoped grant., validate_model_runtime() (+4 more)

### Community 50 - "JiraApi"
Cohesion: 0.14
Nodes (12): issue_destination(), JiraApi, JiraApiError, NoRedirect, numeric_id(), Any, Exception, QA-owned Jira Cloud attachment client; credentials stay in environment and… (+4 more)

### Community 51 - "BrowserCapabilityCache"
Cohesion: 0.13
Nodes (12): Protocol, browser_capability_cache_key(), BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority. (+4 more)

### Community 52 - "build_parser"
Cohesion: 0.32
Nodes (17): ArgumentParser, _add_action_authority_arguments(), _add_action_parsers(), add_common_input(), _add_finalization_authority_arguments(), add_github_parsers(), add_jira_parsers(), _add_ledger_arguments() (+9 more)

### Community 53 - "run_finalization_artifacts.py"
Cohesion: 0.08
Nodes (59): _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition., _review_candidate_ids() (+51 more)

### Community 55 - "record_performance_span"
Cohesion: 0.23
Nodes (12): measure_performance_span(), performance_span_path(), _prepare_spans_dir(), Path, Return the fixed non-authoritative path for one immutable span., Create one span exactly once without changing canonical run artifacts., Measure and persist a complete span while preserving caller exceptions., record_performance_span() (+4 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 58 - "referrals.py"
Cohesion: 0.14
Nodes (26): AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., load_handoffs(), _merge_handoff_content(), merge_run(), _probable_duplicates(), Any, Path (+18 more)

### Community 59 - "benchmark.py"
Cohesion: 0.29
Nodes (17): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+9 more)

### Community 60 - "validate_orchestration_state"
Cohesion: 0.05
Nodes (66): Require an exact, unambiguous logical identity from the fixed roster., validate_agent_identity(), bind_browser_session_alias(), Any, Canonical executor-local browser alias binding., Append one proven executor-local alias to a stable browser identity., Bounded browser-allocation preflight and deterministic execution-mode policy., Bind successful attach/create proof to setup coordinates and roster authority. (+58 more)

### Community 61 - "canonical_json"
Cohesion: 0.13
Nodes (47): _initial_review_lineage(), _memory_review(), canonical_json(), build_memory_review_queue(), Bind review-required held outcomes to exact post-promotion authority., _check(), _console_authority(), diagnose_retention() (+39 more)

### Community 62 - "DeliveryGateTests"
Cohesion: 0.17
Nodes (8): collect(), layer(), main(), Path, Partition one stable flat suite without overlap or omission., shard(), DeliveryGateTests, TestSuite

### Community 63 - "test_orchestration_knowledge_gate.py"
Cohesion: 0.05
Nodes (66): attachment_lease_observation(), attest_fixture_browser_binding(), bootstrap_decision(), bootstrap_decision_for_setup(), bootstrap_observation(), browser_binding_attestation(), browser_binding_revocation(), lead_attachment_lease_observation() (+58 more)

### Community 65 - "validate_package"
Cohesion: 0.22
Nodes (12): Path, SkillPackageValidationTests, frontmatter(), main(), openai_interface(), Path, qualify(), Return structural errors and warnings for one skill package. (+4 more)

### Community 66 - "refresh_plan_intake"
Cohesion: 0.09
Nodes (9): _bind_workflow_sources(), Bind workflow source descriptors into the sealed intake authority., Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), passing_handoff(), HarnessContractFinalizationTests, LeadTakeoverHandoffTests, Execute the exact queue in one Lead-first degraded lineage. (+1 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.24
Nodes (12): allowedOrigins, attach(), { chromium }, consoleEvents, execute(), identity(), inScope(), lines (+4 more)

### Community 68 - "candidates.py"
Cohesion: 0.19
Nodes (28): _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates(), _finding_is_promotable() (+20 more)

### Community 69 - "expect_digest"
Cohesion: 0.09
Nodes (49): expect_digest(), expect_int(), Validate one canonical expected or observed browser predicate/value., validate_action_observation(), Validate one lossless projection of a persisted compiled-action result., validate_action_result_projection(), _prepare_handoff(), Any (+41 more)

### Community 70 - "memory_commands.py"
Cohesion: 0.16
Nodes (31): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor(), _memory_enable() (+23 more)

### Community 72 - "action_review.py"
Cohesion: 0.14
Nodes (29): build_action_selection_from_input(), build_developer_action_review(), build_intake_action_selection(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build a digest-bound board whose typed selections cannot drift. (+21 more)

### Community 74 - "diagnose_memory"
Cohesion: 0.06
Nodes (37): _canonical_read(), diagnose_memory(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state(), _presence(), Any (+29 more)

### Community 76 - "manifest_build.py"
Cohesion: 0.25
Nodes (18): cms_legacy_finding_identity(), finding_key(), required_provider_fields(), tracking_key(), build_scan_plan(), Any, Deterministic tracker duplicate-scan planning., build_manifest() (+10 more)

### Community 77 - "attachment_lease.py"
Cohesion: 0.15
Nodes (30): append_browser_attachment_lease(), _assignment_map(), attachment_lease_input_path(), attachment_lease_status(), _build_lease(), _current_context(), _expected_executor(), next_attachment_lease_sequence() (+22 more)

### Community 78 - "expect_stable_id"
Cohesion: 0.08
Nodes (55): expect_id_list(), expect_stable_id(), validate_expectation_source(), _validate_observation_decision(), _validate_annotation_shape(), _validate_fallback_request(), _claim_requested_event(), _completed_dependency_release_sequence() (+47 more)

### Community 79 - "feedback.py"
Cohesion: 0.05
Nodes (83): console_authority_digest(), Bind the complete validated console source/annotation pair set., memory_delivery_bindings(), memory_delivery_receipts_digest(), packet_rows(), Any, Normalize the persisted specialist packet set without inventing rows., Return the exact structured bindings physically carried by packet bytes. (+75 more)

### Community 80 - "core.py"
Cohesion: 0.07
Nodes (68): build_assignment_identity(), canonical_text(), canonical_ticket_target(), derive_checkpoint_disposition(), derive_disposition(), evidence_dimension(), expect_list(), expect_shell_safe_argument() (+60 more)

### Community 81 - "expect_keys"
Cohesion: 0.16
Nodes (33): expect_keys(), validate_match(), _validate_selection(), Deterministic specialist memory delivery projection and validation., Validate one specialist's normalized, byte-bounded memory envelope., _validate_omissions(), _validate_packet_bindings(), validate_packet_memory() (+25 more)

### Community 82 - "orchestration_commands.py"
Cohesion: 0.22
Nodes (24): agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run() (+16 more)

### Community 83 - "timestamp_value"
Cohesion: 0.16
Nodes (26): _approval_map(), _merged_record(), plan_memory_promotion(), promote_memory(), prune_memory(), Any, Catalog promotion, inspection, revocation, and expiry operations., Purely derive one promotion receipt and its exact catalog-after snapshot. (+18 more)

### Community 84 - "run_next_authority.py"
Cohesion: 0.23
Nodes (21): attachment_lease_receipt_path(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer(), handoffs_by_assignment(), load_network_authority(), load_packets() (+13 more)

### Community 86 - "plan_impact.py"
Cohesion: 0.38
Nodes (9): derive_memory_effects(), build_memory_plan_impact(), _memory_ids(), Any, Deterministic plan-memory impact projection and validation., Validate plan-memory lineage and optionally its exact source artifacts., Project one plan selection into a compact deterministic lineage artifact., validate_memory_plan_impact() (+1 more)

### Community 87 - "run_next.py"
Cohesion: 0.21
Nodes (22): _advance_referrals(), _all_handoff_authority(), _console_annotation_action(), command_argv(), _feedback_action(), _finalization_argv(), blocked_learning_action(), Any (+14 more)

### Community 88 - "materialize_completed_run"
Cohesion: 0.13
Nodes (21): derive_candidates(), init_memory(), materialize_completed_run(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation., Use the candidate artifact's sealed decision time explicitly. (+13 more)

### Community 89 - "document_digest"
Cohesion: 0.10
Nodes (39): digest(), document_digest(), merge_referral_candidates(), Any, Namespaced specialist findings retain source evidence and join ordinary Lead…, project_memory_delivery(), Project one assignment's compact, binding-aware memory envelope., build_mapper_memory_probe_result() (+31 more)

### Community 91 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 92 - "fail"
Cohesion: 0.20
Nodes (26): fail(), build_browser_bootstrap_decision(), _derive_capability(), Any, Build a sealed pre-orchestration decision from bounded capability evidence., _target_url(), _validate_allocation(), validate_attachment_verification() (+18 more)

### Community 93 - ".initialize_run"
Cohesion: 0.29
Nodes (6): allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe()

### Community 94 - "run_cli"
Cohesion: 0.06
Nodes (36): Return the sole independently sealed action from a validated batch., single_run_next_action(), materialize_canonical_learning_run(), Complete one stable run after automatic plan recall and packet projection., cli_json_bytes(), enable_learning_workspace(), initialize_run_for_plan(), MemoryCliSurfaceTests (+28 more)

### Community 95 - "HarnessError"
Cohesion: 0.08
Nodes (43): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+35 more)

### Community 96 - "OrchestrationStore"
Cohesion: 0.13
Nodes (18): Event, Queue, OrchestrationStore, Any, Path, PathLike, Create generation-zero state exactly once under the mutation lock., Apply a global transition if the complete inspected snapshot is current. (+10 more)

### Community 97 - "intake.py"
Cohesion: 0.07
Nodes (42): _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents(), build_handoff_template(), _capture_index_template() (+34 more)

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

### Community 104 - "JiraUploadRecoveryTests"
Cohesion: 0.18
Nodes (11): artifact_paths(), binding(), main(), Any, Namespace, Path, upload(), upload_state() (+3 more)

### Community 105 - "report_context.py"
Cohesion: 0.29
Nodes (13): _action_item(), append_runtime_observation_action_board(), _observation_blocker(), Any, Final-report projection for runtime network observations., Place unresolved network work beside, but outside, FILE/FIX authority., Keep the exact, sanitized state needed to reproduce a network symptom., Require occurrence evidence plus exact finding identity/reproduction proof. (+5 more)

### Community 106 - "performance_commands.py"
Cohesion: 0.36
Nodes (9): _benchmark(), Any, Emit, CLI handlers for explicitly non-authoritative performance telemetry., _record_span(), _reuse_summary(), _summary(), load_performance_spans() (+1 more)

### Community 108 - "execute_browser_queue"
Cohesion: 0.06
Nodes (31): RuntimeError, author(), main(), Path, _load_skill_version(), Read the installable skill version from its single package authority., Path, reuse_summary() (+23 more)

### Community 109 - "memory_run_finalization_fixtures.py"
Cohesion: 0.15
Nodes (16): AuthorityHandoffs, orchestration_state_fixture(), Reduce bound fixture handoffs through canonical risk-derived waves., canonical_delivery_authority(), insert_record(), prepared_finalization_run(), Any, Path (+8 more)

### Community 110 - "cms_plan_fixture"
Cohesion: 0.25
Nodes (5): cms_plan_fixture(), cms_publish_trace_fixture(), CmsCatalogAndPlanTests, passing_cms_handoff(), profile_plan()

### Community 111 - "peer_classification.py"
Cohesion: 0.36
Nodes (11): _checkpoint_action(), _classified_event(), _console_events(), _execution_evidence(), _network_events(), prepare_peer_classification_authority(), Any, Machine-classified console and network inputs for peer-wave learning. (+3 more)

### Community 112 - "rendering.py"
Cohesion: 0.24
Nodes (16): Provider-independent draft readiness; delivery never controls QA results., display_json_value(), _fix_source(), md_bullets(), md_escape(), md_numbered(), Any, Provider-safe Markdown ticket rendering. (+8 more)

### Community 113 - "summary.py"
Cohesion: 0.38
Nodes (10): _draft_next_action(), _next_action(), Any, Ticket publication result recording and Lead handoff summary., Return deterministic ticket counts and only selected incomplete work., _summarize_finding(), summarize_ticket_completion(), summarize_ticket_handoff() (+2 more)

### Community 114 - "jira.py"
Cohesion: 0.11
Nodes (28): jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract., field_format(), jira_issue_identity(), jira_readback_fields(), jira_required_fields() (+20 more)

### Community 116 - "GitHubScreenshotsTests"
Cohesion: 0.15
Nodes (4): FakeGitHub, GitHubScreenshotsTests, Path, A saved remote model: writes replace local refs exactly as gh does.

### Community 118 - "run_next_batch.py"
Cohesion: 0.24
Nodes (11): _action_order(), build_run_next_batch(), Any, Sealed batch envelope for one or more canonical ``run-next`` actions., Validate one exact run-next batch and every nested action., Wrap independently sealed actions in one deterministic public envelope., _snapshot_digest(), validate_run_next_batch() (+3 more)

### Community 119 - "finalization.py"
Cohesion: 0.19
Nodes (18): _derive_outcome(), finalize_run(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting., _summarize_coverage(), _summarize_remediation(), _summarize_tickets_findings_cleanup() (+10 more)

### Community 120 - "ticket_action.py"
Cohesion: 0.39
Nodes (8): build_ticket_action(), _effective_provider_operation(), _provider_payload(), Any, Canonical per-finding authority emitted immediately before provider work., Build deterministic current-authority proof before a provider call., Rederive one preflight and reject skipped, stale, or substituted bytes., validate_ticket_action()

### Community 122 - "run_next_execution.py"
Cohesion: 0.28
Nodes (25): is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., input_schema(), active_assignment_action(), _assignment_lane(), assignment_projection(), _binding_actor(), browser_binding_open_action() (+17 more)

### Community 123 - "compile_reuse_input"
Cohesion: 0.22
Nodes (5): compile_reuse_input(), Bind exact path parameters; never rewrite selectors, assertions or effects., Resolve whole workflows or individual steps; leave all coverage untouched., _route_bind(), WorkflowReuseTests

### Community 124 - "test_observations_action_handoff.py"
Cohesion: 0.22
Nodes (15): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_log() (+7 more)

### Community 125 - "resources.py"
Cohesion: 0.14
Nodes (27): Validate the pre-call sidecar and reject unfenced operational calls., validate_browser_call_before(), browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path (+19 more)

### Community 130 - "build_run_next_action"
Cohesion: 0.19
Nodes (22): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., authority_row(), build_run_next_action(), Any, Path, Sealed public contract for canonical ``run-next`` actions., validate_run_next_action() (+14 more)

## Knowledge Gaps
- **134 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+129 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **16 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `lifecycle.py`, `configuration.py`, `build_run_next_action`, `test_jira_api_upload.py`, `verify_artifact_seal`, `validate_plan`, `run_next_remediation.py`, `cli/__init__.py`, `catalog.py`, `peer.py`, `browser.py`, `orchestration/__init__.py`, `expect_object`, `seal_artifact`, `expect_bool`, `learning_commands.py`, `test_orchestration_contract.py`, `expect_enum`, `browser_state_commands.py`, `console.py`, `performance.py`, `storage.py`, `github_attachments.py`, `model_policy.py`, `record_performance_span`, `referrals.py`, `benchmark.py`, `validate_orchestration_state`, `canonical_json`, `candidates.py`, `expect_digest`, `memory_commands.py`, `action_review.py`, `diagnose_memory`, `manifest_build.py`, `attachment_lease.py`, `expect_stable_id`, `feedback.py`, `core.py`, `expect_keys`, `orchestration_commands.py`, `run_next_authority.py`, `plan_impact.py`, `run_next.py`, `document_digest`, `HarnessError`, `intake.py`, `mapper_execution.py`, `run_next_delivery.py`, `build_result_handoff`, `report_context.py`, `performance_commands.py`, `execute_browser_queue`, `peer_classification.py`, `jira.py`, `run_next_batch.py`, `finalization.py`, `ticket_action.py`, `run_next_execution.py`, `compile_reuse_input`, `test_observations_action_handoff.py`, `resources.py`?**
  _High betweenness centrality (0.144) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `lifecycle.py`, `configuration.py`, `test_jira_api_upload.py`, `write_json`, `verify_artifact_seal`, `validate_plan`, `run_next_remediation.py`, `cli/__init__.py`, `WorkerTurnController`, `orchestration/__init__.py`, `expect_object`, `seal_artifact`, `learning_commands.py`, `test_performance_benchmark.py`, `test_orchestration_contract.py`, `expect_enum`, `storage.py`, `github_attachments.py`, `model_policy.py`, `JiraApi`, `BrowserCapabilityCache`, `run_finalization_artifacts.py`, `record_performance_span`, `referrals.py`, `canonical_json`, `test_orchestration_knowledge_gate.py`, `expect_digest`, `memory_commands.py`, `action_review.py`, `diagnose_memory`, `manifest_build.py`, `feedback.py`, `core.py`, `orchestration_commands.py`, `timestamp_value`, `run_next_authority.py`, `plan_impact.py`, `MemorySanitizationCacheTests`, `fail`, `.initialize_run`, `run_cli`, `OrchestrationStore`, `intake.py`, `mapper_execution.py`, `build_result_handoff`, `JiraUploadRecoveryTests`, `execute_browser_queue`, `summary.py`, `run_next_batch.py`, `test_observations_action_handoff.py`, `.initialize`?**
  _High betweenness centrality (0.103) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `lifecycle.py`, `write_json`, `handoff_fixture`, `CaptureLocatorBindingTests`, `scan_fixture`, `PlaywrightCaptureTests`, `referrals.py`, `validate_orchestration_state`, `test_orchestration_knowledge_gate.py`, `refresh_plan_intake`, `diagnose_memory`, `._authority`, `feedback.py`, `materialize_completed_run`, `.initialize_run`, `run_cli`, `execute_browser_queue`, `memory_run_finalization_fixtures.py`, `cms_plan_fixture`, `jira.py`, `GitHubScreenshotsTests`, `compile_reuse_input`, `.initialize`?**
  _High betweenness centrality (0.074) - this node is a cross-community bridge._
- **Are the 37 inferred relationships involving `HarnessError` (e.g. with `AssignmentCompilerTests` and `BrowserBindingContractTests`) actually correct?**
  _`HarnessError` has 37 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _134 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `lifecycle.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13783533765032377 - nodes in this community are weakly interconnected._
- **Should `test_jira_api_upload.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09288824383164006 - nodes in this community are weakly interconnected._