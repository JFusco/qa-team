# Deterministic QA Harness

Read this reference when creating a run plan, assigning browser specialists, merging handoffs, triaging findings, or publishing tickets. The harness is the source of truth for record shape, stable identity, deduplication, eligibility, and completion. It does not control the browser or publish tickets.

## Contents

- Run files and authoring sequence
- Plan and handoff contracts
- Stable identity and merge rules
- Triage and eligibility gates
- Ticket manifest, retry behavior, and results
- Exit codes

## Run files

Keep one run in its own directory:

```text
run/
|-- plan.json
|-- role-packets.json
|-- handoffs/
|   |-- functional.json
|   |-- regression.json
|   `-- ux-accessibility.json
|-- triage.json
|-- scan-plan.json            # auto only
|-- tracker-scan.json          # auto only
|-- ledger.json
|-- ticket-manifest.json
|-- ticket-results.json        # auto only
`-- report.json
```

The Lead owns every file except the immutable specialist files under `handoffs/`. Give agents distinct filenames and test data. Never allow specialists to update a shared ledger or publish tickets.

All documents use `schema_version: "browser-qa/v3"`. Version 1 and version 2 artifacts are rejected rather than normalized silently. If a v2 run is in flight, preserve its directory as historical evidence, start a new run directory, and regenerate the plan and every derived artifact from v3 templates. Before publishing from the restarted run, search by the same deterministic exact tracking keys and reuse any proven open exact-key ticket already created by the earlier run; never recreate it. IDs are lowercase stable slugs using letters, digits, `.`, `_`, `:`, or `-`. Do not put timestamps, build numbers, random data, prose, or ticket status in a stable ID.

## Authoring sequence

Resolve paths before running any command. `QA_SKILL_DIR` is the absolute directory that contains the loaded `SKILL.md`; it is not the application repository. `QA_RUN_DIR` is an absolute, writable directory for this run. Keep browser evidence under `QA_RUN_DIR`.

```bash
QA_SKILL_DIR="/absolute/path/to/qa-team"
QA_RUN_DIR="/absolute/path/to/current-qa-run"
```

1. Resolve the minimal safe discovery boundary: target and allowed origins, browser/persona, authentication, mutation limits, forbidden actions, test-data namespace, cleanup, and any supplied user or requirement sources. Generate a starting plan:

   ```bash
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" template --kind plan --run-id "$RUN_ID" --out "$QA_RUN_DIR/plan.json"
   ```

2. Apply the risk-triggered discovery policy before final coverage. For an undocumented, gated, branching, stateful, form-based, or multi-step flow, run the Workflow Discovery/Mapper in the browser first and encode its source-tagged workflow graph, evidence, unknowns, and cleanup in the plan. For a simple fully specified flow, record `not-required` and the reason.

3. Fill the remaining target, ticket, scope, variant, workflow, and coverage values. Use one coverage row per observable scenario and variant combination, with an ordered checkpoint path through its workflow graph and exactly one owner. Validate the completed plan before specialist browser work:

   ```bash
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" validate --kind plan --input "$QA_RUN_DIR/plan.json"
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" role-packets --plan "$QA_RUN_DIR/plan.json" --out "$QA_RUN_DIR/role-packets.json"
   ```

4. Give each specialist its packet. The specialist uses the actual browser and writes one handoff. The template contains one complete example execution and finding; replace it rather than appending real results beside it. Then validate the handoff:

   ```bash
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" template --kind handoff --run-id "$RUN_ID" --out "$QA_RUN_DIR/handoffs/$AGENT_ID.json"
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" validate --kind handoff --plan "$QA_RUN_DIR/plan.json" --input "$QA_RUN_DIR/handoffs/$AGENT_ID.json"
   ```

5. Merge without triage to obtain computed finding keys. Author `triage.json` using those exact keys, then merge again with the Lead decisions:

   ```bash
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" merge --plan "$QA_RUN_DIR/plan.json" --handoffs-dir "$QA_RUN_DIR/handoffs" --out "$QA_RUN_DIR/ledger.json"
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" template --kind triage --run-id "$RUN_ID" --out "$QA_RUN_DIR/triage.json"
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" merge --plan "$QA_RUN_DIR/plan.json" --handoffs-dir "$QA_RUN_DIR/handoffs" --triage "$QA_RUN_DIR/triage.json" --out "$QA_RUN_DIR/ledger.json"
   ```

6. For `auto` only, generate the deterministic tracker search plan. Then create the full tracker-scan template, replace its single placeholder search with one result per `scan-plan.json` entry, and use the applicable tracker skill to run both exact-key and exact-title searches. The scan plan's `required_provider_fields` lists fields that must be verified on the target process; for an Azure Bug this is `System.Description`, `Microsoft.VSTS.TCM.ReproSteps`, and `Microsoft.VSTS.TCM.SystemInfo`. Populate the tracker scan's top-level `provider_field_validation` with the exact required list, one observation per field (`reference_name`, `data_type: "html"`, and `read_only: false`), and direct evidence. Use `status: "not-required"` with empty field arrays when the plan has no required provider fields. Per-search `metadata_validation` covers requested labels and tags only. Set `matches` to an empty array when no item matched. For every match, record `observed_tracking_key` and `key_evidence`; `key_match: true` is valid only when the observed value equals the searched key. Do not claim a search or field check occurred unless it did. Skip this step for unresolved `draft` and all `off` runs.

   ```bash
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" scan-plan --plan "$QA_RUN_DIR/plan.json" --handoffs-dir "$QA_RUN_DIR/handoffs" --triage "$QA_RUN_DIR/triage.json" --ledger "$QA_RUN_DIR/ledger.json" --out "$QA_RUN_DIR/scan-plan.json"
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" template --kind tracker-scan --run-id "$RUN_ID" --out "$QA_RUN_DIR/tracker-scan.json"
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" validate --kind tracker-scan --plan "$QA_RUN_DIR/plan.json" --input "$QA_RUN_DIR/tracker-scan.json"
   ```

7. Generate the publishing queue. `create` and `reuse` entries are eligible; `draft`, `hold`, and `suppress` are terminal non-write decisions with reason codes.

   ```bash
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" manifest --plan "$QA_RUN_DIR/plan.json" --handoffs-dir "$QA_RUN_DIR/handoffs" --triage "$QA_RUN_DIR/triage.json" --ledger "$QA_RUN_DIR/ledger.json" --tracker-scan "$QA_RUN_DIR/tracker-scan.json" --out "$QA_RUN_DIR/ticket-manifest.json"
   ```

   Omit `--tracker-scan` for `draft` and `off`. The harness rederives the ledger from the exact handoff directory and optional triage file before it will build a manifest.

8. For `auto` only, publish eligible entries sequentially through the GitHub or Azure issue-creator skill. After each write or reuse, immediately record and verify the exact external ID and URL. Skip this step for `draft` and `off`:

   ```bash
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" record-ticket --plan "$QA_RUN_DIR/plan.json" --handoffs-dir "$QA_RUN_DIR/handoffs" --triage "$QA_RUN_DIR/triage.json" --ledger "$QA_RUN_DIR/ledger.json" --tracker-scan "$QA_RUN_DIR/tracker-scan.json" --manifest "$QA_RUN_DIR/ticket-manifest.json" --results "$QA_RUN_DIR/ticket-results.json" --tracking-key "$TRACKING_KEY" --status created --external-id "$EXTERNAL_ID" --url "$TICKET_URL" --verified
   ```

   Add one `--applied-label` or `--applied-tag` argument for every requested value. A result URL must resolve to the exact manifest target and external ID. For a created Azure work item, read all manifest `azure_fields` back from the work item, calculate the harness-format `sha256:` digest of each exact returned HTML string, and record every reference plus direct read-back evidence:

   ```bash
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" record-ticket \
     --plan "$QA_RUN_DIR/plan.json" --handoffs-dir "$QA_RUN_DIR/handoffs" \
     --triage "$QA_RUN_DIR/triage.json" --ledger "$QA_RUN_DIR/ledger.json" \
     --tracker-scan "$QA_RUN_DIR/tracker-scan.json" \
     --manifest "$QA_RUN_DIR/ticket-manifest.json" \
     --results "$QA_RUN_DIR/ticket-results.json" \
     --tracking-key "$TRACKING_KEY" --status created \
     --external-id "$EXTERNAL_ID" --url "$TICKET_URL" --verified \
     --verified-field "System.Description=$DESCRIPTION_DIGEST" \
     --verified-field "Microsoft.VSTS.TCM.ReproSteps=$REPRO_STEPS_DIGEST" \
     --verified-field "Microsoft.VSTS.TCM.SystemInfo=$SYSTEM_INFO_DIGEST" \
     --field-verification-evidence "$READBACK_EVIDENCE"
   ```

   The verified field set and digests must exactly match the manifest. These arguments are invalid for GitHub, reused, partial, failed, or otherwise non-created results.

9. Finalize after all scoped rows and ticket entries have explicit outcomes:

   ```bash
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" finalize --plan "$QA_RUN_DIR/plan.json" --handoffs-dir "$QA_RUN_DIR/handoffs" --triage "$QA_RUN_DIR/triage.json" --ledger "$QA_RUN_DIR/ledger.json" --tracker-scan "$QA_RUN_DIR/tracker-scan.json" --manifest "$QA_RUN_DIR/ticket-manifest.json" --results "$QA_RUN_DIR/ticket-results.json" --out "$QA_RUN_DIR/report.json"
   ```

   For `draft` and `off`, omit both `--tracker-scan` and `--results`.

## Plan contract

The plan contains an immutable `contract`, source-tagged `workflows`, and a `coverage` matrix.

- `contract.objective`: observable run purpose.
- `completion_tier`: `focused`, `smoke`, `targeted-regression`, `adjacent-integration`, `broad-workflow-regression`, or `exhaustive`.
- `scope`: named features, modules, workflows, or releases with includes, exclusions, and criticality.
- `target`: base URL, explicit environment classification, build reference, and allowed origins. The base URL origin must be present in `allowed_origins`.
- `browser_profiles`: browser, OS, viewport, and optional version/device scale.
- `personas`: stable role IDs and sanitized test-account references.
- `safety`: mutation policy, test-data namespace, forbidden actions, cleanup policy, and any explicit consequential-action authorization.
- `discovery`: fixed `risk-triggered` policy, status (`performed`, `not-required`, or `blocked`), reasons, evidence, unknowns, and cleanup. Performed discovery also requires the mapper ID, timestamp, browser profile, and persona. Blocked discovery requires mapper/timestamp context and attempted-setup evidence; it keeps final completion incomplete.
- `ticketing`: mode, one user-selected provider target when known, authorization source for `auto`, required evidence dimensions, `max_new_tickets`, optional `max_write_attempts`, and requested labels/tags. The target is one object, never a list; its `provider` is either `github` or `azure`, and provider-incompatible fields are rejected. Set `max_new_tickets` explicitly; the generated template uses the conservative default `10`.

An `auto` plan is invalid without both an exact target for the provider selected by the user and an explicit authorization source. One plan cannot target both GitHub and Azure. Non-read-only production testing is invalid without an explicit safety authorization source.

Each workflow graph requires a stable ID, title, prerequisites, entry and terminal step IDs, steps, and transitions. A prerequisite has a stable ID, statement, and source. A step has a stable ID, visible action, expected state, and source. A transition has a stable ID, from/to steps, gate condition, expected behavior when unmet, and source. Sources are exactly `user-instruction`, `requirement`, `browser-observation`, or `unknown`; browser observations must reference discovery evidence. Terminal steps cannot have outgoing transitions.

Each coverage row requires:

- stable `case_id`, `scope_id`, `workflow_id`, and `scenario_id`;
- title, risk, critical flag, and one owner; `critical` is true exactly when `risk` is `critical`, and every critical scope has at least one critical row;
- required `browser_profile` and `persona` variant references, plus only standard or contract-declared variant dimensions;
- one or more expected invariant IDs;
- required evidence dimensions;
- one or more ordered checkpoints. Each checkpoint has a unique checkpoint ID and workflow step ID; every non-entry checkpoint names the transition used to reach it. The harness verifies each edge, while distinct checkpoint IDs allow a retry or loop to revisit the same workflow step.

The harness derives `not-run` only when no specialist execution exists. Specialists report only `pass`, `fail`, `blocked`, or `needs-product-decision`. A pass is an observed execution, never an inference from the absence of an error. Any `blocked`, `not-run`, or required-evidence-gap row keeps final completion incomplete, regardless of the row's risk level. A run with no observed pass, fail, or product-decision execution, or no reviewed UI evidence, is blocked.

## Handoff contract

Every execution requires a globally unique `attempt_id`, planned `case_id`, disposition, RFC 3339 observation time, browser profile, persona, evidence list, and ordered `checkpoint_results`. The source role must own that coverage row, and the execution profile and persona must exactly match its planned variants. A different role performing an independent confirmation needs a separate coverage row owned by that role and a distinct attempt ID. A blocked execution requires a reason and takes precedence over a pass for the same row.

Every handoff also records run-level cleanup with `status`, cleanup `evidence`, and an `artifacts` inventory. Every mutable application item gets a stable `artifact_id`, a `kind` (`application-draft`, `test-record`, `upload`, `cart`, `generated-document`, or `other`), `ownership` (`current-run`, `pre-existing`, `shared`, or `ambiguous`), `disposition` (`discarded`, `deleted`, `retained`, `not-touched`, or `blocked`), and `evidence_ids`. A discarded or deleted item requires direct cleanup evidence. A retained item requires both a reason and `retention_basis` of `user-request` or `documented-investigation`. Protected ownership cannot be discarded or deleted. A completed cleanup cannot leave current-run items blocked or untouched. `not-required` has no artifacts; `pending`, `blocked`, and `not-required` require notes. Current-run unsaved application drafts are discarded after evidence capture by default; sanitized ticket drafts under `QA_RUN_DIR` are retained report artifacts and do not belong in the application-artifact inventory.

Checkpoint results must match the planned checkpoint count and order. Each records the checkpoint ID, `pass`, `fail`, `blocked`, `not-run`, or `needs-product-decision`, the observed state, and evidence IDs from that same execution. Blocked and not-run results require a reason; every result except not-run requires evidence. The harness derives the execution status from its results. A pass requires every checkpoint to pass, while any blocked, not-run, or product-decision checkpoint remains an incomplete coverage gap. A checkpoint whose expected state source is `unknown` can only be blocked, not-run, or `needs-product-decision`.

Evidence requires a stable ID, kind, redaction state, and a relative artifact path or sanitized summary. Paths must remain inside the run directory. Use these kinds: `ui`, `screenshot`, `video`, `console`, `network`, `accessibility`, or `text`. Screenshot and video evidence satisfy the `ui` dimension. `reviewed-safe` means credentials, authorization headers, cookies, tokens, customer data, and restricted payloads were removed.

Every candidate finding requires:

- the affected case IDs and semantic identity fields;
- a detailed description of the finding and its impact;
- preconditions, exact contiguous numbered UI steps, and actual and expected behavior;
- all reproduction attempts and the subset where the issue was observed;
- reproduction mode, confidence, impact, and proposed severity;
- requirement, design-system, WCAG, heuristic, or product-convention anchor;
- affected variants and evidence references;
- sensitivity/redaction decision;
- observable acceptance criteria and cleanup state.

Candidate findings are evidence, not ticket authority. The Lead must independently triage them.

## Stable identity

The harness computes a product finding key from:

```text
scope_id + module_id + workflow_id + route_pattern + state_id
+ action_id + failure_code + expected_invariant_id
```

The result uses the `qaf-v1-` prefix plus a SHA-256 prefix. It computes a separate key using the `qa-v1-` prefix plus a SHA-256 prefix from the finding key and canonical GitHub or Azure destination.

This separation allows candidates to deduplicate before the tracker is known while preserving ticket idempotency after routing. Titles, prose, build IDs, browsers, personas, test data, timestamps, and severity do not affect either finding identity.

Supply `route_pattern` explicitly, such as `/orders/{order-id}`. It must exclude origin, query, and fragment. Preserve path case. Put meaningful query or UI state in `state_id`; do not rely on heuristic URL rewriting.
The finding `action_id` must match a workflow step referenced by a failed or product-decision checkpoint in every observed attempt.

## Merge rules

- Input filenames, coverage, attempts, evidence, findings, and manifest entries are sorted before output.
- Re-running with the same inputs produces byte-identical JSON.
- An identical repeated attempt, evidence item, or source candidate is idempotent.
- Reusing an ID for different content exits with a merge conflict. Do not silently choose the last writer.
- Exact finding keys merge. Attempts, observed attempts, evidence, sources, variants, anchors, and proposals are unioned.
- Coverage disposition is derived in this order: `fail`, `needs-product-decision`, `blocked`, `pass`, `not-run`. All underlying attempts remain visible.
- Each coverage row records derived checkpoint counts and the IDs of blocked, not-run, or product-decision checkpoints; the final report aggregates exactly one disposition per planned checkpoint.
- Findings with the same route, state, action, and expected invariant but different failure codes form a probable-duplicate group. The Lead must explicitly mark them distinct or duplicate before automatic filing.

## Triage and eligibility

Lead triage records the canonical title, disposition, severity, expected-behavior decision, duplicate resolution, ticket target, and `lead_reviewed: true`. A duplicate disposition requires `duplicate_of`.

Automatic filing requires all gates below:

- `G001`: Lead validated the finding.
- `G002`: expected behavior is confirmed.
- `G003`: reproduction and confidence are sufficient.
- `G004`: direct evidence exists.
- `G005`: contract-required evidence dimensions exist.
- `G006`: redaction review passed and the deterministic secret scan found no obvious credential pattern.
- `G007`: sensitive findings use an explicitly approved private target.
- `G008`: the target is resolved.
- `G009`: tracker duplicate search ran.
- `G010`: tracker matches are not ambiguous.
- `G011`: a closed/resolved match is reviewed rather than silently reused.
- `G012`: probable duplicates have a Lead decision.
- `G013`: acceptance criteria exist.
- `G015`: requested labels or tags did not pass tracker metadata validation.
- `G016`: the plan's maximum number of new tickets was reached.
- `G017`: a title-only tracker match requires Lead review.
- `G018`: tracker search used a title other than the final provider title.
- `G019`: an exact-key match has unresolved tracker state.
- `G020`: an existing exact-key item has not been proven to satisfy requested labels or tags.
- `G021`: the failed workflow step still has an `unknown` expectation source.
- `G022`: required provider-field validation did not prove the exact fields are writable HTML.

No match produces `create` until `max_new_tickets` is reached. One unambiguous open exact tracking-key match produces `reuse` only when the scan records the exact observed key and evidence location; when metadata was requested, that match must also include observed labels/tags and explicitly prove they are satisfied. A title-only, closed, resolved, ambiguous, metadata-unverified, provider-field-unverified, or unproven-key match produces `hold`; never reuse by title alone. `draft` produces complete provider-neutral Markdown previews without writing when a target has not been selected. That preview is not an exact future provider payload: after target selection, regenerate the manifest and show the exact GitHub or Azure payload before separately asking for filing authorization. Missing or nonterminal Lead triage keeps the run incomplete. `off` suppresses ticket output and stores no ticket-formatted body.

The secret scan is a backstop, not proof that evidence is safe. The Lead remains responsible for redaction and private routing.

## Ticket manifest and results

The manifest is the only publishing queue. It is sorted by severity and tracking key. Each entry contains the provider target, exact title, provider-formatted body, requested metadata, dedupe evidence, operation, gate reasons, and a retry policy. GitHub uses the required five-section Markdown issue body and no Azure fields. Azure uses the required six-section HTML description. When the selected Azure work-item type is `Bug`, `azure_fields` additionally maps that description to `System.Description`, detailed reproduction and actual/expected behavior to `Microsoft.VSTS.TCM.ReproSteps`, and resolved environment data to `Microsoft.VSTS.TCM.SystemInfo`. All forms render browser, version, OS, viewport, persona, owner role, modeled flags and test data, anchors, hypothesis, cleanup/retest guidance, and regression scope. Missing optional facts render as `Not recorded`.

Ledgers are sealed to the canonical plan digest. Before scan planning, manifest generation, recording, or finalization, the harness rederives the ledger from the original immutable handoffs plus Lead triage and compares it byte-for-byte. Manifests are then sealed to the exact plan, canonical ledger, and tracker-scan digests. Validation, recording, and finalization rederive the canonical manifest and compare it byte-for-byte; a recomputed checksum alone cannot authorize changed evidence, sensitivity, or operations.

Every write uses the tracking key as its idempotency key. Retry only a rate limit or transient failure, within `max_write_attempts`. If the outcome is uncertain, search the exact tracking key before retrying: record an open exact-key match as reused, retry once with the same key only after a confirmed no-match, and hold closed, title-only, or ambiguous results. A partial creation or verification mismatch is recorded as partial and must never cause a replacement ticket.

Only the Lead processes `create` or `reuse` entries. `record-ticket` is idempotent for an identical result and exits with a conflict if the same tracking key is later associated with different content. A created/reused result is not complete until its URL and external ID are verified. A created Azure result has the additional exact-content gate: `verified_fields` must contain every manifest `azure_fields` reference with the digest of the exact HTML read back from Azure, and `field_verification_evidence` must identify the read-back proof. Missing, extra, or mismatched fields fail with `TICKET_FIELD_VERIFICATION_MISMATCH`; field verification data is rejected for every result other than a created Azure item.

## Exit codes

General commands use:

```text
0   command succeeded and its artifact is valid
2   CLI usage error
3   JSON, schema, or semantic validation failure
4   merge conflict requiring Lead resolution
5   phase gate is not satisfied
6   ticket-result or idempotency conflict
70  unexpected I/O or internal error
```

`finalize` uses:

```text
0   complete; pass
10  complete; pass-with-issues
20  complete; fail
30  incomplete or blocked
```

The report keeps `known_test_outcome` separate from `completion_status`. A confirmed product failure therefore remains visible even if ticket publishing or cleanup is incomplete.
It also reports planned checkpoint totals by disposition. Blocked discovery or any blocked, not-run, or product-decision checkpoint appears in incomplete reasons and residual risk.

The report's `cleanup` object includes total artifacts, disposition counts, and the full discovery-plus-specialist artifact inventory. The `tickets` object carries more than aggregate counts: it includes the selected mode and target, an overall handoff status, one disposition per finding, verified URLs when available, and a deterministic `next_action`. Drafted findings also carry a reviewed Markdown or HTML `ticket_preview`, including detailed description and impact, system context, reproduction, actual and expected behavior, evidence, and acceptance criteria. A resolved draft target yields status `drafts-ready`, a provider-specific preview with `exact_for_filing: true`, and an explicit reply phrase for authorization. An unresolved draft whose only remaining gate is its target yields status `target-required`, a preliminary provider-neutral preview with `exact_for_filing: false`, and `next_action.kind: "select-ticket-target"`; it asks only for GitHub `owner/repo` or Azure organization/project. Any other held draft yields `drafts-incomplete` and `next_action.kind: "resolve-draft-blockers"`; it cannot produce a filing-authorization prompt until its content, evidence, privacy, triage, and duplicate gates pass. After target selection, regenerate the exact provider-specific preview and request write authorization separately. Human-facing summaries must render this as the final **Ticket status and next step** section so `draft`, `auto`, and `off` outcomes cannot be mistaken for one another.
