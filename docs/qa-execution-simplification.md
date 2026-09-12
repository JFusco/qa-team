# QA execution simplification

This is a historical execution record. Its ticket-provider and screenshot rules are superseded by [GitHub and Jira ticketing with verified screenshots](github-jira-ticketing-verification.md); current operator guidance is in [findings and ticketing](../references/findings-and-ticketing.md).

Tracking: [JFusco/qa-team#41](https://github.com/JFusco/qa-team/issues/41). The original implementation branch, `codex/qa-execution-simplification`, was based on `origin/main` at `731a635` and merged through pull request 42. The ticket screenshot cleanup is implemented on `codex/remove-ticket-screenshot-remnants`, based on `origin/main` at `867bdf8`. The original working tree and its existing changes were preserved. Operator documentation: [Glean project 16](https://app.glean.com/projects/16).

## Decisions and implementation

Coordination is executable: new runs start with `template --kind plan-input`, and accepted coverage compiles deterministic specialist assignments; a scheduling batch shares one validated snapshot; the reducer advances bookkeeping and a concrete Playwright host persists actual observations. Explicit prerequisites and resource conflicts gate ready work. Capability evidence controls specialist execution versus Lead fallback; no unsupported parallelism is claimed.

Specialist handoffs are validated structured records. Referrals retain source assignment/result and evidence lineage, are bounded by scope/depth/count, and deduplicate retries. Child results must validate before they enter the parent finding ledger. Each accepted finding receives one generated disposition with typed readiness and delivery. Coverage, Issues found, Tickets ready to cut, Findings not ready, and Ticket delivery are always present.

Tickets are optional and ordinary QA defaults to off. Provider-specific work begins only on request. Ticket delivery has no screenshot outcome artifact, attachment policy, screenshot or attachment fields, screenshot section, upload, retry, or attachment verification. The schemas reject these former fields instead of silently accepting them. Browser screenshots remain QA report and independent-retest evidence through validated capture indexes and handoffs. Ready drafts remain separate from authorized writes and verified created/reused tickets. Authorized FIX operates directly from validated findings through an isolated repair, validated commit, draft PR, and independent retest. CMS restoration remains required.

The Lead identifies material unknowns from the request and observed evidence; Python cannot prove that requirements are complete. Typed unresolved questions gate affected scope, roles and cases. A material unknown requires questions even when the testing is simple and no complexity signal is present. Existing batches remain bounded to three questions with answer lineage preserved.

Shared observation writers lock the complete read/validate/append/replace operation. Ticket and PR result transactions also serialize validation and updates with stable file locks. Exact occurrence retries preserve bytes; changed evidence under the same occurrence ID is rejected. Learning uses the authoritative JSON catalog without an unused SQLite index or redundant current-record mirrors. Historical files remain untouched. Product failures and remembered-procedure validity are separate; delivered/exercised/confirmed knowledge does not by itself prove reduced effort or improved coverage.

## Ticket screenshot cleanup

The follow-up cleanup removes `scripts/qa_harness_lib/tickets/screenshots.py`, the `screenshot-outcomes` CLI surface, ticket-plan `attachment_policy`, manifest screenshot and attachment fields, screenshot review status, screenshot-specific tracker compatibility fields, ticket-result attachments, and provider draft screenshot sections. It also removes the unit suite dedicated to the deleted command. Ticket creation now consumes finding, draft, destination, metadata, authorization, and delivery state without a parallel screenshot lifecycle.

This breaking artifact change advances the run schema to `browser-qa/v12` and action review to `browser-qa-action-review/v3`. Old unfinished runs must restart from a current template. Behavioral checks verify that former fields fail closed, ticket manifests and results contain no screenshot or attachment state, ticket bodies contain no screenshot section, and Playwright PNG tampering is still rejected by the capture-index validator.

The corrective verification passed **491 unit, 136 integration, and 9 browser tests (636 total)**. Configured Ruff, gradual mypy, skill validation, and the CMS catalog check also passed. This count is lower than the earlier 643-test base record because the obsolete screenshot-outcome command suite and provider upload cases were deleted with their implementation; it is not missing coverage for a supported feature.

## Adversarial review

The post-cleanup review traced each ticket artifact from the manual operator commands through `run-next`, provider preflight, result validation, summary generation, and the final human handoff. It found and corrected these concrete failures:

- The manual guide wrote `tickets/ticket-manifest.json` and `tickets/ticket-results.json`, while `run-next` reads only `tickets/manifest.json` and `tickets/results.json`. Every guide command now uses the canonical reducer paths.
- The guide said v12 still read the removed `attachment_policy`, while the validator correctly rejected it. The guide now states that unfinished older runs must restart.
- A valid `failed` or `partial` provider result caused `run-next` to request a replacement result under the same immutable tracking key. The reducer now treats both as terminal after the sealed provider retry policy and advances to final handoff without creating a replacement.
- Finalization still classified those terminal provider outcomes as incomplete, and a failed result without a URL could still appear in `Tickets ready to cut`. Terminal failures now complete the run with an explicit failed delivery disposition, and only a genuinely `not-created` delivery is eligible to be cut.
- CLI help and the generic result template advertised states the provider recorder could never accept. `ticket-action` now documents FILE-only authority, and `record-ticket` offers only `created`, `reused`, `partial`, and `failed`.
- Partial results could omit the reason for incomplete delivery, and failed results could claim an unverified remote identity. Partial results now require URL, external ID, and a message; failed results require a message and forbid remote-state claims.
- The human handoff discarded provider failure messages and could offer a partially created ticket as ready to cut again. It now carries the exact message and partial outcome, and any known remote ticket identity prevents a duplicate cut request.
- Standalone action-review validation accepted provider-incompatible formats and arbitrary nested Azure field values. It now enforces Markdown/no-fields for GitHub and unresolved drafts, HTML/string fields for Azure, an exact `System.Description`/body match, and a strict Azure field allowlist.
- Persisted execution provenance still reported hard-coded skill version `1.4.0` after the package reached `1.8.0`. Runtime artifacts now derive the exported skill version from `package.json`, the single installed version authority.

The review also corrected the current architecture topic, which still described v11 and ticket-specific screenshot capture, while leaving dated historical journals unchanged. The browser attachment lease remains because it controls live-tab ownership and has no relationship to ticket file attachments.

Adversarial component verification passed **498 unit, 137 integration, and 9 browser tests (644 total)**. The first sandboxed browser attempt was unable to bind its temporary loopback servers; the identical 9-test suite passed once local server and Chromium execution were allowed. Ruff, gradual mypy, skill validation, and the CMS catalog check also passed. A final consolidated `pnpm run verify:ci` then passed all **644 tests in 595.691 seconds**, including capture-doctor, CMS catalog, skill, and wiki checks.

## Verification record

The original simplification implementation's consolidated `pnpm run verify:ci` passed all **643 tests in 588.708 seconds**, followed by successful skill validation and wiki integrity. The pinned capture doctor and CMS catalog preflight also passed (the existing live CMS certification requirement remains disabled and uncertified adapters are explicitly reported). That run includes the plan-input entry, endpoint identity, referral aggregation, and Lead-provenance fixes. Ruff passed, and gradual mypy found no issues in its two configured files.

Earlier focused verification covered 20 compiler/source-context/report/architecture checks, 9 browser checks, 12 plan-input/reducer checks, and 36 Lead provenance/takeover/proof/routing checks. The earlier 639-test consolidated run also passed. Initial audit full-suite verification was incomplete; that interrupted discovery run is not a baseline pass. Local execution used Python 3.13; the configured CI matrix includes 3.10 and 3.13.

A real local Chromium fixture completed compiled assignment dispatch, Lead fallback, two typed browser actions, persisted observations, validated structured handoff, ledger merge and a final report with one tested/passed case and all five delivery sections. The test verifies complete QA orchestration and that bindings, calls and resource claims close. A separate budget/restart test records actual host process exit and rejects a new process attempting to resume or revoke the prior worker's binding without changing state. This proves the supported local Lead path, not specialist parallelism or a live application's full regression suite.

The browser host validates the actual CDP browser endpoint and target. Its typed action surface includes navigation, locator interactions and observations; it refuses predicates for which it cannot prove a result. Unsupported mutation proofs, mismatches, timeouts and interrupted ownership remain explicit recovery/input boundaries. Existing CMS restoration contracts remain enforced, but live CMS adapters and GitHub/Azure production interoperability were not re-certified by this local fixture.

Referrals currently dispatch child browser work after parent assignments complete. This is an explicit safety boundary because the current host cannot arbitrate concurrent parent/child browser ownership. Child requests are scoped and durable; this implementation does not claim parallel child execution or eliminate this remaining scheduling barrier.

Behavioral authoring checks include [an unblinded decision rehearsal](../evals/behavioral-rehearsal.md) and [independent decisions written before expected assertions were read](../evals/independent-decisions.md). They found contradictory detailed instructions that were corrected. The first independent referral decision was incomplete and is recorded as such. A fresh agent rechecked the corrected guidance and covered all six expected referral decisions; [its record](../evals/referral-recheck.md) remains a prompt rehearsal, not a statistical success rate or live referral execution.

## Live application acceptance

The user-requested [device-targets CRUD test](device-targets-live-test.md) completed through normal plan-input compilation, one functional assignment, explicit native Chrome Lead fallback, 22 accepted browser calls, one fresh attachment renewal, structured handoff validation, ledger merge and finalization. Three persisted mutations created, edited and deleted the disposable target. The original Mobile/Tablet/Desktop values and variant counts were unchanged. No calls, claims or bindings remained open. [Machine-readable acceptance counts](device-targets-acceptance.json) preserve the result.

The run exposed and fixed an inaccurate Lead-provenance restriction: a verified Lead fallback may now report its actual host model/effort or explicitly `unreported`; planned specialist model policy remains strict. All 36 focused provenance, takeover, proof and routing tests pass. The final 643-test consolidated suite includes this fix and passed.

Native execution required a temporary adapter driver to bridge the existing CLI contracts to actual CUA observations. This authenticated Chrome path is not the automatic CDP host and demonstrates no native specialist continuation or throughput improvement. A draft with an incorrectly transcribed link name was abandoned before browser execution; its artifacts were retained. An unconfirmed pre-test message-channel console anomaly remains in the separate structured diagnostic review. The canonical product findings schema requires a failing or unresolved checkpoint, so no failed checkpoint was invented to classify that anomaly. UI coverage passed; network behavior, referrals and independent specialist ownership were not exercised by this CRUD run.

## Scheduling microbenchmark

Reproduce with `python3 -B scripts/benchmarks/scheduling.py <source-tree>`. The same accepted fixture with two ready workers was run against the baseline and implementation. This is a synthetic scheduling measurement, with one warm-up and ten measured batches using the repository's monotonic performance span builder. Both runs emit the same two required browser-binding actions. [Recorded measurements](scheduling-benchmark.json) include per-batch counts and all measured durations.

| Per scheduling batch | Baseline | Implementation |
| --- | ---: | ---: |
| Reducer invocations | 2 | 2 |
| Packet-set compilations | 2 | 1 |
| Plan validations | 6 | 2 |
| Execution queue compilations | 21 | 9 |
| Prepared snapshots | n/a | 1 |
| Median profiled duration | 109.021 ms | 61.041 ms |

These diagnostic timings were collected locally with Python 3.13 and other test workloads active. They establish reduced repeated preparation in this fixture, not an end-to-end QA speedup. No browser work was launched, no coverage completed and no finding verified in this microbenchmark. Time to first verified finding and recovery correctness require runtime evidence; they are not inferred from scheduling time. Full matched production benchmarking remains separate from this bounded measurement.

## Development checks

Runtime Python stays standard-library based. Install development checks with `python3 -m pip install -r requirements-dev.txt`; use `pnpm lint:python` and `pnpm typecheck:python`. Ruff checks maintained harness modules; mypy is deliberately gradual and covers the new result-handoff contract and suite runner, not the entire legacy harness. CI checks Python 3.10 and 3.13.

`pnpm test:unit`, `pnpm test:integration`, and `pnpm test:browser` use unittest. The collector retains historical fixture imports while excluding duplicate imported test classes. New browser tests live in the browser layer. `pnpm test` runs all layers; pinned Chromium is required for browser tests. Behavioral checks replace incidental module-count, file-length, and prose phrase assertions. Authority, import initialization, exports, control-flow, resource ownership, CMS cleanup and retest invariants remain checked.

## Operator documentation delivery

Updated and read back all six existing artifacts in [Glean project 16](https://app.glean.com/projects/16), preserving their identities and designs. The adversarial pass was applied in reverse guide order, 06 through 01, and the final saved project list was verified in ascending 01–06 order with no replacement artifacts. The guides now describe the removed ticket screenshot lifecycle, retained QA capture/retest evidence, `browser-qa/v12`, `browser-qa-action-review/v3`, canonical ticket artifact paths, package-authoritative version provenance, terminal failed/partial provider results, strict provider field formats, and the consolidated 644-test verification. They identify `codex/remove-ticket-screenshot-remnants` as pending merge and do not describe the cleanup as released from main.

| Order | Original artifact |
| --- | --- |
| 01 | [Start Here](https://app.glean.com/library/7c32f2ce87e94026ab4e7aa2c10c46be) |
| 02 | [The QA Operating Model](https://app.glean.com/library/e687d6e1b6314ac0ad57c311eec1398d) |
| 03 | [How to Run a QA Engagement](https://app.glean.com/library/c384a418cbb549bbbe3620134d1e66b0) |
| 04 | [Evidence & Ticketing Standard](https://app.glean.com/library/a2ab11ba32334f7e86351ed55fd24b60) |
| 05 | [Remediation & Retest](https://app.glean.com/library/c824648709da41409a62c2f8b08db67f) |
| 06 | [Technical Reference & Source Register](https://app.glean.com/library/337cc2553ab24b388dd00e8ecb634e22) |

Glean currently orders this artifact list by recent content updates; renaming alone did not reliably reorder it. The overview and saved project instructions require preserving numbered identities and links, finishing coordinated content updates in reverse guide order, and reading back the resulting 01–06 list. This is a verified delivery order and documented maintenance procedure, not a claim that future unrelated edits cannot change Glean's sorting.

Final review corrected stale rollout claims, borrowed cross-project navigation, and wording that conflated ticket readiness with FILE authorization or remediation completion. During the final reverse-order update, a similarly named non-QA source conversation exposed an unrelated Design Passport artifact; its accidental QA-only edit was removed and its prior verification date and content were read back before the correct QA source conversation was used. The local diagnostic review also has an additive v2 disposition record separating delivery mode from readiness; original run artifacts and accepted browser evidence remain unchanged.
