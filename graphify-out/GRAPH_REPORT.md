# Graph Report - qa-team  (2026-09-09)

## Corpus Check
- 149 files · ~148,240 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1929 nodes · 8207 edges · 74 communities (57 shown, 17 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 202 edges (avg confidence: 0.57)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `4d946530`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- run_cli
- manifest.py
- artifacts.py
- expect_bool
- document_digest
- handoff_fixture
- read_json
- merge_run_fixture
- expect_list
- SetupScriptTests
- action_review.py
- expect_stable_id
- refresh_plan_intake
- catalog.py
- test_observations_action_handoff.py
- on-merge-sync.cjs
- HarnessError
- plan_fixture
- audit-plan-candidates.cjs
- playwright_capture.mjs
- MemoryStore
- expect_object
- test_orchestration_contract.py
- reducer.py
- validate_browser_call_sidecars
- merge_run
- plans.cjs
- wiki-graph.cjs
- fail
- HarnessContractTests
- archive-plan.cjs
- viewer.js
- routing.cjs
- memory_commands.py
- core.py
- common.cjs
- storage.py
- scripts
- digest
- cms_plan_fixture
- check.cjs
- cli/__init__.py
- HarnessArchitectureTests
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- canonical_json
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- ActionSelectionRemediationTests
- dates.cjs
- persistence.py
- seal_artifact
- HarnessTicketProviderTests
- RetestCaptureBindingTests
- validate_orchestration_state
- setup.sh
- package.json
- ticket_action.py
- TicketActionPreflightTests
- records.py
- cases.py
- DeliveryGateTests
- HarnessRemediationTests
- routing.js
- validate_skill.py
- @commitlint/cli
- @playwright/test
- @semantic-release/changelog
- @semantic-release/git
- @semantic-release/release-notes-generator
- execution/__init__.py
- tickets/__init__.py

## God Nodes (most connected - your core abstractions)
1. `fail()` - 300 edges
2. `expect_object()` - 196 edges
3. `expect_keys()` - 175 edges
4. `expect_stable_id()` - 158 edges
5. `expect_string()` - 146 edges
6. `expect_enum()` - 123 edges
7. `expect_list()` - 109 edges
8. `document_digest()` - 103 edges
9. `plan_fixture()` - 93 edges
10. `HarnessError` - 92 edges

## Surprising Connections (you probably didn't know these)
- `_validate()` --calls--> `validate_orchestration_state()`  [INFERRED]
  scripts/qa_harness_lib/cli/commands.py → scripts/qa_harness_lib/orchestration/contract.py
- `_mapper_packet()` --calls--> `validate_memory_artifact()`  [INFERRED]
  scripts/qa_harness_lib/cli/commands.py → scripts/qa_harness_lib/memory/artifacts.py
- `_manifest()` --calls--> `build_manifest()`  [INFERRED]
  scripts/qa_harness_lib/cli/commands.py → scripts/qa_harness_lib/tickets/manifest_build.py
- `validated_run_dir()` --calls--> `validate_run_layout()`  [INFERRED]
  scripts/qa_harness_lib/cli/orchestration_commands.py → scripts/qa_harness_lib/orchestration/storage.py
- `agent_packets()` --calls--> `validate_memory_artifact()`  [INFERRED]
  scripts/qa_harness_lib/cli/orchestration_commands.py → scripts/qa_harness_lib/memory/artifacts.py

## Import Cycles
- None detected.

## Communities (74 total, 17 thin omitted)

### Community 0 - "run_cli"
Cohesion: 0.06
Nodes (55): OrchestrationFixtures, console_observations_fixture(), ConsoleObservationContractTests, KnownConsoleNoiseLifecycleTests, Path, HandoffValidationProofTests, Path, MemoryAdversarialReviewTests (+47 more)

### Community 1 - "manifest.py"
Cohesion: 0.07
Nodes (66): cms_legacy_finding_identity(), canonical_text(), canonical_ticket_target(), finding_key(), required_provider_fields(), tracking_key(), build_scan_plan(), Any (+58 more)

### Community 2 - "artifacts.py"
Cohesion: 0.15
Nodes (36): datetime, Strict run-sidecar and catalog artifact validation., Validate exactly one canonical public memory artifact kind., validate_console_observations(), validate_memory_artifact(), validate_memory_catalog(), _validate_query(), Public constants for browser-QA memory v1. (+28 more)

### Community 3 - "expect_bool"
Cohesion: 0.16
Nodes (18): derive_checkpoint_disposition(), derive_disposition(), expect_bool(), has_secret(), Any, summarize_checkpoints(), unique_sorted(), validate_ledger() (+10 more)

### Community 4 - "document_digest"
Cohesion: 0.11
Nodes (48): _decision_queue(), _validate_remediation_artifact(), document_digest(), _derive_outcome(), finalize_run(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting. (+40 more)

### Community 5 - "handoff_fixture"
Cohesion: 0.15
Nodes (19): cms_publish_trace_fixture(), remediation_plan_fixture(), attachment_results(), AuthorityHandoffs, bind_handoffs_to_packets_fixture(), capture_index_fixture(), existing_screenshot_evidence(), _handoff_binding() (+11 more)

### Community 6 - "read_json"
Cohesion: 0.16
Nodes (52): _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), dispatch(), _finalize(), _key() (+44 more)

### Community 7 - "merge_run_fixture"
Cohesion: 0.08
Nodes (5): merge_run_fixture(), scan_fixture(), validation_receipts_fixture(), HarnessMergeTicketingTests, HarnessSecurityFinalizationTests

### Community 8 - "expect_list"
Cohesion: 0.21
Nodes (25): expect_id_list(), expect_list(), expect_string_list(), _validate_case_variants(), _validate_edge(), _validate_flake(), _validate_workflow(), Any (+17 more)

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "action_review.py"
Cohesion: 0.12
Nodes (36): build_developer_action_review(), _classification(), _held_recommendation(), parse_action_selection(), Any, Digest-bound developer action boards and one-reply selections., Build a digest-bound board whose Q IDs cannot drift between replies., Validate an optional review/selection pair against current write authority. (+28 more)

### Community 11 - "expect_stable_id"
Cohesion: 0.07
Nodes (72): expect_digest(), expect_int(), expect_stable_id(), validate_top(), verify_artifact_seal(), _prepare_handoff(), Any, Specialist handoff, triage, tracker, and result validation. (+64 more)

### Community 12 - "refresh_plan_intake"
Cohesion: 0.08
Nodes (5): Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), HarnessContractFinalizationTests, LeadTakeoverHandoffTests, Build one ordinary specialist segment with exact readiness proof.

### Community 13 - "catalog.py"
Cohesion: 0.14
Nodes (36): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, Path, CMS adapter catalog, identity resolution, and certification validation. (+28 more)

### Community 14 - "test_observations_action_handoff.py"
Cohesion: 0.16
Nodes (26): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_log() (+18 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "HarnessError"
Cohesion: 0.12
Nodes (44): Exception, Namespace, _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), load_ledger_authority(), load_remediation_authority(), load_ticket_action_authority() (+36 more)

### Community 17 - "plan_fixture"
Cohesion: 0.14
Nodes (8): plan_fixture(), affected_targets(), install_open_intake(), intake_question(), IntakeContractTests, capability_block(), escalate_first_assignment(), ModelRoutingContractTests

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "MemoryStore"
Cohesion: 0.19
Nodes (10): PathLike, init_memory_store(), MemoryStore, Any, Path, Persist every distinct receipt as immutable source-keyed history., Read catalog and immutable promotion history under one lock., One explicitly selected namespace beneath an absolute memory root. (+2 more)

### Community 21 - "expect_object"
Cohesion: 0.13
Nodes (57): expect_enum(), expect_keys(), expect_object(), expect_shell_safe_argument(), expect_string(), Reject strings that execute or escape when a downstream CLI uses double quotes., validate_capture_binding(), validate_cleanup() (+49 more)

### Community 22 - "test_orchestration_contract.py"
Cohesion: 0.14
Nodes (8): Validate the pre-call sidecar and reject unfenced operational calls., validate_browser_call_before(), Validate the global claim chain and return historical/current claim state., validate_claim_history(), ClaimAndCallTests, OrchestrationFixtures, RecoveryAndReducerTests, ResourceAndStorageTests

### Community 23 - "reducer.py"
Cohesion: 0.16
Nodes (23): derive_independent_verdicts(), Any, Independent product, QA-orchestration, and completion verdict projection., Add one deterministic finalization blocker without weakening validation., Add deterministic finalization blockers without collapsing their domains., Project canonical ledger rows into the orchestration verdict reducer., with_orchestration_blocker(), with_orchestration_blockers() (+15 more)

### Community 24 - "validate_browser_call_sidecars"
Cohesion: 0.16
Nodes (11): Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_sidecars(), Any, Enforce one assignment, handoff tip, and cleanup identity per lineage., Enforce one same-worker access probe, then freshly claimed Lead takeover., _requires_lead_fallback(), _segment_for_call(), validate_attempt_lineages() (+3 more)

### Community 25 - "merge_run"
Cohesion: 0.18
Nodes (16): evidence_dimension(), build_handoff_validation_receipt(), handoff_assignment_id(), load_handoff_validation_receipts(), Any, Path, Build deterministic proof emitted by successful handoff validation., Resolve the planned packet assignment independently of its executor. (+8 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.14
Nodes (24): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+16 more)

### Community 28 - "fail"
Cohesion: 0.23
Nodes (26): expect_url(), fail(), canonical_http_origin(), CaptureTargetBinding, Any, Path, Playwright capture, evidence, and finding identity validation., Exact build and origin authority for one capture phase. (+18 more)

### Community 30 - "archive-plan.cjs"
Cohesion: 0.13
Nodes (24): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+16 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.15
Nodes (24): adjacency(), edgeCost(), edgeKey(), edgeType(), EVIDENCE_TYPE_PRIORITY, formatBytes(), formatGithubRef(), formatRoute() (+16 more)

### Community 33 - "memory_commands.py"
Cohesion: 0.22
Nodes (23): _catalog_namespace(), _derive_candidates_from_sources(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_forget(), _memory_init(), _memory_inspect() (+15 more)

### Community 34 - "core.py"
Cohesion: 0.08
Nodes (36): Shared constants, deterministic serialization, and validation primitives., Public API for the browser-QA harness., Any, Model capability blocks and physical-agent assignment validation., validate_agent_assignments(), validate_escalation_provenance(), validate_model_capability_blocks(), Deterministic delegated-runtime Luna rejection to Terra escalation. (+28 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "storage.py"
Cohesion: 0.20
Nodes (19): build_reference_set_paths(), build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path, Version-neutral on-disk layout for QA run artifacts. (+11 more)

### Community 37 - "scripts"
Cohesion: 0.09
Nodes (22): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+14 more)

### Community 38 - "digest"
Cohesion: 0.32
Nodes (21): digest(), _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates() (+13 more)

### Community 39 - "cms_plan_fixture"
Cohesion: 0.17
Nodes (5): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, passing_cms_handoff(), profile_plan()

### Community 40 - "check.cjs"
Cohesion: 0.15
Nodes (20): fromArgs(), fs, { key: githubRefKey }, { loadPolicy, policyProblems }, main(), path, { repoRoot, walk, slash, digest, hasSymlinkComponent }, { spawnSync } (+12 more)

### Community 41 - "cli/__init__.py"
Cohesion: 0.22
Nodes (18): ArgumentParser, main(), print_json(), Any, Stable command-line entry points., _add_action_authority_arguments(), _add_action_parsers(), add_common_input() (+10 more)

### Community 42 - "HarnessArchitectureTests"
Cohesion: 0.15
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

### Community 46 - "canonical_json"
Cohesion: 0.18
Nodes (16): canonical_json(), _candidate_match(), _case_variant_compatible(), _overlap(), Any, Retrieve active, unexpired records under count and byte caps., retrieve_memory(), _score() (+8 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.19
Nodes (6): BaseHTTPRequestHandler, FixtureHandler, node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 50 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 51 - "persistence.py"
Cohesion: 0.35
Nodes (11): browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path, Immutable persistence boundary for browser-call before/after sidecars., Return the canonical, lineage-scoped path for one call sidecar. (+3 more)

### Community 52 - "seal_artifact"
Cohesion: 0.26
Nodes (16): seal_artifact(), _approval_map(), forget_memory(), _merged_record(), promote_memory(), prune_memory(), Any, Catalog promotion, inspection, revocation, and expiry operations. (+8 more)

### Community 55 - "validate_orchestration_state"
Cohesion: 0.20
Nodes (15): Stable schema, status, routing, and safety constants., Any, Validate the complete ownership/call/lineage state consumed by the reducer., validate_orchestration_state(), Deterministic browser ownership, recovery, and run orchestration contracts., advance_browser_claim(), _claim_event(), complete_browser_call() (+7 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 58 - "ticket_action.py"
Cohesion: 0.23
Nodes (14): Resolve one canonical provider/remediation action from a validated selection., selected_action_for_tracking(), build_ticket_action(), _effective_provider_operation(), _provider_payload(), Any, Canonical per-finding authority emitted immediately before provider work., Build deterministic current-authority proof before a provider call. (+6 more)

### Community 60 - "records.py"
Cohesion: 0.35
Nodes (12): _binding_case_selectors(), _binding_console_safe(), _binding_overlap(), _binding_payload(), _binding_project_match(), _binding_score(), _binding_variant_compatible(), project_memory_selection() (+4 more)

### Community 61 - "cases.py"
Cohesion: 0.38
Nodes (12): validate_expectation_source(), Any, Workflow graph and coverage-row validation for run plans., _validate_case(), _validate_case_evidence(), _validate_checkpoints(), validate_coverage(), _validate_prerequisites() (+4 more)

## Knowledge Gaps
- **124 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+119 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `manifest.py`, `artifacts.py`, `expect_bool`, `document_digest`, `read_json`, `expect_list`, `action_review.py`, `expect_stable_id`, `catalog.py`, `test_observations_action_handoff.py`, `HarnessError`, `expect_object`, `test_orchestration_contract.py`, `reducer.py`, `validate_browser_call_sidecars`, `merge_run`, `core.py`, `storage.py`, `digest`, `canonical_json`, `persistence.py`, `validate_orchestration_state`, `ticket_action.py`, `records.py`, `cases.py`?**
  _High betweenness centrality (0.078) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `run_cli`, `handoff_fixture`, `merge_run_fixture`, `cms_plan_fixture`, `refresh_plan_intake`, `TicketActionPreflightTests`?**
  _High betweenness centrality (0.056) - this node is a cross-community bridge._
- **Why does `run_cli()` connect `run_cli` to `handoff_fixture`, `cli/__init__.py`, `refresh_plan_intake`, `test_observations_action_handoff.py`, `plan_fixture`, `TicketActionPreflightTests`?**
  _High betweenness centrality (0.052) - this node is a cross-community bridge._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _124 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `run_cli` be split into smaller, more focused modules?**
  _Cohesion score 0.05519013360739979 - nodes in this community are weakly interconnected._
- **Should `manifest.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07074504442925496 - nodes in this community are weakly interconnected._
- **Should `artifacts.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14587737843551796 - nodes in this community are weakly interconnected._