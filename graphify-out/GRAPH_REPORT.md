# Graph Report - qa-team  (2026-09-28)

## Corpus Check
- 352 files · ~325,779 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 4571 nodes · 20263 edges · 172 communities (149 shown, 23 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 556 edges (avg confidence: 0.63)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a4084604`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- commands.py
- lifecycle.py
- configuration.py
- test_jira_attachments.py
- MemoryArtifactContractTests
- plan_fixture
- host_executor.py
- expect_stable_id
- refresh_plan_intake
- SetupScriptTests
- load_mapper_packet_authority
- render_ticket
- cli/__init__.py
- catalog.py
- learning_summary.py
- on-merge-sync.cjs
- jira.py
- mapper_execution.py
- audit-plan-candidates.cjs
- playwright_capture.mjs
- ModelRoutingContractTests
- schedule_ready_assignments
- start_browser_call
- MemoryStore
- run_next_remediation.py
- test_orchestration_contract.py
- plans.cjs
- wiki-graph.cjs
- attachment_lease_observation
- OrchestrationFixtures
- archive-plan.cjs
- viewer.js
- routing.cjs
- read_regular
- OrchestrationStore
- common.cjs
- timestamp_value
- scripts
- run_next_execution.py
- memory_run_finalization_fixtures.py
- record_binding.py
- github_attachments.py
- test_harness_architecture.py
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- materialize_unstarted_run
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- WorkerTurnController
- test_jira_api_upload.py
- BrowserCapabilityCache
- build_parser
- run_finalization.py
- RetestCaptureBindingTests
- write_json
- setup.sh
- package.json
- referrals.py
- validate_orchestration_state
- browser_state_commands.py
- doctor_retention.py
- DeliveryGateTests
- run_cli
- routing.js
- validate_package
- learning_loop_e2e_fixtures.py
- playwright_host.mjs
- learning_identity.py
- expect_int
- memory_commands.py
- execution/__init__.py
- build_developer_action_review
- seal_artifact
- ._authority
- JiraUploadRecoveryTests
- expect_object
- reducer.py
- feedback_comparison.py
- peer_classification.py
- test_model_policy.py
- orchestration_commands.py
- scan_fixture
- run_next.py
- ActionSelectionRemediationTests
- fail
- expect_id_list
- materialize_completed_run
- learning_plan
- MemorySanitizationCacheTests
- ._prepared
- FixtureHandler
- build_agent_identity
- SkillEvaluationTests
- HarnessError
- test_worker_turn.py
- test_learning_trace_roles.py
- reconcile-merges.cjs
- run_next_preplan.py
- core.py
- test_skill_evals.py
- _process_record
- build_result_handoff
- run_skill_evals.py
- browser_bindings.py
- performance.py
- persistence.py
- BrowserFixture
- run_trial
- cms_plan_fixture
- run_process
- manifest_build.py
- validate_memory_artifact
- finalization.py
- workflow_promotion_basis
- GitHubScreenshotsTests
- SecretScanCacheTests
- build_run_next_batch
- assert_session_cleanup
- refresh-issue-state.cjs
- doctor.py
- rendering.py
- compile_reuse_input
- learning_commands.py
- CompanionHostTests
- test_observations_action_handoff.py
- .initialize
- Q: How should the GitHub issue creator and Jira ticket creator be generalized for global use without QA Team, CEC, handoff, or screenshot coupling?
- CompanionIntegrityTests
- Path
- RunNextTailContractTests
- CaptureLocatorBindingTests
- run_next_delivery.py
- project_companions
- Q: CEC is just one project though - we shouldn't be targeting one project - those fields exist on bug tickets no matter what project
- Q: Adversarially review the canonical GitHub issue creator implementation before commit, push, PR, and merge.
- authority.py
- Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?
- test_performance_telemetry.py
- can_start_unbound_lead_claim
- planning/templates.py
- Q: Where should the GitHub issue creator be canonicalized and which QA Team validation and delivery contracts must it align with?
- browser.py
- browser_fixture.mjs
- PlaywrightHostTests
- storage.py
- IntakeContractTests
- assignment_lane_authority_digest
- benchmark.py
- test_referral_report.py
- authenticated-session.sh
- capture-workflow.sh
- form-automation.sh
- ticket_action.py
- report_context.py
- MidQueueFixture
- summary.py
- test_run_next_delivery_tail.py
- _derive_console_annotations
- test_performance_benchmark.py
- RunNextAdvanceTests
- validate_pr_body.cjs
- performance_commands.py
- Any
- compile_plan_assignments
- semantic-release-notes.cjs
- PullRequestBodyTests
- project_execution_queue
- ReleaseNotesTests
- chrome-devtools-mcp
- @semantic-release/github

## God Nodes (most connected - your core abstractions)
1. `fail()` - 627 edges
2. `expect_object()` - 399 edges
3. `expect_keys()` - 301 edges
4. `HarnessError` - 295 edges
5. `expect_stable_id()` - 294 edges
6. `document_digest()` - 238 edges
7. `expect_string()` - 217 edges
8. `expect_enum()` - 215 edges
9. `seal_artifact()` - 213 edges
10. `canonical_json()` - 211 edges

## Surprising Connections (you probably didn't know these)
- `prepare()` --calls--> `now()`  [INFERRED]
  evals/companions/fixture.py → scripts/tests/browser/test_execution_simplification_e2e.py
- `prepare()` --calls--> `atomic_write_json()`  [EXTRACTED]
  evals/companions/fixture.py → scripts/qa_harness_lib/core.py
- `prepare()` --calls--> `read_json()`  [EXTRACTED]
  evals/companions/fixture.py → scripts/qa_harness_lib/core.py
- `prepare()` --calls--> `seal_artifact()`  [EXTRACTED]
  evals/companions/fixture.py → scripts/qa_harness_lib/core.py
- `prepare()` --calls--> `build_intake_template()`  [EXTRACTED]
  evals/companions/fixture.py → scripts/qa_harness_lib/planning/intake.py

## Import Cycles
- None detected.

## Communities (172 total, 23 thin omitted)

### Community 0 - "commands.py"
Cohesion: 0.14
Nodes (50): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), _execute_browser_queue() (+42 more)

### Community 1 - "lifecycle.py"
Cohesion: 0.12
Nodes (45): agent_packets(), Write only isolated specialist packets into a validated stable run., _build_mapper_query(), _encoded_json(), initialize_run_learning(), _learning_path(), load_mapper_memory_recall(), load_plan_mapper_memory_recall() (+37 more)

### Community 2 - "configuration.py"
Cohesion: 0.19
Nodes (26): build_learning_session(), build_memory_configuration(), build_unconfigured_learning_session(), _canonical_memory_path(), enable_memory(), _git(), load_memory_configuration(), memory_configuration_path() (+18 more)

### Community 3 - "test_jira_attachments.py"
Cohesion: 0.10
Nodes (29): Ticket targets, validation, rendering, and tracking internals., attachment_name(), evidence_description(), main(), Any, Path, No match permits an initial upload; an uncertain upload always requires a new…, Append deterministic filename/caption bullets without changing other rich nodes. (+21 more)

### Community 5 - "plan_fixture"
Cohesion: 0.05
Nodes (40): build_finding_readiness(), Any, Project canonical findings into ready/needs-info/not-applicable rows. A ready…, _bind_workflow_sources(), cms_publish_trace_fixture(), plan_fixture(), Bind workflow source descriptors into the sealed intake authority., Overwrite fixture knowledge edges with the harness risk/scope projection. (+32 more)

### Community 6 - "host_executor.py"
Cohesion: 0.10
Nodes (27): host_worker_digest(), lead_host_input(), Any, Path, Lead-only CDP authority is derived from real host observations and process…, AgentBrowserHost, BrowserHost, execute_browser_queue() (+19 more)

### Community 7 - "expect_stable_id"
Cohesion: 0.05
Nodes (140): canonical_json(), canonical_text(), document_digest(), expect_digest(), expect_stable_id(), verify_artifact_seal(), build_handoff_validation_receipt(), Deterministic handoff validation receipts and Lead acceptance. (+132 more)

### Community 8 - "refresh_plan_intake"
Cohesion: 0.09
Nodes (7): Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), passing_handoff(), HarnessContractFinalizationTests, LeadTakeoverHandoffTests, Execute the exact queue in one Lead-first degraded lineage., Build one ordinary specialist segment from the compiled queue.

### Community 9 - "SetupScriptTests"
Cohesion: 0.13
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "load_mapper_packet_authority"
Cohesion: 0.12
Nodes (27): Any, Emit, Path, CLI persistence boundary for the structured Workflow Mapper result., Validate the Mapper result and persist its one canonical receipt., validate_mapper_result_command(), _validated_run_dir(), load_mapper_packet_authority() (+19 more)

### Community 11 - "render_ticket"
Cohesion: 0.19
Nodes (21): descendants(), JiraFormattingTests, Any, _blocks(), document(), heading(), _inline(), items() (+13 more)

### Community 12 - "cli/__init__.py"
Cohesion: 0.21
Nodes (16): advance_run(), _local_arguments(), Any, Path, Amortize CLI startup across canonical, local Lead bookkeeping commands. Every…, Allow only native-emitted local commands, with all paths in this run., dispatch(), main() (+8 more)

### Community 13 - "catalog.py"
Cohesion: 0.15
Nodes (33): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, datetime, Path (+25 more)

### Community 14 - "learning_summary.py"
Cohesion: 0.15
Nodes (23): memory_delivery_bindings(), memory_delivery_receipts_digest(), packet_rows(), Any, Normalize the persisted specialist packet set without inventing rows., Return the exact structured bindings physically carried by packet bytes., Bind the exact accepted specialist validation-receipt set., blocked_memory_learning_summary() (+15 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.11
Nodes (36): fs, { key: githubRefKey }, { loadPolicy, policyProblems }, main(), path, {
  repoRoot,
  walk,
  slash,
  digest,
  hasSymlinkComponent,
}, { spawnSync }, {
  splitFrontmatter,
  scalar,
  list,
  frontmatterProblems,
} (+28 more)

### Community 16 - "jira.py"
Cohesion: 0.13
Nodes (24): field_format(), jira_issue_identity(), jira_readback_fields(), jira_required_fields(), jira_site(), jira_summary_query(), metadata_index(), _numeric_id() (+16 more)

### Community 17 - "mapper_execution.py"
Cohesion: 0.11
Nodes (31): Validate one canonical expected or observed browser predicate/value., validate_action_observation(), build_mapper_memory_probe_result(), build_mapper_memory_projection(), _compile_record_probes(), _delivery(), _memory_status(), _packet_probes() (+23 more)

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "ModelRoutingContractTests"
Cohesion: 0.21
Nodes (3): capability_block(), escalate_first_assignment(), ModelRoutingContractTests

### Community 21 - "schedule_ready_assignments"
Cohesion: 0.14
Nodes (19): _assignment_rows(), build_assignment_lanes(), Any, Create one pristine, digest-addressed lane per assignment., Validate exact, sorted one-to-one coverage of assignment locks., Select a deterministic maximal ready set under locks and actor capacity., Reserve every selected lane with deterministic dispatch fences., Fence one specialist lane after confirmed provider-side revocation. (+11 more)

### Community 22 - "start_browser_call"
Cohesion: 0.15
Nodes (9): Any, Append the next immutable plan-compiled browser action. The caller supplies…, _seal_state(), start_browser_call(), ExecutionQueueAdversarialTests, _finish_queue(), _finish_readiness(), _plan_packet_state() (+1 more)

### Community 23 - "MemoryStore"
Cohesion: 0.12
Nodes (18): init_memory_store(), MemoryStore, Any, Path, PathLike, One JSON catalog authority with CAS-safe writes and promotion history., Persist every distinct receipt as immutable source-keyed history., Read catalog and immutable promotion history under one lock. (+10 more)

### Community 24 - "run_next_remediation.py"
Cohesion: 0.29
Nodes (23): _commit_gate(), _decision_gate(), _fix_input_action(), _load_fix_handoffs(), _load_prior_retests(), _load_remediation_plan(), _next_fix_target(), _pr_manifest_gate() (+15 more)

### Community 25 - "test_orchestration_contract.py"
Cohesion: 0.17
Nodes (10): Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_sidecars(), Validate the global claim chain and return historical/current claim state., validate_claim_history(), Enforce one assignment, handoff tip, and cleanup identity per lineage., Enforce one same-worker access probe, then freshly claimed Lead takeover. The…, validate_attempt_lineages(), validate_recovery_policy() (+2 more)

### Community 26 - "plans.cjs"
Cohesion: 0.12
Nodes (28): fromArgs(), { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, digest() (+20 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.13
Nodes (25): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, atomicWrite(), slash() (+17 more)

### Community 28 - "attachment_lease_observation"
Cohesion: 0.12
Nodes (12): attachment_lease_input_path(), Path, Project the canonical append-only input path for the next live-tab probe., attachment_lease_observation(), Build a fresh exact adapter live-handle observation for an active claim., lead_context(), BrowserAttachmentLeaseTests, claimed_context() (+4 more)

### Community 29 - "OrchestrationFixtures"
Cohesion: 0.14
Nodes (6): Validate the pre-call sidecar and reject unfenced operational calls., validate_browser_call_before(), ClaimAndCallTests, OrchestrationFixtures, RecoveryAndReducerTests, ResourceAndStorageTests

### Community 30 - "archive-plan.cjs"
Cohesion: 0.09
Nodes (38): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+30 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.15
Nodes (25): adjacency(), edgeCost(), edgeKey(), edgeType(), EVIDENCE_TYPE_PRIORITY, formatBytes(), formatGithubRef(), formatRoute() (+17 more)

### Community 33 - "read_regular"
Cohesion: 0.47
Nodes (11): _console_authorities(), ensure_peer(), handoffs_by_assignment(), load_network_authority(), load_packets(), Any, Path, Require canonical byte identity with a harness-rederived final report. (+3 more)

### Community 34 - "OrchestrationStore"
Cohesion: 0.19
Nodes (10): OrchestrationStore, Any, Path, PathLike, Create generation-zero state exactly once under the mutation lock., Apply a global transition if the complete inspected snapshot is current., Remove one lane's mutable rows so a lane CAS cannot edit peers/global authority., Merge one lane transition while accepting unrelated lane progress. (+2 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "timestamp_value"
Cohesion: 0.24
Nodes (25): _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates(), _finding_is_promotable() (+17 more)

### Community 37 - "scripts"
Cohesion: 0.08
Nodes (26): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, lint:commit, lint:commits:last, lint:pr (+18 more)

### Community 38 - "run_next_execution.py"
Cohesion: 0.29
Nodes (21): is_pending_binding_recovery(), Return whether an active lane is fenced for its one resume attempt., input_schema(), active_assignment_action(), _assignment_lane(), assignment_projection(), _binding_actor(), browser_binding_open_action() (+13 more)

### Community 39 - "memory_run_finalization_fixtures.py"
Cohesion: 0.15
Nodes (16): build_memory_feedback(), Derive every feedback field from persisted delivery and run authority., project_memory_record_for_delivery(), Seal a bounded current-state projection without changing catalog authority., AuthorityHandoffs, orchestration_state_fixture(), Reduce bound fixture handoffs through canonical risk-derived waves., canonical_delivery_authority() (+8 more)

### Community 40 - "record_binding.py"
Cohesion: 0.31
Nodes (13): _binding_case_selectors(), _binding_console_safe(), _binding_overlap(), _binding_payload(), _binding_project_match(), _binding_score(), _binding_variant_compatible(), project_memory_selection() (+5 more)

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
Cohesion: 0.10
Nodes (21): agent-browser, @commitlint/cli, @commitlint/config-conventional, husky, devDependencies, agent-browser, @commitlint/cli, @commitlint/config-conventional (+13 more)

### Community 46 - "materialize_unstarted_run"
Cohesion: 0.21
Nodes (10): _attestation(), BrowserBindingCliTests, Path, _reserved_specialist(), _schedule(), CanonicalRunNextTests, mapper_discovery(), materialize_unstarted_run() (+2 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.32
Nodes (4): node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 49 - "WorkerTurnController"
Cohesion: 0.17
Nodes (11): Any, Read the runtime-scoped cache or perform one bounded capability probe., Execute serial actions in one worker turn, yielding at the 240s budget., Fence the one recovery attempt before run-next requests a resume., One durable browser binding used by an assignment-local action loop., Use one fenced 10s recovery; otherwise revoke before assignment fallback., Own probe/open/resume/recovery while provider credentials stay adapter-local., WorkerLoopResult (+3 more)

### Community 50 - "test_jira_api_upload.py"
Cohesion: 0.11
Nodes (24): issue_destination(), JiraApi, JiraApiError, NoRedirect, numeric_id(), Any, Exception, QA-owned Jira Cloud attachment client; credentials stay in environment and… (+16 more)

### Community 51 - "BrowserCapabilityCache"
Cohesion: 0.14
Nodes (10): Protocol, BrowserBindingAdapter, BrowserCapabilityCache, Any, Path, PathLike, Disposable runtime cache; never an orchestration or evidence authority., External runtime API required for resumable specialist browser ownership.… (+2 more)

### Community 52 - "build_parser"
Cohesion: 0.32
Nodes (17): ArgumentParser, _add_action_authority_arguments(), _add_action_parsers(), add_common_input(), _add_finalization_authority_arguments(), add_github_parsers(), add_jira_parsers(), _add_ledger_arguments() (+9 more)

### Community 53 - "run_finalization.py"
Cohesion: 0.09
Nodes (54): _contradicted_rows(), plan_contradiction_quarantine(), Any, quarantine_contradicted_memory(), Recoverable catalog transition for finalized memory contradictions., Apply or resume one exact contradiction quarantine transition., Purely derive the exact contradiction quarantine transition., _review_candidate_ids() (+46 more)

### Community 55 - "write_json"
Cohesion: 0.11
Nodes (23): console_observations_fixture(), ConsoleObservationContractTests, KnownConsoleNoiseLifecycleTests, Path, MemoryAdversarialReviewTests, bind_selection(), mapper_required_intake(), MemoryBindingTests (+15 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.17
Nodes (11): description, engines, node, name, packageManager, pnpm, ignoredBuiltDependencies, private (+3 more)

### Community 58 - "referrals.py"
Cohesion: 0.12
Nodes (31): evidence_dimension(), AcceptedHandoffs, List-compatible authority carrying receipts and orchestration proof., _merge_coverage(), _merge_findings(), _merge_handoff_content(), merge_run(), _probable_duplicates() (+23 more)

### Community 59 - "validate_orchestration_state"
Cohesion: 0.18
Nodes (24): Bind every packet-compiled call to the exact lease consumed at start., validate_call_attachment_leases(), Validate sealed consequential-action authorizations by stable ID., validate_authorizations(), _deferred_recovery_assignment_ids(), Any, Private cross-artifact checks used by the orchestration state contract., Return assignments whose lane proves recovery/fallback is in flight. (+16 more)

### Community 60 - "browser_state_commands.py"
Cohesion: 0.24
Nodes (26): advance_claim(), attest_browser_binding(), bind_browser_alias(), _binding_lane_guard(), complete_call(), lead_fallback(), Any, Emit (+18 more)

### Community 61 - "doctor_retention.py"
Cohesion: 0.43
Nodes (16): _check(), _console_authority(), diagnose_retention(), _exists(), _output_state(), Any, Path, Artifact-derived retention and review state for ``memory-doctor``. (+8 more)

### Community 62 - "DeliveryGateTests"
Cohesion: 0.17
Nodes (8): collect(), layer(), main(), Path, Partition one stable flat suite without overlap or omission., shard(), DeliveryGateTests, TestSuite

### Community 63 - "run_cli"
Cohesion: 0.05
Nodes (82): advance_browser_claim(), Advance one explicit claim/release handshake transition., Real Lead CDP fallback: compiled intent through executed browser proof and…, attest_fixture_browser_binding(), bootstrap_decision(), bootstrap_decision_for_setup(), bootstrap_observation(), browser_binding_attestation() (+74 more)

### Community 65 - "validate_package"
Cohesion: 0.22
Nodes (12): Path, SkillPackageValidationTests, frontmatter(), main(), openai_interface(), Path, qualify(), Return structural errors and warnings for one skill package. (+4 more)

### Community 66 - "learning_loop_e2e_fixtures.py"
Cohesion: 0.18
Nodes (26): _bind_handoff_to_run(), _browser_result_input(), _claim_event(), drive_run_next_learning_run(), _execute_emitted_action(), _finish_assignment(), _input_for_action(), _orchestration_setup() (+18 more)

### Community 67 - "playwright_host.mjs"
Cohesion: 0.06
Nodes (53): AgentBrowserDriver, exec, executable, packagePath, require, actions, CREDENTIAL_FIELD_REFERENCE, CREDENTIAL_NAME (+45 more)

### Community 68 - "learning_identity.py"
Cohesion: 0.23
Nodes (14): build_learning_trace(), build_persisted_learning_trace(), _fixed_target(), load_persisted_mapper_validation(), project_target_agents(), Any, Roster-bound target identity projections for observable learning., Build cross-role source-to-evidence rows from persisted receipts. (+6 more)

### Community 69 - "expect_int"
Cohesion: 0.06
Nodes (66): derive_checkpoint_disposition(), expect_int(), execution_proof_index(), Any, Exact browser-result projections consumed by specialist handoffs., Validate one lossless projection of a persisted compiled-action result., Index one validated proof by planned checkpoint and executable case., Require a checkpoint to equal its ordered persisted browser results. (+58 more)

### Community 70 - "memory_commands.py"
Cohesion: 0.11
Nodes (43): _catalog_namespace(), _derive_candidates_from_sources(), _emit_review(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_doctor(), _memory_enable() (+35 more)

### Community 72 - "build_developer_action_review"
Cohesion: 0.21
Nodes (12): build_developer_action_review(), _classification(), _held_recommendation(), Any, Build a digest-bound board whose typed selections cannot drift., _recommended_selection(), _review_item(), _source_binding() (+4 more)

### Community 74 - "seal_artifact"
Cohesion: 0.23
Nodes (13): seal_artifact(), diagnose_memory(), Produce sealed, actionable health for project and optional run memory., MemoryDoctorAuthorityV2Tests, _approval(), _invoke(), MemoryReviewCliV2Tests, Any (+5 more)

### Community 77 - "expect_object"
Cohesion: 0.07
Nodes (130): Validate a benchmark design without granting it QA authority., _validate_cohort(), _validate_pair(), validate_performance_benchmark_plan(), expect_enum(), expect_keys(), expect_list(), expect_object() (+122 more)

### Community 78 - "reducer.py"
Cohesion: 0.20
Nodes (22): Any, Validate blocker domains without conflating product and harness failures., validate_blockers(), _action(), build_orchestration_summary(), derive_orchestration_verdicts(), Any, Structured blockers, deterministic next actions, and independent verdict axes. (+14 more)

### Community 79 - "feedback_comparison.py"
Cohesion: 0.19
Nodes (24): _binding_action_results(), _binding_attempts(), _comparison(), derive_feedback_evaluation(), _evidence_by_id(), _execution_result_authority(), _finding_evaluation(), _known_console_evaluation() (+16 more)

### Community 80 - "peer_classification.py"
Cohesion: 0.36
Nodes (11): _checkpoint_action(), _classified_event(), _console_events(), _execution_evidence(), _network_events(), prepare_peer_classification_authority(), Any, Machine-classified console and network inputs for peer-wave learning. (+3 more)

### Community 81 - "test_model_policy.py"
Cohesion: 0.35
Nodes (5): build_model_policy(), model_for_role(), ModelPolicyTests, Current policy, provenance boundaries, and bounded retry behavior., retry_input()

### Community 82 - "orchestration_commands.py"
Cohesion: 0.22
Nodes (23): _bootstrap_observation_path(), _bootstrap_path(), browser_bootstrap_preflight(), _canonical_state_path(), init_orchestration(), init_reference_set(), init_run(), _load_packets() (+15 more)

### Community 83 - "scan_fixture"
Cohesion: 0.05
Nodes (4): scan_fixture(), HarnessContractTests, HarnessMergeTicketingTests, HarnessTicketProviderTests

### Community 84 - "run_next.py"
Cohesion: 0.14
Nodes (37): _advance_referrals(), _all_handoff_authority(), Any, _setup_input_action(), _console_annotation_action(), authority_row(), build_run_next_action(), command_argv() (+29 more)

### Community 86 - "fail"
Cohesion: 0.05
Nodes (117): _load_skill_version(), Stable schema, status, routing, and safety constants., Read the installable skill version from its single package authority., build_assignment_identity(), fail(), Require an exact, unambiguous logical identity from the fixed roster., Project a unique task identity for one fixed-roster assignment slot., Require an exact fixed-roster identity and deterministic task slot label. (+109 more)

### Community 87 - "expect_id_list"
Cohesion: 0.09
Nodes (42): validate_cms_case(), expect_id_list(), validate_expectation_source(), _claim_requested_event(), _completed_dependency_release_sequence(), Any, Deterministic knowledge-wave claim gating and state lineage validation., Bind a fully validated peer projection to the exact pre-claim state. (+34 more)

### Community 88 - "materialize_completed_run"
Cohesion: 0.15
Nodes (22): derive_candidates(), init_memory(), materialize_completed_run(), _passing_functional_handoff(), promotion_evaluated_at(), Any, Path, Write one small, canonical, completed v12 run for memory derivation. (+14 more)

### Community 89 - "learning_plan"
Cohesion: 0.26
Nodes (7): ConsoleLearningV2Tests, observations(), selection(), learning_plan(), learning_session(), peer_authority(), PeerLearningV2Tests

### Community 91 - "._prepared"
Cohesion: 0.16
Nodes (5): ExecutionProofPromotionTests, MemoryPersistedRecallGateTests, Path, _read(), MemoryRunFinalizationV2Tests

### Community 93 - "build_agent_identity"
Cohesion: 0.19
Nodes (14): build_agent_identity(), Project one logical harness actor from the fixed role-based roster., _actual_executors(), _invoked_actors(), Any, Assigned-specialist and actual-executor reporting for finalization., Keep planned assignment identity separate from observed executors., summarize_agents() (+6 more)

### Community 94 - "SkillEvaluationTests"
Cohesion: 0.12
Nodes (3): aggregate(), load_cases(), SkillEvaluationTests

### Community 95 - "HarnessError"
Cohesion: 0.15
Nodes (30): blocked_post_finalization_report(), _clear_finalization_failure(), _console_observations(), finalize_command(), _load_persisted_failure(), _persist_finalization_failure(), _persisted_learning_evaluated_at(), _project_guarded_review() (+22 more)

### Community 96 - "test_worker_turn.py"
Cohesion: 0.18
Nodes (11): Barrier, _assignment(), _controller(), FailingOpenAdapter, FailingResumeAdapter, FakeAdapter, _resource(), _state() (+3 more)

### Community 97 - "test_learning_trace_roles.py"
Cohesion: 0.36
Nodes (7): CrossRoleLearningProjectionTests, _discovery(), _mapper_intake(), MapperMemoryReceiptTests, _packet_with_records(), Path, _result()

### Community 98 - "reconcile-merges.cjs"
Cohesion: 0.18
Nodes (17): remoteSlug(), collectPulls(), copyWikiForDryRun(), { execFileSync }, flattenPages(), fs, githubRequest(), isWikiBotPull() (+9 more)

### Community 99 - "run_next_preplan.py"
Cohesion: 0.37
Nodes (14): validate_mapper_plan_result(), _intake_required(), _load_mapper_packet(), _load_mapper_recall(), _mapper_generation_required(), _mapper_result_required(), _mapper_validation_argv(), _mapper_validation_required() (+6 more)

### Community 100 - "core.py"
Cohesion: 0.06
Nodes (58): canonical_ticket_target(), derive_disposition(), digest(), expect_bool(), has_secret(), Any, Shared constants, deterministic serialization, and validation primitives., summarize_checkpoints() (+50 more)

### Community 101 - "test_skill_evals.py"
Cohesion: 0.14
Nodes (28): child_environment(), cleanup_fingerprinted_processes(), _fingerprint_decisions(), FingerprintCleanupError, _fingerprinted_processes(), _freeze_fingerprint(), ProcessIdentity, ProcessRecord (+20 more)

### Community 102 - "_process_record"
Cohesion: 0.18
Nodes (16): _create_git_object_probe(), create_sandbox_fingerprint(), git_isolation_layout(), _git_output(), isolation_prefix(), _ProcBSDInfo, _process_record(), Path (+8 more)

### Community 103 - "build_result_handoff"
Cohesion: 0.19
Nodes (13): build_result_handoff(), _coverage(), FindingDisposition, Any, Deterministic, complete human handoff projected from accepted run artifacts., Require a one-to-one disposition for every accepted finding. Readiness is…, render_result_handoff(), _screenshot_delivery() (+5 more)

### Community 104 - "run_skill_evals.py"
Cohesion: 0.13
Nodes (21): case_operations(), operation(), prepare(), Synthetic inputs for live trials; only the shipped harness produces receipts., Bootstrap real reducer authority up to the first browser assignment., affected_skills(), _bounded_pid_list(), _darwin_libproc() (+13 more)

### Community 105 - "browser_bindings.py"
Cohesion: 0.15
Nodes (23): append_browser_binding_attestation(), append_browser_binding_revocation(), BrowserBindingStore, Any, datetime, Path, PathLike, Browser-binding attestations, revocations, and immutable receipt storage. (+15 more)

### Community 106 - "performance.py"
Cohesion: 0.20
Nodes (26): _assignment_concurrency(), _coordination_rates(), _critical_path(), _delegation_wait(), _distribution(), _execution_mode(), _expect_number(), _expect_rfc3339() (+18 more)

### Community 107 - "persistence.py"
Cohesion: 0.35
Nodes (11): browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path, Immutable persistence boundary for browser-call before/after sidecars., Return the canonical, lineage-scoped path for one call sidecar. (+3 more)

### Community 108 - "BrowserFixture"
Cohesion: 0.18
Nodes (14): author(), main(), Path, Path, reuse_summary(), prepare_browser_run(), fixture_plan(), now() (+6 more)

### Community 109 - "run_trial"
Cohesion: 0.23
Nodes (6): BrowserFixture, host_command(), run_trial(), runtime_blocker(), EvaluationFixtureTests, The evaluation oracle records real input and derives its browser source.

### Community 110 - "cms_plan_fixture"
Cohesion: 0.17
Nodes (4): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, profile_plan()

### Community 111 - "run_process"
Cohesion: 0.15
Nodes (14): _cleanup_tracked_processes(), cleanup_trial_processes(), confirm_trial_cleanup(), launch_tracked_process(), Popen, Fast-path ancestry tracker; Seatbelt fingerprinting is authoritative., Arm trusted descendant tracking before any evaluated code can run., Portable fallback for unit probes that do not run under Seatbelt. (+6 more)

### Community 112 - "manifest_build.py"
Cohesion: 0.23
Nodes (20): cms_legacy_finding_identity(), finding_key(), required_provider_fields(), tracking_key(), build_scan_plan(), Any, Deterministic tracker duplicate-scan planning., finding_screenshots() (+12 more)

### Community 113 - "validate_memory_artifact"
Cohesion: 0.16
Nodes (35): _initial_review_lineage(), _memory_review(), Validate exactly one canonical public memory artifact kind., _remember_validated_artifact(), validate_memory_artifact(), validate_memory_catalog(), build_memory_review_queue(), Bind review-required held outcomes to exact post-promotion authority. (+27 more)

### Community 114 - "finalization.py"
Cohesion: 0.15
Nodes (22): _derive_outcome(), finalize_run(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting., _summarize_coverage(), _summarize_remediation(), _summarize_tickets_findings_cleanup() (+14 more)

### Community 115 - "workflow_promotion_basis"
Cohesion: 0.38
Nodes (6): Any, Deterministic guarded-hybrid candidate promotion classifications., Return every workflow fact source as one canonical, duplicate-free set., Classify workflow authority from exact sealed-intake source membership., workflow_promotion_basis(), workflow_source_descriptors()

### Community 116 - "GitHubScreenshotsTests"
Cohesion: 0.15
Nodes (4): FakeGitHub, GitHubScreenshotsTests, Path, A saved remote model: writes replace local refs exactly as gh does.

### Community 118 - "build_run_next_batch"
Cohesion: 0.27
Nodes (8): _action_order(), build_run_next_batch(), Any, Wrap independently sealed actions in one deterministic public envelope., _snapshot_digest(), action(), assignment(), RunNextBatchTests

### Community 119 - "assert_session_cleanup"
Cohesion: 0.17
Nodes (7): assert_session_cleanup(), Path, Authentication recovery state must be gone before a run is finalized., Map the canonical validator to the evaluator's zero-tolerance gate., session_cleanup_errors(), Encrypt real recovery artifacts and reject mismatched scopes or unsafe paths., SessionRecoveryTests

### Community 120 - "refresh-issue-state.cjs"
Cohesion: 0.18
Nodes (21): advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery(), normalizeRepository(), parseGithubQuery(), ref() (+13 more)

### Community 121 - "doctor.py"
Cohesion: 0.52
Nodes (11): _canonical_read(), _doctor_check(), _encoded_json(), _feedback_state(), _packet_state(), _presence(), Any, Path (+3 more)

### Community 122 - "rendering.py"
Cohesion: 0.18
Nodes (20): jira_ticket_content(), profile_content(), Any, Project QA facts into the standalone Jira template's content contract., Provider-independent draft readiness; delivery never controls QA results., display_json_value(), _fix_source(), md_bullets() (+12 more)

### Community 123 - "compile_reuse_input"
Cohesion: 0.27
Nodes (3): compile_reuse_input(), Resolve whole workflows or individual steps; leave all coverage untouched., WorkflowReuseTests

### Community 124 - "learning_commands.py"
Cohesion: 0.14
Nodes (36): _learning_console_annotations(), _learning_feedback(), _learning_peer_insights(), _packet_authority(), _peer_predecessor_authority(), _persist_immutable(), _plan(), Any (+28 more)

### Community 125 - "CompanionHostTests"
Cohesion: 0.36
Nodes (3): CompanionHostTests, operation(), Real alternate execution, exact diagnostic targeting, and run-local recovery.

### Community 126 - "test_observations_action_handoff.py"
Cohesion: 0.22
Nodes (15): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_log() (+7 more)

### Community 128 - "Q: How should the GitHub issue creator and Jira ticket creator be generalized for global use without QA Team, CEC, handoff, or screenshot coupling?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: How should the GitHub issue creator and Jira ticket creator be generalized for global use without QA Team, CEC, handoff, or screenshot coupling?, Source Nodes

### Community 129 - "CompanionIntegrityTests"
Cohesion: 0.22
Nodes (3): CompanionIntegrityTests, CompletedProcess, Behavioral checks for companion integrity validation without launching browsers.

### Community 130 - "Path"
Cohesion: 0.49
Nodes (3): learning_session(), OrchestrationKnowledgeGateCliTests, Path

### Community 133 - "run_next_delivery.py"
Cohesion: 0.35
Nodes (17): command_action(), input_action(), ledger_flags(), _load_review_selection(), Any, Authority, Path, Deterministic ticket preparation and delivery stages for ``run-next``. (+9 more)

### Community 134 - "project_companions"
Cohesion: 0.22
Nodes (4): project_companions(), Any, Include explicit scoped expertise and tools needed by selected operations., CompanionContractTests

### Community 135 - "Q: CEC is just one project though - we shouldn't be targeting one project - those fields exist on bug tickets no matter what project"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: CEC is just one project though - we shouldn't be targeting one project - those fields exist on bug tickets no matter what project, Source Nodes

### Community 136 - "Q: Adversarially review the canonical GitHub issue creator implementation before commit, push, PR, and merge."
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Adversarially review the canonical GitHub issue creator implementation before commit, push, PR, and merge., Source Nodes

### Community 137 - "authority.py"
Cohesion: 0.12
Nodes (48): canonical_run_finalization_args(), _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), _load_finalization_remediation(), load_ledger_authority(), load_remediation_authority(), _load_run_learning_authority() (+40 more)

### Community 138 - "Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Were ticket screenshot attachments removed, and why is tickets/screenshots.py still present?, Source Nodes

### Community 139 - "test_performance_telemetry.py"
Cohesion: 0.17
Nodes (17): build_performance_span(), load_performance_spans(), measure_performance_span(), performance_span_path(), _prepare_spans_dir(), Path, Build a completed span whose duration comes only from a monotonic clock., Return the fixed non-authoritative path for one immutable span. (+9 more)

### Community 140 - "can_start_unbound_lead_claim"
Cohesion: 0.38
Nodes (6): can_start_unbound_lead_claim(), is_unbound_lead_execution(), Any, Eligibility for serialized Lead execution using attachment leases only., Exclude durable bindings and any specialist execution or takeover history., Only a fresh reserved assignment may enter the lease-only path.

### Community 141 - "planning/templates.py"
Cohesion: 0.14
Nodes (19): build_handoff_template(), _capture_index_template(), Any, Declarative specialist-handoff starter document., build_intake_template(), Return a sealed, author-editable intake starting shape., build_plan_input_template(), build_plan_template() (+11 more)

### Community 142 - "Q: Where should the GitHub issue creator be canonicalized and which QA Team validation and delivery contracts must it align with?"
Cohesion: 0.40
Nodes (4): Answer, Outcome, Q: Where should the GitHub issue creator be canonicalized and which QA Team validation and delivery contracts must it align with?, Source Nodes

### Community 143 - "browser.py"
Cohesion: 0.24
Nodes (19): Any, Validate exact after/before binding and state-specific proof., validate_browser_call_after(), assess_authorized_intermediate(), _call_timestamp(), _claim_for_call(), _intermediate_mismatch_reason(), _origin() (+11 more)

### Community 144 - "browser_fixture.mjs"
Cohesion: 0.40
Nodes (4): interactions, lines, requests, server

### Community 145 - "PlaywrightHostTests"
Cohesion: 0.18
Nodes (3): PlaywrightHost, Default pinned Playwright executor., PlaywrightHostTests

### Community 146 - "storage.py"
Cohesion: 0.21
Nodes (17): build_reference_set_paths(), build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path, Version-neutral on-disk layout for QA run artifacts. (+9 more)

### Community 147 - "IntakeContractTests"
Cohesion: 0.26
Nodes (4): affected_targets(), install_open_intake(), intake_question(), IntakeContractTests

### Community 148 - "assignment_lane_authority_digest"
Cohesion: 0.27
Nodes (10): Event, Queue, assignment_lane_authority_digest(), Locked compare-and-swap storage for the authoritative orchestration snapshot., _assignments(), _initial_state(), _mutate_worker(), OrchestrationStateStoreTests (+2 more)

### Community 149 - "benchmark.py"
Cohesion: 0.29
Nodes (17): _action_durations(), _bootstrap_median_delta(), build_matched_benchmark_report(), _cohort_report(), _derived_seed(), _distribution(), _p90(), _paired_metric() (+9 more)

### Community 150 - "test_referral_report.py"
Cohesion: 0.22
Nodes (10): append_referral_coverage(), merge_referral_outcomes(), Any, Project accepted referral completion without hiding child coverage or cleanup., Parent findings already include child candidates through canonical merge., A required child's unresolved or noncritical result cannot become a pass., referral_gaps(), completed_child() (+2 more)

### Community 154 - "ticket_action.py"
Cohesion: 0.23
Nodes (14): Resolve one canonical provider/remediation action from a validated selection., selected_action_for_tracking(), build_ticket_action(), _effective_provider_operation(), _provider_payload(), Any, Canonical per-finding authority emitted immediately before provider work., Build deterministic current-authority proof before a provider call. (+6 more)

### Community 155 - "report_context.py"
Cohesion: 0.29
Nodes (13): _action_item(), append_runtime_observation_action_board(), _observation_blocker(), Any, Final-report projection for runtime network observations., Place unresolved network work beside, but outside, FILE/FIX authority., Keep the exact, sanitized state needed to reproduce a network symptom., Require occurrence evidence plus exact finding identity/reproduction proof. (+5 more)

### Community 157 - "summary.py"
Cohesion: 0.29
Nodes (12): Reject provider filing unless FILE is selected under current authority., validate_ticket_action_authorization(), _draft_next_action(), _next_action(), Any, Ticket publication result recording and Lead handoff summary., Return deterministic ticket counts and only selected incomplete work., _summarize_finding() (+4 more)

### Community 158 - "test_run_next_delivery_tail.py"
Cohesion: 0.41
Nodes (8): _failed_handoff(), _fixed_handoff(), _ledger(), Path, _run_directory(), RunNextDeliveryTailTests, _selection(), _ticket_results()

### Community 159 - "_derive_console_annotations"
Cohesion: 0.26
Nodes (12): _active_session(), _annotation(), build_console_annotations(), _candidate_records(), _derive_console_annotations(), _exact_known_noise(), load_console_authorities(), _payload() (+4 more)

### Community 160 - "test_performance_benchmark.py"
Cohesion: 0.36
Nodes (6): benchmark_plan(), benchmark_spans(), multi_role_spans(), pair_fixture(), PerformanceBenchmarkTests, single_role_spans()

### Community 162 - "validate_pr_body.cjs"
Cohesion: 0.39
Nodes (8): fs, main(), readableText(), REQUIRED_CHECKS, REQUIRED_SECTIONS, sections(), validatePullRequestBody(), withoutComments()

### Community 163 - "performance_commands.py"
Cohesion: 0.43
Nodes (7): _benchmark(), Any, Emit, CLI handlers for explicitly non-authoritative performance telemetry., _record_span(), _reuse_summary(), _summary()

### Community 164 - "Any"
Cohesion: 0.36
Nodes (8): _candidate_match(), _case_variant_compatible(), _overlap(), Any, _qualification(), Apply deterministic relevance rules; scores only order qualified rows., _results_status(), _score()

### Community 165 - "compile_plan_assignments"
Cohesion: 0.43
Nodes (4): compile_plan_assignments(), Any, Fill derived routing for intent-only plans; retain explicit historical inputs.…, AssignmentCompilerTests

### Community 166 - "semantic-release-notes.cjs"
Cohesion: 0.46
Nodes (7): classify(), clean(), compareText(), generateNotes(), GROUPS, plural(), renderEntry()

### Community 168 - "project_execution_queue"
Cohesion: 0.40
Nodes (6): is_repeat_safe_interruption(), project_execution_queue(), Any, QueueProgress, Only interrupted nonmutating, repeat-safe reads qualify for this retry., Validate ordered calls and retain one exact result per canonical action. Lead…

## Knowledge Gaps
- **172 isolated node(s):** `{ releaseRules }`, `lines`, `interactions`, `requests`, `server` (+167 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **23 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Work-memory lessons

**Preferred sources** — corroborated by past sessions; start here.
- `ticket_action.py` (2× useful, score=1.434952587)

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `commands.py`, `lifecycle.py`, `test_jira_attachments.py`, `run_next_delivery.py`, `host_executor.py`, `expect_stable_id`, `authority.py`, `load_mapper_packet_authority`, `test_performance_telemetry.py`, `cli/__init__.py`, `catalog.py`, `learning_summary.py`, `browser.py`, `jira.py`, `mapper_execution.py`, `storage.py`, `benchmark.py`, `schedule_ready_assignments`, `start_browser_call`, `run_next_remediation.py`, `test_orchestration_contract.py`, `ticket_action.py`, `report_context.py`, `OrchestrationFixtures`, `summary.py`, `_derive_console_annotations`, `read_regular`, `timestamp_value`, `compile_plan_assignments`, `run_next_execution.py`, `project_execution_queue`, `github_attachments.py`, `referrals.py`, `validate_orchestration_state`, `browser_state_commands.py`, `run_cli`, `expect_int`, `expect_object`, `reducer.py`, `feedback_comparison.py`, `peer_classification.py`, `orchestration_commands.py`, `run_next.py`, `expect_id_list`, `HarnessError`, `run_next_preplan.py`, `core.py`, `build_result_handoff`, `browser_bindings.py`, `performance.py`, `persistence.py`, `manifest_build.py`, `validate_memory_artifact`, `finalization.py`, `build_run_next_batch`, `assert_session_cleanup`, `doctor.py`, `compile_reuse_input`, `learning_commands.py`, `test_observations_action_handoff.py`?**
  _High betweenness centrality (0.157) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `commands.py`, `lifecycle.py`, `configuration.py`, `project_companions`, `expect_stable_id`, `host_executor.py`, `authority.py`, `load_mapper_packet_authority`, `test_performance_telemetry.py`, `cli/__init__.py`, `planning/templates.py`, `learning_summary.py`, `mapper_execution.py`, `assignment_lane_authority_digest`, `MemoryStore`, `run_next_remediation.py`, `test_orchestration_contract.py`, `attachment_lease_observation`, `summary.py`, `OrchestrationFixtures`, `test_performance_benchmark.py`, `read_regular`, `OrchestrationStore`, `compile_plan_assignments`, `github_attachments.py`, `WorkerTurnController`, `test_jira_api_upload.py`, `BrowserCapabilityCache`, `run_finalization.py`, `write_json`, `referrals.py`, `doctor_retention.py`, `run_cli`, `learning_identity.py`, `expect_int`, `memory_commands.py`, `build_developer_action_review`, `seal_artifact`, `JiraUploadRecoveryTests`, `expect_object`, `test_model_policy.py`, `orchestration_commands.py`, `fail`, `MemorySanitizationCacheTests`, `._prepared`, `build_agent_identity`, `core.py`, `test_skill_evals.py`, `_process_record`, `build_result_handoff`, `run_skill_evals.py`, `browser_bindings.py`, `run_trial`, `run_process`, `manifest_build.py`, `validate_memory_artifact`, `build_run_next_batch`, `assert_session_cleanup`, `doctor.py`, `learning_commands.py`, `test_observations_action_handoff.py`, `.initialize`?**
  _High betweenness centrality (0.104) - this node is a cross-community bridge._
- **Why does `run_cli()` connect `run_cli` to `Path`, `RunNextTailContractTests`, `MemoryArtifactContractTests`, `plan_fixture`, `refresh_plan_intake`, `test_performance_telemetry.py`, `cli/__init__.py`, `ModelRoutingContractTests`, `MemoryStore`, `attachment_lease_observation`, `test_performance_benchmark.py`, `RunNextAdvanceTests`, `materialize_unstarted_run`, `write_json`, `learning_loop_e2e_fixtures.py`, `seal_artifact`, `._authority`, `materialize_completed_run`, `learning_plan`, `build_agent_identity`, `BrowserFixture`, `test_observations_action_handoff.py`, `.initialize`?**
  _High betweenness centrality (0.044) - this node is a cross-community bridge._
- **Are the 47 inferred relationships involving `HarnessError` (e.g. with `BrowserFixture` and `FingerprintCleanupError`) actually correct?**
  _`HarnessError` has 47 INFERRED edges - model-reasoned connections that need verification._
- **What connects `{ releaseRules }`, `lines`, `interactions` to the rest of the system?**
  _172 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `commands.py` be split into smaller, more focused modules?**
  _Cohesion score 0.1444121915820029 - nodes in this community are weakly interconnected._
- **Should `lifecycle.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11756168359941944 - nodes in this community are weakly interconnected._