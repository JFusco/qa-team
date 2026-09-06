# Graph Report - .  (2026-09-06)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 1895 nodes · 8199 edges · 74 communities (57 shown, 17 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 185 edges (avg confidence: 0.55)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d5b298ac`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Community 0
- Community 1
- Community 2
- Community 3
- Community 4
- Community 5
- Community 6
- Community 7
- Community 8
- Community 9
- Community 10
- Community 11
- Community 12
- Community 13
- Community 14
- Community 15
- Community 16
- Community 17
- Community 18
- Community 19
- Community 20
- Community 21
- Community 22
- Community 23
- Community 24
- Community 25
- Community 26
- Community 27
- Community 28
- Community 29
- Community 30
- Community 31
- Community 32
- Community 33
- Community 34
- Community 35
- Community 36
- Community 37
- Community 38
- Community 39
- Community 40
- Community 41
- Community 42
- Community 43
- Community 44
- Community 45
- Community 46
- Community 47
- Community 48
- Community 49
- Community 50
- Community 51
- Community 52
- Community 53
- Community 54
- Community 55
- Community 56
- Community 57
- Community 58
- Community 59
- Community 60
- Community 61
- Community 62
- Community 63
- Community 64
- Community 65
- Community 66
- Community 67
- Community 68
- Community 69
- Community 70
- Community 71
- Community 72

## God Nodes (most connected - your core abstractions)
1. `fail()` - 295 edges
2. `expect_object()` - 195 edges
3. `expect_keys()` - 174 edges
4. `expect_stable_id()` - 158 edges
5. `expect_string()` - 147 edges
6. `expect_enum()` - 125 edges
7. `expect_list()` - 113 edges
8. `document_digest()` - 105 edges
9. `HarnessError` - 97 edges
10. `plan_fixture()` - 89 edges

## Surprising Connections (you probably didn't know these)
- `_manifest()` --calls--> `build_manifest()`  [INFERRED]
  scripts/qa_harness_lib/cli/commands.py → scripts/qa_harness_lib/tickets/manifest_build.py
- `validate_artifact()` --indirect_call--> `validate_handoff()`  [INFERRED]
  scripts/qa_harness_lib/cli/validation.py → scripts/qa_harness_lib/execution/handoff.py
- `validate_artifact()` --indirect_call--> `validate_triage()`  [INFERRED]
  scripts/qa_harness_lib/cli/validation.py → scripts/qa_harness_lib/tickets/tracking.py
- `DeveloperActionTests` --uses--> `HarnessError`  [INFERRED]
  scripts/tests/unit/test_observations_action_handoff.py → scripts/qa_harness_lib/core.py
- `ObservationTests` --uses--> `HarnessError`  [INFERRED]
  scripts/tests/unit/test_observations_action_handoff.py → scripts/qa_harness_lib/core.py

## Import Cycles
- None detected.

## Communities (74 total, 17 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.06
Nodes (54): console_observations_fixture(), ConsoleObservationContractTests, KnownConsoleNoiseLifecycleTests, Path, HandoffValidationProofTests, Path, MemoryAdversarialReviewTests, bind_selection() (+46 more)

### Community 1 - "Community 1"
Cohesion: 0.06
Nodes (71): cms_legacy_finding_identity(), finding_key(), required_provider_fields(), tracking_key(), build_scan_plan(), Any, Deterministic tracker duplicate-scan planning., build_handoff_template() (+63 more)

### Community 2 - "Community 2"
Cohesion: 0.10
Nodes (68): datetime, canonical_text(), verify_artifact_seal(), Any, Strict run-sidecar and catalog artifact validation., Validate exactly one canonical public memory artifact kind., _validate_candidates(), validate_case_selector() (+60 more)

### Community 3 - "Community 3"
Cohesion: 0.14
Nodes (50): expect_bool(), expect_enum(), expect_keys(), expect_object(), expect_shell_safe_argument(), has_secret(), Reject strings that execute or escape when a downstream CLI uses double quotes., Run-wide, privacy-safe network anomaly capture and Lead reconciliation. The… (+42 more)

### Community 4 - "Community 4"
Cohesion: 0.11
Nodes (47): _decision_queue(), document_digest(), _derive_outcome(), finalize_run(), Any, Path, Run completion, orchestration, cleanup, and verdict reporting., _summarize_agents() (+39 more)

### Community 5 - "Community 5"
Cohesion: 0.16
Nodes (19): cms_publish_trace_fixture(), remediation_plan_fixture(), attachment_results(), AuthorityHandoffs, bind_handoffs_to_packets_fixture(), capture_index_fixture(), existing_screenshot_evidence(), _handoff_binding() (+11 more)

### Community 6 - "Community 6"
Cohesion: 0.14
Nodes (50): _action_selection(), _bind_intake(), _certify_cms(), _cms_catalog_check(), _developer_action_review(), dispatch(), _finalize(), _key() (+42 more)

### Community 7 - "Community 7"
Cohesion: 0.08
Nodes (5): merge_run_fixture(), scan_fixture(), validation_receipts_fixture(), HarnessMergeTicketingTests, HarnessSecurityFinalizationTests

### Community 8 - "Community 8"
Cohesion: 0.11
Nodes (41): canonical_ticket_target(), derive_checkpoint_disposition(), derive_disposition(), expect_digest(), expect_int(), Any, Shared constants, deterministic serialization, and validation primitives., summarize_checkpoints() (+33 more)

### Community 9 - "Community 9"
Cohesion: 0.14
Nodes (3): CompletedProcess, Path, SetupScriptTests

### Community 10 - "Community 10"
Cohesion: 0.12
Nodes (35): build_developer_action_review(), _classification(), _held_recommendation(), parse_action_selection(), Any, Digest-bound developer action boards and one-reply selections., Build a digest-bound board whose Q IDs cannot drift between replies., Validate an optional review/selection pair against current write authority. (+27 more)

### Community 11 - "Community 11"
Cohesion: 0.15
Nodes (36): expect_stable_id(), expect_string(), validate_expectation_source(), validate_top(), _origin(), Browser-call sidecars, authorized intermediate states, and live claim gates., Validate exact after/before binding and state-specific proof., _validate_after_shape() (+28 more)

### Community 12 - "Community 12"
Cohesion: 0.09
Nodes (5): Rebind the default no-interview intake after a fixture changes its contract., refresh_plan_intake(), HarnessContractFinalizationTests, LeadTakeoverHandoffTests, Build one ordinary specialist segment with exact readiness proof.

### Community 13 - "Community 13"
Cohesion: 0.15
Nodes (32): cms_profile_digest(), _coordinate_shape(), load_cms_catalog(), _parse_timestamp(), _phase_machine(), Any, Path, CMS adapter catalog, identity resolution, and certification validation. (+24 more)

### Community 14 - "Community 14"
Cohesion: 0.16
Nodes (26): append_network_observation(), build_observation_log(), network_symptom_fingerprint(), observation_decision_id(), Any, Return the correlation-safe fingerprint shared by repeated occurrences., reconcile_observations(), validate_observation_log() (+18 more)

### Community 15 - "Community 15"
Cohesion: 0.12
Nodes (33): atomicWrite(), ensureInside(), hasSymlinkComponent(), advanceFence(), closingIssues(), githubRefs(), key(), normalizeGithubQuery() (+25 more)

### Community 16 - "Community 16"
Cohesion: 0.18
Nodes (34): Namespace, _effective_retest_artifacts_root(), load_action_selection_authority(), load_finalization_authority(), load_ledger_authority(), load_remediation_authority(), load_ticket_action_authority(), Any (+26 more)

### Community 17 - "Community 17"
Cohesion: 0.16
Nodes (8): plan_fixture(), affected_targets(), install_open_intake(), intake_question(), IntakeContractTests, capability_block(), escalate_first_assignment(), ModelRoutingContractTests

### Community 18 - "Community 18"
Cohesion: 0.12
Nodes (33): audit(), branchIssueNumbers(), classify(), distinctiveTitleWords(), { execFileSync }, extractPaths(), findPrForMergeSubject(), fmtCommit() (+25 more)

### Community 19 - "Community 19"
Cohesion: 0.17
Nodes (29): assertAllowedPageUrl(), assertLocator(), CaptureError, digestBytes(), digestDocument(), doctor(), executeAction(), expectEnum() (+21 more)

### Community 20 - "Community 20"
Cohesion: 0.19
Nodes (10): PathLike, init_memory_store(), MemoryStore, Any, Path, Persist every distinct receipt as immutable source-keyed history., Read catalog and immutable promotion history under one lock., One explicitly selected namespace beneath an absolute memory root. (+2 more)

### Community 21 - "Community 21"
Cohesion: 0.19
Nodes (25): expect_id_list(), expect_list(), expect_string_list(), Structured QA, product, environment, and provider blockers., Any, Model capability blocks and physical-agent assignment validation., validate_agent_assignments(), validate_escalation_provenance() (+17 more)

### Community 22 - "Community 22"
Cohesion: 0.16
Nodes (5): Validate the global claim chain and return historical/current claim state., validate_claim_history(), ClaimAndCallTests, OrchestrationFixtures, RecoveryAndReducerTests

### Community 23 - "Community 23"
Cohesion: 0.14
Nodes (26): derive_independent_verdicts(), Any, Independent product, QA-orchestration, and completion verdict projection., Add one deterministic finalization blocker without weakening validation., Add deterministic finalization blockers without collapsing their domains., Project canonical ledger rows into the orchestration verdict reducer., with_orchestration_blocker(), with_orchestration_blockers() (+18 more)

### Community 24 - "Community 24"
Cohesion: 0.13
Nodes (17): Validate sealed consequential-action authorizations by stable ID., Validate immutable before/after pairs and per-lineage digest chains., validate_authorizations(), validate_browser_call_sidecars(), Any, Aggregate validation boundary for one orchestration-state artifact., Validate the complete ownership/call/lineage state consumed by the reducer., validate_orchestration_state() (+9 more)

### Community 25 - "Community 25"
Cohesion: 0.11
Nodes (25): Exception, parse_verified_field_arguments(), Parse repeatable REFERENCE_NAME=SHA256 read-back assertions., evidence_dimension(), HarnessError, Expected command failure with a stable machine-readable code., AcceptedHandoffs, build_handoff_validation_receipt() (+17 more)

### Community 26 - "Community 26"
Cohesion: 0.13
Nodes (26): { discover }, fs, main(), parse(), path, { repoRoot, atomicWrite }, remoteSlug(), walk() (+18 more)

### Community 27 - "Community 27"
Cohesion: 0.14
Nodes (24): { collect, resolveWikiLink, kind }, connections(), fs, main(), path, { repoRoot, slash, hasSymlinkComponent, atomicWrite }, slash(), collect() (+16 more)

### Community 28 - "Community 28"
Cohesion: 0.24
Nodes (25): expect_url(), fail(), canonical_http_origin(), CaptureTargetBinding, Any, Path, Playwright capture, evidence, and finding identity validation., Exact build and origin authority for one capture phase. (+17 more)

### Community 30 - "Community 30"
Cohesion: 0.13
Nodes (24): { archive, validateArchiveInput, STATUSES }, fs, { inferPlanDate }, main(), parse(), path, { repoRoot }, archive() (+16 more)

### Community 31 - "Community 31"
Cohesion: 0.19
Nodes (25): addMetaLink(), addMetaRow(), addRelationship(), applyView(), buildIndexes(), buildLegend(), buildModel(), buildRenderer() (+17 more)

### Community 32 - "Community 32"
Cohesion: 0.15
Nodes (24): adjacency(), edgeCost(), edgeKey(), edgeType(), EVIDENCE_TYPE_PRIORITY, formatBytes(), formatGithubRef(), formatRoute() (+16 more)

### Community 33 - "Community 33"
Cohesion: 0.22
Nodes (23): _catalog_namespace(), _derive_candidates_from_sources(), _load_observations(), _memory_bind(), _memory_candidates(), _memory_forget(), _memory_init(), _memory_inspect() (+15 more)

### Community 34 - "Community 34"
Cohesion: 0.12
Nodes (24): canonical_json(), bind_intake(), blocking_intake_questions(), build_mapper_packet(), Any, Bind one revision to its exact predecessor and preserve prior decisions., validate_intake_lineage(), _project_mapper_memory() (+16 more)

### Community 35 - "Community 35"
Cohesion: 0.11
Nodes (21): crypto, { execFileSync }, fs, path, repoRoot(), substantive(), wikiPath(), { discover } (+13 more)

### Community 36 - "Community 36"
Cohesion: 0.19
Nodes (20): Deterministic browser ownership, recovery, and run orchestration contracts., build_reference_set_paths(), build_run_paths(), initialize_reference_set_layout(), initialize_run_layout(), _pending_report(), Any, Path (+12 more)

### Community 37 - "Community 37"
Cohesion: 0.09
Nodes (22): scripts, capture:doctor, check:setup, cms:catalog, cms:certifications, commit, lint:commit, lint:commits:last (+14 more)

### Community 38 - "Community 38"
Cohesion: 0.32
Nodes (21): digest(), _all_execution_times(), _checkpoint_reachability(), _console_candidates(), derive_memory_candidates(), _edge_candidates(), _expiry(), _finding_candidates() (+13 more)

### Community 39 - "Community 39"
Cohesion: 0.17
Nodes (5): cms_plan_fixture(), CmsCatalogAndPlanTests, CmsTraceAndCertificationTests, passing_cms_handoff(), profile_plan()

### Community 40 - "Community 40"
Cohesion: 0.15
Nodes (20): fromArgs(), fs, { key: githubRefKey }, { loadPolicy, policyProblems }, main(), path, { repoRoot, walk, slash, digest, hasSymlinkComponent }, { spawnSync } (+12 more)

### Community 41 - "Community 41"
Cohesion: 0.22
Nodes (18): ArgumentParser, main(), print_json(), Any, Stable command-line entry points., _add_action_authority_arguments(), _add_action_parsers(), add_common_input() (+10 more)

### Community 42 - "Community 42"
Cohesion: 0.15
Nodes (11): AST, AsyncFunctionDef, FunctionDef, ImportFrom, HarnessArchitectureTests, _implementation_files(), _is_declarative_builder(), _module_name() (+3 more)

### Community 43 - "Community 43"
Cohesion: 0.30
Nodes (6): clean_git_environment(), HuskyHookParityTests, make_executable(), PrePushHookTests, CompletedProcess, Path

### Community 44 - "Community 44"
Cohesion: 0.17
Nodes (14): { releaseRules }, git(), releaseCommits(), { analyzeCommits }, analyzedRelease(), assert, { classifyCommit, releaseRules }, main() (+6 more)

### Community 45 - "Community 45"
Cohesion: 0.12
Nodes (17): dotenv, husky, devDependencies, dotenv, husky, semantic-release, @semantic-release/commit-analyzer, @semantic-release/github (+9 more)

### Community 46 - "Community 46"
Cohesion: 0.26
Nodes (16): seal_artifact(), _approval_map(), forget_memory(), _merged_record(), promote_memory(), prune_memory(), Any, Catalog promotion, inspection, revocation, and expiry operations. (+8 more)

### Community 47 - "Community 47"
Cohesion: 0.19
Nodes (6): BaseHTTPRequestHandler, FixtureHandler, node_arch(), PlaywrightCaptureTests, CompletedProcess, Path

### Community 50 - "Community 50"
Cohesion: 0.27
Nodes (13): today(), dateFromPlanBasename(), dateFromSessionPath(), evidenceDates(), fileMtimeDate(), fs, { git, today }, gitCommitDate() (+5 more)

### Community 51 - "Community 51"
Cohesion: 0.35
Nodes (11): browser_call_sidecar_path(), _call_pair(), persist_browser_call_after(), persist_browser_call_before(), Any, Path, Immutable persistence boundary for browser-call before/after sidecars., Return the canonical, lineage-scoped path for one call sidecar. (+3 more)

### Community 52 - "Community 52"
Cohesion: 0.27
Nodes (12): build_ticket_action(), _effective_provider_operation(), _provider_payload(), Any, Canonical per-finding authority emitted immediately before provider work., Build deterministic current-authority proof before a provider call., Rederive one preflight and reject skipped, stale, or substituted bytes., Return the only ticket-action digest valid for each selected key. (+4 more)

### Community 55 - "Community 55"
Cohesion: 0.22
Nodes (7): Stable schema, status, routing, and safety constants., derive_assignment_lock_keys(), Any, Reject concurrent assignments that share tab, auth, record, or namespace state., Return canonical lock keys for one validated assignment binding., validate_serialization_locks(), ResourceAndStorageTests

### Community 56 - "Community 56"
Cohesion: 0.40
Nodes (7): fail(), fail_usage(), preflight_destination(), require_absolute_cli_path(), setup.sh script, usage(), validate_resolved_root()

### Community 57 - "Community 57"
Cohesion: 0.22
Nodes (8): description, engines, node, name, packageManager, private, type, version

### Community 58 - "Community 58"
Cohesion: 0.31
Nodes (9): assess_authorized_intermediate(), _claim_for_call(), _intermediate_mismatch_reason(), Any, Return a deterministic continue/block assessment without expanding authority., Accept only an exact, already-authorized intermediate browser state., Validate the pre-call sidecar and reject unfenced operational calls., validate_authorized_intermediate() (+1 more)

### Community 60 - "Community 60"
Cohesion: 0.48
Nodes (7): _candidate_match(), _case_variant_compatible(), _overlap(), Any, Retrieve active, unexpired records under count and byte caps., retrieve_memory(), _score()

### Community 61 - "Community 61"
Cohesion: 0.53
Nodes (6): build_remediation_plan(), effective_ticket_operation(), Any, Resolve a selected scanned draft to create/reuse without mutating it., validate_ticket_record_against_manifest(), validate_ticket_results()

## Knowledge Gaps
- **124 isolated node(s):** `{ releaseRules }`, `name`, `version`, `private`, `description` (+119 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `fail()` connect `Community 28` to `Community 1`, `Community 2`, `Community 3`, `Community 4`, `Community 6`, `Community 8`, `Community 10`, `Community 11`, `Community 13`, `Community 14`, `Community 16`, `Community 21`, `Community 22`, `Community 23`, `Community 24`, `Community 25`, `Community 34`, `Community 36`, `Community 38`, `Community 51`, `Community 52`, `Community 55`, `Community 58`, `Community 61`?**
  _High betweenness centrality (0.087) - this node is a cross-community bridge._
- **Why does `plan_fixture()` connect `Community 17` to `Community 0`, `Community 5`, `Community 7`, `Community 39`, `Community 12`, `Community 59`?**
  _High betweenness centrality (0.055) - this node is a cross-community bridge._
- **Why does `HarnessError` connect `Community 25` to `Community 0`, `Community 1`, `Community 2`, `Community 3`, `Community 4`, `Community 6`, `Community 8`, `Community 10`, `Community 14`, `Community 16`, `Community 20`, `Community 22`, `Community 24`, `Community 28`, `Community 33`, `Community 41`, `Community 46`, `Community 55`, `Community 61`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._
- **What connects `{ releaseRules }`, `name`, `version` to the rest of the system?**
  _124 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Community 0` be split into smaller, more focused modules?**
  _Cohesion score 0.056332320162107395 - nodes in this community are weakly interconnected._
- **Should `Community 1` be split into smaller, more focused modules?**
  _Cohesion score 0.06167527251864601 - nodes in this community are weakly interconnected._
- **Should `Community 2` be split into smaller, more focused modules?**
  _Cohesion score 0.10082023239917977 - nodes in this community are weakly interconnected._