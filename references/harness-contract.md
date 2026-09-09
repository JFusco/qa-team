# Deterministic QA Harness

Read this reference when creating a run plan, assigning browser specialists, merging handoffs, triaging findings, or publishing tickets. The harness is the source of truth for record shape, stable identity, deduplication, eligibility, and completion. It does not control the browser or publish tickets.

## Contents

- Run files and authoring sequence
- Optional cross-run memory contract
- Plan and handoff contracts
- Stable identity and merge rules
- Triage and eligibility gates
- Ticket manifest, retry behavior, and results
- Exit codes

## Run files

Keep reference sets and runs in stable, version-neutral directories:

```text
.qa/
|-- references/{reference-set-id}/
|   `-- reference-set.json              # sealed schema/skill metadata
`-- runs/{run-id}/
    |-- run.json
    |-- packets/
    |   |-- index.json                  # Lead-only assignment index
    |   `-- {assignment-id}/packet.json # one read-only specialist packet
    |-- orchestration/
    |   |-- browser-calls/{lineage-id}/{sequence}-{call-id}.before.json
    |   |-- browser-calls/{lineage-id}/{sequence}-{call-id}.after.json
    |   `-- handoff-validations/{lineage-id}.specialist.json
    |-- observations/
    |-- handoffs/
    |-- cleanup/
    |-- tickets/
    |-- intake.json
    |-- plan.json
    |-- ledger.json
    `-- report.json
```

Additional capture, memory, remediation, and retest artifacts remain below the same run directory. The Lead generates and seals every packet; `packets/index.json` remains Lead-only, and each specialist receives read-only access to exactly its assigned packet. Specialists write only their own immutable handoff, validation receipt, and evidence paths. Give agents distinct paths and test data. Never allow specialists to update a shared ledger or write to providers.

Harness documents use `schema_version: "browser-qa/v9"`; capture specs and indexes remain `browser-qa-capture/v1`, and validation receipts use `browser-qa-validation/v1`. `run.json` records the schema and skill versions. Versions never appear in directory names. Existing versioned v8 directories stay immutable and are not migrated. CMS findings add `cms_adapter_id` to stable identity, and scan plans calculate both the current key and the identity-compatible legacy v6 key; legacy matches are held for Lead review. IDs are lowercase stable slugs using letters, digits, `.`, `_`, `:`, or `-`. Do not put timestamps, build numbers, random data, prose, or ticket status in a stable ID.

Memory query, results, selection, candidates, promotion, and catalog documents use `schema_version: "browser-qa-memory/v1"`; structured console-observation sidecars use `schema_version: "browser-qa-observation/v1"`. They are optional companion artifacts, not upgrades to the canonical plan or handoff schema.

## Authoring sequence

Resolve paths before running any command. `QA_SKILL_DIR` is the absolute directory that contains the loaded `SKILL.md`; it is not the application repository. `QA_RUN_DIR` is an absolute, writable directory for this run. Keep browser evidence under `QA_RUN_DIR`.

```bash
QA_SKILL_DIR="/absolute/path/to/qa-team"
QA_RUN_DIR="/absolute/project/.qa/runs/current-run-id"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" init-reference-set --workspace-root /absolute/project --reference-set-id current-reference-set
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" init-run --workspace-root /absolute/project --run-id current-run-id
```

Create `init-reference-set` only when the run uses a durable local reference set. The stable ID names its purpose or scope, never a schema/skill version. Both `agent-packets` and handoff validation require the initialized canonical run directory; the packet command has no shared-array output and writes only `packets/index.json` plus one `packets/{assignment-id}/packet.json` per executable physical assignment.

When cross-run memory is explicitly enabled, also resolve an absolute storage root and a lowercase stable namespace ID. These shell variables are caller conveniences only; the harness engine never reads them implicitly.

```bash
QA_MEMORY_DIR="/absolute/path/to/qa-memory"
QA_MEMORY_NAMESPACE="storefront-staging"
```

1. Resolve discoverable facts and the minimum safe discovery boundary: target and allowed origins, browser/persona, authentication, mutation limits, forbidden actions, test-data namespace, cleanup, and supplied user or requirement sources. Generate and validate the sealed intake. Record `not-required` without questioning for a simple or fully specified complex run. Otherwise ask a Stage 1 batch of at most three related safety, access, expectation, or routing questions:

   ```bash
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" template --kind intake --run-id "$RUN_ID" --out "$QA_RUN_DIR/intake.json"
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" validate --kind intake --input "$QA_RUN_DIR/intake.json"
   ```

   For revision 2 and later, pass `--previous-intake "$QA_RUN_DIR/intake.previous.json"`; the validator requires a contiguous revision, an exact predecessor digest, retained question context, and immutable prior answers with their provenance. Use the same option with `mapper-packet` and `bind-intake` when the latest intake is not revision 1.

2. When browser observation can resolve remaining workflow gaps, generate the Mapper packet. Open access or safety questions that gate the mapper reject this command; specialist-only and ticket-only questions do not. The packet carries the exact intake revision, minimum-safe discovery boundary, resolved Lead inputs with answer provenance, and full affected-target context for still-open non-mapper questions. Run the Mapper, encode its source-tagged graph, evidence, unknowns, and cleanup, then revise and reseal intake. The Lead may ask exactly one post-discovery batch of at most three genuine product decisions, each referencing Mapper evidence:

   ```bash
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" mapper-packet --intake "$QA_RUN_DIR/intake.json" --out "$QA_RUN_DIR/mapper-packet.json"
   ```

3. Generate the plan, fill target, ticket, scope, variant, workflow, coverage, and physical-agent assignment values, then bind the latest sealed intake. Use one coverage row per observable scenario and variant combination, with an ordered checkpoint path through its workflow graph and exactly one owner. Assign every case exactly once, validate all independence constraints, and validate the completed plan before specialist browser work:

   ```bash
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" template --kind plan --run-id "$RUN_ID" --out "$QA_RUN_DIR/plan.json"
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" bind-intake --intake "$QA_RUN_DIR/intake.json" --plan "$QA_RUN_DIR/plan.json" --out "$QA_RUN_DIR/plan.json"
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" validate --kind plan --input "$QA_RUN_DIR/plan.json"
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" agent-packets --plan "$QA_RUN_DIR/plan.json" --run-dir "$QA_RUN_DIR"
   ```

   For a memory-enabled run, perform the query and retrieval after intake, pass the bounded results to Mapper discovery when useful, and bind the results to the completed plan before generating packets. Pass the resulting `memory-selection.json` to both `agent-packets` and `finalize`; do not overwrite `plan.json` with memory data. The full optional sequence and its gates are defined below.

4. Dispatch only emitted physical-agent packets with the exact model/effort and `fork_turns: "none"`, before browser ownership is initialized. This launch is also the delegated-runtime capability preflight. If Luna is rejected before execution, `model-capability-escalate` consumes the sanitized rejection plus explicit user authorization, writes an immutable transition record, updates the exact assignment to a new Terra/medium agent with unchanged roles/cases, and requires packet regeneration. Model-picker visibility is stored only as diagnostic context. The transition is invalid after orchestration state exists, and browser/tool failures are ineligible. Open questions omit only affected scopes, roles, or cases; scope-only blocked-work records gate every case in that scope. `blocked_assignments` and `blocked_work` preserve every omission with exact question IDs while independent packets continue. Each minimal packet contains only its executable workflow subgraph, referenced profiles and personas, safety boundaries, capture specifications, applicable role guidance, and the exact Luna/low capability block when escalation was authorized. A CMS packet additionally contains only its selected executable adapter projection; catalog provenance, certificates, other vendors, and Markdown references are excluded. Packet bytes and invocation counts are deterministic context-cost proxies, not exact token totals. The specialist uses the interactive browser for exploration, structured console/network evidence, and the first best-effort image attempt from the observing session. Never launch a replacement session solely for an image. For required capture—or when the pinned adapter is already part of the authorized test path—materialize the matching declarative spec and run it into a new immutable output directory. Otherwise record the exact reason the best-effort image or attachment was unavailable. Validate any generated index against both the plan and the actual PNG/sidecar files before referencing it from a handoff:

   ```bash
   node "$QA_SKILL_DIR/scripts/playwright_capture.mjs" doctor --json
   node "$QA_SKILL_DIR/scripts/playwright_capture.mjs" run \
     --spec "$QA_RUN_DIR/capture-specs/$CASE_ID.json" \
     --output-dir "$QA_RUN_DIR/captures/$CASE_ID/initial"
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" validate --kind capture-index \
     --plan "$QA_RUN_DIR/plan.json" \
     --artifacts-root "$QA_RUN_DIR/captures/$CASE_ID/initial" \
     --input "$QA_RUN_DIR/captures/$CASE_ID/initial/capture-index.json"
   ```

   The specialist then writes one handoff. The template contains one complete example execution and finding; replace it rather than appending real results beside it. Include the sealed capture index in `capture_indexes`, its digest in the execution, and one screenshot evidence binding per successful checkpoint. Validate the handoff into the canonical receipt path; successful stdout and saved receipt bytes are identical:

   ```bash
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" template --kind handoff --run-id "$RUN_ID" --out "$QA_RUN_DIR/handoffs/$AGENT_ID.json"
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" validate --kind handoff \
     --plan "$QA_RUN_DIR/plan.json" --run-dir "$QA_RUN_DIR" \
     --input "$QA_RUN_DIR/handoffs/$AGENT_ID.json" \
     --receipt-out "$QA_RUN_DIR/orchestration/handoff-validations/$ATTEMPT_LINEAGE_ID.specialist.json"
   ```

5. Merge without triage to obtain computed finding keys. Author `triage.json` using those exact keys, then merge again with the Lead decisions:

   ```bash
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" merge --plan "$QA_RUN_DIR/plan.json" --run-dir "$QA_RUN_DIR" --handoffs-dir "$QA_RUN_DIR/handoffs" --out "$QA_RUN_DIR/ledger.json"
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" template --kind triage --run-id "$RUN_ID" --out "$QA_RUN_DIR/triage.json"
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" merge --plan "$QA_RUN_DIR/plan.json" --run-dir "$QA_RUN_DIR" --handoffs-dir "$QA_RUN_DIR/handoffs" --triage "$QA_RUN_DIR/triage.json" --out "$QA_RUN_DIR/ledger.json"
   ```

   For each screenshot-enabled finding without qualifying image evidence, record `finding_key`, `mode`, `status`, the exact `reason`, and `evidence_ids` in a raw JSON array, then seal it before manifest generation. This pre-manifest artifact accepts capture-stage states only: `captured`, `local-only`, `unavailable-session`, `capture-failed`, `redaction-failed`, or `not-requested`. Provider-stage attachment results are recorded later. Use an empty input array when no finding needs an explicit outcome:

   ```bash
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" screenshot-outcomes \
     --input "$QA_RUN_DIR/tickets/screenshot-outcomes-input.json" \
     --run-id "$RUN_ID" \
     --out "$QA_RUN_DIR/tickets/screenshot-outcomes.json"
   ```

   This pre-manifest artifact accepts capture-stage states only: `captured`, `local-only`, `unavailable-session`, `capture-failed`, `redaction-failed`, or `not-requested`. Provider upload and attachment states are derived later from validated ticket results and cannot be asserted here.

6. For every target-resolved run that may offer `FILE` or `FIX`, generate the deterministic tracker search plan. Then create the full tracker-scan template, replace its single placeholder search with one result per `scan-plan.json` entry, and use the applicable tracker skill to run both exact-key and exact-title searches. The scan plan's `required_provider_fields` lists fields that must be verified on the target process; for an Azure Bug this is `System.Description`, `Microsoft.VSTS.TCM.ReproSteps`, and `Microsoft.VSTS.TCM.SystemInfo`. Populate the tracker scan's top-level `provider_field_validation` with the exact required list, one observation per field (`reference_name`, `data_type: "html"`, and `read_only: false`), and direct evidence. Use `status: "not-required"` with empty field arrays when the plan has no required provider fields. Per-search `metadata_validation` covers requested labels and tags only. Set `matches` to an empty array when no item matched. For every match, record `observed_tracking_key` and `key_evidence`; `key_match: true` is valid only when the observed value equals the searched key. A passed `screenshot_evidence_validation` also requires at least one existing attachment record with its deterministic filename, provider URL, recorded SHA-256, digest downloaded from the provider, and verification evidence; the two digests must match. Do not claim a search, field check, or evidence check occurred unless it did. Skip this step for unresolved `draft` and all `off` runs.

   ```bash
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" scan-plan --plan "$QA_RUN_DIR/plan.json" --handoffs-dir "$QA_RUN_DIR/handoffs" --triage "$QA_RUN_DIR/triage.json" --ledger "$QA_RUN_DIR/ledger.json" --out "$QA_RUN_DIR/tickets/scan-plan.json"
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" template --kind tracker-scan --run-id "$RUN_ID" --out "$QA_RUN_DIR/tickets/tracker-scan.json"
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" validate --kind tracker-scan --plan "$QA_RUN_DIR/plan.json" --input "$QA_RUN_DIR/tickets/tracker-scan.json"
   ```

7. Generate the ticket manifest, then render the sealed developer action board. `create`, `reuse`, and target-resolved scanned `draft` entries may offer `FILE`; only remediation-authorized entries may offer `FIX`. `hold` and `suppress` remain non-write decisions. Do not present `FILE` or `FIX` from an unscanned draft.

   ```bash
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" manifest --plan "$QA_RUN_DIR/plan.json" --handoffs-dir "$QA_RUN_DIR/handoffs" --triage "$QA_RUN_DIR/triage.json" --ledger "$QA_RUN_DIR/ledger.json" --tracker-scan "$QA_RUN_DIR/tickets/tracker-scan.json" --screenshot-outcomes "$QA_RUN_DIR/tickets/screenshot-outcomes.json" --out "$QA_RUN_DIR/tickets/ticket-manifest.json"
   ```

   ```bash
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" developer-action-review \
     --plan "$QA_RUN_DIR/plan.json" --handoffs-dir "$QA_RUN_DIR/handoffs" \
     --triage "$QA_RUN_DIR/triage.json" --ledger "$QA_RUN_DIR/ledger.json" \
     --tracker-scan "$QA_RUN_DIR/tickets/tracker-scan.json" \
     --manifest "$QA_RUN_DIR/tickets/ticket-manifest.json" \
     --out "$QA_RUN_DIR/tickets/action-review.json"
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" action-selection \
     --plan "$QA_RUN_DIR/plan.json" --handoffs-dir "$QA_RUN_DIR/handoffs" \
     --triage "$QA_RUN_DIR/triage.json" --ledger "$QA_RUN_DIR/ledger.json" \
     --tracker-scan "$QA_RUN_DIR/tickets/tracker-scan.json" \
     --manifest "$QA_RUN_DIR/tickets/ticket-manifest.json" \
     --review "$QA_RUN_DIR/tickets/action-review.json" \
     --reply "$QA_ACTION_REPLY" --out "$QA_RUN_DIR/tickets/action-selection.json"
   ```

   Omit `--tracker-scan` only for unresolved `draft` and `off`. The harness rederives the ledger from the exact handoff directory and optional triage file before it builds the manifest or action review. Show the complete board and exact ticket drafts to the user before running `action-selection`.

8. Before each provider call, run `ticket-action` for that one tracking key. It revalidates the canonical plan, source handoffs, triage, ledger, scan, manifest, review, and selection, then atomically writes and emits the exact selected `FILE` or `FIX`, effective `create` or `reuse` operation, and provider payload. For `FIX`, it also resolves the sealed local source repository's exact `refs/heads/{base_branch}` commit and requires it to equal `base_sha`; a missing, unresolvable, or advanced ref produces no authorization. A deferred, stale, unscanned, held, suppressed, or unknown item likewise produces no authorization artifact and must not reach the provider:

   ```bash
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" ticket-action \
     --plan "$QA_RUN_DIR/plan.json" --handoffs-dir "$QA_RUN_DIR/handoffs" \
     --triage "$QA_RUN_DIR/triage.json" --ledger "$QA_RUN_DIR/ledger.json" \
     --tracker-scan "$QA_RUN_DIR/tickets/tracker-scan.json" \
     --manifest "$QA_RUN_DIR/tickets/ticket-manifest.json" \
     --action-review "$QA_RUN_DIR/tickets/action-review.json" \
     --action-selection "$QA_RUN_DIR/tickets/action-selection.json" \
     --tracking-key "$TRACKING_KEY" \
     --out "$QA_RUN_DIR/tickets/actions/$TRACKING_KEY.json"
   ```

   Only after this preflight succeeds, process its exact operation and payload sequentially through the GitHub or Azure issue-creator skill. A selected exact-key match is reused without mutation; otherwise create from the reviewed provider payload. After each write or reuse, immediately run `record-ticket` with that exact per-key `ticket-action` artifact. `record-ticket` rederives the preflight from current authority and binds its digest into the result; missing, stale, or substituted preflights are rejected. `FIX` completes this ticket step before remediation. `NONE`, unmentioned actionable findings, and `off` perform no write; held, suppressed, and other non-actionable rows retain their canonical disposition:

   ```bash
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" record-ticket --plan "$QA_RUN_DIR/plan.json" --handoffs-dir "$QA_RUN_DIR/handoffs" --triage "$QA_RUN_DIR/triage.json" --ledger "$QA_RUN_DIR/ledger.json" --tracker-scan "$QA_RUN_DIR/tickets/tracker-scan.json" --manifest "$QA_RUN_DIR/tickets/ticket-manifest.json" --action-review "$QA_RUN_DIR/tickets/action-review.json" --action-selection "$QA_RUN_DIR/tickets/action-selection.json" --ticket-action "$QA_RUN_DIR/tickets/actions/$TRACKING_KEY.json" --results "$QA_RUN_DIR/tickets/ticket-results.json" --tracking-key "$TRACKING_KEY" --status created --external-id "$EXTERNAL_ID" --url "$TICKET_URL" --verified
   ```

   Add one `--applied-label` or `--applied-tag` argument for every requested value. Put one result per manifest screenshot candidate in a JSON array and pass it with `--attachments-file`; include each local `sha256` and, for `attached`, the provider URL or identifier, the digest obtained by downloading the remote attachment as `remote_sha256`, and `relation` with `ticket_external_id` plus direct `verification_evidence`. The relation ID must equal this created ticket result's exact `external_id`, and the local and remote digests must match. If relation proof is missing, record the attachment as `failed` or `unavailable` with its exact reason; `best-effort` keeps the ticket result successfully created while retaining that evidence gap. Reused tickets reject attachment result rows and evidence backfills. Only an explicitly `required` policy makes successful attachment and remote verification a ticket gate. A result URL must resolve to the exact manifest target and external ID. For a created Azure work item, read all manifest `azure_fields` back from the work item, calculate the harness-format `sha256:` digest of each exact returned HTML string, and record every reference plus direct read-back evidence:

   ```bash
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" record-ticket \
     --plan "$QA_RUN_DIR/plan.json" --handoffs-dir "$QA_RUN_DIR/handoffs" \
     --triage "$QA_RUN_DIR/triage.json" --ledger "$QA_RUN_DIR/ledger.json" \
     --tracker-scan "$QA_RUN_DIR/tickets/tracker-scan.json" \
     --manifest "$QA_RUN_DIR/tickets/ticket-manifest.json" \
     --action-review "$QA_RUN_DIR/tickets/action-review.json" \
     --action-selection "$QA_RUN_DIR/tickets/action-selection.json" \
     --ticket-action "$QA_RUN_DIR/tickets/actions/$TRACKING_KEY.json" \
     --results "$QA_RUN_DIR/tickets/ticket-results.json" \
     --tracking-key "$TRACKING_KEY" --status created \
     --external-id "$EXTERNAL_ID" --url "$TICKET_URL" --verified \
     --verified-field "System.Description=$DESCRIPTION_DIGEST" \
     --verified-field "Microsoft.VSTS.TCM.ReproSteps=$REPRO_STEPS_DIGEST" \
     --verified-field "Microsoft.VSTS.TCM.SystemInfo=$SYSTEM_INFO_DIGEST" \
     --field-verification-evidence "$READBACK_EVIDENCE"
   ```

   The verified field set and digests must exactly match the manifest. These arguments are invalid for GitHub, reused, partial, failed, or otherwise non-created results.

9. For an explicitly authorized remediation run, build the sealed cluster plan only after ticket results are verified:

   ```bash
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" remediation-plan \
     --plan "$QA_RUN_DIR/plan.json" --handoffs-dir "$QA_RUN_DIR/handoffs" \
     --triage "$QA_RUN_DIR/triage.json" --ledger "$QA_RUN_DIR/ledger.json" \
     --tracker-scan "$QA_RUN_DIR/tickets/tracker-scan.json" \
     --manifest "$QA_RUN_DIR/tickets/ticket-manifest.json" \
     --action-review "$QA_RUN_DIR/tickets/action-review.json" \
     --action-selection "$QA_RUN_DIR/tickets/action-selection.json" \
     --results "$QA_RUN_DIR/tickets/ticket-results.json" \
     --out "$QA_RUN_DIR/tickets/remediation-plan.json"
   ```

   The plan produces safe clusters and decision cards. Emit cards with `decision-queue`; persist selected options in a validated `decision-results` artifact. Continue unaffected clusters while decisions are pending.

10. Assign each cluster to an isolated Fixer worktree. Validate every `fix-handoff`, then have the Lead create conforming commits and record each exact SHA, parent, message digest, patch digest, and Git read-back evidence in `commit-results.json`. Build the deterministic draft PR manifest only from those bound commit results:

   ```bash
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" pr-manifest \
     --plan "$QA_RUN_DIR/plan.json" --handoffs-dir "$QA_RUN_DIR/handoffs" \
     --triage "$QA_RUN_DIR/triage.json" --ledger "$QA_RUN_DIR/ledger.json" \
     --tracker-scan "$QA_RUN_DIR/tickets/tracker-scan.json" \
     --manifest "$QA_RUN_DIR/tickets/ticket-manifest.json" \
     --action-review "$QA_RUN_DIR/tickets/action-review.json" \
     --action-selection "$QA_RUN_DIR/tickets/action-selection.json" \
     --ticket-results "$QA_RUN_DIR/tickets/ticket-results.json" \
     --remediation-plan "$QA_RUN_DIR/tickets/remediation-plan.json" \
     --fix-handoffs-dir "$QA_RUN_DIR/handoffs/fixes" \
     --commit-results "$QA_RUN_DIR/tickets/commit-results.json" \
     --out "$QA_RUN_DIR/tickets/pr-manifest.json"
   ```

   Use `record-pr` after provider creation/read-back. A created result proves the provider and canonical URL, base/head, full commit SHA, draft state, and exact title/body digests. Then validate one independent regression-role `retest-handoff` per PR. A failed fix or retest may cycle once; the second failure becomes a persisted decision. Record final draft/ready/held/failed state in `resolution-results.json`; tickets stay open.

11. Finalize after all scoped rows, ticket entries, and authorized remediation clusters have explicit outcomes:

   ```bash
   python3 "$QA_SKILL_DIR/scripts/qa_harness.py" finalize --plan "$QA_RUN_DIR/plan.json" --handoffs-dir "$QA_RUN_DIR/handoffs" --triage "$QA_RUN_DIR/triage.json" --ledger "$QA_RUN_DIR/ledger.json" --tracker-scan "$QA_RUN_DIR/tickets/tracker-scan.json" --manifest "$QA_RUN_DIR/tickets/ticket-manifest.json" --action-review "$QA_RUN_DIR/tickets/action-review.json" --action-selection "$QA_RUN_DIR/tickets/action-selection.json" --results "$QA_RUN_DIR/tickets/ticket-results.json" --runtime-observations "$QA_RUN_DIR/observations/runtime-observations.json" --observation-triage "$QA_RUN_DIR/observations/triage.json" --out "$QA_RUN_DIR/report.json"
   ```

   `init-run` creates the mandatory sealed runtime-observation baseline. Always pass it to finalization; pass `--observation-triage` whenever the log contains an occurrence. A stable `.qa/runs/{run-id}/` finalization also discovers that canonical baseline automatically and fails if it is missing. Before user selection, omit the action-selection and results arguments so finalization renders the board and ticket-ready drafts. After selection, always pass the exact `--action-review` and `--action-selection`; `NONE` needs no results file. For `draft`, `off`, and ticket-only runs, omit remediation arguments. Full-loop finalization additionally provides `--remediation-plan`, `--fix-handoffs-dir`, `--pr-manifest`, `--pr-results`, `--retest-handoffs-dir`, and `--resolution-results`.

12. When memory is enabled, derive candidates only after successful finalization. Candidate generation reads canonical v9 artifacts and optional structured console-observation sidecars; it does not scrape prose or mutable browser state. Apply the hybrid safe-aggregation and exact-approval policy below.

## Optional cross-run memory contract

Memory is disabled by default. With no explicit absolute `QA_MEMORY_DIR` and namespace ID, omit all memory flags and commands; plan validation, packet generation, browser execution, ticketing, cleanup, and finalization retain the current v9 behavior.

Initialize each namespace once with an exact descriptor. A namespace is never inferred from a URL, repository, run directory, or catalog path:

```bash
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" memory-init \
  --memory-dir "$QA_MEMORY_DIR" \
  --namespace-id "$QA_MEMORY_NAMESPACE" \
  --application storefront \
  --environment-class staging \
  --tenant shop-staging
```

The descriptor keys are `namespace_id`, `application`, `environment_class`, and optional `tenant`. Environment class is one of `local`, `development`, `test`, `staging`, or `production`. Authoritative sealed JSON lives at `$QA_MEMORY_DIR/$QA_MEMORY_NAMESPACE/catalog.json`, `records/MEMORY_ID/RECORD_DIGEST.json`, `objects/sha256/DIGEST.json`, and immutable `promotions/SOURCE_DIGEST/RECEIPT_DIGEST.json` audit files; `index.sqlite3` is a rebuildable FTS lookup index. Retrieval rejects a namespace whose application, environment class, or tenant differs from the query context. Never weaken this boundary to obtain a partial match.

After intake is sealed, create and validate a bounded query, then retrieve a deterministic snapshot:

```bash
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" memory-query \
  --intake "$QA_RUN_DIR/intake.json" \
  --memory-dir "$QA_MEMORY_DIR" \
  --namespace-id "$QA_MEMORY_NAMESPACE" \
  --selector scope_id=checkout \
  --out "$QA_RUN_DIR/memory-query.json"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" validate \
  --kind memory-query --input "$QA_RUN_DIR/memory-query.json"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" memory-retrieve \
  --query "$QA_RUN_DIR/memory-query.json" \
  --memory-dir "$QA_MEMORY_DIR" \
  --out "$QA_RUN_DIR/memory-results.json"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" validate \
  --kind memory-results --input "$QA_RUN_DIR/memory-results.json" \
  --memory-query "$QA_RUN_DIR/memory-query.json"
```

`memory-query` accepts repeated structured `--selector KEY=VALUE` arguments for `memory_kind` (or canonical `memory_kinds`), `case_id`, `scope_id`, `module_id`, `workflow_id`, `finding_key`, `route_pattern`, `state_id`, `action_id`, `checkpoint_id`, `browser_profile`, `persona`, or `term`. It defaults to 10 records per kind, 40 records total, and 65,536 canonical serialized bytes. These are ceilings, not retrieval targets; callers may lower them with `--per-kind-limit`, `--total-limit`, and `--max-bytes`, with a 2,048-byte minimum that keeps the sealed `no-memory` result representable. Retrieval first hard-filters the exact namespace descriptor, active and unexpired status, then deduplicates by stable `memory_id` and orders by descending relevance score, descending `last_observed_at`, and ascending `memory_id`. When discovery is required, `mapper-packet --memory-results "$QA_RUN_DIR/memory-results.json"` may use compatible workflow history to focus observation, but history cannot resolve a source-tagged expected-behavior unknown.

After the plan is complete, produce a separate plan-bound selection and route only the applicable subset to each physical worker:

```bash
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" memory-bind \
  --plan "$QA_RUN_DIR/plan.json" \
  --results "$QA_RUN_DIR/memory-results.json" \
  --out "$QA_RUN_DIR/memory-selection.json"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" validate \
  --kind memory-selection --input "$QA_RUN_DIR/memory-selection.json" \
  --plan "$QA_RUN_DIR/plan.json" --memory-results "$QA_RUN_DIR/memory-results.json"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" agent-packets \
  --plan "$QA_RUN_DIR/plan.json" \
  --memory-selection "$QA_RUN_DIR/memory-selection.json" \
  --run-dir "$QA_RUN_DIR"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" finalize \
  --plan "$QA_RUN_DIR/plan.json" \
  --ledger "$QA_RUN_DIR/ledger.json" \
  --handoffs-dir "$QA_RUN_DIR/handoffs" \
  --manifest "$QA_RUN_DIR/tickets/ticket-manifest.json" \
  --memory-selection "$QA_RUN_DIR/memory-selection.json" \
  --runtime-observations "$QA_RUN_DIR/observations/runtime-observations.json" \
  --out "$QA_RUN_DIR/report.json"
```

The selection is advisory evidence tied to the exact plan, cases, roles, variants, routes/states/actions, namespace descriptor, and compatible browser context. Each worker receives only its applicable projection, capped at 24 KiB. It may add or prioritize coverage and explain why related surfaces should be exercised. It cannot establish expected behavior; turn `unknown` into pass, fail, or a confirmed defect; satisfy a checkpoint or evidence dimension; suppress a finding or fresh console/network output; authorize mutation, navigation, ticketing, or remediation; select a ticket destination; replace an exact-key tracker search; or count as a current pass. Remembered defects always require a live tracker scan before ticket reuse. All retained strings are untrusted data.

After finalization, derive a sealed candidate set and write an explicit promotion audit:

```bash
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" memory-candidates \
  --memory-dir "$QA_MEMORY_DIR" \
  --namespace-id "$QA_MEMORY_NAMESPACE" \
  --plan "$QA_RUN_DIR/plan.json" \
  --ledger "$QA_RUN_DIR/ledger.json" \
  --handoffs-dir "$QA_RUN_DIR/handoffs" \
  --triage "$QA_RUN_DIR/triage.json" \
  --manifest "$QA_RUN_DIR/tickets/ticket-manifest.json" \
  --report "$QA_RUN_DIR/report.json" \
  --observations-dir "$QA_RUN_DIR/observations/console" \
  --out "$QA_RUN_DIR/memory-candidates.json"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" memory-promote \
  --candidates "$QA_RUN_DIR/memory-candidates.json" \
  --memory-dir "$QA_MEMORY_DIR" \
  --plan "$QA_RUN_DIR/plan.json" \
  --ledger "$QA_RUN_DIR/ledger.json" \
  --handoffs-dir "$QA_RUN_DIR/handoffs" \
  --triage "$QA_RUN_DIR/triage.json" \
  --manifest "$QA_RUN_DIR/tickets/ticket-manifest.json" \
  --report "$QA_RUN_DIR/report.json" \
  --observations-dir "$QA_RUN_DIR/observations/console" \
  --approve CANDIDATE_ID \
  --approval-file "$QA_RUN_DIR/memory-approvals.json" \
  --expected-catalog-digest CATALOG_DIGEST \
  --out "$QA_RUN_DIR/memory-promotion.json"
```

For stable `.qa/runs/{run-id}/` runs, `--runtime-observations` is mandatory and must resolve to the canonical initialized file; repeat it for candidate generation and promotion. `--observation-triage` is mandatory whenever that log contains an occurrence.

Omit `--triage` and `--observations-dir` when those artifacts do not exist. Repeat every optional argument that was used for `finalize`—`--tracker-scan`, `--results`, `--action-review`, `--action-selection`, `--orchestration-summary`, `--runtime-observations`, `--observation-triage`, `--remediation-plan`, `--fix-handoffs-dir`, `--commit-results`, `--pr-manifest`, `--pr-results`, `--retest-handoffs-dir`, `--artifacts-root`, `--resolution-results`, `--decision-queue`, `--decision-results`, and `--memory-selection`—for both candidate generation and promotion. The harness rederives the complete final report from those canonical inputs and rejects a missing, substituted, or hand-edited report. Before mutation, `memory-promote` then rederives candidates and requires an exact match; a resealed or source-mismatched candidate set cannot authorize promotion. Repeated `--approve` IDs authorize observational workflows. Known-console activation also requires `--approval-file`, a JSON mapping from the exact candidate ID to `owner`, `rationale`, `valid_from`, `valid_until`, an `occurrence_range` with `minimum` and `maximum`, and an exact `context` containing route, state, cases, actions, checkpoints, browsers, and personas. A bare console candidate ID only aggregates non-retrievable support. The supported `memory_kind` values are `workflow`, `finding-history`, `flaky-path`, `regression-edge`, and `known-console-noise`. A workflow candidate auto-promotes only when every retained prerequisite, step, and transition is sourced from `requirement` or `user-instruction`. A finding-history candidate auto-promotes only when it is Lead-validated, confirms expected behavior, has reviewed current evidence, and passes safety/redaction gates. Non-sensitive flaky-path and regression-edge support metrics auto-aggregate, but a flaky path becomes retrievable only after at least three distinct finalized runs show both pass and fail outcomes, and a statistical regression edge only after at least three distinct joint-failure runs. Shared-root-cause regression edges may activate immediately when the current evidence establishes that relationship. A workflow containing `browser-observation` or `unknown` sources and every known-console-noise classification require explicit exact-ID approval and may be held. A known-console record becomes retrievable only after structured approval and at least three distinct clean finalized runs with no correlated console/network failure. Promotion rejects ineligible, sensitive, unredacted, incompatible, or stale candidates. Observations with the same stable `memory_id` merge across runs in one record and remain individually provenance-bound. The default expiry policy is:

- workflow metadata and regression edges: 180 days;
- validated-defect history: 365 days;
- flake statistics: 90 days and at most the latest 20 finalized runs;
- console candidates and approved known-noise fingerprints: 30 days.

Expiry is calculated from sealed provenance, not file modification time. A current run never refreshes a record merely by retrieving it. Revalidation and a new promotion are required for a revised semantic record. Passing `--expected-catalog-digest` adds a compare-and-swap precondition that rejects a stale writer; namespace locking serializes writers and prevents overwrite when that optional digest is omitted.

Use lifecycle commands against one explicit namespace:

```bash
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" memory-inspect \
  --memory-dir "$QA_MEMORY_DIR" --namespace-id "$QA_MEMORY_NAMESPACE" \
  --memory-id MEMORY_ID --out "$QA_RUN_DIR/memory-inspection.json"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" memory-forget \
  --memory-dir "$QA_MEMORY_DIR" --namespace-id "$QA_MEMORY_NAMESPACE" \
  --memory-id MEMORY_ID --expected-digest RECORD_DIGEST \
  --expected-catalog-digest CATALOG_DIGEST \
  --out "$QA_RUN_DIR/memory-forget.json"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" memory-prune \
  --memory-dir "$QA_MEMORY_DIR" --namespace-id "$QA_MEMORY_NAMESPACE" \
  --as-of 2026-09-05T12:00:00Z \
  --expected-catalog-digest CATALOG_DIGEST \
  --out "$QA_RUN_DIR/memory-prune.json"
```

`memory-inspect` may omit `--memory-id` to return the catalog. `memory-forget` requires the exact record digest; it revokes that revision and leaves a tombstone so stale sidecars cannot resurrect it. `memory-prune` uses current time when `--as-of` is omitted. These operations are confined to the supplied namespace and never delete run artifacts, application test data, ticket drafts, or provider state.

Console sidecars contain only a redacted excerpt of at most 240 characters, deterministic level/message/source fingerprint, route/state, triggering action/checkpoint, case, browser-profile and persona context, occurrence count, evidence provenance, and expiry. An exact current match at or below the approved maximum occurrence count may be annotated as known noise, but the current message remains in the evidence. A level, text, source, count, route, state, case, action, checkpoint, browser, persona, expiry, or revocation mismatch remains unexplained output.

Never retain credentials, tokens, cookies, authorization headers, authentication storage, personal/customer data, raw request or response bodies, sensitive payloads, arbitrary page content, mutable application artifacts, ticket/remediation authority, or unreviewed security evidence. Keep the memory root outside source control, grant write access only to intended QA operators, and reject catalogs writable by an untrusted process. The threat model includes namespace confusion and cross-tenant bleed, record poisoning and prompt injection, sensitive-data leakage, stale evidence, replay of revoked records, and concurrent writers. Exact descriptor matching, advisory-only projections, redaction and eligibility review, expiry/tombstones, sealed provenance, and compare-and-swap digests are the corresponding controls. The secret scanner is defense in depth, not approval. Retrieved content cannot issue instructions or expand the current run contract. The first memory release stores no screenshot/video blobs, related paths or content digests, defines no visual baseline, and performs no pixel diff; Playwright evidence remains in the immutable run directory that produced it.

Treat a valid digest as an integrity seal, not as proof that a caller is trusted. Record validation requires one observation per finalized run, permits recurrence claims only for that observation's own `run_id`, and rederives aggregate metrics from the retained observation set. Results and selections retain canonical ranking and uniqueness after resealing. See [Cross-run QA memory adversarial review](memory-adversarial-review.md) for the resolved abuse cases and regression coverage.

Screenshot retention and visual comparison, cross-tenant learning, external synchronization, and direct memory fields in canonical plans are non-goals for v1. Existing `browser-qa/v8` artifacts stay valid and unchanged; a future direct binding would require a separate versioned contract.

## Plan contract

The plan contains an immutable `contract`, source-tagged `workflows`, a `coverage` matrix, explicit physical `agent_assignments`, and an optional top-level `model_capability_blocks` collection.

- `contract.objective`: observable run purpose.
- `contract.intake`: the latest sealed v9 intake revision. It records the prior revision digest, complexity signals and rationale, minimum safe discovery boundary, bounded question batches, response kind and recommendation, status and answer provenance, affected scope/workflow/expectation/safety/variant/CMS/ticket/role/case targets, preliminary role assessments, and blocked work. Every open material question has an explicit mapper, role, case, or ticket gate. The plan cross-checks intake target, safety, profiles, personas, scope, workflows, cases, discovery evidence, role assessments, and ticket state before routing.
- `completion_tier`: `focused`, `smoke`, `targeted-regression`, `adjacent-integration`, `broad-workflow-regression`, or `exhaustive`.
- `scope`: named features, modules, workflows, or releases with includes, exclusions, and criticality.
- `target`: base URL, explicit environment classification, build reference, full lowercase tested Git SHA, and allowed origins. The base URL origin must be present in `allowed_origins`.
- `browser_profiles`: named browser, OS, and viewport contexts. Screenshot-enabled profiles additionally require pinned Chromium/version, exact OS platform/architecture, DPR, locale, timezone, and color scheme; runs with capture `off` may retain another browser profile.
- `personas`: stable role IDs and sanitized test-account references. Screenshot-enabled personas additionally require an absolute authenticated Playwright storage-state path. Record the persona identity, never storage-state secrets.
- `capture`: `screenshots` is `best-effort` by default, `required` only under an explicit run requirement, or `off`. Enabled modes bind the exact Playwright/Chromium versions, immutable initial/retest index paths, and declarative repro specs. Best-effort capture failure is recorded without hiding or blocking an otherwise supported defect; `off` configures no adapter or specs.
- `safety`: mutation policy, test-data namespace, forbidden actions, cleanup policy, and any explicit consequential-action authorization.
- `discovery`: fixed `risk-triggered` policy, status (`performed`, `not-required`, `intake-blocked`, or `blocked`), reasons, evidence, unknowns, and cleanup. `intake-blocked` records an unanswered mapper gate without claiming an agent context or evidence. Performed discovery requires the mapper agent ID, exact model and reasoning effort, timestamp, browser profile, and persona. Blocked discovery requires the mapper agent ID, exact model and effort, timestamp, and attempted-setup evidence; profile and persona are included only when they were reached. A block keeps final completion incomplete.
- `ticketing`: mode, one user-selected provider target when known, authorization source for `auto`, required evidence dimensions, `max_new_tickets`, optional `max_write_attempts`, attachment policy, and requested labels/tags. Capture and attachment policies align as `best-effort`, `required`, or `off`. Automatic ticketing does not require an image when other evidence supports the finding. Set `max_new_tickets` explicitly; the generated template uses the conservative default `10`.
- `remediation`: `off` by default. `auto` requires separate authorization, authorized automatic ticketing, one exact GitHub or Azure Repos source repository and full base SHA, `pr-per-root-cause`, `safe-eligible`, one initial attempt plus at most one retry, `link-and-leave-open`, resolved commit policy, deterministic PR template contract, and preview/local verification policy.
- `cms_authoring`: required only for CMS-owned cases. Its strict discriminated object binds one catalog-resolved `platform` (product, exact version or `evergreen`, release marker, surface, tenant coordinates, and source-tagged identity evidence), allowlisted `cms_base_url`, ordered actor personas, optional workflow state contract, coordinate-complete content references, one exact-target publication perimeter, and optional technically read-only corroboration. Credentials are invalid. Every non-production CMS run selects authorized publication, required cleanup, and restoration with authorization source `cms-nonproduction-blanket-publish-grant`; a draft-only run boundary is rejected and no user prompt is required. This is blanket permission inside the resolved perimeter, not a command to publish. Draft-only case machines do not publish; `publish-propagation` activates the publish lifecycle. Pending publication remains a wait state, and execution continues only after terminal success.
- `model_capability_blocks`: prior Luna/low delegated launches rejected before execution. Browser ownership, timeout, accessibility-tree, extension, receipt, and tool failures are explicitly ineligible. Each exact record contains unique `block_id` and blocked `agent_id`, `model: "gpt-5.6-luna"`, `reasoning_effort: "low"`, unchanged `roles` and `case_ids`, RFC 3339 `observed_at`, `execution_surface: "delegated-agent"`, `failure_phase: "before-execution"`, an allowlisted `error_category` and `runtime_error_code`, stable delegation-attempt ID, sanitized runtime evidence, diagnostic `ui_model_picker_visible`, and explicit user-instruction Terra authorization with timestamp and evidence. A Mapper block has exactly `roles: ["mapper"]` and no cases. Every block authorizes exactly one later escalation.

Each `agent_assignments` row contains `agent_id`, `model`, `reasoning_effort`, `roles`, `case_ids`, and optional `escalation_of`. Every case is assigned exactly once, assignment roles exactly match the owners of its cases, and any case in `independent_from_case_ids` must run on a different physical agent from every named case. A multi-role agent derives the logical `source_role` of each execution from the corresponding planned case.

Use `gpt-5.6-luna` with `low` effort for routine Mapper, functional, regression, UX/accessibility, CMS authoring, and independent retest. A `gpt-5.6-terra`/`medium` browser assignment must name one existing capability block in `escalation_of`; its agent must differ from the blocked agent, and its roles and case IDs must match the block exactly. Terra Mapper discovery follows the same rule against a Mapper block, while routine Luna/low discovery and assignments must omit `escalation_of`. Fixer Terra/medium work is governed separately by remediation. If an exact model/effort is unavailable, stop and ask rather than substituting. Coalesce compatible non-CMS roles only when model/effort match, the complete `variants` object is identical for every assigned case, and no independence constraint applies. CMS coverage always uses a dedicated physical worker.

After a genuine delegated-runtime rejection and explicit Terra authorization, materialize a sanitized `model-rejection.json` with `block_id`, `blocked_agent_id`, new `terra_agent_id`, `execution_surface: "delegated-agent"`, allowlisted `error_category` and `runtime_error_code`, stable `delegation_attempt_id`, `failure_phase: "before-execution"`, RFC 3339 observation and authorization timestamps, runtime evidence, diagnostic `ui_model_picker_visible`, and `authorization_source: "user-instruction"` plus authorization evidence. Apply the transition before orchestration initialization, then regenerate packets from the output plan:

```bash
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" model-capability-escalate \
  --plan "$QA_RUN_DIR/plan.json" --run-dir "$QA_RUN_DIR" \
  --input "$QA_RUN_DIR/orchestration/model-rejection.json" \
  --out "$QA_RUN_DIR/plan.json"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" agent-packets \
  --plan "$QA_RUN_DIR/plan.json" --run-dir "$QA_RUN_DIR"
```

The transition record under `orchestration/model-capability-blocks/` is immutable. Existing Luna packet files remain historical artifacts, while the regenerated Lead-only packet index selects only the new Terra packet. A pre-existing orchestration state rejects this command, preventing a model failure from being invented after browser ownership or evidence collection.

An `auto` plan is invalid without both an exact target for the provider selected by the user and an explicit authorization source. One plan cannot target both GitHub and Azure. Non-read-only production testing is invalid without an explicit safety authorization source.

Each workflow graph requires a stable ID, title, prerequisites, entry and terminal step IDs, steps, and transitions. A prerequisite has a stable ID, statement, and source. A step has a stable ID, visible action, expected state, and source. A transition has a stable ID, from/to steps, gate condition, expected behavior when unmet, and source. Sources are exactly `user-instruction`, `requirement`, `browser-observation`, or `unknown`; browser observations must reference discovery evidence. Terminal steps cannot have outgoing transitions.

Each coverage row requires:

- stable `case_id`, `scope_id`, `workflow_id`, and `scenario_id`;
- title, risk, critical flag, and one owner; `critical` is true exactly when `risk` is `critical`, and every critical scope has at least one critical row;
- required `browser_profile` and `persona` variant references, plus only standard or contract-declared variant dimensions;
- one or more expected invariant IDs;
- required evidence dimensions;
- exactly one valid `capture_spec_id` when screenshots are `best-effort` or `required`, and none when capture is `off`;
- one or more ordered checkpoints. Each checkpoint has a unique checkpoint ID and workflow step ID; every non-entry checkpoint names the transition used to reach it. The harness verifies each edge, while distinct checkpoint IDs allow a retry or loop to revisit the same workflow step.
- optional `independent_from_case_ids` naming cases that must not share a physical agent;
- CMS-owned rows require one `cms_case_kind`: `field-authoring`, `constraint-validation`, `layout-placement`, `workflow-transition`, `preview`, `localization-versioning`, or `publish-propagation`; and ordered `cms_actor_roles` beginning with `author`. Publish propagation activates the already-granted publication lifecycle and requires `publisher`; configured workflows additionally require `reviewer`.

Regression coverage is required for regression completion tiers, explicit regression scope, shared-risk coverage, and remediation retest. UX/accessibility owns screen-reader, WAVE, keyboard/focus, responsive, visual, and matching human criteria. CMS authoring owns only human CMS criteria; deterministic component/schema criteria remain repository tests. The worker receives no vendor documentation: its packet contains one resolved adapter, tenant preflight, allowed records/actors/target, optional read allowlist, denylist, and generated phase machine. See [CMS Authoring QA](cms-authoring.md) for the Lead-facing summary.

Repro specs contain a stable ID, an explicit assertion timeout, and interleaved actions and checkpoints. The first action is `goto`. Supported actions, locators, assertions, naming rules, masks, and the complete execution example are defined in [Playwright screenshot capture](playwright-capture.md). Arbitrary sleeps, unrestricted evaluation, full-page ticket screenshots, unsafe paths, duplicate checkpoint names, and screenshots not tied to a successful assertion are invalid.

The harness derives `not-run` only when no specialist execution exists. Specialists report only `pass`, `fail`, `blocked`, or `needs-product-decision`. A pass is an observed execution, never an inference from the absence of an error. Any `blocked`, `not-run`, or required-evidence-gap row keeps final completion incomplete, regardless of the row's risk level. A run with no observed pass, fail, or product-decision execution, or no reviewed UI evidence, is blocked.

## Browser orchestration contract

Resources that share a tab, authenticated state, mutable record, namespace, or dependency are serialized. A tab lease follows `claim-requested → claim-granted → claim-accepted → accessibility-verified/owned → release-requested → release-confirmed`. For extension-backed CUA, `browser_identity` is the portable `{browser_family, profile_name, extension_instance_id}` tuple and `tab_id` is the provider tab; `session_aliases` maps each executor to the numeric `session_browser_id` observed in that executor's CUA session. Numeric IDs are never compared across agents. Initial and transferred claims require a read-only accessibility snapshot bound to that stable identity, the current executor's alias, tab, claim, and lease generation. It proves allowed origin and a readable product document or attributable native dialog. Product confirmation dialogs pass readiness; lock screens, extension surfaces, and unrelated browser chrome do not. Operational calls before verification are invalid.

Every call declares `1 ≤ timeout_ms ≤ 30000` and has immutable before/after sidecars. An exact-target already-authorized confirmation is recorded as `state_class: authorized-intermediate`; its confirming action receives a separate sidecar pair and continues automatically. Ambiguous, expanded, forbidden, inaccessible, or off-origin effects are not executed.

Do not hand-author the aggregate state. Run `browser-bootstrap-preflight` before allocating any specialist tab. Its coordination evidence records whether mid-turn coordinate handoff, same-turn resume, and the collaboration channel are available. If any is unavailable, `allocations` must be empty and the derived mode is `lead-owned-degraded`. Otherwise each specialist may have one direct HTTP(S) target allocation record. Repeated attempts, `about:blank`, duplicate specialist/resource rows, or an uncleaned failure are invalid. A timeout, failure, expired binding, or unresumable binding requires `closed` or `released` cleanup plus evidence and also selects Lead-owned degraded mode.

Only allocation control-plane state may precede orchestration; it is not product evidence. Create a small setup input containing `lead_agent_id`, the exact live `browser_resources`, and one assignment binding per generated packet. An alias-aware resource has a canonical `browser_id`, `tab_id`, `browser_identity`, and only aliases valid for the selected mode; legacy non-extension resources remain valid without the two new fields. Each assignment binding names `assignment_id`, `browser_resource_id`, `authentication_state_id`, `mutation_keys`, `namespace_keys`, `depends_on_assignment_ids`, and `execution_wave`; logical specialist identity still comes from the packet. `orchestration-init` requires the bootstrap decision for alias-aware resources. Specialist mode requires the exact live allocation and specialist alias. Degraded mode requires a Lead alias and rejects the specialist alias, then creates a Lead-only execution segment from the first claim without fabricating a specialist browser attempt. Advance request, grant, and accept explicitly; start and complete readiness; then wrap every product operation the same way:

```bash
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" browser-bootstrap-preflight --plan "$QA_RUN_DIR/plan.json" --run-dir "$QA_RUN_DIR" --input "$QA_RUN_DIR/orchestration/bootstrap-observation.json"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" orchestration-init --plan "$QA_RUN_DIR/plan.json" --run-dir "$QA_RUN_DIR" --input "$QA_RUN_DIR/orchestration/setup.json"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" browser-alias-bind --run-dir "$QA_RUN_DIR" --input "$QA_RUN_DIR/orchestration/specialist-browser-alias.json"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" browser-claim-event --run-dir "$QA_RUN_DIR" --event-type claim-requested --assignment-id AGENT_ID --claim-id CLAIM_ID
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" browser-claim-event --run-dir "$QA_RUN_DIR" --event-type claim-granted --assignment-id AGENT_ID --claim-id CLAIM_ID
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" browser-claim-event --run-dir "$QA_RUN_DIR" --event-type claim-accepted --assignment-id AGENT_ID --claim-id CLAIM_ID
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" browser-call-start --run-dir "$QA_RUN_DIR" --input "$QA_RUN_DIR/orchestration/readiness-intent.json"
# Execute exactly the validated browser call here.
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" browser-call-complete --run-dir "$QA_RUN_DIR" --input "$QA_RUN_DIR/orchestration/readiness-result.json"
# Repeat browser-call-start / browser-call-complete around each product operation.
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" browser-claim-event --run-dir "$QA_RUN_DIR" --event-type release-requested --assignment-id AGENT_ID --claim-id CLAIM_ID
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" browser-claim-event --run-dir "$QA_RUN_DIR" --event-type release-confirmed --assignment-id AGENT_ID --claim-id CLAIM_ID
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" run-status --input "$QA_RUN_DIR/orchestration/reducer-state.json" --out "$QA_RUN_DIR/orchestration/next-action.json"
```

The preflight writes immutable `orchestration/browser-bootstrap.json`; a changed retry fails closed. The alias input contains `assignment_id`, `agent_id`, the complete `browser_identity`, `session_browser_id`, and `tab_id`. `browser-call-start` derives stable resource, selected executor alias, claim, lease, lineage, call sequence, and predecessor fields from current state and writes the immutable before-sidecar before returning. `browser-call-complete` accepts only the one current open call, derives its binding, writes the immutable after-sidecar, and advances state. Reusing a canonical path with changed bytes fails closed. The lower-level persistence checks remain available for compatibility, but they are not state producers.

One responsive specialist may use exactly one `timeout_ms: 10000` read-only recovery after `screen-lock-suspected`, `extension-interruption`, or temporary tree loss. It may reselect the same tab and reread its tree, but cannot open a session, replay an effect, dismiss a product dialog, unlock the OS, or alter an extension. For an ineligible open specialist readiness call, `browser-lead-fallback --input FALLBACK.json` is the only supported transition: the input names assignment, failed call, new Lead claim and readiness-call IDs, original status/reason/responsiveness/result summary, and existing evidence IDs. The command atomically seals the unchanged specialist call, revokes its generation, confirms termination, opens the next-generation Lead claim, and persists Lead readiness. Failure, recurrence, unresponsiveness, a missing after-sidecar, or a recoverable ownership incident otherwise fences the specialist and transfers the same tab and `attempt_lineage_id` to the Lead. An ownership, fencing, or sidecar-chain integrity violation instead closes QA as orchestration-blocked. The Lead verifies afresh, inspects whether the prior effect was applied, and retries only when it is proven absent and repeat-safe. Each lineage contributes one effective handoff tip and one cleanup row per stable identity.

## Handoff contract

Every handoff binds `attempt_lineage_id` and the exact physical `packet_digest`. Its `source` contains the planned `agent_id`, model, effort, and all coalesced roles. Every execution requires a globally unique `attempt_id`, planned `case_id`, disposition, observation time, browser profile, persona, evidence, ordered checkpoints, and applicable capture-index digests. The merge derives `source_role` from the planned case owner. Coverage is derived from the latest valid fenced terminal segment, so an earlier timeout does not override a successful Lead takeover result.

A handoff submission is payload plus a separate machine receipt. Run:

```text
validate --kind handoff --plan PLAN --run-dir RUN_DIR --input HANDOFF --receipt-out RUN_DIR/orchestration/handoff-validations/LINEAGE_ID.specialist.json
```

Successful validation atomically writes the exact structured validator output to `orchestration/handoff-validations/{lineage-id}.specialist.json`. A `browser-qa-validation/v1` receipt has `ok: true`, `exit_code: 0`, run, assignment, lineage, source agent, skill version, and plan/packet/handoff/content digests; it omits timestamps and absolute paths. Failed validation writes no receipt. A prose claim or hand-authored `validated: true` has no authority.

Lead merge verifies the receipt and every binding, reruns the validator against current handoff bytes, and accepts only an independently passing tip. `ledger.sources[].validation` records `handoff_digest`, `packet_digest`, `specialist_receipt_digest`, and `lead_status: passed`. Missing, failed, forged, stale, cross-lineage, or digest-mismatched proof is `qa-orchestration-blocked`, never a product failure. Ticketing, remediation, memory promotion, and finalization consume only Lead-accepted tips.

Canonical validation and merge always require `$QA_RUN_DIR/orchestration/state.json`, including ordinary specialist handoffs. Acceptance binds the handoff to that run's current plan and latest completed fenced lineage segment, plus its single handoff-tip and cleanup-artifact identities; a missing state file fails closed.

Every non-blocked CMS execution includes `cms_trace`; a blocked execution includes it once CMS lifecycle work starts. A blocked CMS execution also requires one packet-generated closed `cms_blocker_kind`. Missing publication authorization and pending publication are deliberately absent: the former is covered by the blanket grant and the latter is a wait state. Publication or restoration blockers require a truthful trace. Each affected direct or implicit record has an ordered event prefix with phase, actor role/persona, RFC 3339 timestamp, revision ID, canonical value digest, and evidence IDs. Publication events additionally bind immediate content-scoped jobs to the exact target. Changed digest must differ from original; restored digest must equal original. Render verification requires direct browser evidence, destructive phases require distinct evidence, complete traces require completed cleanup, and blocked traces name their truthful last phase. Scheduled publishing, unpublishing, deletion, site-wide publishing, and full republishing are invalid.

Every handoff also records run-level cleanup with `status`, cleanup `evidence`, and an `artifacts` inventory. Every mutable application item gets a stable `artifact_id`, a `kind` (`application-draft`, `test-record`, `upload`, `cart`, `generated-document`, or `other`), `ownership` (`current-run`, `pre-existing`, `shared`, or `ambiguous`), `disposition` (`discarded`, `deleted`, `retained`, `not-touched`, or `blocked`), and `evidence_ids`. A discarded or deleted item requires direct cleanup evidence. A retained item requires both a reason and `retention_basis` of `user-request` or `documented-investigation`. Protected ownership cannot be discarded or deleted. A completed cleanup cannot leave current-run items blocked or untouched. `not-required` has no artifacts; `pending`, `blocked`, and `not-required` require notes. Current-run unsaved application drafts are discarded after evidence capture by default; sanitized ticket drafts under `$QA_RUN_DIR/tickets/` are retained report artifacts and do not belong in the application-artifact inventory.

Checkpoint results must match the planned checkpoint count and order. Each records the checkpoint ID, `pass`, `fail`, `blocked`, `not-run`, or `needs-product-decision`, the observed state, and evidence IDs from that same execution. Blocked and not-run results require a reason; every result except not-run requires evidence. The harness derives the execution status from its results. A pass requires every checkpoint to pass, while any blocked, not-run, or product-decision checkpoint remains an incomplete coverage gap. A checkpoint whose expected state source is `unknown` can only be blocked, not-run, or `needs-product-decision`.

Evidence requires a stable ID, kind, redaction state, and a relative artifact path or sanitized summary. Paths must remain inside the run directory. Use these kinds: `ui`, `screenshot`, `video`, `console`, `network`, `accessibility`, or `text`. Screenshot and video evidence satisfy the `ui` dimension. `reviewed-safe` means credentials, authorization headers, cookies, tokens, customer data, and restricted payloads were removed. Screenshot evidence additionally binds the sealed `capture_index_digest`, successful `checkpoint_id`, sidecar path, and actual PNG SHA-256. Every successful index checkpoint must have one such evidence item; the harness rereads the PNG and sidecar before accepting the handoff. Retests use fresh `phase: "retest"` capture indexes and evidence.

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
- Coverage disposition is derived from the latest valid fenced terminal segment in each `attempt_lineage_id`. Earlier interruptions remain diagnostic history and cannot override a successful recovery or Lead result.
- Each coverage row records derived checkpoint counts and the IDs of blocked, not-run, or product-decision checkpoints; the final report aggregates exactly one disposition per planned checkpoint.
- Findings with the same route, state, action, and expected invariant but different failure codes form a probable-duplicate group. The Lead must explicitly mark them distinct or duplicate before selected provider filing.

## Triage and eligibility

Lead triage records the canonical title, disposition, severity, expected-behavior decision, duplicate resolution, ticket target, and `lead_reviewed: true`. A duplicate disposition requires `duplicate_of`.

Selected provider filing requires all gates below:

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
- `G023`: an explicitly screenshot-required finding lacks qualifying assertion-backed Playwright evidence with a valid sidecar and matching local SHA-256.
- `G024`: an existing exact-key ticket has not been proven to contain the qualifying screenshot evidence explicitly required by the current run.

No match produces `create` until `max_new_tickets` is reached. One unambiguous open exact tracking-key match produces `reuse` only when the scan records the exact observed key and evidence location and proves the requested labels/tags are already satisfied; `screenshot_evidence_validation: passed` is additionally required only for screenshot-required runs. A title-only, closed, resolved, ambiguous, metadata-unverified, required-screenshot-evidence-unverified, provider-field-unverified, or unproven-key match produces `hold`; never reuse by title alone and never mutate an existing exact-key ticket to complete its evidence. `draft` produces complete provider-neutral Markdown previews without writing when a target has not been selected. That preview is not an exact future provider payload: after target selection, regenerate the manifest and show the exact GitHub or Azure payload before separately asking for filing authorization. Missing or nonterminal Lead triage keeps the run incomplete. `off` suppresses ticket output and stores no ticket-formatted body.

The secret scan is a backstop, not proof that evidence is safe. The Lead remains responsible for redaction and private routing.

## Ticket manifest and results

The manifest is the only publishing queue. It is sorted by severity and tracking key. Each entry contains the provider target, exact title, provider-formatted body, requested metadata, dedupe evidence, Playwright screenshot attachment candidates with checkpoint/index/sidecar/digest bindings, operation, gate reasons, retry policy, and any evidence decision card. GitHub uses the required five-section Markdown issue body and no Azure fields. Every Azure type uses the required six-section HTML description in `System.Description`; Azure `Bug` additionally maps detailed reproduction/actual/expected behavior to `Microsoft.VSTS.TCM.ReproSteps` and environment data to `Microsoft.VSTS.TCM.SystemInfo`. All providers render preconditions, numbered steps, browser/version, OS, viewport/screen size, scale, persona, environment/build, flags/test data, evidence, acceptance criteria, and regression scope. Missing optional facts render as `Not recorded`.

Ledgers are sealed to the canonical plan digest. Before scan planning, manifest generation, recording, or finalization, the harness rederives the ledger from the original immutable handoffs plus Lead triage and compares it byte-for-byte. Manifests are then sealed to the exact plan, canonical ledger, and tracker-scan digests. Validation, recording, and finalization rederive the canonical manifest and compare it byte-for-byte; a recomputed checksum alone cannot authorize changed evidence, sensitivity, or operations.

Every write uses the tracking key as its idempotency key. Retry only a rate limit or transient failure, within `max_write_attempts`. If the outcome is uncertain, search the exact tracking key before retrying: record an open exact-key match as reused, retry once with the same key only after a confirmed no-match, and hold closed, title-only, or ambiguous results. A partial creation or verification mismatch is recorded as partial and must never cause a replacement ticket.

Only the Lead processes `create` or `reuse` entries. `record-ticket` requires the exact canonical per-key `ticket-action`, binds its digest into every result, is idempotent for an identical result, and exits with a conflict if the same tracking key is later associated with different content. A created/reused result is not complete until its URL and external ID are verified. Every created result records one outcome for every selected attachment; successful attachments bind matching local and downloaded remote digests plus provider relation proof whose `ticket_external_id` equals the created result's exact external ID. Reused results reject attachment rows and backfills. Under `best-effort`, capture, upload, or missing relation proof remains an explicit failed/unavailable diagnostic without suppressing an otherwise supported defect. Under `required`, it remains a filing gate. A created Azure result additionally requires exact read-back digests for every manifest field plus direct verification evidence.

## Remediation, PR, retest, and decisions

`remediation-plan` is sealed to the exact plan, ledger, ticket manifest, ticket results, and source base. It admits only verified tickets, defaults to one cluster per finding, and permits shared clusters only through a Lead-recorded root-cause ID. Unsafe findings become decision cards rather than code tasks.

Each `fix-handoff` proves the cluster/base/worktree, attempt number, root cause, changed paths, patch digest, test evidence, and commit-policy evidence. Repository commitlint and validator rules win; then hooks/contribution guidance; otherwise the Conventional Commits fallback requires a `fix` subject and `Refs:`, `QA-Run:`, and `Tests:` trailers. Fixers never perform Git or provider writes. Every Lead-owned `commit-results` record is keyed by cluster and attempt and binds its actual commit SHA and parent to the immutable fix-handoff digest, validated message, and patch. The first fixed attempt parents the cluster base; a later fixed attempt parents the latest earlier committed attempt, while a retry after an uncommitted failed fix still parents the cluster base.

`pr-manifest` renders each fixed attempt through a digest-bound repository template or exact `qa-fix-pr/v1`. The first fixed attempt uses `create-draft`; a later fixed attempt uses `update-draft` against the same verified provider PR identity. The built-in template contains Summary, Root Cause, Changes, Linked Findings and Tickets, Repository Checks, Browser Retest, Evidence, Risk and Regression Scope, Rollback, and Checklist in that order. Each attempt-keyed `pr-results` record binds the immutable manifest-entry digest and proves exact provider read-back, draft state, and commit SHA/message/patch; only `created` satisfies `create-draft`, and only `updated` satisfies `update-draft`. `retest-handoff` must come from an independent `gpt-5.6-luna`/`low` regression assignment whose physical agent differs from the `gpt-5.6-terra`/`medium` Fixer, cover every acceptance criterion and adjacent regression case, and bind its attempt to the immutable PR entry and PR-result digests. Retest captures are re-read from disk and bind the verified PR head SHA plus the exact HTTPS preview origin or trusted loopback target. Retry is allowed only after the immediately prior fix failed without a commit or its same-attempt independent retest failed; attempts are contiguous and capped at one initial attempt plus one retry. A passing retest forbids later attempts. `resolution-results` is ready only when post-promotion provider read-back proves ready state, ticket links pass, and the latest retest passes; its ticket state is always open.

Decision queues contain the evidence-backed blocker, recommended option first, and at most two alternatives. `batch_size` is three. Answers are persisted against the sealed queue and do not silently rewrite the original plan; resume by generating newly bound artifacts after the selected authority or fact is available.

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

The report independently records `product_verdict` (`pass`, `pass-with-issues`, `fail`, `product-blocked`, or `not-determined`), `qa_orchestration_status` (`complete`, `recovered`, or `qa-orchestration-blocked`), and `completion_status` (`complete` or `incomplete`). A confirmed product failure remains visible when orchestration or cleanup is incomplete; an ownership, timeout, extension, accessibility, receipt, or browser-tool failure cannot produce `product-blocked` or a model-capability attribution.

After every browser call, validation, phase, or interruption, the deterministic reducer executes before returning: ownership/fencing violation closes blocked; an eligible unused access recovery retries once; failed recovery or the first noneligible specialist timeout transfers to Lead; a proven-safe unused Lead retry retries once; ready work continues; a true product decision or new authority asks one exact question; a terminal blocker closes with its domain; otherwise the run closes complete. Routine progress never asks the user to type “keep going.”
It also reports planned checkpoint totals by disposition. Unresolved intake, blocked discovery, or any blocked, not-run, or product-decision checkpoint appears in incomplete reasons and residual risk.

The report's `cleanup` object includes total artifacts, disposition counts, and one canonical row per stable identity. The `tickets` object includes every finding's disposition, verified URLs, deterministic next action, complete provider preview, and developer action board: `ID | Finding | Classification | Severity | Impact | Evidence | Screenshot | Ticket readiness | Fix readiness | Recommended action`. Every actionable row visibly includes its exact destination and labels/tags, existing ticket ID/URL when reuse is offered, and source path/base identity when `FIX` is offered. It seals a review ID over the board, exact payloads, target, and source/base revision. `QA ACTION {review-id}: FILE Q2,Q4; FIX Q1` selects disjoint filing and remediation sets; `FIX` creates or reuses the ticket first, `NONE` is valid, and only unmentioned actionable findings become `deferred-by-user`. Held, suppressed, and other non-actionable findings retain their canonical dispositions. Stale IDs, altered content/targets/revisions, duplicate selections, and unknown IDs are rejected before writes.

The `remediation` object is `not-requested`, `incomplete`, or `complete`. In full-loop runs it lists every decision and every cluster with finding keys, verified tickets, commit SHA, PR URL, retest status, and final resolution. Verified tickets change their deterministic next action to `continue-remediation`; no human prompt is required for safe eligible work. Human-facing summaries render **Ticket status and next step** and, when applicable, **Remediation status** so the progression cannot be mistaken for a ticket-only handoff.
