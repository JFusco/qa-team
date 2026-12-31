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
- Captures screenshots best-effort from the observing session, with pinned Playwright available for assertion-backed deterministic evidence when it was already part of the authorized path; an image failure never hides an otherwise supported defect. Capture bindings remain available for visual verification and retesting.
- Produces deterministic version-neutral run storage, isolated physical-agent packets, validated handoff receipts, finding identities, ticket manifests, and separate product/orchestration verdicts.
- Automatically recalls, delivers, audits, and retains bounded QA knowledge when an ignored project-local learning configuration enables it.
- Assigns each physical agent an explicit model and effort, emits minimal context packets, and records invocation and byte-count cost proxies.
- Resolves human CMS authoring against one executable adapter catalog, then gives a dedicated worker only the selected profile, exact tenant boundary, generated lifecycle, and read-only corroboration allowlist.
- Drafts or safely files deduplicated issues to the user-selected GitHub or Jira destination, optionally with verified screenshots.
- Optionally carries validated findings through isolated root-cause fixes, deterministic draft PRs, and independent browser retests.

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

The mapper runs only when its risk triggers apply. Functional, regression, UX/accessibility, and CMS roles are likewise invoked only when routed cases need them. The compiler groups compatible same-role cases by variants, model, effort, and independence requirements. Each assignment has one role. Specialists return immutable evidence handoffs. Only the Lead may merge findings, make duplicate decisions, or publish tickets.

## Optional tickets and deterministic results

Ordinary QA defaults to `off`: no provider setup, tracker searches, or ticket questions. Requested `draft` mode prepares provider-specific drafts when a target is resolved; requested `auto` mode permits the existing bounded filing workflow after digest-bound `FILE` selection. `FIX` authorizes remediation separately and never implies a ticket write.

The generated final handoff always includes coverage, issues found, tickets ready to cut, findings not ready, and actual ticket delivery. Every accepted finding has a stable ID and one disposition. Ticket readiness is `ready`, `needs-info`, or `not-applicable` with reasons. Ready rows contain complete drafts, exact destinations, and validated metadata. A ready draft remains distinct from a created ticket; successful delivery includes verified IDs/URLs.

Screenshots remain QA evidence for reports and independent retests. Jira filing can optionally attach reviewed screenshots when requested: the draft review lists the exact files and captions, and delivery verifies every saved attachment. Uploads use Jira's REST API with configured credentials, so they require no browser interaction. See [Jira API uploads](references/jira-cloud.md#direct-api-command) for setup and [findings and ticketing](references/findings-and-ticketing.md) for the optional provider boundary.

You can supply a Jira Cloud project or board link with a QA request. The Lead resolves the project, Bug type, and current field metadata through your connected Atlassian account, then prepares a reviewable draft. Description, reproduction, current behavior, expected behavior, and system information map to the project's native fields where available. OS, browser/version, viewport, and any recorded screen dimensions stay in System Information when the project has no dedicated field. A selected `FILE` action authorizes delivery; every written field is read back and checked. See [Jira Cloud](references/jira-cloud.md).

## Full-loop remediation

Set remediation to `auto` only when the request explicitly authorizes source changes, branches, pushes, and draft pull requests. Authorized runs require an exact source repository/base plus a digest-bound `FIX` selection and follow this progression:

```text
find issues -> validate findings -> select fixes
            -> isolate root-cause fixes -> draft PRs -> independent browser retest
            -> ready for review, or a selectable decision when unsafe/unresolved
```

One finding becomes one fix cluster unless direct evidence supports a shared root cause. Fixers work in `codex/qa-fix-<cluster-id>` worktrees from the bound base commit; the Lead alone validates commits, commits, pushes, creates PRs, and verifies any optional ticket links. Repository commitlint, hooks, and contribution rules take precedence. Without them, commits use Conventional Commits with `Refs`, `QA-Run`, and `Tests` trailers.

PRs begin as drafts. A digest-bound repository template wins when unambiguous; otherwise `qa-fix-pr/v1` renders Summary, Root Cause, Changes, Linked Findings and Tickets, Repository Checks, Browser Retest, Evidence, Risk and Regression Scope, Rollback, and Checklist sections. Lead-owned commit results bind the actual SHA and parent to the validated message and patch. Provider read-back must match that commit plus the sealed title/body/base/head/draft manifest. A PR becomes ready only after repository checks and an independent regression agent—different from the Fixer—passes browser retesting and a second provider read-back proves ready state. Automatic merge, deployment, release, destructive migration, force-push, assignment, and pre-merge ticket closure remain outside the authority.

## Install

Install prerequisites are Git, Bash, Python 3.13 or newer available as `python3`, Node.js 24.14 or newer, and pnpm. Setup installs the frozen JavaScript dependencies and the pinned hermetic Chromium build before creating skill links. Clone the project into a permanent location: the installer creates global skill symlinks back to this checkout, so moving or deleting it breaks the installation.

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

### Ticket creator companions

The GitHub skill is maintained in `skills/github-issue-creator`. The Jira skill is maintained in the private [JFusco/jira-ticket-creator](https://github.com/JFusco/jira-ticket-creator) repository. Companion installation intentionally follows the same manual symlink pattern for both; `setup.sh` installs only the root QA Team skill. Run these commands from the permanent checkout, preserving any existing installation:

```bash
mkdir -p "$HOME/.agents/skills"
ln -s "$PWD/skills/github-issue-creator" "$HOME/.agents/skills/github-issue-creator"
git clone git@github.com:JFusco/jira-ticket-creator.git /absolute/path/jira-ticket-creator
ln -s /absolute/path/jira-ticket-creator "$HOME/.agents/skills/jira-ticket-creator"
```

When Codex and Claude share that folder through their `skills` symlinks, both see the companions automatically. Otherwise link these same canonical directories into the selected host's skills folder. Reload the host after installation.

Both companions are globally usable provider skills. When upgrading an existing installation, verify the standalone Jira checkout and repoint its installed link before pulling a QA Team release that removes the packaged copy. QA Team vendors a checksum-verified formatter independently of that link. Direct requests for their documented draft, create, and Jira reformat operations need no QA Team handoff or run artifact. Either skill can also honor an explicitly authorized exact payload from any calling workflow without learning that workflow's approval vocabulary. The GitHub companion uses the authenticated `gh` CLI, writes bodies through `--body-file`, validates labels, reconciles uncertain creates, and verifies saved content; see its [authentication guidance](skills/github-issue-creator/references/authentication.md). Jira treats reproduction, actual result, expected result, and system information as project-neutral Bug semantics, then discovers their writable IDs and schemas from each selected project's current Bug metadata. Attachment upload is intentionally outside both companion skills for now.

QA Team-specific `FILE`, selection, and receipt rules stay in the root [GitHub adapter](references/github-issues.md) and [Jira adapter](references/jira-cloud.md), outside the installed provider packages. Neither companion nor the Jira adapter targets a saved customer/project profile or carries reusable project field IDs. Historical live acceptance evidence remains in the [GitHub/Jira verification record](docs/github-jira-ticketing-verification.md), not in the operational field contract.

For Jira, connect Atlassian with access to the chosen project. Ticket creation and field editing use the authenticated connector. The skill handles standalone requests such as `Use jira-ticket-creator to draft a Bug for this Jira board...`; an explicit standalone create request authorizes that ticket, while a draft request remains a draft. QA Team's separate screenshot delivery path remains documented in the root [Jira adapter](references/jira-cloud.md) and is not installed as part of the companion.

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

The QA harness uses only the Python standard library. Screenshot capture uses the repository-pinned Playwright/Chromium runtime; run `pnpm run capture:doctor` when setup or browser launch fails. Browser exploration requires a Codex environment with subagents and an interactive browser that exposes console and network evidence. Authenticated GitHub or Jira tooling for tickets, and GitHub or Azure Repos tooling for remediation is required for every selected provider operation, including a `FILE` selected from an initially `draft` run and any `FILE` or `FIX` selected from an authorized `auto` run.

## Use

Invoke the skill by name and provide the target, scope, safety limits, and desired ticket mode:

```text
Use $qa-team to smoke-test checkout at https://staging.example.test
with the QA buyer account. Do not place real orders. Cover Chrome desktop
and keyboard accessibility, and use draft ticket mode.
```

Name one GitHub repository or Jira site/project and whether to draft or file findings at intake. For example: “QA checkout and file confirmed bugs to GitHub owner/repo with screenshots.” The Lead reviews evidence and duplicates, then derives FILE selections from that authorization after readiness and ticket limits. Explicit finding choices take precedence; code fixes need separate authorization. Missing destination information holds filing while safe QA continues. Screenshots default to off; “with screenshots” enables only the chosen provider. GitHub uploads require a `gh` version with `issue create/edit --attach` support. See [ticketing guidance](references/findings-and-ticketing.md) and the [real GitHub/Jira acceptance results](docs/github-jira-ticketing-verification.md).

The Lead asks only when a recognized complexity signal coexists with a material unknown affecting safety, expected behavior, coverage, or routing. It resolves requirements, repository facts, and safely observable browser facts first; then it asks related batches of at most three questions. Access and safety blockers are handled before discovery. An insufficiently documented complex workflow can then use the mapper to learn the reachable path, followed by at most one evidence-linked product-decision batch. Open answers gate only the affected mapper, role, case, or ticket operation, so independent QA continues.

Every mutable application artifact created during discovery or specialist testing is inventoried with its stable ID, kind, ownership, disposition, and cleanup evidence. Temporary application drafts and test records owned by the current QA run are discarded during cleanup after evidence capture unless you explicitly ask to keep them or they have a documented investigation purpose. Pre-existing, shared, or ambiguously owned data is never deleted. Sanitized ticket drafts under `$QA_RUN_DIR/tickets/` are report artifacts, not application cleanup targets, and remain available so you can review or authorize them.

## Observable QA learning loop

The learning loop is automatic for configured projects and off otherwise. Recalled records are advisory: they may prioritize or expand coverage, but never satisfy current evidence, define expected behavior, suppress fresh console/network output, or grant mutation, ticket, or remediation authority.

Enable it once. The command refuses to write unless `.qa/` is untracked and ignored by Git:

```bash
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" memory-enable \
  --workspace-root /absolute/project \
  --mode read-write \
  --namespace-id storefront-staging \
  --application storefront \
  --environment-class staging \
  --tenant shop-staging
```

This creates sealed `.qa/config.json` and an authoritative v3 catalog under `.qa/memory/<namespace-id>/`. Per-run `--learning-mode` may narrow `read-write → read-only → off`; it cannot widen project authority.

Bootstrap the run, then enter the reducer before materializing a plan:

```bash
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" init-run \
  --workspace-root /absolute/project --run-id "$RUN_ID" \
  --as-of 2026-09-10T14:00:00Z
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" run-next \
  --run-dir "$QA_RUN_DIR" --evaluated-at 2026-09-10T14:05:00Z
```

`init-run` seals session authority and performs configured expiry maintenance. `run-next` first obtains and validates intake. In learning-enabled `read-only` and `read-write` v17 runs, its pre-plan gate creates and validates the singleton `learning/mapper-query.json` plus `learning/mapper-results.json` before `plan.json` may be materialized. When the Mapper role is required, those artifacts bind the exact pre-discovery intake delivered by the persisted `mapper-packet`; discovery may then produce a later valid intake revision for the final plan. The reducer next requires a worker-sealed discovery resource and native browser rounds before the Workflow Mapper submits a constrained draft; native completion builds `mapper-result.json`, then the exact `validate --kind mapper-result` command persists immutable `orchestration/mapper-validation.json`. See [managed Mapper discovery](references/mapper-discovery.md). No final plan is accepted until its discovery and workflows exactly equal that receipt-bound result. When the Mapper is not required, recall binds the final intake directly and neither Mapper execution artifact exists. The singleton Mapper recall is never refreshed or replaced.

`run-next` next emits the plan input and its exact `agent-packets` command. Before creating specialist packets, `agent-packets` validates the persisted Mapper packet and intake/query/results digest chain plus the final intake's valid ancestry for a Mapper-required run; without a Mapper packet, it validates recall directly against the final intake. Plan-phase recall then independently binds the final plan and its intake. Missing, partial, or tampered Mapper lineage fails closed at this packet-generation gate. If the lineage is damaged only after packets or product execution exist, product finalization remains available while learning is blocked and catalog writes are forbidden. Effective mode `off` neither creates nor requires that lineage.

Call `run-next` again after every completed transition. It reads only canonical run files and emits a sealed `run-next-batch` with the inspected `snapshot_digest`, a `disposition`, and zero or more independently sealed `run-next-action` rows. Actions are ordered by `(knowledge_wave, execution_wave, assignment_id)`; independent assignment actions may be dispatched together. A worker uses `run-next --assignment-id ID` and drives only that lane until completion, fallback, blocking, or its 240-second yield boundary.

| Batch disposition | Required behavior |
| --- | --- |
| `actions` | Dispatch every independent sealed action once; execute each `command`/`argv` exactly or materialize only its declared `required_input`. |
| `wait` | No action is currently safe for that scope; retain the lane and resume from canonical state. |
| `blocked` | Stop that assignment lane. Unrelated lanes remain eligible. |
| `complete` | Stop that scope; the canonical terminal artifacts are authoritative. |

Browser work is command-driven, not prose-dispatched. Every workflow step has a nonempty typed `execution` list: stable operation ID, action, structured target and parameters, expected predicate/value, mutation class, and timeout. `agent-packets` compiles those operations plus accessibility readiness into a sealed, contiguous `execution_queue`. `parallel_browser_execution` is sealed as `auto` by default; `off` is the one-Lead rollback path. A global-CAS scheduler reserves a deterministic maximal conflict-free ready set under browser, authentication, mutation, namespace, execution-dependency, and knowledge-dependency locks plus runtime capacity. Each lane has its own revision/digest fence, execution mode, durable binding generation, attachment lease, and at most one open call.

Capability-positive specialists open a runtime-owned browser binding once, then resume the same opaque handle on every later worker turn. Only binding coordinates and attestation digests enter run artifacts; provider resume credentials remain outside the run in the runtime secret store. Every resume performs a read-only liveness probe and is followed by a fresh 300-second attachment lease before operational work. A worker yields by 240 seconds. One failed lane receives one 10-second same-binding recovery; fallback remains fenced until provider revocation is confirmed, after which only that lane may attach as Lead-owned degraded. Other lanes continue independently. Each browser operation still uses immutable before/after sidecars, an explicit `call_id`, structured `observed: {predicate, value}`, and lane-CAS state replacement, so independent lanes may complete out of order without losing updates.

Non-authoritative monotonic spans and matched benchmark gates are documented in [Performance telemetry](references/performance-telemetry.md). Filesystem mtimes and historical artifact envelopes are not runtime telemetry or SLAs.

Do not choose an assignment or browser operation, compose a command, infer a phase, or supply a reducer-state file. A packet handoff alone is not browser authority. Re-running `run-next` against identical canonical bytes and the same `evaluated_at` returns the same action ID and bytes.

Every delivered case/record binding receives a harness-derived feedback row:

- use: `delivered`, `exercised`, `applied`, or `not-exercised`;
- memory validation: `confirmed`, `contradicted`, or `not-evaluated`;
- product conformance: `pass`, `fail`, or `not-evaluated`;
- impact: `focused-retest`, `annotation-only`, or `none`.

The feedback reducer accepts no caller-authored outcome or witness input. A remembered workflow that matches an existing plan is `exercised` when its compiled actions execute, with impact `none`: matching execution does not establish that memory changed coverage or saved time. Other physically delivered bindings report `delivered`; unused bindings report `not-exercised`. Explicit Mapper probes compiled from memory retain `applied/focused-retest`, and exact fresh console annotations retain `applied/annotation-only`, because their additional actions are traceable to that record. Legacy `consulted-no-change` receipts remain readable.

Each binding contains a sealed `memory-feedback-comparison`. Its `derived_validation` describes memory validity; `product_conformance` describes the observed application. An exact workflow can be confirmed when every bound checkpoint passes. A failing checkpoint or Mapper probe records product conformance `fail` and keeps memory validity `not-evaluated`, with failure evidence retained: a product regression alone does not invalidate or quarantine the testing procedure. Finding occurrence can confirm matching finding history; unprovable claims remain unevaluated. The learning summary reports product-conformance counts separately from memory validation and use. These count feedback bindings and Mapper records; unique case coverage remains in the product report. Finalization recomputes these outcomes against persisted packets, receipts, and typed execution evidence; authored outcome changes and forged witnesses fail closed.

New runs start with `python3 scripts/qa_harness.py template --kind plan-input --run-id RUN_ID --out RUN_DIR/plan-input.json`. Resolve its contract, workflows, and coverage, then use the emitted `agent-packets` command. Physical assignments are compiler output; the intent template contains none. The historical `template --kind plan` remains available for explicitly assigned artifacts.

For newly compiled plans, `depends_on_case_ids` declares real prerequisites; the compiler derives assignment dependencies and rejects cycles. Case risk orders ready assignments without adding wait edges. Resource locks still serialize shared tabs, authentication state, and mutable records. Before a declared dependent claim, `run-next` validates predecessor handoffs and receipts and materializes the sealed peer supplement automatically. Historical plans without `knowledge_policy: explicit` retain their original risk-ordered dependency projection.

Only typed finding, blocker, unexplained console/network, contradiction, and checkpoint-gap signals can enter a supplement. Signals carry canonical IDs and evidence references, never a free-form summary. A clean predecessor still produces a zero-insight supplement whose `predecessor_authority` proves that every required handoff and receipt was evaluated. Same-run peer mediation remains active when cross-run memory is `off`; it uses the sealed run session but reads and writes no catalog. Same-wave, started, stale, cross-scope, secret-like, or oversized delivery is rejected. An exact known-console match annotates fresh evidence and never removes it.

A complete `read-write` finalization first seals `learning/finalization-transaction.json`, then derives candidates, quarantines contradicted prior records, and assigns every candidate a structured `promotion_basis`. Eligible validated finding facts, safe aggregates, and workflows whose every structural source descriptor exactly matches a requirement or user instruction in the sealed intake auto-promote. Browser-observed workflows, workflows with incomplete or unbound source provenance, and known-console rules are held in `learning/review-queue.json`. A plan-authored source label alone is not promotion authority. Catalog mutation is compare-and-swap guarded and an interrupted run can resume only along the transaction's exact before/intermediate/after digest lineage. `run-next` exposes one exact review-input schema: an exhaustive `approve|reject|hold` decision for every queued candidate, with owner and rationale. `memory-review` is one-shot and terminal; it never rewrites an immutable approval in a repeated review loop.

The run-local proof lives under `learning/`: session, maintenance, mapper and plan queries/results, selection, plan impact, peer insights, console annotations, feedback, `finalization-transaction.json`, candidates, contradiction quarantine, `promotion.json`, `review-queue.json`, and `report.json`. Reviewed decisions never overwrite that lineage; they first seal `review-transaction.json`, then produce `review-promotion.json`, `review-receipt.json`, and `reviewed-report.json`. The current report traces `source run → memory record → case/agent → use/validation → fresh evidence` and reports catalog health. Its target-agent rows retain stable assignment/agent IDs while projecting the fixed roster `title` and `role` only from the exact-validated packet index.

The namespace's sealed `catalog.json` is the sole current-record authority. Retrieval reads it directly, uses deterministic qualification/ranking, and emits a constant `json` backend diagnostic. There is no disposable SQLite index or duplicate current-record/object tree to build or repair. Existing v3 catalogs remain readable; legacy index and mirror files are ignored and left untouched, as are retained source evidence and promotion history. Catalog writes still use interprocess locking, atomic replacement, generation checks, and compare-and-swap digests.

Retrieval qualifies exact finding, case, checkpoint, action, workflow, scope, or state matches. Module, route, and term matches need corroborating context. Browser/persona-only matches are Mapper fallback and never reach specialists. Results distinguish empty catalog, incompatibility, expiry, weak relevance, and count/byte omissions.

Low-level `learning-console-annotations`, `learning-peer-insights`, `learning-feedback`, `finalize`, `memory-review`, `memory-query`, `memory-retrieve`, `memory-bind`, `memory-candidates`, and `memory-promote` are reducer/debug surfaces. `run-next` selects them during a normal run; the Lead does not sequence them. `memory-doctor` is a diagnostic selected by `run-next` after a learning failure. `memory-inspect`, `memory-forget`, and explicit-time `memory-prune --as-of ...` are explicit namespace maintenance. Older schemas have no migration, fallback reader, or backfill.

## Deterministic harness

The harness validates run records and phase transitions and atomically persists browser-call sidecars. `run-next` is the sole normal next-action authority. Its sealed action binds canonical authority digests, exact absolute paths, an explicit evaluation time, and either exact argv plus an optional compiled execution action, one required-input schema, or completion. Narrative progress text cannot advance the state machine. The harness does not control the browser, modify product source code, or write to providers itself.

```text
stable .qa/runs/<run-id> -> sealed learning session -> adaptive intake
     -> enabled singleton Mapper recall -> conditional Mapper packet/discovery
     -> final sealed intake with validated ancestry -> browser-qa/v17 plan
     -> independent plan query -> selection -> compacted packet bindings
     -> run-next -> exact execution action from sealed packet queue -> bounded browser call
     -> validated predecessor proof -> optional typed peer insights -> later risk wave
     -> optional asserted Playwright captures -> checkpointed specialist handoff + receipt
     -> Lead revalidation -> latest-lineage merge and Lead triage
     -> tracker scan (target-resolved ticket work) -> ticket manifest + action board
     -> selected FILE/FIX ticket results
     -> remediation plan -> isolated fix handoffs -> deterministic draft PR manifest
     -> provider read-back -> independent retest
     -> resolution results -> persisted delivery/feedback proof -> final report
     -> candidate/quarantine/promotion reducers -> learning report -> namespace catalog
```

Each coverage case follows an ordered path through its workflow graph. Every execution records one evidence-linked result per checkpoint, so a final screen cannot stand in for untested intermediate gates, validation, branches, recovery, or persistence.

Current execution uses `browser-qa/v17` and `browser-qa-memory/v3`. The separate v16 reader is read-only. Drain active runs before upgrade and keep the original runtime to interpret older v17 evidence. Recalled procedures must pass current [assertion rules](references/mapper-discovery.md#assertion-contract) before execution. Runs use `.qa/runs/<run-id>/`; versions live inside artifacts, never in directory names. Older run and catalog files are ignored by learning and rejected when submitted as current input. Every non-production CMS run automatically gives the dedicated CMS worker blanket publish-and-restore ownership inside the resolved instance, target, and allowlisted-record perimeter. No authorization prompt is made. Draft-only cases do not spend that authority; `publish-propagation` activates it, and the worker waits for terminal success before render verification and again after restoration.

Each referral must independently support every requested case with its own execution evidence. The harness checks optional runtime requests against the resolved assignment or fenced Lead. Handoff claims alone cannot establish actual model or usage.

Managed retry receipts record a stopped Mapper rejection or insufficient Mapper or routine specialist results. They grant no execution rights. Check the external ledger, current project grant and budget for the single retry across reasons. Lead, Fixer, regression author and independent retest cannot retry through either route. See [retry boundaries](references/harness-contract.md#retry-boundaries).

Each case is assigned exactly once through `plan.agent_assignments`. Routine Mapper, functional, regression, UX/accessibility, CMS authoring, and independent-retest assignments use `gpt-6-luna` with `high` effort. Dispatch happens before browser ownership so the delegated runtime itself is the capability preflight. A `gpt-6-sol`/`medium` browser specialist assignment is valid only when `model-capability-escalate` records a genuine pre-execution Luna rejection, current user or scoped Lead authorization before packet publication, the same roles and case IDs, and a different agent. A model visible in the UI picker may still be unavailable to delegated agents and is not proof by itself. Browser ownership, timeouts, accessibility trees, extension surfaces, receipts, and tool failures never qualify. Fixer work uses Sol/medium under its separate remediation contract. Each worker receives one physical packet file with `fork_turns: "none"`; CMS packets additionally contain only the resolved adapter, tenant preflight, allowed records and actors, exact target, read-only operations, forbidden operations, and generated phase machine.

Start a run with absolute paths:

```bash
export QA_SKILL_DIR=/Users/joe.fusco/Projects/qa-team
export QA_RUN_DIR=/absolute/project/.qa/runs/checkout-smoke-001

python3 "$QA_SKILL_DIR/scripts/qa_harness.py" --help
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" \
  init-reference-set --workspace-root /absolute/project \
  --reference-set-id checkout-authoring
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" \
  init-run --workspace-root /absolute/project --run-id checkout-smoke-001 \
  --as-of 2026-09-10T14:00:00Z
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" \
  template --kind intake --run-id checkout-smoke-001 \
  --out "$QA_RUN_DIR/intake.json"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" \
  validate --kind intake --input "$QA_RUN_DIR/intake.json"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" \
  run-next --run-dir "$QA_RUN_DIR" \
  --evaluated-at 2026-09-10T14:05:00Z
```

Omit `init-reference-set` when the run has no durable local reference set. A reference set lives at `.qa/references/<reference-set-id>/reference-set.json`; its sealed record contains the schema and skill versions, while its directory name stays version-neutral. Do not materialize `plan.json` before this first post-intake `run-next` call. In enabled modes, let the pre-plan gate persist the singleton Mapper recall; execute its exact Mapper command when emitted, resolve and reseal any later final intake revision, then rerun `run-next` for lineage/ancestry validation and the plan input/`agent-packets` action. New-work packet, handoff-receipt, and merge commands reject noncanonical or legacy versioned run directories. `agent-packets` exposes no shared packet-array output.

Before a specialist performs product browser work, use `orchestration-init` with the real browser/tab coordinates, their `tab_id_source`, complete browser identity/session aliases, and generated packet assignments. The canonical tab coordinate is the adapter's `providerTabId` when present; otherwise it is the exact adapter tab `id` returned by successful get/create and used by the live handle. Never construct a composite ID. Advance `browser-claim-event` through request, grant, and accept. When `run-next` emits `browser-attachment-lease`, use successful `getTab` or freshly probe the already-bound live handle read-only; the original successful direct create may authorize only its exact first bound-allocation lease. Write only the emitted generation/sequence-specific input and execute the command unchanged. Then wrap accessibility readiness and every product operation with the emitted `browser-call-start --evaluated-at ...` and `browser-call-complete`; renew after 300 seconds before another start, then request and confirm release. These commands derive and seal claim, lease, lineage, sequence, predecessor, readiness, and handoff bindings. Initialization also fails early when the canonical run directory is not writable.

When intake assesses the Mapper as required, `run-next` emits the exact `mapper-packet --intake "$QA_RUN_DIR/intake.json" --run-dir "$QA_RUN_DIR" --out "$QA_RUN_DIR/mapper-packet.json"` action after enabled Mapper query/results have been sealed for that pre-discovery intake. It then emits `mapper-discovery-resource-required` for worker-supplied resource input, `mapper-discovery-required` for a native browser round, and `mapper-draft-required` for the Workflow Mapper's constrained draft. A completed draft builds native `mapper-result.json`, after which `mapper-result-validation-required` emits the exact receipt command. See [managed Mapper discovery](references/mapper-discovery.md). The result binds the packet, source intake, fixed Mapper identity, model, browser/persona, evidence, cleanup, and workflow graph; the receipt binds every evidence digest. After receipt validation, the final plan may bind a later intake only when its ancestry reaches that packet-bound revision, and its discovery/workflows must exactly equal the accepted result. Never overwrite the singleton Mapper recall with the later intake; plan-phase recall binds the final plan independently. When the Mapper is not required, no Mapper packet or result/receipt is created and enabled Mapper recall binds the final intake directly.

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

## Offline handoff comparison

From the source checkout run `python3 -B -m scripts.benchmarks.handoffs --offline` to reproduce the [full and compact draft comparison](scripts/benchmarks/README.md). Production uses full handoffs. The comparison requires no provider, ticket credentials or live QA run.

Run `python3 -B -m scripts.benchmarks.effort --offline` for the [scripted functional effort comparison](scripts/benchmarks/README.md#functional-effort-comparison). Both arms use full drafts. Production retains Luna High and live results remain unmeasured.

## Contribute and validate

Repository checks require Python 3.13 or newer, Node.js 24.14 or newer, and the pnpm version declared in `package.json`. Quality runs once on Python 3.13; the release workflow uses the same version. CI stays pinned to that minor version instead of following a floating latest release.

```bash
corepack enable
corepack install
pnpm install --frozen-lockfile
pnpm validate
```

`pnpm install --frozen-lockfile` runs Husky's safe prepare step. The pre-commit hook first honors an executable legacy hook and then performs advisory wiki maintenance; pre-push honors its legacy hook and blocks on `pnpm run verify:push`. The commit-message hook invokes standalone Commitlint. `.env` and `.env.local` stay local and are never committed.

| Command | Purpose |
| --- | --- |
| `pnpm run check:setup` | Run focused installer syntax and behavior tests. |
| `pnpm run capture:doctor` | Verify the exact pinned Playwright package and hermetic Chromium runtime. |
| `pnpm run cms:catalog` | Validate the executable CMS catalog, profiles, provenance, and registered certificate integrity. |
| `pnpm run cms:certifications` | Run the release certification check. Hard-fails only when `require_all_profiles_for_release` is true in the CMS catalog; currently deferred until live adapter certificates exist. |
| `pnpm test` | Run all unittest layers. |
| `pnpm run test:unit` / `pnpm run test:integration` / `pnpm run test:browser` | Run one explicit unittest layer. |
| `pnpm run lint:python` / `pnpm run typecheck:python` | Run development-only Ruff and gradual mypy checks. |
| `pnpm run test:fast` | Run the fast unit-test lane. |
| `pnpm run verify:push` | Run the fast tests and skill validation used by pre-push. |
| `pnpm validate` | Run the full local repository validation. |
| `pnpm run verify:ci` | Run the stable CI alias for full validation. |
| `pnpm run lint:commit` / `pnpm run lint:commits:last` | Validate one message or the latest commit with the shared policy. |
| `pnpm run release:preflight` | Reject aggregated breaking-change bodies before release analysis. |
| `pnpm run release:preflight:selftest` | Verify feature, fix, revert, breaking, and non-release policy cases. |
| `pnpm run release:dry` | Run semantic-release without publishing. |

GitHub Actions reports `Quality / quality` and `Commit message lint / commitlint`
for PR delivery. Commitlint also validates the deterministic PR body. Delivery
uses ordinary Git and GitHub commands and stops after opening the PR. Main pushes
run frozen install, pinned Chromium install, release preflight, full `verify:ci`,
then private `semantic-release`: changelog, version files, release commit/tag,
and GitHub Release only (`npmPublish: false`, with no npm token or OIDC).
Release notes always use the fixed Summary, Breaking changes, Features, Fixes,
and Other changes sections generated from conventional commits. Branch
protection remains repository-managed and is not changed by this project.

See [the simplification execution record](docs/qa-execution-simplification.md) for current test boundaries, the scheduling measurement, and retained limitations.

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

## Commit messages

Use a specific scoped Conventional Commit, for example
`fix(auth): reject expired reset tokens`. Begin the subject with an action verb
and keep the subject at most 50 characters. Leave a blank line before an
optional body; explain the reason, impact, or tradeoff when the diff alone does
not make it clear. Wrap body and footer lines at 72 characters. Mark breaking
changes with `!` or a `BREAKING CHANGE:` footer. Follow the repository's
commitlint rules for allowed types and scopes. Avoid vague or ticket-only
subjects.

## Maintainer code map

After the normal pnpm install and installing Graphify 0.9.36, run
`graphify hook install` and verify with `graphify hook status`. The
[repository-local Graphify skill](.agents/skills/graphify/SKILL.md) guides
queries; native Git hooks refresh the existing shared code map. Use
`PYTHONHASHSEED=0 graphify update .` after pulls or merges. The wiki retains
history and decisions. No Graphify agent tool hooks are installed.
