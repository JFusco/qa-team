# Graph Report - qa-team  (2026-09-12)

## Corpus Check
- 299 files · ~286,143 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 3963 nodes · 18220 edges · 126 communities (109 shown, 17 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 568 edges (avg confidence: 0.66)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `dd1ae174`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- read_json
- lifecycle.py
- materialize_completed_run
- jira_attachments.py
- seal_artifact
- feedback.py
- jira.py
- verify_artifact_seal
- merge_run_fixture
- SetupScriptTests
- run_next_remediation.py
- doctor_retention.py
- BrowserFixture
- has_secret
- expect_bool
- on-merge-sync.cjs
- WorkerTurnController
- validate_plan
- audit-plan-candidates.cjs
- playwright_capture.mjs
- validation.py
- orchestration/__init__.py
- BrowserBindingStore
- learning_commands.py
- write_json
- storage.py
- plans.cjs
- wiki-graph.cjs
- run_cli
- test_orchestration_contract.py
- archive-plan.cjs
- viewer.js
- routing.cjs
- manifest_build.py
- @commitlint/cli
- common.cjs
- expect_keys
- scripts
- performance.py
- rendering.py
- check.cjs
- github_attachments.py
- test_harness_architecture.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- memory_run_finalization_fixtures.py
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- cli/__init__.py
- JiraApi
- performance_summary.py
- document_digest
- run_finalization_artifacts.py
- RetestCaptureBindingTests
- expect_object
- setup.sh
- package.json
- JiraUploadRecoveryTests
- GitHubScreenshotsTests
- Namespace
- doctor.py
- DeliveryGateTests
- test_orchestration_cli.py
- routing.js
- validate_skill.py
- retest.py
- playwright_host.mjs
- handoff_fixture
- core.py
- memory_commands.py
- execution/__init__.py
- collect
- configuration.py
- ._authority
- plan_fixture
- validate_observation_log
- referrals.py
- persistence.py
- run_next_delivery.py
- mapper_execution.py
- test_worker_turn.py
- orchestration_commands.py
- finalization.py
- cms_plan_fixture
- benchmark.py
- dates.cjs
- .initialize_run
- peer_authority.py
- test_referrals.py
- HarnessError
- validate_persisted_agent_packets
- ticket_action.py
- knowledge.py
- expect_string
- OrchestrationStore
- fail
- render_ticket
- pr.py
- .initialize
- semantic-release
- @semantic-release/npm
- build_result_handoff
- test_performance_benchmark.py
- span_fixture
- browser_bindings.py
- compile_plan_assignments
- test_learning_trace_roles.py
- planning/templates.py
- BrowserCapabilityCache
- performance_commands.py
- @playwright/test
- digest
- Emit
- Exception
- Authority
- expect_digest
- feedback_comparison.py
- record_binding.py
- RunNextTailContractTests
- action_review.py
- run_next.py
- Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?
- learning_identity.py
- test_run_next_delivery_tail.py

## God Nodes (most connected - your core abstractions)
1. `fail()` - 605 edges
2. `expect_object()` - 392 edges
3. `expect_keys()` - 293 edges
4. `expect_stable_id()` - 291 edges
5. `HarnessError` - 277 edges
6. `document_digest()` - 225 edges
7. `expect_string()` - 210 edges
8. `expect_enum()` - 209 edges
9. `canonical_json()` - 207 edges
10. `expect_list()` - 204 edges

## Surprising Connections (you probably didn't know these)
- `upload()` --calls--> `reconcile()`  [INFERRED]
  skills/jira-ticket-creator/scripts/jira_upload.py → scripts/qa_harness_lib/tickets/jira_attachment_files.py
- `upload()` --calls--> `screenshot_bytes()`  [INFERRED]
  skills/jira-ticket-creator/scripts/jira_upload.py → scripts/qa_harness_lib/tickets/jira_attachment_files.py
- `upload()` --calls--> `verify_staged()`  [INFERRED]
  skills/jira-ticket-creator/scripts/jira_upload.py → scripts/qa_harness_lib/tickets/jira_attachment_files.py
- `artifact_paths()` --calls--> `verify_staged()`  [INFERRED]
  skills/jira-ticket-creator/scripts/jira_upload.py → scripts/qa_harness_lib/tickets/jira_attachment_files.py
- `_mapper_packet()` --calls--> `recall_mapper_memory()`  [INFERRED]
  scripts/qa_harness_lib/cli/commands.py → scripts/qa_harness_lib/memory/lifecycle.py

## Import Cycles
- None detected.

## Communities (126 total, 17 thin omitted)

### Community 0 - "read_json"
Cohesion: 0.16
Nodes (45): Emit, _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), dispatch(), _execute_browser_queue() (+37 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.17
Nodes (33): _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall(), load_run_learning_session(), _persist_immutable() (+25 more)

### Community 2 - "materialize_completed_run"
Cohesion: 0.17
Nodes (18): derive_candidates(), init_memory(), materialize_completed_run(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation., Use the candidate artifact's sealed decision time explicitly. (+10 more)

### Community 3 - "jira_attachments.py"
Cohesion: 0.08
Nodes (30): Ticket targets, validation, rendering, and tracking internals., Any, Path, Bind opt-in Jira screenshots to reviewed QA evidence and delivery receipts., stage_action_screenshots(), validate_action_bundle(), verify_action_screenshots(), Any (+22 more)

### Community 4 - "seal_artifact"
Cohesion: 0.11
Nodes (39): seal_artifact(), _approval_map(), forget_memory(), inspect_memory(), _merged_record(), plan_memory_promotion(), promote_memory(), prune_memory() (+31 more)

### Community 5 - "feedback.py"
Cohesion: 0.12
Nodes (33): console_authority_digest(), Bind the complete validated console source/annotation pair set., memory_delivery_bindings(), memory_delivery_receipts_digest(), packet_rows(), Any, Normalize the persisted specialist packet set without inventing rows., Return the exact structured bindings physically carried by packet bytes. (+25 more)

### Community 6 - "jira.py"
Cohesion: 0.12
Nodes (23): field_format(), jira_issue_identity(), jira_readback_fields(), jira_required_fields(), jira_site(), metadata_index(), _numeric_id(), parse_jira_url() (+15 more)

### Community 7 - "verify_artifact_seal"
Cohesion: 0.08
Nodes (74): canonical_text(), verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., Validate exactly one canonical public memory artifact kind., _validate_candidates(), validate_case_selector(), validate_console_observations() (+66 more)

### Community 8 - "merge_run_fixture"
Cohesion: 0.03
Nodes (12): Overwrite fixture knowledge edges with the harness risk/scope projection., refresh_plan_knowledge(), checkpoint_result_fixture(), merge_run_fixture(), Build one typed no-orchestration checkpoint projection for unit fixtures., validation_receipts_fixture(), scan_fixture(), HarnessContractFinalizationTests (+4 more)

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "run_next_remediation.py"
Cohesion: 0.15
Nodes (36): _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target(), _pr_manifest_gate() (+28 more)

### Community 11 - "doctor_retention.py"
Cohesion: 0.14
Nodes (42): _check(), _console_authority(), diagnose_retention(), _exists(), _output_state(), Any, Path, Artifact-derived retention and review state for ``memory-doctor``. (+34 more)

### Community 12 - "BrowserFixture"
Cohesion: 0.14
Nodes (7): PlaywrightHost, One concrete JSON-lines process; credentials remain in process memory., now(), RealExecutionSimplificationTests, BrowserFixture, PlaywrightHostTests, A live HTTP + Chromium fixture with actual endpoint, target, version, and…

### Community 13 - "has_secret"
Cohesion: 0.13
Nodes (37): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+29 more)

### Community 14 - "expect_bool"
Cohesion: 0.12
Nodes (33): expect_bool(), Validate one canonical expected or observed browser predicate/value., validate_action_observation(), validate_top(), Any, Validate exact after/before binding and state-specific proof., validate_browser_call_after(), assess_authorized_intermediate() (+25 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "WorkerTurnController"
Cohesion: 0.17
Nodes (10): append_browser_binding_attestation(), Append one exact open/resume attestation to durable binding history., Any, Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local. (+2 more)

### Community 17 - "validate_plan"
Cohesion: 0.20
Nodes (30): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+22 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "validation.py"
Cohesion: 0.12
Nodes (46): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+38 more)

### Community 21 - "orchestration/__init__.py"
Cohesion: 0.09
Nodes (43): Transfer a closed specialist interruption after revocation and Lead attach., transition_to_lead_fallback(), Deterministic browser ownership, recovery, and run orchestration contracts., assignment_lane_authority_digest(), assignment_lane_authority_projection(), _assignment_rows(), build_assignment_lanes(), _optional_digest() (+35 more)

### Community 22 - "BrowserBindingStore"
Cohesion: 0.10
Nodes (24): BrowserBindingStore, Any, Path, PathLike, Immutable, non-secret materialization of provider binding receipts., seal_browser_binding_attestation(), seal_browser_binding_revocation(), host_worker_digest() (+16 more)

### Community 23 - "learning_commands.py"
Cohesion: 0.33
Nodes (20): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+12 more)

### Community 24 - "write_json"
Cohesion: 0.10
Nodes (22): console_observations_fixture(), ConsoleObservationContractTests, KnownConsoleNoiseLifecycleTests, Path, MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), MemoryBindingTests (+14 more)

### Community 25 - "storage.py"
Cohesion: 0.20
Nodes (19): build_reference_set_paths(), build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path, Version-neutral on-disk layout for QA run artifacts. (+11 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.14
Nodes (24): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+16 more)

### Community 28 - "run_cli"
Cohesion: 0.05
Nodes (54): Real Lead CDP fallback: compiled intent through executed browser proof and…, Any, Path, Execution helpers kept outside the bounded run-next test module., Shared batch-aware run-next CLI assertions for split test modules., Validate the one JSON-line envelope emitted by the run-next CLI., Return the sole independently sealed action from a validated batch., RunNextCliTestCase (+46 more)

### Community 29 - "test_orchestration_contract.py"
Cohesion: 0.06
Nodes (31): Any, Independent product, QA-orchestration, and completion verdict projection., Add one deterministic finalization blocker without weakening validation., Add deterministic finalization blockers without collapsing their domains., with_orchestration_blocker(), with_orchestration_blockers(), Validate the pre-call sidecar and reject unfenced operational calls., Validate immutable before/after pairs and per-lineage digest chains. (+23 more)

### Community 30 - "archive-plan.cjs"
Cohesion: 0.13
Nodes (24): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+16 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.15
Nodes (24): adjacency(), edgeCost(), edgeKey(), edgeType(), EVIDENCE_TYPE_PRIORITY, formatBytes(), formatGithubRef(), formatRoute() (+16 more)

### Community 33 - "manifest_build.py"
Cohesion: 0.20
Nodes (22): cms_legacy_finding_identity(), finding_key(), required_provider_fields(), tracking_key(), build_scan_plan(), Any, Deterministic tracker duplicate-scan planning., finding_screenshots() (+14 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "expect_keys"
Cohesion: 0.09
Nodes (61): expect_keys(), expect_list(), validate_expectation_source(), Validate one specialist's normalized, byte-bounded memory envelope., _validate_omissions(), _validate_packet_bindings(), validate_packet_memory(), _validate_packet_records() (+53 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+18 more)

### Community 38 - "performance.py"
Cohesion: 0.17
Nodes (18): build_performance_span(), _expect_number(), _expect_rfc3339(), load_performance_spans(), measure_performance_span(), performance_span_path(), _prepare_spans_dir(), Path (+10 more)

### Community 39 - "rendering.py"
Cohesion: 0.18
Nodes (20): jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract., Provider-independent draft readiness; delivery never controls QA results., display_json_value(), _fix_source(), md_bullets() (+12 more)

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

### Community 46 - "memory_run_finalization_fixtures.py"
Cohesion: 0.14
Nodes (17): AuthorityHandoffs, orchestration_state_fixture(), Reduce bound fixture handoffs through canonical risk-derived waves., canonical_delivery_authority(), finalize_prepared_run(), insert_record(), prepared_finalization_run(), Any (+9 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.19
Nodes (6): BaseHTTPRequestHandler, FixtureHandler, node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "cli/__init__.py"
Cohesion: 0.21
Nodes (21): ArgumentParser, main(), print_json(), Any, Stable command-line entry points., _add_action_authority_arguments(), _add_action_parsers(), add_common_input() (+13 more)

### Community 50 - "JiraApi"
Cohesion: 0.11
Nodes (12): FakeJira, JiraApiTransportTests, ResponseOpener, issue_destination(), JiraApi, JiraApiError, NoRedirect, numeric_id() (+4 more)

### Community 51 - "performance_summary.py"
Cohesion: 0.26
Nodes (20): _assignment_concurrency(), _coordination_rates(), _critical_path(), _delegation_wait(), _distribution(), _execution_mode(), _observed_envelope(), _overlap_metrics() (+12 more)

### Community 52 - "document_digest"
Cohesion: 0.07
Nodes (52): canonical_json(), document_digest(), merge_referral_candidates(), Any, Namespaced specialist findings retain source evidence and join ordinary Lead…, project_memory_delivery(), Project one assignment's compact, binding-aware memory envelope., _assignment_for_case() (+44 more)

### Community 53 - "run_finalization_artifacts.py"
Cohesion: 0.09
Nodes (58): _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition., _review_candidate_ids() (+50 more)

### Community 55 - "expect_object"
Cohesion: 0.09
Nodes (60): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), expect_id_list(), expect_object(), expect_stable_id(), Run-wide, privacy-safe network anomaly capture and Lead reconciliation. The… (+52 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 58 - "JiraUploadRecoveryTests"
Cohesion: 0.18
Nodes (12): JiraApi, Namespace, JiraUploadRecoveryTests, artifact_paths(), binding(), main(), Any, Path (+4 more)

### Community 59 - "GitHubScreenshotsTests"
Cohesion: 0.15
Nodes (4): FakeGitHub, GitHubScreenshotsTests, Path, A saved remote model: writes replace local refs exactly as gh does.

### Community 61 - "doctor.py"
Cohesion: 0.07
Nodes (36): build_unconfigured_learning_session(), _canonical_read(), diagnose_memory(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state(), _presence() (+28 more)

### Community 63 - "test_orchestration_cli.py"
Cohesion: 0.05
Nodes (62): complete_browser_call(), Any, Close the current call and bind the result to its fenced executor., _seal_state(), advance_browser_claim(), Any, Advance one explicit claim/release handshake transition., Append the next immutable plan-compiled browser action. The caller supplies… (+54 more)

### Community 66 - "retest.py"
Cohesion: 0.20
Nodes (24): expect_url(), canonical_http_origin(), CaptureTargetBinding, Any, Path, Playwright capture, evidence, and finding identity validation., Exact build and origin authority for one capture phase., Return a deterministic http(s) origin or fail closed. (+16 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.24
Nodes (12): allowedOrigins, attach(), { chromium }, consoleEvents, execute(), identity(), inScope(), lines (+4 more)

### Community 68 - "handoff_fixture"
Cohesion: 0.05
Nodes (50): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, remediation_plan_fixture(), bind_handoffs_to_packets_fixture(), capture_index_fixture(), _handoff_binding(), handoff_fixture() (+42 more)

### Community 69 - "core.py"
Cohesion: 0.16
Nodes (17): build_assignment_identity(), canonical_ticket_target(), derive_checkpoint_disposition(), derive_disposition(), Any, Shared constants, deterministic serialization, and validation primitives., Project a unique task identity for one fixed-roster assignment slot., Require an exact fixed-roster identity and deterministic task slot label. (+9 more)

### Community 70 - "memory_commands.py"
Cohesion: 0.22
Nodes (26): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _initial_review_lineage(), _load_observations(), _memory_candidates(), _memory_doctor(), _memory_enable() (+18 more)

### Community 72 - "collect"
Cohesion: 0.38
Nodes (5): collect(), layer(), main(), Path, TestSuite

### Community 74 - "configuration.py"
Cohesion: 0.18
Nodes (28): build_learning_session(), build_memory_configuration(), build_memory_review_queue(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration(), memory_configuration_path() (+20 more)

### Community 76 - "plan_fixture"
Cohesion: 0.08
Nodes (18): fixture_plan(), _bind_workflow_sources(), plan_fixture(), Bind workflow source descriptors into the sealed intake authority., Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), affected_targets(), install_open_intake() (+10 more)

### Community 77 - "validate_observation_log"
Cohesion: 0.10
Nodes (37): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_log() (+29 more)

### Community 78 - "referrals.py"
Cohesion: 0.25
Nodes (17): _child_metadata(), _child_plan(), load_referral_authority(), load_referral_summary(), Any, Path, Evidence-bound specialist referrals as bounded, independently runnable child…, Read-only rederivation: persisted summary/status is never treated as authority. (+9 more)

### Community 79 - "persistence.py"
Cohesion: 0.35
Nodes (11): browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path, Immutable persistence boundary for browser-call before/after sidecars., Return the canonical, lineage-scoped path for one call sidecar. (+3 more)

### Community 80 - "run_next_delivery.py"
Cohesion: 0.35
Nodes (17): Authority, command_action(), input_action(), ledger_flags(), _load_review_selection(), Any, Path, Deterministic ticket preparation and delivery stages for ``run-next``. (+9 more)

### Community 81 - "mapper_execution.py"
Cohesion: 0.19
Nodes (25): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), build_mapper_result() (+17 more)

### Community 82 - "test_worker_turn.py"
Cohesion: 0.16
Nodes (14): Barrier, RuntimeError, One durable browser binding used by an assignment-local action loop., WorkerTurn, _assignment(), _controller(), FailingOpenAdapter, FailingResumeAdapter (+6 more)

### Community 83 - "orchestration_commands.py"
Cohesion: 0.23
Nodes (23): agent_packets(), _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run() (+15 more)

### Community 84 - "finalization.py"
Cohesion: 0.17
Nodes (23): _derive_outcome(), finalize_run(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting., _summarize_coverage(), _summarize_remediation(), _summarize_tickets_findings_cleanup() (+15 more)

### Community 85 - "cms_plan_fixture"
Cohesion: 0.16
Nodes (6): cms_plan_fixture(), cms_publish_trace_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, passing_cms_handoff(), profile_plan()

### Community 86 - "benchmark.py"
Cohesion: 0.29
Nodes (17): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+9 more)

### Community 87 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 88 - ".initialize_run"
Cohesion: 0.29
Nodes (6): allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path, readable_probe()

### Community 89 - "peer_authority.py"
Cohesion: 0.17
Nodes (16): load_claim_peer_authority(), load_peer_classification_authority(), Any, Path, Canonical classifier authority loading for peer-wave reducers., Load the exact predecessor evidence required to claim one knowledge lane., Load exact console annotations and terminal network triage from a run., _regular_json_files() (+8 more)

### Community 90 - "test_referrals.py"
Cohesion: 0.22
Nodes (12): evidence_dimension(), AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., _merge_coverage(), _merge_findings(), _merge_handoff_content(), merge_run(), _probable_duplicates() (+4 more)

### Community 91 - "HarnessError"
Cohesion: 0.08
Nodes (44): Exception, blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at() (+36 more)

### Community 92 - "validate_persisted_agent_packets"
Cohesion: 0.16
Nodes (17): _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents(), assignment_intake_projection(), _attempt_lineage_id() (+9 more)

### Community 93 - "ticket_action.py"
Cohesion: 0.27
Nodes (12): Resolve one canonical provider/remediation action from a validated selection., selected_action_for_tracking(), build_ticket_action(), _effective_provider_operation(), _provider_payload(), Any, Canonical per-finding authority emitted immediately before provider work., Build deterministic current-authority proof before a provider call. (+4 more)

### Community 94 - "knowledge.py"
Cohesion: 0.30
Nodes (11): _claim_requested_event(), _completed_dependency_release_sequence(), Any, Deterministic knowledge-wave claim gating and state lineage validation., Bind a fully validated peer projection to the exact pre-claim state., Match every state lock to the canonical plan-derived knowledge DAG., Cross-check plan-derived locks, claim events, and immutable lineage bindings., validate_peer_claim_authority() (+3 more)

### Community 95 - "expect_string"
Cohesion: 0.09
Nodes (61): validate_cms_case(), expect_enum(), expect_shell_safe_argument(), expect_string(), expect_string_list(), Reject strings that execute or escape when a downstream CLI uses double quotes., validate_cleanup(), validate_evidence() (+53 more)

### Community 96 - "OrchestrationStore"
Cohesion: 0.13
Nodes (17): Event, Queue, OrchestrationStore, Any, Path, PathLike, Create generation-zero state exactly once under the mutation lock., Apply a global transition if the complete inspected snapshot is current. (+9 more)

### Community 97 - "fail"
Cohesion: 0.06
Nodes (91): fail(), Require an exact, unambiguous logical identity from the fixed roster., validate_agent_identity(), bind_browser_session_alias(), Any, Canonical executor-local browser alias binding., Append one proven executor-local alias to a stable browser identity., append_browser_attachment_lease() (+83 more)

### Community 98 - "render_ticket"
Cohesion: 0.19
Nodes (21): descendants(), JiraFormattingTests, Any, _blocks(), document(), heading(), _inline(), items() (+13 more)

### Community 99 - "pr.py"
Cohesion: 0.40
Nodes (10): build_pr_manifest(), pr_url_matches_source(), Any, Path, Pull-request manifest, result, and repository-template contracts., record_pr_result(), render_pr_body(), render_repository_pr_body() (+2 more)

### Community 103 - "build_result_handoff"
Cohesion: 0.11
Nodes (23): append_referral_coverage(), merge_referral_outcomes(), Any, Project accepted referral completion without hiding child coverage or cleanup., Parent findings already include child candidates through canonical merge., A required child's unresolved or noncritical result cannot become a pass., referral_gaps(), build_result_handoff() (+15 more)

### Community 104 - "test_performance_benchmark.py"
Cohesion: 0.36
Nodes (6): benchmark_plan(), benchmark_spans(), multi_role_spans(), pair_fixture(), PerformanceBenchmarkTests, single_role_spans()

### Community 105 - "span_fixture"
Cohesion: 0.47
Nodes (3): PerformanceTelemetryTests, Path, span_fixture()

### Community 106 - "browser_bindings.py"
Cohesion: 0.47
Nodes (8): datetime, Browser-binding attestations, revocations, and immutable receipt storage., _timestamp_instant(), validate_browser_binding_attestation(), validate_browser_binding_records(), validate_browser_binding_revocation(), _validate_role_title(), _validate_timestamp()

### Community 107 - "compile_plan_assignments"
Cohesion: 0.43
Nodes (4): compile_plan_assignments(), Any, Fill derived routing for intent-only plans; retain explicit historical inputs.…, AssignmentCompilerTests

### Community 108 - "test_learning_trace_roles.py"
Cohesion: 0.30
Nodes (8): CrossRoleLearningProjectionTests, _lead_only_authority(), _discovery(), _mapper_intake(), MapperMemoryReceiptTests, _packet_with_records(), Path, _result()

### Community 109 - "planning/templates.py"
Cohesion: 0.16
Nodes (18): build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document., build_intake_template(), Return a sealed, author-editable intake starting shape., build_plan_input_template(), build_plan_template() (+10 more)

### Community 110 - "BrowserCapabilityCache"
Cohesion: 0.17
Nodes (9): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+1 more)

### Community 111 - "performance_commands.py"
Cohesion: 0.48
Nodes (6): _benchmark(), Any, Emit, CLI handlers for explicitly non-authoritative performance telemetry., _record_span(), _summary()

### Community 113 - "digest"
Cohesion: 0.17
Nodes (31): digest(), _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates() (+23 more)

### Community 117 - "expect_digest"
Cohesion: 0.07
Nodes (63): expect_digest(), expect_int(), validate_finding_identity(), execution_proof_index(), Any, Exact browser-result projections consumed by specialist handoffs., Validate one lossless projection of a persisted compiled-action result., Index one validated proof by planned checkpoint and executable case. (+55 more)

### Community 121 - "feedback_comparison.py"
Cohesion: 0.19
Nodes (25): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+17 more)

### Community 122 - "record_binding.py"
Cohesion: 0.47
Nodes (9): _binding_case_selectors(), _binding_console_safe(), _binding_overlap(), _binding_payload(), _binding_project_match(), _binding_score(), _binding_variant_compatible(), Any (+1 more)

### Community 124 - "action_review.py"
Cohesion: 0.14
Nodes (29): build_action_selection_from_input(), build_developer_action_review(), build_intake_action_selection(), _classification(), _held_recommendation(), Any, Digest-bound developer action boards and typed selections., Build a digest-bound board whose typed selections cannot drift. (+21 more)

### Community 125 - "run_next.py"
Cohesion: 0.06
Nodes (106): _load_skill_version(), Stable schema, status, routing, and safety constants., Read the installable skill version from its single package authority., build_agent_identity(), Project one logical harness actor from the fixed role-based roster., Rebind a persisted decision to its observation and orchestration setup., validate_browser_bootstrap_authority(), is_pending_binding_recovery() (+98 more)

### Community 127 - "Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?, Source Nodes

### Community 129 - "learning_identity.py"
Cohesion: 0.26
Nodes (14): build_learning_trace(), build_persisted_learning_trace(), _fixed_target(), load_persisted_mapper_validation(), project_target_agents(), Any, Roster-bound target identity projections for observable learning., Build cross-role source-to-evidence rows from persisted receipts. (+6 more)

### Community 131 - "test_run_next_delivery_tail.py"
Cohesion: 0.41
Nodes (8): _failed_handoff(), _fixed_handoff(), _ledger(), Path, _run_directory(), RunNextDeliveryTailTests, _selection(), _ticket_results()

## Knowledge Gaps
- **137 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+132 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `read_json`, `lifecycle.py`, `jira_attachments.py`, `seal_artifact`, `feedback.py`, `jira.py`, `verify_artifact_seal`, `run_next_remediation.py`, `doctor_retention.py`, `has_secret`, `expect_bool`, `WorkerTurnController`, `validate_plan`, `validation.py`, `orchestration/__init__.py`, `BrowserBindingStore`, `learning_commands.py`, `storage.py`, `test_orchestration_contract.py`, `manifest_build.py`, `expect_keys`, `performance.py`, `github_attachments.py`, `performance_summary.py`, `document_digest`, `expect_object`, `doctor.py`, `test_orchestration_cli.py`, `retest.py`, `core.py`, `validate_observation_log`, `referrals.py`, `persistence.py`, `run_next_delivery.py`, `mapper_execution.py`, `orchestration_commands.py`, `finalization.py`, `benchmark.py`, `peer_authority.py`, `HarnessError`, `validate_persisted_agent_packets`, `ticket_action.py`, `knowledge.py`, `expect_string`, `pr.py`, `build_result_handoff`, `browser_bindings.py`, `compile_plan_assignments`, `digest`, `expect_digest`, `feedback_comparison.py`, `action_review.py`, `run_next.py`?**
  _High betweenness centrality (0.136) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `read_json`, `learning_identity.py`, `lifecycle.py`, `jira_attachments.py`, `seal_artifact`, `feedback.py`, `verify_artifact_seal`, `run_next_remediation.py`, `doctor_retention.py`, `expect_bool`, `WorkerTurnController`, `validation.py`, `orchestration/__init__.py`, `BrowserBindingStore`, `run_cli`, `test_orchestration_contract.py`, `manifest_build.py`, `expect_keys`, `performance.py`, `github_attachments.py`, `cli/__init__.py`, `JiraApi`, `document_digest`, `run_finalization_artifacts.py`, `JiraUploadRecoveryTests`, `doctor.py`, `test_orchestration_cli.py`, `retest.py`, `core.py`, `memory_commands.py`, `configuration.py`, `validate_observation_log`, `mapper_execution.py`, `orchestration_commands.py`, `finalization.py`, `.initialize_run`, `peer_authority.py`, `test_referrals.py`, `expect_string`, `OrchestrationStore`, `fail`, `pr.py`, `.initialize`, `build_result_handoff`, `test_performance_benchmark.py`, `span_fixture`, `browser_bindings.py`, `compile_plan_assignments`, `planning/templates.py`, `BrowserCapabilityCache`, `expect_digest`, `action_review.py`, `run_next.py`?**
  _High betweenness centrality (0.089) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `read_json`, `lifecycle.py`, `materialize_completed_run`, `test_run_next_delivery_tail.py`, `jira.py`, `merge_run_fixture`, `write_json`, `run_cli`, `memory_run_finalization_fixtures.py`, `GitHubScreenshotsTests`, `doctor.py`, `test_orchestration_cli.py`, `handoff_fixture`, `._authority`, `cms_plan_fixture`, `.initialize_run`, `test_referrals.py`, `.initialize`, `compile_plan_assignments`, `test_learning_trace_roles.py`, `feedback_comparison.py`?**
  _High betweenness centrality (0.072) - this node is a cross-community bridge._
- **Are the 35 inferred relationships involving `HarnessError` (e.g. with `AssignmentCompilerTests` and `BrowserBindingContractTests`) actually correct?**
  _`HarnessError` has 35 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _137 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `jira_attachments.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08489795918367347 - nodes in this community are weakly interconnected._
- **Should `seal_artifact` be split into smaller, more focused modules?**
  _Cohesion score 0.1073170731707317 - nodes in this community are weakly interconnected._