# Graph Report - qa-team  (2026-09-09)

## Corpus Check
- 152 files · ~151,904 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1980 nodes · 8693 edges · 81 communities (62 shown, 19 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 196 edges (avg confidence: 0.56)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `64c77a06`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- materialize_completed_run
- manifest.py
- verify_artifact_seal
- expect_enum
- finalization.py
- handoff_fixture
- expect_object
- merge_run_fixture
- bind_selection
- SetupScriptTests
- action_review.py
- orchestration/__init__.py
- refresh_plan_intake
- catalog.py
- test_observations_action_handoff.py
- on-merge-sync.cjs
- commands.py
- plan_fixture
- audit-plan-candidates.cjs
- playwright_capture.mjs
- MemoryStore
- expect_list
- test_orchestration_contract.py
- expect_bool
- run_cli
- document_digest
- plans.cjs
- wiki-graph.cjs
- core.py
- HarnessContractTests
- archive-plan.cjs
- viewer.js
- routing.cjs
- make_query
- expect_string
- common.cjs
- expect_keys
- scripts
- validate_browser_call_sidecars
- cms_plan_fixture
- check.cjs
- parser.py
- HarnessArchitectureTests
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- browser.py
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- ActionSelectionRemediationTests
- dates.cjs
- storage.py
- manifest_build.py
- canonical_json
- RetestCaptureBindingTests
- persistence.py
- setup.sh
- package.json
- ledger.py
- TicketActionPreflightTests
- HarnessTicketProviderTests
- fail
- DeliveryGateTests
- HarnessRemediationTests
- routing.js
- validate_skill.py
- test_browser_bootstrap.py
- @playwright/test
- @semantic-release/changelog
- @semantic-release/git
- @semantic-release/release-notes-generator
- execution/__init__.py
- tickets/__init__.py
- test_console_observations.py
- ._authority
- screenshots.py
- has_secret
- claims.py
- husky
- CrossAgentBrowserIdentityCliTests

## God Nodes (most connected - your core abstractions)
1. `fail()` - 318 edges
2. `expect_object()` - 209 edges
3. `expect_keys()` - 187 edges
4. `expect_stable_id()` - 170 edges
5. `expect_string()` - 155 edges
6. `expect_enum()` - 131 edges
7. `expect_list()` - 117 edges
8. `document_digest()` - 111 edges
9. `HarnessError` - 102 edges
10. `plan_fixture()` - 97 edges

## Surprising Connections (you probably didn't know these)
- `_manifest()` --calls--> `build_manifest()`  [INFERRED]
  scripts/qa_harness_lib/cli/commands.py → scripts/qa_harness_lib/tickets/manifest_build.py
- `validate_artifact()` --indirect_call--> `validate_handoff()`  [INFERRED]
  scripts/qa_harness_lib/cli/validation.py → scripts/qa_harness_lib/execution/handoff.py
- `validate_artifact()` --indirect_call--> `validate_tracker_scan()`  [INFERRED]
  scripts/qa_harness_lib/cli/validation.py → scripts/qa_harness_lib/tickets/tracking.py
- `validate_artifact()` --indirect_call--> `validate_triage()`  [INFERRED]
  scripts/qa_harness_lib/cli/validation.py → scripts/qa_harness_lib/tickets/tracking.py
- `BrowserBootstrapCliTests` --uses--> `HarnessError`  [INFERRED]
  scripts/tests/unit/test_browser_bootstrap.py → scripts/qa_harness_lib/core.py

## Import Cycles
- None detected.

## Communities (81 total, 19 thin omitted)

### Community 0 - "materialize_completed_run"
Cohesion: 0.17
Nodes (19): MemoryFinalityTests, derive_candidates(), init_memory(), materialize_completed_run(), MemoryCandidateAuthorityTests, MemoryPromotionLifecycleTests, _passing_functional_handoff(), Any (+11 more)

### Community 1 - "manifest.py"
Cohesion: 0.21
Nodes (26): canonical_text(), _provider_payload(), Ticket gates, rendering, manifests, recording, and summaries., display_json_value(), _fix_source(), html_list(), html_text(), md_bullets() (+18 more)

### Community 2 - "verify_artifact_seal"
Cohesion: 0.07
Nodes (100): datetime, verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., Validate exactly one canonical public memory artifact kind., _validate_candidates(), validate_case_selector(), validate_console_observations() (+92 more)

### Community 3 - "expect_enum"
Cohesion: 0.16
Nodes (29): expect_digest(), expect_enum(), expect_int(), validate_top(), _prepare_handoff(), Specialist handoff, triage, tracker, and result validation., Any, Validation of canonical ledger source and takeover attribution. (+21 more)

### Community 4 - "finalization.py"
Cohesion: 0.19
Nodes (19): _derive_outcome(), finalize_run(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting., _summarize_agents(), _summarize_coverage(), _summarize_remediation() (+11 more)

### Community 5 - "handoff_fixture"
Cohesion: 0.15
Nodes (19): cms_publish_trace_fixture(), remediation_plan_fixture(), attachment_results(), AuthorityHandoffs, bind_handoffs_to_packets_fixture(), capture_index_fixture(), existing_screenshot_evidence(), _handoff_binding() (+11 more)

### Community 6 - "expect_object"
Cohesion: 0.23
Nodes (25): expect_object(), expect_shell_safe_argument(), Any, Reject strings that execute or escape when a downstream CLI uses double quotes., validate_capture_binding(), validate_cleanup(), validate_evidence(), Any (+17 more)

### Community 7 - "merge_run_fixture"
Cohesion: 0.08
Nodes (5): merge_run_fixture(), scan_fixture(), validation_receipts_fixture(), HarnessMergeTicketingTests, HarnessSecurityFinalizationTests

### Community 8 - "bind_selection"
Cohesion: 0.23
Nodes (11): bind_selection(), mapper_required_intake(), MemoryBindingTests, Any, Path, cli_json_bytes(), initialize_run_for_plan(), MemoryCliSurfaceTests (+3 more)

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "action_review.py"
Cohesion: 0.11
Nodes (37): build_developer_action_review(), _classification(), _held_recommendation(), parse_action_selection(), Any, Digest-bound developer action boards and one-reply selections., Build a digest-bound board whose Q IDs cannot drift between replies., Validate an optional review/selection pair against current write authority. (+29 more)

### Community 11 - "orchestration/__init__.py"
Cohesion: 0.12
Nodes (37): Validate and rederive a sealed bootstrap decision., validate_browser_bootstrap_decision(), Any, Aggregate validation boundary for one orchestration-state artifact., Validate the complete ownership/call/lineage state consumed by the reducer., validate_orchestration_state(), Deterministic browser ownership, recovery, and run orchestration contracts., browser_session_alias() (+29 more)

### Community 12 - "refresh_plan_intake"
Cohesion: 0.09
Nodes (5): Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), HarnessContractFinalizationTests, LeadTakeoverHandoffTests, Build one ordinary specialist segment with exact readiness proof.

### Community 13 - "catalog.py"
Cohesion: 0.14
Nodes (35): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, Path, CMS adapter catalog, identity resolution, and certification validation. (+27 more)

### Community 14 - "test_observations_action_handoff.py"
Cohesion: 0.14
Nodes (27): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_log() (+19 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "commands.py"
Cohesion: 0.05
Nodes (154): Exception, Namespace, _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), load_ledger_authority(), load_remediation_authority(), load_ticket_action_authority() (+146 more)

### Community 17 - "plan_fixture"
Cohesion: 0.15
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

### Community 21 - "expect_list"
Cohesion: 0.20
Nodes (29): expect_id_list(), expect_list(), expect_string_list(), Any, _validate_executions(), _validate_findings(), Any, Validation phases for sealed adaptive-intake snapshots. (+21 more)

### Community 22 - "test_orchestration_contract.py"
Cohesion: 0.15
Nodes (4): ClaimAndCallTests, OrchestrationFixtures, RecoveryAndReducerTests, ResourceAndStorageTests

### Community 23 - "expect_bool"
Cohesion: 0.17
Nodes (24): expect_bool(), Any, Structured QA, product, environment, and provider blockers., Validate blocker domains without conflating product and harness failures., validate_blockers(), _action(), build_orchestration_summary(), derive_orchestration_verdicts() (+16 more)

### Community 24 - "run_cli"
Cohesion: 0.13
Nodes (9): Run the public Python CLI boundary and decode its JSON-line output., run_cli(), write_json(), MemoryArtifactContractTests, MemoryTwoRunEndToEndTests, selectors(), MemoryStorageSecurityTests, OrchestrationCliPersistenceTests (+1 more)

### Community 25 - "document_digest"
Cohesion: 0.10
Nodes (31): document_digest(), seal_artifact(), AcceptedHandoffs, build_handoff_validation_receipt(), load_handoff_validation_receipts(), Any, Path, Deterministic handoff validation receipts and Lead acceptance. (+23 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.14
Nodes (24): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+16 more)

### Community 28 - "core.py"
Cohesion: 0.10
Nodes (28): finding_key(), Shared constants, deterministic serialization, and validation primitives., required_provider_fields(), build_scan_plan(), Any, Deterministic tracker duplicate-scan planning., Public API for the browser-QA harness., build_handoff_template() (+20 more)

### Community 30 - "archive-plan.cjs"
Cohesion: 0.13
Nodes (24): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+16 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.15
Nodes (24): adjacency(), edgeCost(), edgeKey(), edgeType(), EVIDENCE_TYPE_PRIORITY, formatBytes(), formatGithubRef(), formatRoute() (+16 more)

### Community 33 - "make_query"
Cohesion: 0.33
Nodes (9): MemoryAdversarialReviewTests, initialize_catalog(), make_query(), memory_payload(), memory_record(), MemoryRetrievalTests, Any, Path (+1 more)

### Community 34 - "expect_string"
Cohesion: 0.17
Nodes (33): expect_string(), expect_url(), canonical_http_origin(), CaptureTargetBinding, Any, Path, Playwright capture, evidence, and finding identity validation., Exact build and origin authority for one capture phase. (+25 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "expect_keys"
Cohesion: 0.22
Nodes (17): expect_keys(), _validate_case_variants(), _validate_edge(), _validate_flake(), _validate_workflow(), build_browser_bootstrap_decision(), _derive_mode(), Any (+9 more)

### Community 37 - "scripts"
Cohesion: 0.09
Nodes (22): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+14 more)

### Community 38 - "validate_browser_call_sidecars"
Cohesion: 0.20
Nodes (8): Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_sidecars(), Enforce one assignment, handoff tip, and cleanup identity per lineage., Enforce one same-worker access probe, then freshly claimed Lead takeover., validate_attempt_lineages(), validate_recovery_policy(), AggregateAndFallbackTests, RecoveryFallbackEdgeTests

### Community 39 - "cms_plan_fixture"
Cohesion: 0.17
Nodes (5): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, passing_cms_handoff(), profile_plan()

### Community 40 - "check.cjs"
Cohesion: 0.15
Nodes (20): fromArgs(), fs, { key: githubRefKey }, { loadPolicy, policyProblems }, main(), path, { repoRoot, walk, slash, digest, hasSymlinkComponent }, { spawnSync } (+12 more)

### Community 41 - "parser.py"
Cohesion: 0.32
Nodes (14): ArgumentParser, _add_action_authority_arguments(), _add_action_parsers(), add_common_input(), _add_finalization_authority_arguments(), _add_ledger_arguments(), _add_memory_parsers(), _add_orchestration_parsers() (+6 more)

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
Nodes (17): @commitlint/cli, dotenv, devDependencies, @commitlint/cli, dotenv, semantic-release, @semantic-release/commit-analyzer, @semantic-release/github (+9 more)

### Community 46 - "browser.py"
Cohesion: 0.24
Nodes (17): assess_authorized_intermediate(), _claim_for_call(), _intermediate_mismatch_reason(), _origin(), Any, Browser-call sidecars, authorized intermediate states, and live claim gates., Validate sealed consequential-action authorizations by stable ID., Return a deterministic continue/block assessment without expanding authority. (+9 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.19
Nodes (6): BaseHTTPRequestHandler, FixtureHandler, node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 50 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 51 - "storage.py"
Cohesion: 0.20
Nodes (19): build_reference_set_paths(), build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path, Version-neutral on-disk layout for QA run artifacts. (+11 more)

### Community 52 - "manifest_build.py"
Cohesion: 0.28
Nodes (15): cms_legacy_finding_identity(), canonical_ticket_target(), tracking_key(), _attachments(), build_manifest(), _build_manifest_entry(), _decision_card(), _draft_match_gate() (+7 more)

### Community 53 - "canonical_json"
Cohesion: 0.15
Nodes (24): Stable schema, status, routing, and safety constants., canonical_json(), digest(), blocking_intake_questions(), build_mapper_packet(), _project_mapper_memory(), Any, Return deterministic open-question gates for routing and reporting. (+16 more)

### Community 55 - "persistence.py"
Cohesion: 0.35
Nodes (11): browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path, Immutable persistence boundary for browser-call before/after sidecars., Return the canonical, lineage-scoped path for one call sidecar. (+3 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 58 - "ledger.py"
Cohesion: 0.27
Nodes (16): derive_checkpoint_disposition(), derive_disposition(), evidence_dimension(), summarize_checkpoints(), unique_sorted(), handoff_assignment_id(), Resolve the planned packet assignment independently of its executor., _merge_coverage() (+8 more)

### Community 61 - "fail"
Cohesion: 0.16
Nodes (31): validate_cms_case(), expect_stable_id(), fail(), validate_expectation_source(), _validate_assignment(), Any, Model capability blocks and physical-agent assignment validation., validate_agent_assignments() (+23 more)

### Community 66 - "test_browser_bootstrap.py"
Cohesion: 0.31
Nodes (5): allocation(), BrowserBootstrapCliTests, BrowserBootstrapContractTests, coordination(), Path

### Community 74 - "test_console_observations.py"
Cohesion: 0.34
Nodes (4): console_observations_fixture(), ConsoleObservationContractTests, KnownConsoleNoiseLifecycleTests, Path

### Community 76 - "screenshots.py"
Cohesion: 0.39
Nodes (10): build_screenshot_outcomes(), capture_mode(), Any, _qualifying_screenshot_ids(), Screenshot policy outcomes shared by manifests, tickets, and handoff views., Derive success/off states and require a recorded reason for failures., resolve_screenshot_outcome(), screenshot_outcome_map() (+2 more)

### Community 77 - "has_secret"
Cohesion: 0.29
Nodes (9): has_secret(), Run-wide, privacy-safe network anomaly capture and Lead reconciliation. The…, Bind a defect disposition to the exact occurrence and later ledger proof., _validate_finding_binding(), validate_network_occurrence(), _validate_observation_decision(), _validate_route(), render_repository_pr_body() (+1 more)

### Community 78 - "claims.py"
Cohesion: 0.36
Nodes (9): _normalized_origin(), Any, Single-owner browser-tab claims with explicit fencing and access proof., Validate the global claim chain and return historical/current claim state., Validate read-only proof that the exact claimed tab is accessible., _require_binding(), _transition_claim(), validate_accessibility_snapshot() (+1 more)

## Knowledge Gaps
- **124 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+119 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **19 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `manifest.py`, `verify_artifact_seal`, `expect_enum`, `finalization.py`, `expect_object`, `action_review.py`, `orchestration/__init__.py`, `catalog.py`, `test_observations_action_handoff.py`, `commands.py`, `expect_list`, `expect_bool`, `document_digest`, `core.py`, `expect_string`, `expect_keys`, `validate_browser_call_sidecars`, `browser.py`, `storage.py`, `manifest_build.py`, `canonical_json`, `persistence.py`, `ledger.py`, `screenshots.py`, `has_secret`, `claims.py`?**
  _High betweenness centrality (0.096) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `materialize_completed_run`, `make_query`, `test_browser_bootstrap.py`, `handoff_fixture`, `cms_plan_fixture`, `merge_run_fixture`, `bind_selection`, `test_console_observations.py`, `orchestration/__init__.py`, `._authority`, `refresh_plan_intake`, `CrossAgentBrowserIdentityCliTests`, `run_cli`, `TicketActionPreflightTests`?**
  _High betweenness centrality (0.064) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `commands.py` to `manifest.py`, `verify_artifact_seal`, `handoff_fixture`, `action_review.py`, `orchestration/__init__.py`, `test_observations_action_handoff.py`, `MemoryStore`, `expect_list`, `test_orchestration_contract.py`, `run_cli`, `document_digest`, `core.py`, `expect_string`, `validate_browser_call_sidecars`, `parser.py`, `ledger.py`, `fail`, `test_browser_bootstrap.py`, `CrossAgentBrowserIdentityCliTests`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _124 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `verify_artifact_seal` be split into smaller, more focused modules?**
  _Cohesion score 0.0687960687960688 - nodes in this community are weakly interconnected._
- **Should `handoff_fixture` be split into smaller, more focused modules?**
  _Cohesion score 0.14814814814814814 - nodes in this community are weakly interconnected._
- **Should `merge_run_fixture` be split into smaller, more focused modules?**
  _Cohesion score 0.0792156862745098 - nodes in this community are weakly interconnected._