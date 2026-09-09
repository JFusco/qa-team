# QA Team

`qa-team` is a reusable Codex skill for evidence-backed browser QA. It coordinates a Lead QA and only the specialists required by the routed coverage, including functional, regression, UX/accessibility, CMS authoring, and authorized remediation work.

It is designed for hands-on testing of web applications. Ticket-only runs do not modify product code. An explicit full-loop contract can continue verified findings through isolated fixes, draft pull requests, and independent browser retesting.

## What it does

- Exercises real user workflows in an interactive browser.
- Runs a Lead-owned adaptive intake for complex work with material unknowns, then maps observable workflow gaps before assigning test coverage.
- Covers success, alternate, negative, permission, state-transition, persistence, and cross-module cases.
- Builds risk-based regression coverage around critical and adjacent paths.
- Reviews responsive UX, keyboard and focus behavior, semantics, content clarity, and accessibility.
- Correlates visible behavior with redacted console and network evidence from the first Lead browser call through cleanup, including recovered user-visible 404s.
- Uses single-owner browser leases, post-claim accessibility verification, bounded calls, immutable call sidecars, one narrow access-recovery probe, and automatic Lead takeover.
- Captures screenshots best-effort from the observing session, with pinned Playwright available for assertion-backed deterministic evidence when it was already part of the authorized path; an image failure never hides an otherwise supported defect. Interactive screenshots remain contextual unless they carry the bindings required for a manifest attachment.
- Produces deterministic version-neutral run storage, isolated physical-agent packets, validated handoff receipts, finding identities, ticket manifests, and separate product/orchestration verdicts.
- Optionally retains bounded, evidence-backed workflow, defect, flake, regression-edge, and console memory across runs in an explicitly initialized local namespace.
- Assigns each physical agent an explicit model and effort, emits minimal context packets, and records invocation and byte-count cost proxies.
- Resolves human CMS authoring against one executable adapter catalog, then gives a dedicated worker only the selected profile, exact tenant boundary, generated lifecycle, and read-only corroboration allowlist.
- Drafts or safely files deduplicated issues to the user-selected GitHub or Azure destination.
- Optionally carries verified tickets through isolated root-cause fixes, deterministic draft PRs, and independent browser retests.

## Team roles

| Role | Responsibility |
| --- | --- |
| Lead QA | Owns adaptive intake, resolves scope and safety boundaries, assigns coverage, triages findings, controls deduplication and ticket publishing, and owns the final verdict. |
| Workflow Discovery/Mapper | Runs first when risk-triggered, mapping source-tagged prerequisites, gates, branches, terminal states, and unknowns without filing defects. |
| Functional and state explorer | Tests primary, alternate, negative, permission, transition, persistence, and cross-module behavior. |
| Regression tester | Independently checks critical baselines, adjacent risk, shared components, and fix verification. |
| UX and accessibility tester | Reviews usability, responsive behavior, keyboard and focus flow, semantics, content, and interaction consistency. |
| CMS authoring tester | Runs alone for human form, constraint, placement, workflow, preview, localization/versioning, or authorized publish-propagation criteria. |
| Fixer (full-loop only) | Implements one authorized root-cause cluster in an isolated worktree and returns evidence to the Lead. |

The mapper runs only when its risk triggers apply. Functional, regression, UX/accessibility, and CMS roles are likewise invoked only when routed cases need them. Compatible non-CMS logical roles may share one physical agent only when their model and effort match, their complete coverage `variants` objects are identical, and no independence rule applies; CMS coverage always receives a dedicated physical worker. Specialists return immutable evidence handoffs. Only the Lead may merge findings, make duplicate decisions, or publish tickets.

## Ticket modes

| Mode | Behavior |
| --- | --- |
| `draft` | Default. Produces complete previews without external writes: provider-specific when the target is resolved, preliminary and provider-neutral otherwise. A later digest-bound `FILE` selection may authorize only those reviewed items; `FIX` is offered only in a separately remediation-authorized `auto` run. |
| `auto` | Prepares eligible provider work under an explicitly authorized run contract, but still requires the final digest-bound `FILE` or `FIX` selection before any external ticket write. |
| `off` | Produces no ticket-formatted output and performs no tracker search or write. |

Each run uses at most one ticket provider. The user chooses GitHub Issues or Azure Boards and supplies its exact destination; the Lead never infers a provider or mirrors a finding into both systems. If both are available but neither is selected, the Lead asks which one to use before provider-specific search, formatting, or filing. Ticket authority does not include assignment, closure, comments, branches, pull requests, or unrelated tracker changes. Full-loop remediation is a separate explicit authorization for one exact GitHub or Azure Repos source repository and base commit.

If the request omits ticket routing, the Lead asks near the start whether to use `draft`, `auto`, or `off` and, when tickets are wanted, which GitHub `owner/repo` or Azure organization/project should receive them. QA findings use Azure work-item type `Bug` unless another existing type is explicitly requested. QA can continue safely with provider-neutral drafts while that answer is pending; no tracker search or write occurs until the route and authority are explicit.

After browser review, specialists surface evidence-backed candidate findings to the Lead. The Lead reproduces and triages them, merges related findings, and removes sensitive data in every mode. When a ticket target is resolved, the Lead performs the read-only exact-key/title scan before offering `FILE` or `FIX`, including for a draft that may be selected later. An unresolved draft remains provider-neutral and unscanned; `off` reports findings without tracker search or ticket formatting.

Every completed QA response ends with **Ticket status and next step**. It states whether tracker writes occurred, gives each validated finding a disposition and link or reason, and provides the exact continuation. It first renders a developer action board—`ID | Finding | Classification | Severity | Impact | Evidence | Screenshot | Ticket readiness | Fix readiness | Recommended action`—then the complete proposed ticket content. Each actionable row visibly names the exact destination, labels/tags, existing ticket ID/URL when reuse is offered, and source path/base identity when `FIX` is offered. One digest-bound reply can select work, for example `QA ACTION <review-id>: FILE Q2,Q4; FIX Q1`; `FIX` creates or reuses a ticket before remediation, and only unmentioned actionable items are deferred. Immediately before each provider operation, `ticket-action` revalidates the entire current authority chain and emits the only payload the provider may receive. Stale review IDs or changed payloads, targets, or revisions are rejected before external writes.

GitHub findings use a normal structured Markdown issue body. Every provider payload carries equivalent preconditions, numbered reproduction steps, actual/expected behavior, browser/version, OS, viewport or screen size, environment/build, persona, evidence, and acceptance criteria. Azure Boards keeps that content in `System.Description`; `Bug` items additionally populate native **Repro Steps** and **System Info** fields. Before a Bug write, the tracker scan proves all three exact fields exist as writable HTML fields. After an Azure create, the Lead reads every mapped field back and records exact content digests and verification evidence before calling the result complete.

Screenshots default to best-effort. Capture immediately from the browser session that observed the problem and never open another session solely for an image. Every successful Playwright locator capture retains its sidecar and digest proof, and every successful provider attachment is verified. Capture or attachment failure is recorded verbatim in the draft but does not hide or block an otherwise supported defect unless the run explicitly sealed screenshots as required.

## Full-loop remediation

Set remediation to `auto` only when the request explicitly authorizes source changes, branches, pushes, and draft pull requests. Authorized runs require an exact ticket target plus a digest-bound `FIX` selection and follow this progression:

```text
find issues -> surface findings -> create or reuse verified tickets
            -> isolate root-cause fixes -> draft PRs -> independent browser retest
            -> ready for review, or a selectable decision when unsafe/unresolved
```

One finding becomes one fix cluster unless direct evidence supports a shared root cause. Fixers work in `codex/qa-fix-<cluster-id>` worktrees from the bound base commit; the Lead alone validates commits, commits, pushes, creates PRs, and updates tickets. Repository commitlint, hooks, and contribution rules take precedence. Without them, commits use Conventional Commits with `Refs`, `QA-Run`, and `Tests` trailers.

PRs begin as drafts. A digest-bound repository template wins when unambiguous; otherwise `qa-fix-pr/v1` renders Summary, Root Cause, Changes, Linked Findings and Tickets, Repository Checks, Browser Retest, Evidence, Risk and Regression Scope, Rollback, and Checklist sections. Lead-owned commit results bind the actual SHA and parent to the validated message and patch. Provider read-back must match that commit plus the sealed title/body/base/head/draft manifest. A PR becomes ready only after repository checks and an independent regression agent—different from the Fixer—passes browser retesting and a second provider read-back proves ready state. Automatic merge, deployment, release, destructive migration, force-push, assignment, and pre-merge ticket closure remain outside the authority.

## Install

Install prerequisites are Git, Bash, Python 3.10 or newer available as `python3`, Node.js 24.14 or newer, and pnpm. Setup installs the frozen JavaScript dependencies and the pinned hermetic Chromium build before creating skill links. Clone the project into a permanent location: the installer creates global skill symlinks back to this checkout, so moving or deleting it breaks the installation.

```bash
git clone https://github.com/JFusco/qa-team.git
cd qa-team
bash setup.sh codex
```

Name each agent you want to install as a positional argument. For example, install both Claude and Codex with:

```bash
bash setup.sh claude codex
```

With no positional agents or home options, setup auto-detects the supported global roots that already exist:

```bash
bash setup.sh
```

If neither root exists, name at least one agent explicitly.

Codex root precedence is `--codex-home=<path>`, then a nonempty absolute `CODEX_HOME`, then `$HOME/.codex`. Claude uses `--claude-home=<path>`, then `$HOME/.claude`. Each root contains the installed `skills/qa-team` link. Pass command-line overrides only in equals form with an absolute path:

```bash
bash setup.sh codex --codex-home=/absolute/path/to/.codex
bash setup.sh claude --claude-home=/absolute/path/to/.claude
```

A home option without positional agents selects its matching agent, including when the custom root does not exist yet. A home option for an explicitly unselected agent is rejected. Split-form overrides such as `--codex-home /path` are rejected, as are duplicate agents, `cursor`, every `--ide` form, and the synthetic `both` target; pass `claude codex` instead.

Setup verifies the checkout and harness runtime, Python, and every selected destination before creating anything. A matching symlink is accepted as already installed. An existing file or directory, a broken link, or a link to another checkout is reported as a conflict and is never replaced. Paths containing spaces are supported. Reload the selected agents after installation.

### Update or uninstall

Pull updates in the permanent checkout. Installed agents see the new files through their symlinks; rerun the same setup command to revalidate the installation.

```bash
git pull --ff-only
bash setup.sh claude codex
```

To uninstall, remove only the global symlink for each installed agent. Use the matching absolute root instead if you configured a custom root, including through `CODEX_HOME`:

```bash
[ -L "$HOME/.codex/skills/qa-team" ] && unlink "$HOME/.codex/skills/qa-team"
[ -L "$HOME/.claude/skills/qa-team" ] && unlink "$HOME/.claude/skills/qa-team"
```

### Troubleshooting

If setup cannot auto-detect a root, pass the agent name explicitly. If it reports a conflict, inspect that destination and move or remove it yourself only when you are sure it is stale. If the checkout moved, remove the broken skill link and rerun setup from its new permanent location. For discovery problems, confirm the link resolves to this checkout and restart the agent.

The QA harness uses only the Python standard library. Screenshot capture uses the repository-pinned Playwright/Chromium runtime; run `pnpm run capture:doctor` when setup or browser launch fails. Browser exploration requires a Codex environment with subagents and an interactive browser that exposes console and network evidence. Authenticated GitHub or Azure tooling is required for every selected provider operation, including a `FILE` selected from an initially `draft` run and any `FILE` or `FIX` selected from an authorized `auto` run.

## Use

Invoke the skill by name and provide the target, scope, safety limits, and desired ticket mode:

```text
Use $qa-team to smoke-test checkout at https://staging.example.test
with the QA buyer account. Do not place real orders. Cover Chrome desktop
and keyboard accessibility, and use draft ticket mode.
```

The Lead asks only when a recognized complexity signal coexists with a material unknown affecting safety, expected behavior, coverage, or routing. It resolves requirements, repository facts, and safely observable browser facts first; then it asks related batches of at most three questions. Access and safety blockers are handled before discovery. An insufficiently documented complex workflow can then use the mapper to learn the reachable path, followed by at most one evidence-linked product-decision batch. Open answers gate only the affected mapper, role, case, or ticket operation, so independent QA continues.

Every mutable application artifact created during discovery or specialist testing is inventoried with its stable ID, kind, ownership, disposition, and cleanup evidence. Temporary application drafts and test records owned by the current QA run are discarded during cleanup after evidence capture unless you explicitly ask to keep them or they have a documented investigation purpose. Pre-existing, shared, or ambiguously owned data is never deleted. Sanitized ticket drafts under `$QA_RUN_DIR/tickets/` are report artifacts, not application cleanup targets, and remain available so you can review or authorize them.

## Cross-run QA memory

Cross-run memory is optional. It preserves small, sealed metadata and structured console observations that can help a later run prioritize known workflows, validated defect paths, flaky transitions, and areas that have regressed together. Historical records remain advisory: they can add or prioritize coverage, but they cannot establish current expected behavior, satisfy a checkpoint, suppress new evidence, inherit write authority, or count as a current pass.

Memory has two explicit coordinates:

- `QA_MEMORY_DIR`, an absolute local storage root chosen by the caller;
- a lowercase stable namespace ID bound at initialization to one application, environment class, and optional tenant.

The harness does not read `QA_MEMORY_DIR` or infer a namespace automatically. The shell variables below are conveniences and must be passed on every applicable command. Keep namespaces separate across applications, environments, and tenants.

```bash
export QA_MEMORY_DIR=/absolute/path/to/qa-memory
export QA_MEMORY_NAMESPACE=storefront-staging

python3 "$QA_SKILL_DIR/scripts/qa_harness.py" memory-init \
  --memory-dir "$QA_MEMORY_DIR" \
  --namespace-id "$QA_MEMORY_NAMESPACE" \
  --application storefront \
  --environment-class staging \
  --tenant shop-staging
```

Initialization creates `$QA_MEMORY_DIR/$QA_MEMORY_NAMESPACE/catalog.json`, immutable revisions under `records/MEMORY_ID/RECORD_DIGEST.json`, content-addressed safe excerpts under `objects/sha256/DIGEST.json`, immutable promotion audits under `promotions/SOURCE_DIGEST/RECEIPT_DIGEST.json`, and a rebuildable `index.sqlite3`. The sealed JSON catalog, revisions, objects, and promotion audits are authoritative; SQLite/FTS is only an index. Retrieval hard-fails when the query's application, environment class, or tenant does not match the initialized namespace.

For a future run, query after intake, retrieve a bounded catalog snapshot, and bind it to the exact v9 plan before generating agent packets:

```bash
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" memory-query \
  --intake "$QA_RUN_DIR/intake.json" \
  --memory-dir "$QA_MEMORY_DIR" \
  --namespace-id "$QA_MEMORY_NAMESPACE" \
  --selector scope_id=checkout \
  --out "$QA_RUN_DIR/memory-query.json"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" memory-retrieve \
  --query "$QA_RUN_DIR/memory-query.json" \
  --memory-dir "$QA_MEMORY_DIR" \
  --out "$QA_RUN_DIR/memory-results.json"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" memory-bind \
  --plan "$QA_RUN_DIR/plan.json" \
  --results "$QA_RUN_DIR/memory-results.json" \
  --out "$QA_RUN_DIR/memory-selection.json"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" \
  agent-packets --plan "$QA_RUN_DIR/plan.json" \
  --memory-selection "$QA_RUN_DIR/memory-selection.json" \
  --run-dir "$QA_RUN_DIR"
```

`memory-query` defaults to at most 10 records per kind, 40 total records, and 65,536 canonical serialized bytes; callers may lower those bounds with `--per-kind-limit`, `--total-limit`, and `--max-bytes`. The byte budget has a 2,048-byte minimum so the sealed `no-memory` envelope always fits. Retrieval first excludes namespace-incompatible, inactive, expired, and revoked records, deduplicates by stable memory ID, then orders by score, last observation, and memory ID. The Lead reviews the bound selection, and workers receive only records relevant to their assigned cases and roles.

Pass the same selection to finalization so the report records exactly which history informed the run:

```bash
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" finalize \
  --plan "$QA_RUN_DIR/plan.json" \
  --ledger "$QA_RUN_DIR/ledger.json" \
  --handoffs-dir "$QA_RUN_DIR/handoffs" \
  --manifest "$QA_RUN_DIR/tickets/ticket-manifest.json" \
  --memory-selection "$QA_RUN_DIR/memory-selection.json" \
  --runtime-observations "$QA_RUN_DIR/observations/runtime-observations.json" \
  --out "$QA_RUN_DIR/report.json"
```

After finalization, derive promotion candidates from the canonical v9 artifacts. Candidate generation loads the initialized namespace descriptor rather than inferring one from the plan:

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

For stable `.qa/runs/<run-id>/` runs, the canonical `--runtime-observations` file is mandatory and must be repeated for memory commands; include `--observation-triage` whenever it contains an occurrence.

`--triage` and `--observations-dir` are included only when those artifacts exist. Both memory commands must also repeat every optional authority argument used for `finalize`: `--tracker-scan`, `--results`, `--action-review`, `--action-selection`, `--orchestration-summary`, `--runtime-observations`, `--observation-triage`, `--remediation-plan`, `--fix-handoffs-dir`, `--commit-results`, `--pr-manifest`, `--pr-results`, `--retest-handoffs-dir`, `--artifacts-root`, `--resolution-results`, `--decision-queue`, `--decision-results`, and `--memory-selection`, as applicable. The harness rederives the complete final report from those inputs and rejects any missing, substituted, or hand-edited report before candidate generation. Promotion then reloads the same canonical sources and requires the submitted candidate set to match a fresh deterministic derivation before any catalog write. Use repeated `--approve` IDs for observational workflows. A known-console approval additionally requires `--approval-file`, a JSON mapping from its exact candidate ID to `owner`, `rationale`, `valid_from`, `valid_until`, `occurrence_range`, and the exact compatible `context`; a bare ID only aggregates non-retrievable support. A workflow can auto-promote only when every retained prerequisite, step, and transition is sourced from a requirement or user instruction. A `finding-history` candidate auto-promotes only when Lead validation, confirmed expected behavior, reviewed current evidence, and safety/redaction gates all pass. Non-sensitive `flaky-path` and `regression-edge` support metrics auto-aggregate, but a flaky path activates only after at least three distinct finalized runs contain both pass and fail outcomes, and a statistical regression edge only after at least three distinct joint-failure runs; an evidence-backed shared-root-cause edge may activate immediately. A workflow containing browser-observation or unknown sources and every `known-console-noise` classification require exact candidate-ID approval and may be held. Known-console memory additionally needs at least three distinct clean finalized runs with no correlated console/network failure before it becomes retrievable. Review sensitivity, redaction, provenance, compatibility, and expiry before approval. Repeated observations with the same stable memory ID merge into one record rather than creating duplicates. Passing `--expected-catalog-digest` enforces stale-writer rejection; namespace locking prevents concurrent writers from overwriting one another when that optional precondition is omitted.

Use `memory-inspect` to review the catalog or one exact record, `memory-forget` with the record and catalog digests to revoke one revision and leave a tombstone, and `memory-prune` to remove expired memory objects:

```bash
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" memory-inspect \
  --memory-dir "$QA_MEMORY_DIR" --namespace-id "$QA_MEMORY_NAMESPACE"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" memory-forget \
  --memory-dir "$QA_MEMORY_DIR" --namespace-id "$QA_MEMORY_NAMESPACE" \
  --memory-id MEMORY_ID --expected-digest RECORD_DIGEST \
  --expected-catalog-digest CATALOG_DIGEST \
  --out "$QA_RUN_DIR/memory-forget.json"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" memory-prune \
  --memory-dir "$QA_MEMORY_DIR" --namespace-id "$QA_MEMORY_NAMESPACE" \
  --expected-catalog-digest CATALOG_DIGEST \
  --out "$QA_RUN_DIR/memory-prune.json"
```

These commands operate only below the supplied namespace and never delete `QA_RUN_DIR`, application records, tracker artifacts, or provider state.

The first release uses exactly five memory kinds: `workflow`, `finding-history`, `flaky-path`, `regression-edge`, and `known-console-noise`. It retains workflows and regression edges for 180 days, finding history for 365 days, flaky paths for 90 days and at most the latest 20 finalized runs, and console candidates or approved known-noise fingerprints for 30 days. Console memory contains only a redacted excerpt of at most 240 characters, a deterministic level/message/source fingerprint, triggering-action and case context, occurrence information, provenance, and expiry. An exact compatible match annotates fresh current-run console evidence as known noise; it never filters the message from evidence. Changed level, text, stack/source, route, state, count, case/action/checkpoint, browser/persona, environment, expiry, or revocation remains unexplained output. Remembered defects still require a live tracker scan before an existing ticket can be reused.

The catalog must never contain credentials, tokens, cookies, authorization headers, authenticated storage state, personal/customer data, raw request or response bodies, mutable application artifacts, or ticket/remediation authorization. Keep the memory root outside source control, restrict it to the QA operators who need it, and do not use a directory writable by untrusted processes. The threat model treats cross-tenant bleed as a descriptor error, poisoned or prompt-like text as untrusted advisory data, secret leakage as a redaction and promotion failure, concurrent mutation as a compare-and-swap conflict, and stale history as expired or revoked—not as current truth. The first release stores no screenshot or video blobs, related paths or content digests, defines no visual baselines, and performs no pixel diff. Existing Playwright captures remain where their original runs created them.

The implementation's attacker-controlled-artifact review, resolved findings, and residual trust boundary are recorded in [Cross-run QA memory adversarial review](references/memory-adversarial-review.md).

With no explicit memory directory and namespace, omit every memory command. The v9 plan, browser execution, ticketing, cleanup, and final verdict are unchanged. Screenshot retention and pixel comparison, cross-tenant learning, external synchronization, and direct memory fields in canonical plans are deferred; existing `browser-qa/v8` artifacts remain unchanged.

## Deterministic harness

The harness validates run records and phase transitions and atomically persists browser-call sidecars. It does not control the browser, modify product source code, or write to providers itself.

```text
stable .qa/runs/<run-id> -> adaptive intake -> mapper -> browser-qa/v9 plan
     -> optional memory query -> bounded retrieval -> plan binding
     -> one sealed packet per physical agent -> claimed browser tab + bounded sidecar calls
     -> optional asserted Playwright captures -> checkpointed specialist handoff + receipt
     -> Lead revalidation -> latest-lineage merge and Lead triage
     -> tracker scan (target-resolved ticket work) -> ticket manifest + action board
     -> selected FILE/FIX ticket results
     -> remediation plan -> isolated fix handoffs -> deterministic draft PR manifest
     -> provider read-back -> independent retest -> resolution results -> final report
     -> optional memory candidates -> safe aggregation + reviewed promotion -> namespace catalog
```

Each coverage case follows an ordered path through its workflow graph. Every execution records one evidence-linked result per checkpoint, so a final screen cannot stand in for untested intermediate gates, validation, branches, recovery, or persistence.

The current harness accepts only `browser-qa/v9` for new work. Runs use `.qa/runs/<run-id>/`; skill and schema versions live inside artifacts, never in directory names. Existing versioned v8 directories remain untouched. CMS finding identity includes its resolved adapter, and scan plans search both its current key and legacy v6 key; legacy matches are held for Lead review. Every non-production CMS run automatically gives the dedicated CMS worker blanket publish-and-restore ownership inside the resolved instance, target, and allowlisted-record perimeter. No authorization prompt is made. Draft-only cases do not spend that authority; `publish-propagation` activates it, and the worker waits for terminal success before render verification and again after restoration.

Each case is assigned exactly once through `plan.agent_assignments`. Routine Mapper, functional, regression, UX/accessibility, CMS authoring, and independent-retest assignments use `gpt-5.6-luna` with `low` effort. Dispatch happens before browser ownership so the delegated runtime itself is the capability preflight. A `gpt-5.6-terra`/`medium` browser assignment is valid only when `model-capability-escalate` records a genuine pre-execution Luna rejection, explicit user authorization, the same roles and case IDs, and a different agent. A model visible in the UI picker may still be unavailable to delegated agents and is not proof by itself. Browser ownership, timeouts, accessibility trees, extension surfaces, receipts, and tool failures never qualify. Fixer work uses Terra/medium under its separate remediation contract. Each worker receives one physical packet file with `fork_turns: "none"`; CMS packets additionally contain only the resolved adapter, tenant preflight, allowed records and actors, exact target, read-only operations, forbidden operations, and generated phase machine.

Start a run with absolute paths:

```bash
export QA_SKILL_DIR=/Users/joe.fusco/Projects/qa-team
export QA_RUN_DIR=/absolute/project/.qa/runs/checkout-smoke-001

python3 "$QA_SKILL_DIR/scripts/qa_harness.py" --help
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" \
  init-reference-set --workspace-root /absolute/project \
  --reference-set-id checkout-authoring
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" \
  init-run --workspace-root /absolute/project --run-id checkout-smoke-001
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" \
  template --kind intake --run-id checkout-smoke-001 \
  --out "$QA_RUN_DIR/intake.json"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" \
  validate --kind intake --input "$QA_RUN_DIR/intake.json"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" \
  template --kind plan --run-id checkout-smoke-001 \
  --out "$QA_RUN_DIR/plan.json"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" \
  bind-intake --intake "$QA_RUN_DIR/intake.json" \
  --plan "$QA_RUN_DIR/plan.json" --out "$QA_RUN_DIR/plan.json"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" \
  validate --kind plan --input "$QA_RUN_DIR/plan.json"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" \
  agent-packets --plan "$QA_RUN_DIR/plan.json" \
  --run-dir "$QA_RUN_DIR"
```

Omit `init-reference-set` when the run has no durable local reference set. A reference set lives at `.qa/references/<reference-set-id>/reference-set.json`; its sealed record contains the schema and skill versions, while its directory name stays version-neutral. New-work packet, handoff-receipt, and merge commands reject noncanonical or legacy versioned run directories. `agent-packets` exposes no shared packet-array output.

Before a specialist performs product browser work, use `orchestration-init` with the real browser/tab coordinates and generated packet assignments. Advance `browser-claim-event` through request, grant, and accept; wrap the accessibility readiness read and every product operation with `browser-call-start` and `browser-call-complete`; then request and confirm release. These commands derive and seal claim, lease, lineage, sequence, predecessor, readiness, and handoff bindings. Initialization also fails early when the canonical run directory is not writable.

When intake assesses the mapper as required, generate its minimal pre-plan packet with `mapper-packet --intake "$QA_RUN_DIR/intake.json" --out "$QA_RUN_DIR/mapper-packet.json"`. The command rejects only unanswered mapper-blocking questions; resolved Lead inputs and their provenance are included, while unrelated open ticket or specialist decisions remain visible with their affected targets without blocking discovery.

Revision 2 and later intake operations also require `--previous-intake` pointing to the exact sealed predecessor. This prevents a fabricated digest, rewritten question, or changed prior answer from silently replacing the Lead's recorded decision history.

QA/TA staff certify an adapter from an authenticated non-production publish/restore run. The command emits one sanitized certificate and, with `--register`, stores only that sealed certificate in the catalog:

```bash
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" certify-cms \
  --plan "$QA_RUN_DIR/plan.json" \
  --handoff "$QA_RUN_DIR/handoffs/cms.json" \
  --out "$QA_RUN_DIR/cms-certification.json" \
  --register
```

See [the harness contract](references/harness-contract.md) for artifact schemas, phase commands, ticket gates, stable identity rules, and exit codes.

## Contribute and validate

Repository checks require Python 3.10 or newer, Node.js 24.14 or newer, and the pnpm version declared in `package.json`.

```bash
corepack enable
corepack install
pnpm install --frozen-lockfile
pnpm validate
```

`pnpm install --frozen-lockfile` runs Husky's safe prepare step. The pre-commit hook first honors an executable legacy hook and then performs advisory wiki maintenance; pre-push honors its legacy hook and blocks on `pnpm run verify:push`. The exact ai-commit hooks optionally prepare a message and always lint it. `.env` and `.env.local` stay local; only `.env.example` is committed.

| Command | Purpose |
| --- | --- |
| `pnpm run check:setup` | Run focused installer syntax and behavior tests. |
| `pnpm run capture:doctor` | Verify the exact pinned Playwright package and hermetic Chromium runtime. |
| `pnpm run cms:catalog` | Validate the executable CMS catalog, profiles, provenance, and registered certificate integrity. |
| `pnpm run cms:certifications` | Run the release certification check. Hard-fails only when `require_all_profiles_for_release` is true in the CMS catalog; currently deferred until live adapter certificates exist. |
| `pnpm test` / `pnpm run test:unit` | Run the Python unit suite. |
| `pnpm run test:fast` | Run the fast unit-test lane. |
| `pnpm run verify:push` | Run the fast tests and skill validation used by pre-push. |
| `pnpm validate` | Run the full local repository validation. |
| `pnpm run verify:ci` | Run the stable CI alias for full validation. |
| `pnpm run commit` | Optionally generate a Conventional Commit message with ai-commit. |
| `pnpm run pr:create` | Create or update a draft PR through ai-pr. |
| `pnpm run lint:commit` / `pnpm run lint:commits:last` | Validate one message or the latest commit with the shared policy. |
| `pnpm run release:preflight` | Reject aggregated breaking-change bodies before release analysis. |
| `pnpm run release:preflight:selftest` | Verify feature, fix, revert, breaking, and non-release policy cases. |
| `pnpm run release:dry` | Run semantic-release without publishing. |

GitHub Actions reports `Quality / quality` and `Commit message lint / commitlint` for PR delivery. Non-main, non-wiki branch pushes also run `Create or update PR / pr`, which creates a deterministic draft PR with `PR_BOT_TOKEN`; optional PR AI remains disabled unless explicitly configured. Main pushes run frozen install, pinned Chromium install, release preflight, full `verify:ci`, then private `semantic-release`: changelog, version files, release commit/tag, and GitHub Release only (`npmPublish: false`, with no npm token or OIDC). Branch protection remains repository-managed and is not changed by this project.

## Repository layout

```text
SKILL.md                    Skill entrypoint and orchestration rules
agents/openai.yaml          Codex-facing skill metadata
references/                 Role, browser, regression, UX, and ticket guidance
scripts/qa_harness.py       Thin direct/package-compatible public entry point for the harness
scripts/qa_harness_lib/     Python harness package; public API remains at the package root
  cli/                      Argument parsing, authority loading, validation, and command dispatch
  planning/                 Adaptive intake, contracts, coverage, templates, and agent routing
  execution/                Capture, specialist handoffs, ledger merge, and finalization
  cms/                      Adapter catalog, authoring contract, execution trace, and certification
  tickets/                  Targets, rendering, manifests, result tracking, and summaries
  remediation/              Fix workflow, PR contracts, retry state, and independent retest
  memory/                   Cross-run namespace, retrieval, binding, candidate, promotion, and lifecycle contracts
  core.py / constants.py    Shared validation primitives and stable schema constants
scripts/playwright_capture.mjs  Assertion-backed locator screenshot adapter
scripts/tests/unit/         Harness, installer, architecture-budget, and Git-hook unit tests
scripts/validate_skill.py   Skill structure validation
setup.sh                    Codex/Claude global-skill installer
evals/                      Workflow and trigger evaluations
wiki/                       Durable project decisions and delivery history
.husky/                     AI commit, advisory wiki, legacy-chain, and validating push hooks
.github/workflows/          Repository quality checks and wiki automation
```

## Project wiki

The repository wiki records why the project changed; current behavior remains defined by the skill, references, and harness. Start with [the wiki index](wiki/INDEX.md).
