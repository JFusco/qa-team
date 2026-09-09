# Graph Report - qa-team  (2026-09-09)

## Corpus Check
- 150 files · ~150,336 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1951 nodes · 8546 edges · 73 communities (55 shown, 18 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 193 edges (avg confidence: 0.55)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `850941fd`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- run_cli
- manifest.py
- expect_stable_id
- expect_enum
- remediation/workflow.py
- handoff_fixture
- commands.py
- merge_run_fixture
- HarnessError
- SetupScriptTests
- action_review.py
- browser.py
- HarnessContractFinalizationTests
- catalog.py
- test_observations_action_handoff.py
- on-merge-sync.cjs
- validation.py
- plan_fixture
- audit-plan-candidates.cjs
- playwright_capture.mjs
- digest
- expect_keys
- test_orchestration_contract.py
- validate_orchestration_summary
- refresh_plan_intake
- document_digest
- plans.cjs
- wiki-graph.cjs
- planning/templates.py
- HarnessContractTests
- archive-plan.cjs
- viewer.js
- routing.cjs
- canonical_json
- fail
- common.cjs
- HarnessSecurityFinalizationTests
- scripts
- validate_recovery_policy
- cms_plan_fixture
- check.cjs
- parser.py
- HarnessArchitectureTests
- .make_repo
- check-release-commit.selftest.cjs
- devDependencies
- orchestration_commands.py
- PlaywrightCaptureTests
- RemediationRetryLifecycleTests
- ActionSelectionRemediationTests
- dates.cjs
- seal_artifact
- orchestration/__init__.py
- routing.py
- RetestCaptureBindingTests
- persistence.py
- setup.sh
- package.json
- ticket_action.py
- TicketActionPreflightTests
- husky
- expect_object
- DeliveryGateTests
- HarnessRemediationTests
- routing.js
- validate_skill.py
- @playwright/test
- @semantic-release/changelog
- @semantic-release/git
- @semantic-release/release-notes-generator
- execution/__init__.py
- tickets/__init__.py

## God Nodes (most connected - your core abstractions)
1. `fail()` - 310 edges
2. `expect_object()` - 205 edges
3. `expect_keys()` - 183 edges
4. `expect_stable_id()` - 167 edges
5. `expect_string()` - 153 edges
6. `expect_enum()` - 129 edges
7. `expect_list()` - 115 edges
8. `document_digest()` - 110 edges
9. `HarnessError` - 99 edges
10. `plan_fixture()` - 95 edges

## Surprising Connections (you probably didn't know these)
- `_manifest()` --calls--> `build_manifest()`  [INFERRED]
  scripts/qa_harness_lib/cli/commands.py → scripts/qa_harness_lib/tickets/manifest_build.py
- `validate_artifact()` --indirect_call--> `validate_handoff()`  [INFERRED]
  scripts/qa_harness_lib/cli/validation.py → scripts/qa_harness_lib/execution/handoff.py
- `validate_artifact()` --indirect_call--> `validate_triage()`  [INFERRED]
  scripts/qa_harness_lib/cli/validation.py → scripts/qa_harness_lib/tickets/tracking.py
- `CrossAgentBrowserIdentityCliTests` --uses--> `HarnessError`  [INFERRED]
  scripts/tests/unit/test_cross_agent_browser_identity.py → scripts/qa_harness_lib/core.py
- `DeveloperActionTests` --uses--> `HarnessError`  [INFERRED]
  scripts/tests/unit/test_observations_action_handoff.py → scripts/qa_harness_lib/core.py

## Import Cycles
- None detected.

## Communities (73 total, 18 thin omitted)

### Community 0 - "run_cli"
Cohesion: 0.05
Nodes (55): console_observations_fixture(), ConsoleObservationContractTests, KnownConsoleNoiseLifecycleTests, Path, CrossAgentBrowserIdentityCliTests, Path, HandoffValidationProofTests, Path (+47 more)

### Community 1 - "manifest.py"
Cohesion: 0.10
Nodes (52): cms_legacy_finding_identity(), required_provider_fields(), tracking_key(), _attachments(), build_manifest(), _build_manifest_entry(), _decision_card(), _draft_match_gate() (+44 more)

### Community 2 - "expect_stable_id"
Cohesion: 0.11
Nodes (67): datetime, canonical_text(), expect_id_list(), expect_stable_id(), verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., _validate_candidates() (+59 more)

### Community 3 - "expect_enum"
Cohesion: 0.09
Nodes (58): canonical_ticket_target(), derive_checkpoint_disposition(), expect_bool(), expect_digest(), expect_enum(), expect_int(), expect_shell_safe_argument(), has_secret() (+50 more)

### Community 4 - "remediation/workflow.py"
Cohesion: 0.12
Nodes (34): _derive_outcome(), finalize_run(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting., _summarize_agents(), _summarize_coverage(), _summarize_remediation() (+26 more)

### Community 5 - "handoff_fixture"
Cohesion: 0.17
Nodes (17): cms_publish_trace_fixture(), remediation_plan_fixture(), attachment_results(), AuthorityHandoffs, bind_handoffs_to_packets_fixture(), capture_index_fixture(), existing_screenshot_evidence(), handoff_fixture() (+9 more)

### Community 6 - "commands.py"
Cohesion: 0.21
Nodes (34): parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), dispatch() (+26 more)

### Community 7 - "merge_run_fixture"
Cohesion: 0.09
Nodes (5): merge_run_fixture(), scan_fixture(), validation_receipts_fixture(), HarnessMergeTicketingTests, HarnessTicketProviderTests

### Community 8 - "HarnessError"
Cohesion: 0.13
Nodes (14): Exception, main(), print_json(), Any, Stable command-line entry points., HarnessError, Expected command failure with a stable machine-readable code., Path (+6 more)

### Community 9 - "SetupScriptTests"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "action_review.py"
Cohesion: 0.13
Nodes (33): build_developer_action_review(), _classification(), _held_recommendation(), parse_action_selection(), Any, Digest-bound developer action boards and one-reply selections., Build a digest-bound board whose Q IDs cannot drift between replies., Validate an optional review/selection pair against current write authority. (+25 more)

### Community 11 - "browser.py"
Cohesion: 0.09
Nodes (48): assess_authorized_intermediate(), _claim_for_call(), _intermediate_mismatch_reason(), _origin(), Any, Browser-call sidecars, authorized intermediate states, and live claim gates., Validate sealed consequential-action authorizations by stable ID., Return a deterministic continue/block assessment without expanding authority. (+40 more)

### Community 13 - "catalog.py"
Cohesion: 0.14
Nodes (36): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, Path, CMS adapter catalog, identity resolution, and certification validation. (+28 more)

### Community 14 - "test_observations_action_handoff.py"
Cohesion: 0.16
Nodes (26): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_log() (+18 more)

### Community 15 - "on-merge-sync.cjs"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "validation.py"
Cohesion: 0.14
Nodes (48): Namespace, _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), load_ledger_authority(), load_remediation_authority(), load_ticket_action_authority(), Any (+40 more)

### Community 17 - "plan_fixture"
Cohesion: 0.14
Nodes (8): plan_fixture(), affected_targets(), install_open_intake(), intake_question(), IntakeContractTests, capability_block(), escalate_first_assignment(), ModelRoutingContractTests

### Community 18 - "audit-plan-candidates.cjs"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "playwright_capture.mjs"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "digest"
Cohesion: 0.08
Nodes (52): PathLike, digest(), _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry() (+44 more)

### Community 21 - "expect_keys"
Cohesion: 0.19
Nodes (36): expect_keys(), expect_string(), expect_string_list(), Any, Model capability blocks and physical-agent assignment validation., validate_agent_assignments(), validate_escalation_provenance(), validate_model_capability_blocks() (+28 more)

### Community 22 - "test_orchestration_contract.py"
Cohesion: 0.13
Nodes (10): Stable schema, status, routing, and safety constants., Validate the pre-call sidecar and reject unfenced operational calls., Validate immutable before/after pairs and per-lineage digest chains., validate_browser_call_before(), validate_browser_call_sidecars(), OrchestrationCliPersistenceTests, ClaimAndCallTests, OrchestrationFixtures (+2 more)

### Community 23 - "validate_orchestration_summary"
Cohesion: 0.23
Nodes (12): derive_independent_verdicts(), Any, Independent product, QA-orchestration, and completion verdict projection., Add one deterministic finalization blocker without weakening validation., Add deterministic finalization blockers without collapsing their domains., Project canonical ledger rows into the orchestration verdict reducer., with_orchestration_blocker(), with_orchestration_blockers() (+4 more)

### Community 24 - "refresh_plan_intake"
Cohesion: 0.16
Nodes (6): Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), _handoff_binding(), passing_handoff(), LeadTakeoverHandoffTests, Build one ordinary specialist segment with exact readiness proof.

### Community 25 - "document_digest"
Cohesion: 0.11
Nodes (38): derive_disposition(), document_digest(), evidence_dimension(), finding_key(), summarize_checkpoints(), unique_sorted(), AcceptedHandoffs, build_handoff_validation_receipt() (+30 more)

### Community 26 - "plans.cjs"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "wiki-graph.cjs"
Cohesion: 0.14
Nodes (24): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+16 more)

### Community 28 - "planning/templates.py"
Cohesion: 0.16
Nodes (15): build_handoff_template(), Any, Declarative specialist-handoff starter document., build_intake_template(), Return a sealed, author-editable intake starting shape., build_plan_template(), Any, Declarative intake and plan starter documents. (+7 more)

### Community 30 - "archive-plan.cjs"
Cohesion: 0.13
Nodes (24): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+16 more)

### Community 31 - "viewer.js"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "routing.cjs"
Cohesion: 0.15
Nodes (24): adjacency(), edgeCost(), edgeKey(), edgeType(), EVIDENCE_TYPE_PRIORITY, formatBytes(), formatGithubRef(), formatRoute() (+16 more)

### Community 33 - "canonical_json"
Cohesion: 0.13
Nodes (36): _catalog_namespace(), _derive_candidates_from_sources(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_forget(), _memory_init(), _memory_inspect() (+28 more)

### Community 34 - "fail"
Cohesion: 0.21
Nodes (28): expect_url(), fail(), canonical_http_origin(), CaptureTargetBinding, Any, Playwright capture, evidence, and finding identity validation., Exact build and origin authority for one capture phase., Return a deterministic http(s) origin or fail closed. (+20 more)

### Community 35 - "common.cjs"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 37 - "scripts"
Cohesion: 0.09
Nodes (22): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+14 more)

### Community 38 - "validate_recovery_policy"
Cohesion: 0.13
Nodes (14): Any, Enforce one assignment, handoff tip, and cleanup identity per lineage., Return the exact latest completed fenced segment authorized to hand off., Enforce one same-worker access probe, then freshly claimed Lead takeover., _requires_lead_fallback(), _segment_for_call(), validate_attempt_lineages(), validate_handoff_terminal_segment() (+6 more)

### Community 39 - "cms_plan_fixture"
Cohesion: 0.18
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

### Community 46 - "orchestration_commands.py"
Cohesion: 0.24
Nodes (25): advance_claim(), agent_packets(), bind_browser_alias(), _canonical_state_path(), complete_call(), init_orchestration(), init_reference_set(), init_run() (+17 more)

### Community 47 - "PlaywrightCaptureTests"
Cohesion: 0.19
Nodes (6): BaseHTTPRequestHandler, FixtureHandler, node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 50 - "dates.cjs"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 51 - "seal_artifact"
Cohesion: 0.16
Nodes (20): seal_artifact(), build_reference_set_paths(), build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path (+12 more)

### Community 52 - "orchestration/__init__.py"
Cohesion: 0.23
Nodes (15): Any, Validate the complete ownership/call/lineage state consumed by the reducer., validate_orchestration_state(), Deterministic browser ownership, recovery, and run orchestration contracts., advance_browser_claim(), bind_browser_session_alias(), _claim_event(), complete_browser_call() (+7 more)

### Community 53 - "routing.py"
Cohesion: 0.24
Nodes (13): assignment_intake_projection(), _attempt_lineage_id(), build_agent_packet_index(), build_agent_packets(), _project_memory_selection(), Any, Cost-aware physical-agent routing packet projection., Project a validated plan into the smallest deterministic physical-agent… (+5 more)

### Community 55 - "persistence.py"
Cohesion: 0.35
Nodes (11): browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path, Immutable persistence boundary for browser-call before/after sidecars., Return the canonical, lineage-scoped path for one call sidecar. (+3 more)

### Community 56 - "setup.sh"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "package.json"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 58 - "ticket_action.py"
Cohesion: 0.26
Nodes (12): Resolve one canonical provider/remediation action from a validated selection., selected_action_for_tracking(), build_ticket_action(), _effective_provider_operation(), _provider_payload(), Any, Canonical per-finding authority emitted immediately before provider work., Build deterministic current-authority proof before a provider call. (+4 more)

### Community 61 - "expect_object"
Cohesion: 0.15
Nodes (35): expect_list(), expect_object(), validate_expectation_source(), Any, Structured QA, product, environment, and provider blockers., Validate blocker domains without conflating product and harness failures., validate_blockers(), derive_orchestration_verdicts() (+27 more)

## Knowledge Gaps
- **124 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+119 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **18 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `fail` to `manifest.py`, `expect_stable_id`, `expect_enum`, `remediation/workflow.py`, `commands.py`, `HarnessError`, `action_review.py`, `browser.py`, `catalog.py`, `test_observations_action_handoff.py`, `validation.py`, `digest`, `expect_keys`, `test_orchestration_contract.py`, `validate_orchestration_summary`, `document_digest`, `canonical_json`, `validate_recovery_policy`, `orchestration_commands.py`, `seal_artifact`, `orchestration/__init__.py`, `routing.py`, `persistence.py`, `ticket_action.py`, `expect_object`?**
  _High betweenness centrality (0.077) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `HarnessError` to `run_cli`, `canonical_json`, `fail`, `expect_enum`, `remediation/workflow.py`, `manifest.py`, `commands.py`, `validate_recovery_policy`, `parser.py`, `action_review.py`, `orchestration_commands.py`, `test_observations_action_handoff.py`, `validation.py`, `digest`, `test_orchestration_contract.py`, `document_digest`, `planning/templates.py`?**
  _High betweenness centrality (0.063) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `plan_fixture` to `run_cli`, `HarnessSecurityFinalizationTests`, `handoff_fixture`, `cms_plan_fixture`, `merge_run_fixture`, `HarnessContractFinalizationTests`, `test_orchestration_contract.py`, `refresh_plan_intake`, `TicketActionPreflightTests`?**
  _High betweenness centrality (0.060) - this node is a cross-community bridge._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _124 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `run_cli` be split into smaller, more focused modules?**
  _Cohesion score 0.05260293850897878 - nodes in this community are weakly interconnected._
- **Should `manifest.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09877264757451783 - nodes in this community are weakly interconnected._
- **Should `expect_stable_id` be split into smaller, more focused modules?**
  _Cohesion score 0.10882882882882883 - nodes in this community are weakly interconnected._