# Graph Report - qa-team  (2026-09-15)

## Corpus Check
- 316 files · ~297,148 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4137 nodes · 19111 edges · 132 communities (113 shown, 19 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 540 edges (avg confidence: 0.64)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `b9cbfa5c`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- lifecycle.py
- materialize_completed_run
- test_jira_attachments.py
- command_argv
- write_json
- scan_fixture
- verify_artifact_seal
- plan_fixture
- SetupScriptTests
- validation.py
- render_ticket
- cli/__init__.py
- catalog.py
- feedback_comparison.py
- on-merge-sync.cjs
- ModelRoutingContractTests
- WorkerTurnController
- audit-plan-candidates.cjs
- playwright_capture.mjs
- validate_orchestration_state
- lanes.py
- orchestration/__init__.py
- HarnessError
- expect_string
- expect_bool
- plans.cjs
- wiki-graph.cjs
- test_performance_telemetry.py
- test_orchestration_contract.py
- archive-plan.cjs
- viewer.js
- routing.cjs
- MemoryStore
- build_run_next_action
- common.cjs
- run_next_remediation.py
- scripts
- performance.py
- core.py
- check.cjs
- github_attachments.py
- test_harness_architecture.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- bootstrap.py
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- learning_commands.py
- JiraApi
- document_digest
- build_parser
- run_finalization.py
- RetestCaptureBindingTests
- expect_list
- setup.sh
- package.json
- JiraUploadRecoveryTests
- benchmark.py
- build_initial_orchestration_state
- diagnose_memory
- DeliveryGateTests
- test_memory_cli.py
- routing.js
- validate_skill.py
- learning_loop_e2e_fixtures.py
- playwright_host.mjs
- load_mapper_packet_authority
- refresh_plan_intake
- memory_commands.py
- execution/__init__.py
- execution/handoff.py
- configuration.py
- ._authority
- manifest_build.py
- test_observations_action_handoff.py
- storage.py
- learning_summary.py
- MidQueueFixture
- test_run_next_delivery_tail.py
- persistence.py
- orchestration_commands.py
- doctor_retention.py
- ActionSelectionRemediationTests
- record_binding.py
- dates.cjs
- build_template
- doctor.py
- MemorySanitizationCacheTests
- .initialize
- BrowserCapabilityCache
- run_finalization_artifacts.py
- fail
- validate_plan
- mapper_execution.py
- expect_stable_id
- test_peer_learning_v2.py
- run_cli
- semantic-release
- @semantic-release/npm
- finalization.py
- test_performance_benchmark.py
- performance_commands.py
- RunNextAdvanceTests
- host_executor.py
- run_next_batch.py
- compile_reuse_input
- RunNextTailContractTests
- @playwright/test
- timestamp_value
- jira.py
- seal_artifact
- GitHubScreenshotsTests
- SecretScanCacheTests
- project_execution_queue
- cms_plan_fixture
- run_next_delivery.py
- run_next_execution.py
- browser.py
- action_review.py
- rendering.py
- test_orchestration_state_store.py
- run_next.py
- peer.py
- CaptureLocatorBindingTests
- expect_object
- run_next_bootstrap.py
- FixtureHandler
- husky
- Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?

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
- `JiraUploadRecoveryTests` --uses--> `JiraApi`  [INFERRED]
  scripts/tests/unit/test_jira_api_upload.py → skills/jira-ticket-creator/scripts/jira_api.py
- `JiraUploadRecoveryTests` --uses--> `JiraApiError`  [INFERRED]
  scripts/tests/unit/test_jira_api_upload.py → skills/jira-ticket-creator/scripts/jira_api.py
- `JiraUploadRecoveryTests` --uses--> `NoRedirect`  [INFERRED]
  scripts/tests/unit/test_jira_api_upload.py → skills/jira-ticket-creator/scripts/jira_api.py
- `QaApiUploadAuthorizationTests` --uses--> `JiraApi`  [INFERRED]
  scripts/tests/unit/test_jira_api_upload.py → skills/jira-ticket-creator/scripts/jira_api.py
- `QaApiUploadAuthorizationTests` --uses--> `JiraApiError`  [INFERRED]
  scripts/tests/unit/test_jira_api_upload.py → skills/jira-ticket-creator/scripts/jira_api.py

## Import Cycles
- None detected.

## Communities (132 total, 19 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.15
Nodes (49): load_ticket_action_authority(), parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., Resolve required current-authority approval for one provider write., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check() (+41 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.15
Nodes (33): _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), _persist_immutable(), _plan_intake_lineage() (+25 more)

### Community 2 - "materialize_completed_run"
Cohesion: 0.11
Nodes (26): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation. (+18 more)

### Community 3 - "test_jira_attachments.py"
Cohesion: 0.09
Nodes (31): Ticket targets, validation, rendering, and tracking internals., Any, Path, Bind opt-in Jira screenshots to reviewed QA evidence and delivery receipts., stage_action_screenshots(), validate_action_bundle(), verify_action_screenshots(), Any (+23 more)

### Community 4 - "command_argv"
Cohesion: 0.20
Nodes (20): _advance_referrals(), _all_handoff_authority(), _console_annotation_action(), command_argv(), _feedback_action(), _finalization_argv(), blocked_learning_action(), Any (+12 more)

### Community 5 - "write_json"
Cohesion: 0.07
Nodes (42): Return the sole independently sealed action from a validated batch., single_run_next_action(), MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), materialize_canonical_learning_run(), MemoryBindingTests, Any (+34 more)

### Community 6 - "scan_fixture"
Cohesion: 0.05
Nodes (4): scan_fixture(), HarnessContractTests, HarnessMergeTicketingTests, HarnessTicketProviderTests

### Community 7 - "verify_artifact_seal"
Cohesion: 0.07
Nodes (81): canonical_text(), verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., Validate exactly one canonical public memory artifact kind., Bind a process-local validation result to sealed bytes and exact context., _remember_validated_artifact(), _validate_candidates() (+73 more)

### Community 8 - "plan_fixture"
Cohesion: 0.05
Nodes (41): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, _bind_workflow_sources(), cms_publish_trace_fixture(), plan_fixture(), Bind workflow source descriptors into the sealed intake authority., Overwrite fixture knowledge edges with the harness risk/scope projection. (+33 more)

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "validation.py"
Cohesion: 0.13
Nodes (44): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+36 more)

### Community 11 - "render_ticket"
Cohesion: 0.20
Nodes (21): descendants(), JiraFormattingTests, Any, _blocks(), document(), heading(), _inline(), items() (+13 more)

### Community 12 - "cli/__init__.py"
Cohesion: 0.21
Nodes (16): advance_run(), _local_arguments(), Any, Path, Amortize CLI startup across canonical, local Lead bookkeeping commands. Every…, Allow only native-emitted local commands, with all paths in this run., dispatch(), main() (+8 more)

### Community 13 - "catalog.py"
Cohesion: 0.14
Nodes (36): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+28 more)

### Community 14 - "feedback_comparison.py"
Cohesion: 0.19
Nodes (24): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+16 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "ModelRoutingContractTests"
Cohesion: 0.21
Nodes (3): capability_block(), escalate_first_assignment(), ModelRoutingContractTests

### Community 17 - "WorkerTurnController"
Cohesion: 0.20
Nodes (8): assignment_lane_authority_digest(), Any, Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local., WorkerRecoveryResult, WorkerTurnController

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "validate_orchestration_state"
Cohesion: 0.13
Nodes (33): Bind successful attach/create proof to setup coordinates and roster authority., Validate and rederive a sealed bootstrap decision., validate_browser_bootstrap_bindings(), validate_browser_bootstrap_decision(), _deferred_recovery_assignment_ids(), Any, Private cross-artifact checks used by the orchestration state contract., Return assignments whose lane proves recovery/fallback is in flight. (+25 more)

### Community 21 - "lanes.py"
Cohesion: 0.08
Nodes (40): Barrier, assignment_lane_authority_projection(), _assignment_rows(), build_assignment_lanes(), _optional_digest(), _optional_stable_id(), Any, Per-assignment orchestration lanes and deterministic ready-set scheduling. (+32 more)

### Community 22 - "orchestration/__init__.py"
Cohesion: 0.14
Nodes (27): append_browser_binding_attestation(), append_browser_binding_revocation(), BrowserBindingStore, Any, datetime, Path, PathLike, Browser-binding attestations, revocations, and immutable receipt storage. (+19 more)

### Community 23 - "HarnessError"
Cohesion: 0.13
Nodes (31): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+23 more)

### Community 24 - "expect_string"
Cohesion: 0.12
Nodes (45): expect_enum(), expect_shell_safe_argument(), expect_string(), Reject strings that execute or escape when a downstream CLI uses double quotes., validate_cleanup(), validate_evidence(), _validate_decisions(), _normalized_origin() (+37 more)

### Community 25 - "expect_bool"
Cohesion: 0.19
Nodes (21): digest(), expect_bool(), Validate one canonical expected or observed browser predicate/value., validate_action_observation(), Sealed public contract for canonical ``run-next`` actions., _validate_learning_diagnosis(), validate_run_next_action(), Read the runtime-scoped cache or perform one bounded capability probe. (+13 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.19
Nodes (18): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+10 more)

### Community 28 - "test_performance_telemetry.py"
Cohesion: 0.17
Nodes (17): build_performance_span(), load_performance_spans(), measure_performance_span(), performance_span_path(), _prepare_spans_dir(), Path, Build a completed span whose duration comes only from a monotonic clock., Return the fixed non-authoritative path for one immutable span. (+9 more)

### Community 29 - "test_orchestration_contract.py"
Cohesion: 0.08
Nodes (20): Validate the pre-call sidecar and reject unfenced operational calls., Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_before(), validate_browser_call_sidecars(), Validate the global claim chain and return historical/current claim state., validate_claim_history(), Enforce one same-worker access probe, then freshly claimed Lead takeover. The…, validate_recovery_policy() (+12 more)

### Community 30 - "archive-plan.cjs"
Cohesion: 0.13
Nodes (24): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+16 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.11
Nodes (30): { collect, normalizeWikiRoot }, main(), parseArgs(), { repoRoot }, { route, formatRoute }, usage(), adjacency(), edgeCost() (+22 more)

### Community 33 - "MemoryStore"
Cohesion: 0.18
Nodes (11): init_memory_store(), MemoryStore, Any, Path, PathLike, Persist every distinct receipt as immutable source-keyed history., Read catalog and immutable promotion history under one lock., Create an empty generation-zero catalog, or verify an exact existing one. (+3 more)

### Community 34 - "build_run_next_action"
Cohesion: 0.31
Nodes (17): authority_row(), build_run_next_action(), Any, Path, _intake_required(), _load_mapper_packet(), _load_mapper_recall(), _mapper_generation_required() (+9 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "run_next_remediation.py"
Cohesion: 0.22
Nodes (27): _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target(), _pr_manifest_gate() (+19 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+18 more)

### Community 38 - "performance.py"
Cohesion: 0.20
Nodes (26): _assignment_concurrency(), _coordination_rates(), _critical_path(), _delegation_wait(), _distribution(), _execution_mode(), _expect_number(), _expect_rfc3339() (+18 more)

### Community 39 - "core.py"
Cohesion: 0.05
Nodes (62): validate_cms_case(), build_assignment_identity(), canonical_ticket_target(), Any, Shared constants, deterministic serialization, and validation primitives., Project a unique task identity for one fixed-roster assignment slot., Require an exact fixed-roster identity and deterministic task slot label., validate_assignment_identity() (+54 more)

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
Nodes (19): @commitlint/cli, dotenv, devDependencies, @commitlint/cli, dotenv, @semantic-release/changelog, @semantic-release/commit-analyzer, @semantic-release/git (+11 more)

### Community 46 - "bootstrap.py"
Cohesion: 0.12
Nodes (24): bind_browser_session_alias(), Any, Canonical executor-local browser alias binding., Append one proven executor-local alias to a stable browser identity., build_browser_bootstrap_decision(), _derive_capability(), Any, Bounded browser-allocation preflight and deterministic execution-mode policy. (+16 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.32
Nodes (4): node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "learning_commands.py"
Cohesion: 0.22
Nodes (26): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+18 more)

### Community 50 - "JiraApi"
Cohesion: 0.11
Nodes (22): FakeJira, JiraApiTransportTests, ResponseOpener, issue_destination(), JiraApi, JiraApiError, NoRedirect, numeric_id() (+14 more)

### Community 51 - "document_digest"
Cohesion: 0.08
Nodes (57): Canonical classifier authority loading for peer-wave reducers., canonical_json(), derive_disposition(), document_digest(), evidence_dimension(), summarize_checkpoints(), unique_sorted(), AcceptedHandoffs (+49 more)

### Community 52 - "build_parser"
Cohesion: 0.32
Nodes (17): ArgumentParser, _add_action_authority_arguments(), _add_action_parsers(), add_common_input(), _add_finalization_authority_arguments(), add_github_parsers(), add_jira_parsers(), _add_ledger_arguments() (+9 more)

### Community 53 - "run_finalization.py"
Cohesion: 0.09
Nodes (48): _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition., _review_candidate_ids() (+40 more)

### Community 55 - "expect_list"
Cohesion: 0.12
Nodes (43): expect_list(), expect_string_list(), has_secret(), validate_top(), Any, Model capability blocks and physical-agent assignment validation., validate_agent_assignments(), validate_escalation_provenance() (+35 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 59 - "benchmark.py"
Cohesion: 0.29
Nodes (17): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+9 more)

### Community 60 - "build_initial_orchestration_state"
Cohesion: 0.10
Nodes (19): can_start_unbound_lead_claim(), is_unbound_lead_execution(), Any, Eligibility for serialized Lead execution using attachment leases only., Exclude durable bindings and any specialist execution or takeover history., Only a fresh reserved assignment may enter the lease-only path., advance_browser_claim(), build_initial_orchestration_state() (+11 more)

### Community 61 - "diagnose_memory"
Cohesion: 0.11
Nodes (17): diagnose_memory(), Produce sealed, actionable health for project and optional run memory., ExecutionProofPromotionTests, MemoryDoctorAuthorityV2Tests, MemoryPersistedRecallGateTests, Path, _read(), _approval() (+9 more)

### Community 62 - "DeliveryGateTests"
Cohesion: 0.16
Nodes (8): collect(), layer(), main(), Path, Partition one stable flat suite without overlap or omission., shard(), DeliveryGateTests, TestSuite

### Community 63 - "test_memory_cli.py"
Cohesion: 0.05
Nodes (70): attachment_lease_observation(), attest_fixture_browser_binding(), bootstrap_decision(), bootstrap_decision_for_setup(), bootstrap_observation(), browser_binding_attestation(), browser_binding_revocation(), lead_attachment_lease_observation() (+62 more)

### Community 66 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.19
Nodes (25): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+17 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.24
Nodes (12): allowedOrigins, attach(), { chromium }, consoleEvents, execute(), identity(), inScope(), lines (+4 more)

### Community 68 - "load_mapper_packet_authority"
Cohesion: 0.20
Nodes (19): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), build_mapper_validation_receipt() (+11 more)

### Community 69 - "refresh_plan_intake"
Cohesion: 0.09
Nodes (7): Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), passing_handoff(), HarnessContractFinalizationTests, LeadTakeoverHandoffTests, Execute the exact queue in one Lead-first degraded lineage., Build one ordinary specialist segment from the compiled queue.

### Community 70 - "memory_commands.py"
Cohesion: 0.08
Nodes (61): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor() (+53 more)

### Community 72 - "execution/handoff.py"
Cohesion: 0.10
Nodes (37): derive_checkpoint_disposition(), execution_proof_index(), Any, Index one validated proof by planned checkpoint and executable case., Require one handoff execution for every case represented by the queue., Validate one execution's evidence and exact capture-index coverage., validate_execution_case_projection(), validate_execution_evidence() (+29 more)

### Community 74 - "configuration.py"
Cohesion: 0.19
Nodes (28): _memory_enable(), build_learning_session(), build_memory_configuration(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration() (+20 more)

### Community 76 - "manifest_build.py"
Cohesion: 0.23
Nodes (20): cms_legacy_finding_identity(), finding_key(), required_provider_fields(), tracking_key(), build_scan_plan(), Any, Deterministic tracker duplicate-scan planning., finding_screenshots() (+12 more)

### Community 77 - "test_observations_action_handoff.py"
Cohesion: 0.22
Nodes (15): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_log() (+7 more)

### Community 78 - "storage.py"
Cohesion: 0.09
Nodes (41): _child_metadata(), _child_plan(), load_referral_authority(), load_referral_summary(), Any, Path, Evidence-bound specialist referrals as bounded, independently runnable child…, Read-only rederivation: persisted summary/status is never treated as authority. (+33 more)

### Community 79 - "learning_summary.py"
Cohesion: 0.06
Nodes (54): memory_delivery_bindings(), Return the exact structured bindings physically carried by packet bytes., build_memory_feedback(), Any, Derive every feedback field from persisted delivery and run authority., Validate persisted learning authority and return its exact summary., resolve_memory_learning(), build_learning_trace() (+46 more)

### Community 80 - "MidQueueFixture"
Cohesion: 0.25
Nodes (3): MidQueueFixture, Path, LeadMidQueueFallbackTests

### Community 81 - "test_run_next_delivery_tail.py"
Cohesion: 0.41
Nodes (8): _failed_handoff(), _fixed_handoff(), _ledger(), Path, _run_directory(), RunNextDeliveryTailTests, _selection(), _ticket_results()

### Community 82 - "persistence.py"
Cohesion: 0.35
Nodes (11): browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path, Immutable persistence boundary for browser-call before/after sidecars., Return the canonical, lineage-scoped path for one call sidecar. (+3 more)

### Community 83 - "orchestration_commands.py"
Cohesion: 0.15
Nodes (32): agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run() (+24 more)

### Community 84 - "doctor_retention.py"
Cohesion: 0.22
Nodes (27): _check(), _console_authority(), diagnose_retention(), _exists(), _output_state(), Any, Path, Artifact-derived retention and review state for ``memory-doctor``. (+19 more)

### Community 86 - "record_binding.py"
Cohesion: 0.38
Nodes (11): _binding_case_selectors(), _binding_console_safe(), _binding_overlap(), _binding_payload(), _binding_project_match(), _binding_score(), _binding_variant_compatible(), project_memory_selection() (+3 more)

### Community 87 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 88 - "build_template"
Cohesion: 0.32
Nodes (7): build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document., build_template(), Any, Return a minimal validator-shaped document for agent authoring.

### Community 89 - "doctor.py"
Cohesion: 0.40
Nodes (12): _canonical_read(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state(), _presence(), Any, Path (+4 more)

### Community 92 - "BrowserCapabilityCache"
Cohesion: 0.14
Nodes (10): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+2 more)

### Community 94 - "run_finalization_artifacts.py"
Cohesion: 0.19
Nodes (26): derive_memory_effects(), build_memory_plan_impact(), _memory_ids(), Any, Deterministic plan-memory impact projection and validation., Validate plan-memory lineage and optionally its exact source artifacts., Project one plan selection into a compact deterministic lineage artifact., validate_memory_plan_impact() (+18 more)

### Community 95 - "fail"
Cohesion: 0.19
Nodes (31): expect_url(), fail(), canonical_http_origin(), CaptureTargetBinding, Any, Path, Playwright capture, evidence, and finding identity validation., Exact build and origin authority for one capture phase. (+23 more)

### Community 96 - "validate_plan"
Cohesion: 0.11
Nodes (39): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+31 more)

### Community 97 - "mapper_execution.py"
Cohesion: 0.13
Nodes (25): Require an exact, unambiguous logical identity from the fixed roster., validate_agent_identity(), build_mapper_memory_probe_result(), build_mapper_memory_projection(), _compile_record_probes(), _delivery(), _memory_status(), _packet_probes() (+17 more)

### Community 98 - "expect_stable_id"
Cohesion: 0.12
Nodes (31): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), expect_stable_id(), Any, Structured QA, product, environment, and provider blockers., Validate blocker domains without conflating product and harness failures. (+23 more)

### Community 99 - "test_peer_learning_v2.py"
Cohesion: 0.26
Nodes (7): ConsoleLearningV2Tests, observations(), selection(), learning_plan(), learning_session(), peer_authority(), PeerLearningV2Tests

### Community 100 - "run_cli"
Cohesion: 0.09
Nodes (18): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., _attestation(), BrowserBindingCliTests, Path, _reserved_specialist(), _schedule(), allocation() (+10 more)

### Community 103 - "finalization.py"
Cohesion: 0.05
Nodes (62): _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents(), _derive_outcome(), finalize_run() (+54 more)

### Community 105 - "test_performance_benchmark.py"
Cohesion: 0.36
Nodes (6): benchmark_plan(), benchmark_spans(), multi_role_spans(), pair_fixture(), PerformanceBenchmarkTests, single_role_spans()

### Community 106 - "performance_commands.py"
Cohesion: 0.43
Nodes (7): _benchmark(), Any, Emit, CLI handlers for explicitly non-authoritative performance telemetry., _record_span(), _reuse_summary(), _summary()

### Community 108 - "host_executor.py"
Cohesion: 0.06
Nodes (37): RuntimeError, author(), main(), Path, _load_skill_version(), Read the installable skill version from its single package authority., Path, reuse_summary() (+29 more)

### Community 109 - "run_next_batch.py"
Cohesion: 0.24
Nodes (11): _action_order(), build_run_next_batch(), Any, Sealed batch envelope for one or more canonical ``run-next`` actions., Validate one exact run-next batch and every nested action., Wrap independently sealed actions in one deterministic public envelope., _snapshot_digest(), validate_run_next_batch() (+3 more)

### Community 110 - "compile_reuse_input"
Cohesion: 0.24
Nodes (5): compile_reuse_input(), Bind exact path parameters; never rewrite selectors, assertions or effects., Resolve whole workflows or individual steps; leave all coverage untouched., _route_bind(), WorkflowReuseTests

### Community 113 - "timestamp_value"
Cohesion: 0.16
Nodes (33): _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates(), _finding_is_promotable() (+25 more)

### Community 114 - "jira.py"
Cohesion: 0.12
Nodes (24): field_format(), jira_issue_identity(), jira_readback_fields(), jira_required_fields(), jira_site(), jira_summary_query(), metadata_index(), _numeric_id() (+16 more)

### Community 115 - "seal_artifact"
Cohesion: 0.10
Nodes (44): Stable schema, status, routing, and safety constants., seal_artifact(), append_browser_attachment_lease(), _assignment_map(), attachment_lease_input_path(), attachment_lease_status(), _build_lease(), _current_context() (+36 more)

### Community 116 - "GitHubScreenshotsTests"
Cohesion: 0.15
Nodes (4): FakeGitHub, GitHubScreenshotsTests, Path, A saved remote model: writes replace local refs exactly as gh does.

### Community 118 - "project_execution_queue"
Cohesion: 0.36
Nodes (7): is_repeat_safe_interruption(), project_execution_queue(), Any, QueueProgress, Pure canonical queue progress across one fenced Lead takeover., Only interrupted nonmutating, repeat-safe reads qualify for this retry., Validate ordered calls and retain one exact result per canonical action. Lead…

### Community 119 - "cms_plan_fixture"
Cohesion: 0.10
Nodes (8): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, profile_plan(), affected_targets(), install_open_intake(), intake_question(), IntakeContractTests

### Community 121 - "run_next_delivery.py"
Cohesion: 0.35
Nodes (17): command_action(), input_action(), ledger_flags(), _load_review_selection(), Any, Authority, Path, Deterministic ticket preparation and delivery stages for ``run-next``. (+9 more)

### Community 122 - "run_next_execution.py"
Cohesion: 0.28
Nodes (25): is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., input_schema(), active_assignment_action(), _assignment_lane(), assignment_projection(), _binding_actor(), browser_binding_open_action() (+17 more)

### Community 123 - "browser.py"
Cohesion: 0.21
Nodes (21): Any, Validate exact after/before binding and state-specific proof., validate_browser_call_after(), assess_authorized_intermediate(), _call_timestamp(), _claim_for_call(), _intermediate_mismatch_reason(), _origin() (+13 more)

### Community 124 - "action_review.py"
Cohesion: 0.08
Nodes (49): build_action_selection_from_input(), build_developer_action_review(), build_intake_action_selection(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build a digest-bound board whose typed selections cannot drift. (+41 more)

### Community 125 - "rendering.py"
Cohesion: 0.18
Nodes (20): jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract., Provider-independent draft readiness; delivery never controls QA results., display_json_value(), _fix_source(), md_bullets() (+12 more)

### Community 126 - "test_orchestration_state_store.py"
Cohesion: 0.36
Nodes (7): Event, Queue, _assignments(), _initial_state(), _mutate_worker(), OrchestrationStateStoreTests, _validate_test_state()

### Community 129 - "run_next.py"
Cohesion: 0.22
Nodes (23): attachment_lease_receipt_path(), bind_persisted_attachment_lease_authority(), bind_persisted_bootstrap_authority(), _console_authorities(), ensure_peer(), handoffs_by_assignment(), load_network_authority(), load_packets() (+15 more)

### Community 131 - "peer.py"
Cohesion: 0.15
Nodes (27): _active_session(), build_peer_insights(), _checkpoint_action(), _checkpoint_action(), _classified_event(), _console_events(), _execution_evidence(), _network_events() (+19 more)

### Community 133 - "expect_object"
Cohesion: 0.08
Nodes (77): expect_digest(), expect_id_list(), expect_int(), expect_keys(), expect_object(), Exact browser-result projections consumed by specialist handoffs., Validate one lossless projection of a persisted compiled-action result., Require a checkpoint to equal its ordered persisted browser results. (+69 more)

### Community 134 - "run_next_bootstrap.py"
Cohesion: 0.33
Nodes (10): Rebind a persisted decision to its observation and orchestration setup., validate_browser_bootstrap_authority(), orchestration_start_action(), _preflight_command(), _present(), Any, Path, Deterministic pre-orchestration bootstrap actions for ``run-next``. (+2 more)

### Community 138 - "Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?, Source Nodes

## Knowledge Gaps
- **137 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+132 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `lifecycle.py`, `run_next.py`, `peer.py`, `command_argv`, `expect_object`, `run_next_bootstrap.py`, `verify_artifact_seal`, `test_jira_attachments.py`, `validation.py`, `cli/__init__.py`, `catalog.py`, `feedback_comparison.py`, `validate_orchestration_state`, `lanes.py`, `orchestration/__init__.py`, `HarnessError`, `expect_string`, `expect_bool`, `test_performance_telemetry.py`, `test_orchestration_contract.py`, `build_run_next_action`, `run_next_remediation.py`, `performance.py`, `core.py`, `github_attachments.py`, `bootstrap.py`, `learning_commands.py`, `document_digest`, `expect_list`, `benchmark.py`, `build_initial_orchestration_state`, `load_mapper_packet_authority`, `memory_commands.py`, `execution/handoff.py`, `manifest_build.py`, `test_observations_action_handoff.py`, `storage.py`, `learning_summary.py`, `persistence.py`, `orchestration_commands.py`, `doctor.py`, `run_finalization_artifacts.py`, `validate_plan`, `mapper_execution.py`, `expect_stable_id`, `finalization.py`, `host_executor.py`, `run_next_batch.py`, `compile_reuse_input`, `timestamp_value`, `jira.py`, `seal_artifact`, `project_execution_queue`, `run_next_delivery.py`, `run_next_execution.py`, `browser.py`, `action_review.py`?**
  _High betweenness centrality (0.156) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `lifecycle.py`, `run_next.py`, `test_jira_attachments.py`, `expect_object`, `write_json`, `verify_artifact_seal`, `plan_fixture`, `validation.py`, `cli/__init__.py`, `WorkerTurnController`, `lanes.py`, `orchestration/__init__.py`, `expect_string`, `test_performance_telemetry.py`, `test_orchestration_contract.py`, `MemoryStore`, `run_next_remediation.py`, `core.py`, `github_attachments.py`, `bootstrap.py`, `JiraApi`, `document_digest`, `run_finalization.py`, `expect_list`, `JiraUploadRecoveryTests`, `diagnose_memory`, `test_memory_cli.py`, `load_mapper_packet_authority`, `memory_commands.py`, `configuration.py`, `manifest_build.py`, `test_observations_action_handoff.py`, `storage.py`, `learning_summary.py`, `orchestration_commands.py`, `doctor_retention.py`, `build_template`, `doctor.py`, `MemorySanitizationCacheTests`, `.initialize`, `BrowserCapabilityCache`, `run_finalization_artifacts.py`, `fail`, `validate_plan`, `mapper_execution.py`, `run_cli`, `finalization.py`, `test_performance_benchmark.py`, `host_executor.py`, `run_next_batch.py`, `action_review.py`, `test_orchestration_state_store.py`?**
  _High betweenness centrality (0.107) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `lifecycle.py`, `materialize_completed_run`, `CaptureLocatorBindingTests`, `write_json`, `scan_fixture`, `feedback_comparison.py`, `ModelRoutingContractTests`, `PlaywrightCaptureTests`, `document_digest`, `build_initial_orchestration_state`, `test_memory_cli.py`, `refresh_plan_intake`, `._authority`, `storage.py`, `learning_summary.py`, `test_run_next_delivery_tail.py`, `.initialize`, `test_peer_learning_v2.py`, `run_cli`, `host_executor.py`, `jira.py`, `GitHubScreenshotsTests`, `cms_plan_fixture`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Are the 36 inferred relationships involving `HarnessError` (e.g. with `AssignmentCompilerTests` and `BrowserBindingContractTests`) actually correct?**
  _`HarnessError` has 36 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _137 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `materialize_completed_run` be split into smaller, more focused modules?**
  _Cohesion score 0.10779220779220779 - nodes in this community are weakly interconnected._
- **Should `test_jira_attachments.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09490196078431372 - nodes in this community are weakly interconnected._