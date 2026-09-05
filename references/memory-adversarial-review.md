# Cross-run QA memory adversarial review

Review date: 2026-09-05
Scope: the opt-in `browser-qa-memory/v1` implementation introduced for [JFusco/qa-team#22](https://github.com/JFusco/qa-team/issues/22)

## Review method

The review treated every caller-supplied JSON document as attacker-controlled, including documents whose digest had been recomputed. It exercised catalog poisoning, namespace and path abuse, source-run inflation, malformed approval data, result reordering, duplicate binding, stale writes, revocation, byte limits, secret-like content, and authority replay. The governing question was whether a syntactically valid and correctly sealed artifact could weaken provenance, isolation, lifecycle, or advisory-only behavior.

## Findings and fixes

| ID | Severity | Adversarial condition | Impact before the fix | Resolution and regression coverage |
| --- | --- | --- | --- | --- |
| MEM-ADV-001 | High | Put an uncommon absolute path such as `/opt/...`, `/srv/...`, `/root/...`, `/Volumes/...`, or a Windows UNC path in retained text. | The original path filter recognized common user and temporary roots but could retain host or artifact location data from other roots. Unbounded application and tenant labels also allowed avoidable catalog amplification. | Expanded portable absolute-path detection, including embedded paths, and capped application/tenant labels at 160 UTF-8 bytes. `test_forbidden_data_is_rejected_from_records` and `test_namespace_labels_have_a_bounded_utf8_size` cover the boundary. |
| MEM-ADV-002 | Medium | Set a valid query's byte ceiling below the size of the sealed empty result. | Retrieval could fail while trying to represent the required explicit `no-memory` result, turning an ordinary empty catalog into a validation failure. | Raised the minimum canonical result budget to 2,048 bytes and documented that floor. `test_empty_catalog_returns_no_memory_at_minimum_byte_budget` proves the empty envelope fits and remains explicit. |
| MEM-ADV-003 | Medium | Supply an approval mapping whose candidate detail is a string, array, or other non-object. | Approval parsing could reach a generic internal exception path instead of returning a stable validation error before mutation. | Validate both approval container forms and every per-candidate detail as objects in the CLI and promotion layer. `test_malformed_approval_details_fail_before_catalog_mutation` also proves the catalog generation and records remain unchanged. |
| MEM-ADV-004 | Medium | Recompute seals after reordering equal-schema results or duplicating a selected memory row. | A self-sealed artifact could violate deterministic ranking or amplify one advisory record in a specialist projection. It could not change a verdict, but it weakened deterministic review and packet quotas. | Results must follow score, freshness, and memory-ID order. Selection rows must preserve result rank, contain unique IDs, and keep Lead-only and specialist sets disjoint. `test_resealed_results_cannot_override_deterministic_ranking` and `test_resealed_selection_cannot_duplicate_a_specialist_record` cover both cases. |
| MEM-ADV-005 | High | Put several claimed run IDs in one observation, then recompute the observation, record, and catalog seals. | One source run could impersonate the three independent finalized runs required to activate flaky-path, statistical regression-edge, or known-console memory. Aggregate counts could also diverge from their observation history. | Each observation may claim support only from its own `run_id`; each run may contribute once per record; known-console approval exists only at aggregate level; and every aggregate is deterministically rederived from its retained observations. `test_one_observation_cannot_forge_three_run_flake_support` plus the promotion/retention suites cover activation and aggregation. |

## Resulting invariants

- A content digest detects accidental mutation; semantic validators still reject maliciously recomputed artifacts.
- Distinct-run thresholds are derived from distinct provenance-bound observations, never trusted from aggregate claims.
- Retrieval order and plan binding are canonical even when a caller can reseal local JSON.
- Empty memory remains a normal, explicit result at every accepted byte limit.
- Approval failures and compare-and-swap conflicts occur before partial catalog mutation.
- Retained text cannot carry supported absolute host paths, secret-like data, or unbounded namespace labels.

## Residual trust boundary

The memory directory is team-controlled local storage, not a hostile multi-tenant service. An attacker with permission to replace the harness code or every authoritative run artifact remains outside this model. Retrieved strings are still untrusted advisory data and cannot establish expected behavior, supply current evidence, suppress output, change a verdict, choose a tracker, or grant mutation authority. Screenshot retention, visual baselines, synchronization, and direct v9 plan fields remain deferred.

## Verification

The dedicated adversarial suite is `scripts/tests/unit/test_memory_adversarial.py`. Repository completion additionally requires `pnpm run test:unit`, `pnpm validate`, and `node scripts/wiki/check.cjs`.
