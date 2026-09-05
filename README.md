# QA Team

`qa-team` is a reusable Codex skill for evidence-backed browser QA. It coordinates a Lead QA and only the specialists required by the routed coverage, including functional, regression, UX/accessibility, CMS authoring, and authorized remediation work.

It is designed for hands-on testing of web applications. Ticket-only runs do not modify product code. An explicit full-loop contract can continue verified findings through isolated fixes, draft pull requests, and independent browser retesting.

## What it does

- Exercises real user workflows in an interactive browser.
- Runs a Lead-owned adaptive intake for complex work with material unknowns, then maps observable workflow gaps before assigning test coverage.
- Covers success, alternate, negative, permission, state-transition, persistence, and cross-module cases.
- Builds risk-based regression coverage around critical and adjacent paths.
- Reviews responsive UX, keyboard and focus behavior, semantics, content clarity, and accessibility.
- Correlates visible behavior with redacted console and network evidence.
- Captures ticket screenshots through pinned Playwright, using explicit assertions, locator-only framing, animation suppression, redaction masks, integrity sidecars, and sealed capture indexes.
- Produces deterministic run artifacts, finding identities, ticket manifests, and final verdicts.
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
| `draft` | Default. Produces complete previews without external writes: provider-specific when the target is resolved, preliminary and provider-neutral otherwise. |
| `auto` | Files sequentially only after explicit authorization, an exact destination, redaction review, duplicate search, evidence gates, and a per-run creation cap. |
| `off` | Produces no ticket-formatted output and performs no tracker search or write. |

Each run uses at most one ticket provider. The user chooses GitHub Issues or Azure Boards and supplies its exact destination; the Lead never infers a provider or mirrors a finding into both systems. If both are available but neither is selected, the Lead asks which one to use before provider-specific search, formatting, or filing. Ticket authority does not include assignment, closure, comments, branches, pull requests, or unrelated tracker changes. Full-loop remediation is a separate explicit authorization for one exact GitHub or Azure Repos source repository and base commit.

If the request omits ticket routing, the Lead asks near the start whether to use `draft`, `auto`, or `off` and, when tickets are wanted, which GitHub `owner/repo` or Azure organization/project should receive them. QA findings use Azure work-item type `Bug` unless another existing type is explicitly requested. QA can continue safely with provider-neutral drafts while that answer is pending; no tracker search or write occurs until the route and authority are explicit.

After browser review, specialists surface evidence-backed candidate findings to the Lead. The Lead reproduces and triages them, merges related findings, and removes sensitive data in every mode. In `draft`, it returns complete previews without an external tracker search; in `auto`, it searches the selected tracker for exact-key and title matches before publishing and verifying eligible tickets sequentially; in `off`, it reports findings without tracker search or ticket formatting.

Every completed QA response ends with **Ticket status and next step**. It states whether tracker writes occurred, gives each validated finding a disposition and link or reason, and provides the exact continuation. Before asking to file drafts, it shows the complete proposed ticket content: detailed description and impact, environment/build and browser-system information, preconditions, numbered reproduction steps, actual behavior, expected results, evidence, and acceptance criteria. When the target is already known, status is `drafts-ready`, the preview is marked `exact_for_filing: true`, and the finalizer supplies an explicit reply phrase to authorize filing. When the target is unresolved, status is `target-required`, the provider-neutral preview is preliminary with `exact_for_filing: false`, and the final report asks only for one GitHub `owner/repo` or Azure organization/project. After that choice, QA regenerates and shows the exact provider-specific preview, then separately asks for filing authorization. Choosing a target never authorizes a write by itself. If any proposed ticket still lacks required content, evidence, safe routing, or Lead resolution, status is `drafts-incomplete`; the finding is held with its reason codes and no filing authorization is requested. An automatic run instead links created or reused tickets and calls out anything still blocked; an `off` run explains how to opt in later.

GitHub findings use a normal structured Markdown issue body. Every provider payload carries equivalent preconditions, numbered reproduction steps, actual/expected behavior, browser/version, OS, viewport or screen size, environment/build, persona, evidence, and acceptance criteria. Azure Boards keeps that content in `System.Description`; `Bug` items additionally populate native **Repro Steps** and **System Info** fields. Before a Bug write, the tracker scan proves all three exact fields exist as writable HTML fields. After an Azure create, the Lead reads every mapped field back and records exact content digests and verification evidence before calling the result complete.

Screenshot-enabled runs require the pinned Playwright adapter; screenshots from an interactive exploration browser do not qualify as ticket evidence. A new GitHub issue or Azure Bug is finalized only after at least one assertion-backed locator PNG passes local sidecar/digest validation and a provider attachment is downloaded and verified against the same SHA-256. Capture, redaction, partial-upload, unavailable-attachment, or remote-digest failures leave the finding blocked and unfiled with retry-or-remain-blocked choices.

## Full-loop remediation

Set remediation to `auto` only when the request explicitly authorizes source changes, branches, pushes, and draft pull requests. Authorized runs require automatic ticketing to an exact target and follow this progression:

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

The QA harness uses only the Python standard library. Screenshot capture uses the repository-pinned Playwright/Chromium runtime; run `pnpm run capture:doctor` when setup or browser launch fails. Browser exploration requires a Codex environment with subagents and an interactive browser that exposes console and network evidence. Authenticated GitHub or Azure tooling is required only for automatic ticket filing.

## Use

Invoke the skill by name and provide the target, scope, safety limits, and desired ticket mode:

```text
Use $qa-team to smoke-test checkout at https://staging.example.test
with the QA buyer account. Do not place real orders. Cover Chrome desktop
and keyboard accessibility, and use draft ticket mode.
```

The Lead asks only when a recognized complexity signal coexists with a material unknown affecting safety, expected behavior, coverage, or routing. It resolves requirements, repository facts, and safely observable browser facts first; then it asks related batches of at most three questions. Access and safety blockers are handled before discovery. An insufficiently documented complex workflow can then use the mapper to learn the reachable path, followed by at most one evidence-linked product-decision batch. Open answers gate only the affected mapper, role, case, or ticket operation, so independent QA continues.

Every mutable application artifact created during discovery or specialist testing is inventoried with its stable ID, kind, ownership, disposition, and cleanup evidence. Temporary application drafts and test records owned by the current QA run are discarded during cleanup after evidence capture unless you explicitly ask to keep them or they have a documented investigation purpose. Pre-existing, shared, or ambiguously owned data is never deleted. Sanitized ticket drafts under the run directory are report artifacts, not application cleanup targets, and remain available so you can review or authorize them.

## Deterministic harness

The harness validates run records and phase transitions. It does not control the browser, modify source code, or write to providers itself.

```text
adaptive intake -> mapper -> follow-up decisions -> browser-qa/v8 plan
     -> minimal agent packets -> asserted Playwright captures -> checkpointed specialist handoffs
     -> capture integrity validation -> merge and Lead triage
     -> tracker scan (auto only) -> ticket manifest
     -> verified ticket results (auto only)
     -> remediation plan -> isolated fix handoffs -> deterministic draft PR manifest
     -> provider read-back -> independent retest -> resolution results -> final report
```

Each coverage case follows an ordered path through its workflow graph. Every execution records one evidence-linked result per checkpoint, so a final screen cannot stand in for untested intermediate gates, validation, branches, recovery, or persistence.

The current harness accepts only `browser-qa/v8`; v7 and older run directories remain immutable, and unfinished work restarts from fresh v8 templates. CMS finding identity includes its resolved adapter, and scan plans search both its current key and legacy v6 key; legacy matches are held for Lead review. Reuse a proven open current-key ticket only when its existing screenshot evidence and requested metadata already satisfy v8. Every non-production CMS run automatically gives the dedicated CMS worker blanket publish-and-restore ownership inside the resolved instance, target, and allowlisted-record perimeter. No authorization prompt is made. Draft-only cases do not spend that authority; `publish-propagation` activates it, and the worker waits for terminal success before render verification and again after restoration.

Each case is assigned exactly once through `plan.agent_assignments`. Routine Mapper, functional, regression, UX/accessibility, CMS authoring, and independent-retest assignments use `gpt-5.4-mini` with `low` effort. A `gpt-5.6-terra`/`medium` browser assignment is valid only when its `escalation_of` resolves to one prior top-level Mini/low model-capability block with the same roles and case IDs and a different agent; Mapper escalation uses the same rule with role `mapper` and no case IDs. Each block authorizes exactly one escalation. Fixer work uses Terra/medium under its separate remediation contract. The harness never silently substitutes an unavailable model/effort. Agent packets use `fork_turns: "none"` and contain only assigned workflow data, referenced profiles/personas, safety boundaries, capture specifications, and applicable role guidance. CMS packets additionally contain only the resolved adapter, tenant preflight, allowed records and actors, exact target, read-only operations, forbidden operations, and generated phase machine—never provenance, certification records, other vendors, or reference paths.

Start a run with absolute paths:

```bash
export QA_SKILL_DIR=/Users/joe.fusco/Projects/qa-team
export QA_RUN_DIR=/absolute/path/to/qa-run

python3 "$QA_SKILL_DIR/scripts/qa_harness.py" --help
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
  --out "$QA_RUN_DIR/agent-packets.json"
```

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
