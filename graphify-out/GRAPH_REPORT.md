# Graph Report - qa-team  (2026-09-16)

## Corpus Check
- 321 files · ~299,212 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4172 nodes · 19186 edges · 138 communities (118 shown, 20 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 517 edges (avg confidence: 0.64)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `f4852ff1`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- lifecycle.py
- materialize_completed_run
- test_jira_attachments.py
- run_cli
- core.py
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
- BrowserBindingStore
- audit-plan-candidates.cjs
- playwright_capture.mjs
- expect_stable_id
- seal_artifact
- validate_browser_binding_records
- finalization_learning.py
- expect_object
- learning_commands.py
- plans.cjs
- wiki-graph.cjs
- test_performance_telemetry.py
- OrchestrationFixtures
- archive-plan.cjs
- viewer.js
- routing.cjs
- MemoryStore
- orchestration_commands.py
- common.cjs
- run_next_remediation.py
- scripts
- performance.py
- candidates.py
- check.cjs
- github_attachments.py
- test_harness_architecture.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- build_initial_orchestration_state
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- review_transaction.py
- test_jira_api_upload.py
- storage.py
- build_parser
- run_finalization.py
- RetestCaptureBindingTests
- expect_id_list
- setup.sh
- package.json
- JiraUploadRecoveryTests
- benchmark.py
- orchestration/__init__.py
- _completed_authority
- DeliveryGateTests
- refresh_plan_intake
- routing.js
- validate_package
- learning_loop_e2e_fixtures.py
- playwright_host.mjs
- load_mapper_packet_authority
- ledger.py
- memory_commands.py
- execution/__init__.py
- action_review.py
- configuration.py
- ._authority
- manifest_build.py
- run_next.py
- fail
- derive_feedback_evaluation
- run_next_delivery.py
- document_digest
- execute_browser_queue
- agent_packets
- doctor_retention.py
- ActionSelectionRemediationTests
- learning_summary.py
- dates.cjs
- ._prepared
- test_browser_binding_cli.py
- MemorySanitizationCacheTests
- .test_supported_cli_builds_claim_call_release_and_handoff_lineage
- FixtureHandler
- test_browser_bootstrap.py
- referrals.py
- @commitlint/cli
- OrchestrationStore
- planning/templates.py
- test_learning_trace_roles.py
- PlaywrightHostTests
- learning_identity.py
- semantic-release
- @semantic-release/npm
- finalization.py
- HarnessError
- initialize_run_learning
- record_performance_span
- RunNextAdvanceTests
- test_execution_simplification_e2e.py
- memory_run_finalization_fixtures.py
- CmsCatalogAndPlanTests
- peer_authority.py
- record_binding.py
- RunNextTailContractTests
- jira.py
- orchestration/workflow.py
- GitHubScreenshotsTests
- SecretScanCacheTests
- build_run_next_batch
- IntakeContractTests
- RuntimeError
- materialize_cli_peer_run
- build_run_next_action
- workflow_promotion_basis
- observations.py
- rendering.py
- CmsTraceAndCertificationTests
- compile_reuse_input
- Q: How should the GitHub issue creator and Jira ticket creator be generalized for global use without QA Team, CEC, handoff, or screenshot coupling?
- execution_templates.py
- AssignmentCompilerTests
- peer.py
- CaptureLocatorBindingTests
- delivery.py
- Q: Adversarially review the canonical GitHub issue creator implementation before commit, push, PR, and merge.
- Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?
- @playwright/test
- Q: Where should the GitHub issue creator be canonicalized and which QA Team validation and delivery contracts must it align with?

## God Nodes (most connected - your core abstractions)
1. `fail()` - 615 edges
2. `expect_object()` - 394 edges
3. `expect_keys()` - 296 edges
4. `expect_stable_id()` - 291 edges
5. `HarnessError` - 279 edges
6. `document_digest()` - 234 edges
7. `expect_string()` - 212 edges
8. `canonical_json()` - 211 edges
9. `seal_artifact()` - 210 edges
10. `expect_enum()` - 209 edges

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

## Communities (138 total, 20 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.13
Nodes (54): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _decision_queue(), _developer_action_review() (+46 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.23
Nodes (26): _build_mapper_query(), _encoded_json(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session(), _persist_immutable(), _plan_intake_lineage() (+18 more)

### Community 2 - "materialize_completed_run"
Cohesion: 0.13
Nodes (23): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation. (+15 more)

### Community 3 - "test_jira_attachments.py"
Cohesion: 0.10
Nodes (29): Ticket targets, validation, rendering, and tracking internals., attachment_name(), evidence_description(), main(), Any, Path, No match permits an initial upload; an uncertain upload always requires a new…, Append deterministic filename/caption bullets without changing other rich nodes. (+21 more)

### Community 4 - "run_cli"
Cohesion: 0.06
Nodes (48): Return the sole independently sealed action from a validated batch., single_run_next_action(), Compiled assignments preserve expertise/independence without risk-based waits., MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), materialize_canonical_learning_run(), MemoryBindingTests (+40 more)

### Community 5 - "core.py"
Cohesion: 0.08
Nodes (44): build_assignment_identity(), canonical_ticket_target(), derive_checkpoint_disposition(), expect_int(), has_secret(), Shared constants, deterministic serialization, and validation primitives., Require an exact, unambiguous logical identity from the fixed roster., Project a unique task identity for one fixed-roster assignment slot. (+36 more)

### Community 6 - "scan_fixture"
Cohesion: 0.04
Nodes (5): scan_fixture(), HarnessContractFinalizationTests, HarnessContractTests, HarnessMergeTicketingTests, HarnessTicketProviderTests

### Community 7 - "verify_artifact_seal"
Cohesion: 0.05
Nodes (130): canonical_text(), expect_digest(), verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., Validate exactly one canonical public memory artifact kind., Bind a process-local validation result to sealed bytes and exact context., _remember_validated_artifact() (+122 more)

### Community 8 - "plan_fixture"
Cohesion: 0.04
Nodes (50): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, _bind_workflow_sources(), cms_plan_fixture(), cms_publish_trace_fixture(), plan_fixture(), Bind workflow source descriptors into the sealed intake authority. (+42 more)

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "validate_plan"
Cohesion: 0.11
Nodes (50): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+42 more)

### Community 11 - "render_ticket"
Cohesion: 0.15
Nodes (26): jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract., descendants(), JiraFormattingTests, Verify deterministic rich-text structure, fact preservation and shared delivery., Any (+18 more)

### Community 12 - "cli/__init__.py"
Cohesion: 0.21
Nodes (16): advance_run(), _local_arguments(), Any, Path, Amortize CLI startup across canonical, local Lead bookkeeping commands. Every…, Allow only native-emitted local commands, with all paths in this run., dispatch(), main() (+8 more)

### Community 13 - "catalog.py"
Cohesion: 0.14
Nodes (36): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+28 more)

### Community 14 - "start_browser_call"
Cohesion: 0.11
Nodes (15): can_start_unbound_lead_claim(), is_unbound_lead_execution(), Any, Eligibility for serialized Lead execution using attachment leases only., Exclude durable bindings and any specialist execution or takeover history., Only a fresh reserved assignment may enter the lease-only path., advance_browser_claim(), Advance one explicit claim/release handshake transition. (+7 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "ModelRoutingContractTests"
Cohesion: 0.22
Nodes (3): capability_block(), escalate_first_assignment(), ModelRoutingContractTests

### Community 17 - "BrowserBindingStore"
Cohesion: 0.06
Nodes (36): Barrier, Protocol, BrowserBindingStore, Any, Path, PathLike, Immutable, non-secret materialization of provider binding receipts., BrowserBindingAdapter (+28 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "expect_stable_id"
Cohesion: 0.12
Nodes (38): expect_stable_id(), validate_expectation_source(), bind_browser_session_alias(), Any, Canonical executor-local browser alias binding., Append one proven executor-local alias to a stable browser identity., Any, Structured QA, product, environment, and provider blockers. (+30 more)

### Community 21 - "seal_artifact"
Cohesion: 0.08
Nodes (49): seal_artifact(), complete_browser_call(), Any, Close packet-compiled browser calls with fenced executor proof., Close the current call and bind the result to its fenced executor., _seal_state(), assignment_lane_authority_digest(), assignment_lane_authority_projection() (+41 more)

### Community 22 - "validate_browser_binding_records"
Cohesion: 0.22
Nodes (10): seal_browser_binding_attestation(), validate_browser_binding_records(), host_worker_digest(), lead_host_input(), Any, Path, Lead-only CDP authority is derived from real host observations and process…, attestation() (+2 more)

### Community 23 - "finalization_learning.py"
Cohesion: 0.19
Nodes (25): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+17 more)

### Community 24 - "expect_object"
Cohesion: 0.06
Nodes (133): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), validate_cms_case(), expect_bool(), expect_enum(), expect_keys() (+125 more)

### Community 25 - "learning_commands.py"
Cohesion: 0.13
Nodes (39): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+31 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.14
Nodes (24): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+16 more)

### Community 28 - "test_performance_telemetry.py"
Cohesion: 0.17
Nodes (13): build_performance_span(), measure_performance_span(), Build a completed span whose duration comes only from a monotonic clock., Measure and persist a complete span while preserving caller exceptions., benchmark_plan(), benchmark_spans(), multi_role_spans(), pair_fixture() (+5 more)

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
Cohesion: 0.15
Nodes (24): adjacency(), edgeCost(), edgeKey(), edgeType(), EVIDENCE_TYPE_PRIORITY, formatBytes(), formatGithubRef(), formatRoute() (+16 more)

### Community 33 - "MemoryStore"
Cohesion: 0.18
Nodes (11): init_memory_store(), MemoryStore, Any, Path, PathLike, Persist every distinct receipt as immutable source-keyed history., Read catalog and immutable promotion history under one lock., Create an empty generation-zero catalog, or verify an exact existing one. (+3 more)

### Community 34 - "orchestration_commands.py"
Cohesion: 0.24
Nodes (26): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+18 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "run_next_remediation.py"
Cohesion: 0.12
Nodes (48): _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target(), _pr_manifest_gate() (+40 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+18 more)

### Community 38 - "performance.py"
Cohesion: 0.20
Nodes (26): _assignment_concurrency(), _coordination_rates(), _critical_path(), _delegation_wait(), _distribution(), _execution_mode(), _expect_number(), _expect_rfc3339() (+18 more)

### Community 39 - "candidates.py"
Cohesion: 0.24
Nodes (24): _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates(), _finding_is_promotable() (+16 more)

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

### Community 46 - "build_initial_orchestration_state"
Cohesion: 0.17
Nodes (22): build_browser_bootstrap_decision(), _derive_capability(), Any, Bind successful attach/create proof to setup coordinates and roster authority., Build a sealed pre-orchestration decision from bounded capability evidence., Validate and rederive a sealed bootstrap decision., Rebind a persisted decision to its observation and orchestration setup., validate_browser_bootstrap_authority() (+14 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.32
Nodes (4): node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "review_transaction.py"
Cohesion: 0.18
Nodes (23): build_memory_review_queue(), Bind review-required held outcomes to exact post-promotion authority., build_learning_report(), build_memory_review_receipt(), _candidate_index(), _catalog_health(), Any, _approved_candidates() (+15 more)

### Community 50 - "test_jira_api_upload.py"
Cohesion: 0.11
Nodes (24): issue_destination(), JiraApi, JiraApiError, NoRedirect, numeric_id(), Any, Exception, QA-owned Jira Cloud attachment client; credentials stay in environment and… (+16 more)

### Community 51 - "storage.py"
Cohesion: 0.20
Nodes (19): build_reference_set_paths(), build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path, Version-neutral on-disk layout for QA run artifacts. (+11 more)

### Community 52 - "build_parser"
Cohesion: 0.32
Nodes (17): ArgumentParser, _add_action_authority_arguments(), _add_action_parsers(), add_common_input(), _add_finalization_authority_arguments(), add_github_parsers(), add_jira_parsers(), _add_ledger_arguments() (+9 more)

### Community 53 - "run_finalization.py"
Cohesion: 0.11
Nodes (38): _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition., _review_candidate_ids(), build_console_annotations() (+30 more)

### Community 55 - "expect_id_list"
Cohesion: 0.12
Nodes (37): expect_id_list(), validate_evidence_capture_reference(), execution_proof_index(), Any, Exact browser-result projections consumed by specialist handoffs., Validate one lossless projection of a persisted compiled-action result., Index one validated proof by planned checkpoint and executable case., Require a checkpoint to equal its ordered persisted browser results. (+29 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 59 - "benchmark.py"
Cohesion: 0.29
Nodes (17): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+9 more)

### Community 60 - "orchestration/__init__.py"
Cohesion: 0.07
Nodes (57): Validate the pre-call sidecar and reject unfenced operational calls., Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_before(), validate_browser_call_sidecars(), Validate the global claim chain and return historical/current claim state., validate_claim_history(), _deferred_recovery_assignment_ids(), Any (+49 more)

### Community 61 - "_completed_authority"
Cohesion: 0.17
Nodes (12): memory_delivery_bindings(), Return the exact structured bindings physically carried by packet bytes., build_memory_feedback(), Derive every feedback field from persisted delivery and run authority., _lead_only_authority(), _completed_authority(), _match(), MemoryPacketDeliveryV2Tests (+4 more)

### Community 62 - "DeliveryGateTests"
Cohesion: 0.17
Nodes (8): collect(), layer(), main(), Path, Partition one stable flat suite without overlap or omission., shard(), DeliveryGateTests, TestSuite

### Community 63 - "refresh_plan_intake"
Cohesion: 0.05
Nodes (58): attachment_lease_observation(), attest_fixture_browser_binding(), bootstrap_decision(), bootstrap_decision_for_setup(), bootstrap_observation(), browser_binding_attestation(), browser_binding_revocation(), lead_attachment_lease_observation() (+50 more)

### Community 65 - "validate_package"
Cohesion: 0.22
Nodes (12): Path, SkillPackageValidationTests, frontmatter(), main(), openai_interface(), Path, qualify(), Return structural errors and warnings for one skill package. (+4 more)

### Community 66 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.20
Nodes (23): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+15 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.24
Nodes (12): allowedOrigins, attach(), { chromium }, consoleEvents, execute(), identity(), inScope(), lines (+4 more)

### Community 68 - "load_mapper_packet_authority"
Cohesion: 0.22
Nodes (16): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), load_mapper_packet_authority() (+8 more)

### Community 69 - "ledger.py"
Cohesion: 0.18
Nodes (19): derive_disposition(), evidence_dimension(), unique_sorted(), AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., _merge_coverage(), _merge_findings(), _merge_handoff_content() (+11 more)

### Community 70 - "memory_commands.py"
Cohesion: 0.16
Nodes (33): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor() (+25 more)

### Community 72 - "action_review.py"
Cohesion: 0.11
Nodes (39): build_action_selection_from_input(), build_developer_action_review(), build_intake_action_selection(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build a digest-bound board whose typed selections cannot drift. (+31 more)

### Community 74 - "configuration.py"
Cohesion: 0.07
Nodes (61): build_learning_session(), build_memory_configuration(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration(), memory_configuration_path() (+53 more)

### Community 76 - "manifest_build.py"
Cohesion: 0.23
Nodes (20): cms_legacy_finding_identity(), finding_key(), required_provider_fields(), tracking_key(), build_scan_plan(), Any, Deterministic tracker duplicate-scan planning., finding_screenshots() (+12 more)

### Community 77 - "run_next.py"
Cohesion: 0.18
Nodes (28): Execute canonical browser work through the shipped exact-tab Playwright host., attachment_lease_receipt_path(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer(), handoffs_by_assignment(), load_network_authority() (+20 more)

### Community 78 - "fail"
Cohesion: 0.08
Nodes (56): fail(), Validate one canonical expected or observed browser predicate/value., validate_action_observation(), _packet_record(), Bind exact path parameters; never rewrite selectors, assertions or effects., _route_bind(), Any, Validate exact after/before binding and state-specific proof. (+48 more)

### Community 79 - "derive_feedback_evaluation"
Cohesion: 0.20
Nodes (21): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+13 more)

### Community 80 - "run_next_delivery.py"
Cohesion: 0.14
Nodes (33): command_action(), input_action(), ledger_flags(), _load_review_selection(), Any, Authority, Path, Deterministic ticket preparation and delivery stages for ``run-next``. (+25 more)

### Community 81 - "document_digest"
Cohesion: 0.06
Nodes (72): canonical_json(), digest(), document_digest(), project_memory_delivery(), Project one assignment's compact, binding-aware memory envelope., build_finalization_failure(), Any, Sealed authority for a failed post-finalization learning reduction. (+64 more)

### Community 82 - "execute_browser_queue"
Cohesion: 0.24
Nodes (6): execute_browser_queue(), HostFailure, _now(), Any, A host failure never authorizes replay of an already-started operation., Drive one already-reserved lane until input, mismatch, failure, or budget.…

### Community 83 - "agent_packets"
Cohesion: 0.21
Nodes (21): agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), _load_packets() (+13 more)

### Community 84 - "doctor_retention.py"
Cohesion: 0.43
Nodes (16): _check(), _console_authority(), diagnose_retention(), _exists(), _output_state(), Any, Path, Artifact-derived retention and review state for ``memory-doctor``. (+8 more)

### Community 86 - "learning_summary.py"
Cohesion: 0.15
Nodes (20): packet_rows(), Normalize the persisted specialist packet set without inventing rows., blocked_memory_learning_summary(), _counts(), disabled_memory_learning_summary(), finalize_memory_learning_summary(), _fixed_target(), _guarded_review_reason_codes() (+12 more)

### Community 87 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 88 - "._prepared"
Cohesion: 0.13
Nodes (8): ExecutionProofPromotionTests, MemoryPersistedRecallGateTests, Path, _read(), MemoryPromotionLifecycleTests, Any, Path, MemoryRunFinalizationV2Tests

### Community 89 - "test_browser_binding_cli.py"
Cohesion: 0.11
Nodes (21): seal_browser_binding_revocation(), finish_ux_assignment(), Any, Path, Shared batch-aware run-next CLI assertions for split test modules., Validate the one JSON-line envelope emitted by the run-next CLI., RunNextCliTestCase, validate_cli_run_next_batch() (+13 more)

### Community 91 - ".test_supported_cli_builds_claim_call_release_and_handoff_lineage"
Cohesion: 0.18
Nodes (7): attachment_lease_input_path(), Path, Project the canonical append-only input path for the next live-tab probe., CrossAgentBrowserIdentityCliTests, Path, OrchestrationCliPersistenceTests, Path

### Community 93 - "test_browser_bootstrap.py"
Cohesion: 0.29
Nodes (6): allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe()

### Community 94 - "referrals.py"
Cohesion: 0.24
Nodes (14): _child_metadata(), _child_plan(), load_referral_summary(), Any, Path, Evidence-bound specialist referrals as bounded, independently runnable child…, Read-only rederivation: persisted summary/status is never treated as authority., Create missing child inputs once; subsequent reductions only verify authority. (+6 more)

### Community 96 - "OrchestrationStore"
Cohesion: 0.13
Nodes (17): Event, Queue, OrchestrationStore, Any, Path, PathLike, Create generation-zero state exactly once under the mutation lock., Apply a global transition if the complete inspected snapshot is current. (+9 more)

### Community 97 - "planning/templates.py"
Cohesion: 0.18
Nodes (15): build_intake_template(), Return a sealed, author-editable intake starting shape., build_plan_input_template(), build_plan_template(), Any, Declarative intake and plan starter documents., New-run coverage intent: physical workers and waits are compiler outputs., build_result_template() (+7 more)

### Community 98 - "test_learning_trace_roles.py"
Cohesion: 0.36
Nodes (7): CrossRoleLearningProjectionTests, _discovery(), _mapper_intake(), MapperMemoryReceiptTests, _packet_with_records(), Path, _result()

### Community 99 - "PlaywrightHostTests"
Cohesion: 0.18
Nodes (3): PlaywrightHost, One concrete JSON-lines process; credentials remain in process memory., PlaywrightHostTests

### Community 100 - "learning_identity.py"
Cohesion: 0.26
Nodes (14): build_learning_trace(), build_persisted_learning_trace(), _fixed_target(), load_persisted_mapper_validation(), project_target_agents(), Any, Roster-bound target identity projections for observable learning., Build cross-role source-to-evidence rows from persisted receipts. (+6 more)

### Community 103 - "finalization.py"
Cohesion: 0.07
Nodes (47): _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents(), _derive_outcome(), finalize_run() (+39 more)

### Community 104 - "HarnessError"
Cohesion: 0.21
Nodes (11): HarnessError, Exception, Expected command failure with a stable machine-readable code., _approval_map(), plan_memory_promotion(), promote_memory(), Any, Purely derive one promotion receipt and its exact catalog-after snapshot. (+3 more)

### Community 105 - "initialize_run_learning"
Cohesion: 0.41
Nodes (7): initialize_run_learning(), Freeze run authority and execute the one run-start expiry transition., MemoryLifecycleV2Tests, Path, _read(), _run(), _workspace()

### Community 106 - "record_performance_span"
Cohesion: 0.20
Nodes (17): _benchmark(), Any, Emit, CLI handlers for explicitly non-authoritative performance telemetry., _record_span(), _reuse_summary(), _summary(), load_performance_spans() (+9 more)

### Community 108 - "test_execution_simplification_e2e.py"
Cohesion: 0.22
Nodes (13): main(), Path, reuse_summary(), prepare_browser_run(), fixture_plan(), now(), Real Lead CDP fallback: compiled intent through executed browser proof and…, RealExecutionSimplificationTests (+5 more)

### Community 109 - "memory_run_finalization_fixtures.py"
Cohesion: 0.31
Nodes (10): AuthorityHandoffs, orchestration_state_fixture(), Reduce bound fixture handoffs through canonical risk-derived waves., canonical_delivery_authority(), finalize_prepared_run(), insert_record(), prepared_finalization_run(), Any (+2 more)

### Community 111 - "peer_authority.py"
Cohesion: 0.29
Nodes (10): load_claim_peer_authority(), load_peer_classification_authority(), Any, Path, Canonical classifier authority loading for peer-wave reducers., Load the exact predecessor evidence required to claim one knowledge lane., Load exact console annotations and terminal network triage from a run., _regular_json_files() (+2 more)

### Community 112 - "record_binding.py"
Cohesion: 0.47
Nodes (9): _binding_case_selectors(), _binding_console_safe(), _binding_overlap(), _binding_payload(), _binding_project_match(), _binding_score(), _binding_variant_compatible(), Any (+1 more)

### Community 114 - "jira.py"
Cohesion: 0.13
Nodes (22): field_format(), jira_issue_identity(), jira_readback_fields(), jira_required_fields(), jira_site(), jira_summary_query(), _numeric_id(), parse_jira_url() (+14 more)

### Community 115 - "orchestration/workflow.py"
Cohesion: 0.11
Nodes (37): Stable schema, status, routing, and safety constants., append_browser_attachment_lease(), _assignment_map(), attachment_lease_status(), _build_lease(), _current_context(), _expected_executor(), next_attachment_lease_sequence() (+29 more)

### Community 116 - "GitHubScreenshotsTests"
Cohesion: 0.15
Nodes (4): FakeGitHub, GitHubScreenshotsTests, Path, A saved remote model: writes replace local refs exactly as gh does.

### Community 118 - "build_run_next_batch"
Cohesion: 0.27
Nodes (8): _action_order(), build_run_next_batch(), Any, Wrap independently sealed actions in one deterministic public envelope., _snapshot_digest(), action(), assignment(), RunNextBatchTests

### Community 119 - "IntakeContractTests"
Cohesion: 0.27
Nodes (4): affected_targets(), install_open_intake(), intake_question(), IntakeContractTests

### Community 120 - "RuntimeError"
Cohesion: 0.25
Nodes (5): RuntimeError, author(), Path, _load_skill_version(), Read the installable skill version from its single package authority.

### Community 121 - "materialize_cli_peer_run"
Cohesion: 0.51
Nodes (4): learning_session(), materialize_cli_peer_run(), OrchestrationKnowledgeGateCliTests, Path

### Community 122 - "build_run_next_action"
Cohesion: 0.13
Nodes (57): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., validate_mapper_plan_result(), _advance_referrals(), _all_handoff_authority(), _console_annotation_action(), authority_row(), build_run_next_action() (+49 more)

### Community 123 - "workflow_promotion_basis"
Cohesion: 0.38
Nodes (6): Any, Deterministic guarded-hybrid candidate promotion classifications., Return every workflow fact source as one canonical, duplicate-free set., Classify workflow authority from exact sealed-intake source membership., workflow_promotion_basis(), workflow_source_descriptors()

### Community 124 - "observations.py"
Cohesion: 0.13
Nodes (31): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Run-wide, privacy-safe network anomaly capture and Lead reconciliation. The…, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations() (+23 more)

### Community 125 - "rendering.py"
Cohesion: 0.24
Nodes (16): Provider-independent draft readiness; delivery never controls QA results., display_json_value(), _fix_source(), md_bullets(), md_escape(), md_numbered(), Any, Provider-safe Markdown ticket rendering. (+8 more)

### Community 127 - "compile_reuse_input"
Cohesion: 0.27
Nodes (3): compile_reuse_input(), Resolve whole workflows or individual steps; leave all coverage untouched., WorkflowReuseTests

### Community 128 - "Q: How should the GitHub issue creator and Jira ticket creator be generalized for global use without QA Team, CEC, handoff, or screenshot coupling?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: How should the GitHub issue creator and Jira ticket creator be generalized for global use without QA Team, CEC, handoff, or screenshot coupling?, Source Nodes

### Community 129 - "execution_templates.py"
Cohesion: 0.60
Nodes (4): build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document.

### Community 131 - "peer.py"
Cohesion: 0.13
Nodes (33): _active_session(), _checkpoint_action(), _checkpoint_action(), _classified_event(), _console_events(), _execution_evidence(), _network_events(), prepare_peer_classification_authority() (+25 more)

### Community 133 - "delivery.py"
Cohesion: 0.14
Nodes (27): memory_delivery_receipts_digest(), Any, Deterministic specialist memory delivery projection and validation., Validate one specialist's normalized, byte-bounded memory envelope., Bind the exact accepted specialist validation-receipt set., _validate_omissions(), _validate_packet_bindings(), validate_packet_memory() (+19 more)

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

- **Why does `fail()` connect `fail` to `commands.py`, `peer.py`, `test_jira_attachments.py`, `core.py`, `delivery.py`, `verify_artifact_seal`, `validate_plan`, `cli/__init__.py`, `catalog.py`, `start_browser_call`, `expect_stable_id`, `seal_artifact`, `validate_browser_binding_records`, `expect_object`, `learning_commands.py`, `orchestration_commands.py`, `run_next_remediation.py`, `performance.py`, `candidates.py`, `github_attachments.py`, `build_initial_orchestration_state`, `review_transaction.py`, `storage.py`, `expect_id_list`, `benchmark.py`, `orchestration/__init__.py`, `load_mapper_packet_authority`, `ledger.py`, `action_review.py`, `configuration.py`, `manifest_build.py`, `run_next.py`, `derive_feedback_evaluation`, `run_next_delivery.py`, `document_digest`, `execute_browser_queue`, `agent_packets`, `learning_summary.py`, `referrals.py`, `finalization.py`, `HarnessError`, `record_performance_span`, `peer_authority.py`, `jira.py`, `orchestration/workflow.py`, `build_run_next_batch`, `build_run_next_action`, `observations.py`, `compile_reuse_input`?**
  _High betweenness centrality (0.145) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `lifecycle.py`, `AssignmentCompilerTests`, `run_cli`, `core.py`, `delivery.py`, `verify_artifact_seal`, `validate_plan`, `cli/__init__.py`, `BrowserBindingStore`, `seal_artifact`, `validate_browser_binding_records`, `finalization_learning.py`, `expect_object`, `learning_commands.py`, `test_performance_telemetry.py`, `OrchestrationFixtures`, `MemoryStore`, `orchestration_commands.py`, `run_next_remediation.py`, `github_attachments.py`, `review_transaction.py`, `test_jira_api_upload.py`, `run_finalization.py`, `JiraUploadRecoveryTests`, `orchestration/__init__.py`, `refresh_plan_intake`, `load_mapper_packet_authority`, `ledger.py`, `memory_commands.py`, `action_review.py`, `configuration.py`, `manifest_build.py`, `run_next.py`, `fail`, `document_digest`, `execute_browser_queue`, `agent_packets`, `doctor_retention.py`, `learning_summary.py`, `._prepared`, `MemorySanitizationCacheTests`, `.test_supported_cli_builds_claim_call_release_and_handoff_lineage`, `test_browser_bootstrap.py`, `referrals.py`, `OrchestrationStore`, `planning/templates.py`, `learning_identity.py`, `finalization.py`, `initialize_run_learning`, `memory_run_finalization_fixtures.py`, `build_run_next_batch`, `observations.py`?**
  _High betweenness centrality (0.126) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `materialize_completed_run`, `AssignmentCompilerTests`, `run_cli`, `CaptureLocatorBindingTests`, `scan_fixture`, `start_browser_call`, `ModelRoutingContractTests`, `PlaywrightCaptureTests`, `_completed_authority`, `refresh_plan_intake`, `ledger.py`, `configuration.py`, `._authority`, `derive_feedback_evaluation`, `._prepared`, `.test_supported_cli_builds_claim_call_release_and_handoff_lineage`, `test_browser_bootstrap.py`, `referrals.py`, `test_learning_trace_roles.py`, `initialize_run_learning`, `test_execution_simplification_e2e.py`, `CmsCatalogAndPlanTests`, `jira.py`, `GitHubScreenshotsTests`, `IntakeContractTests`, `compile_reuse_input`?**
  _High betweenness centrality (0.065) - this node is a cross-community bridge._
- **Are the 36 inferred relationships involving `HarnessError` (e.g. with `AssignmentCompilerTests` and `BrowserBindingContractTests`) actually correct?**
  _`HarnessError` has 36 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _146 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1344155844155844 - nodes in this community are weakly interconnected._
- **Should `materialize_completed_run` be split into smaller, more focused modules?**
  _Cohesion score 0.12560386473429952 - nodes in this community are weakly interconnected._