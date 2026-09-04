---
slug: qa-team-architecture
---
# QA team architecture

## Purpose

`qa-team` is a reusable orchestration skill for hands-on browser QA across a feature, one or many modules, a release, or an end-to-end workflow. It produces an evidence-backed test verdict and can file confirmed findings to an exact GitHub Issues or Azure Boards destination when the run contract explicitly authorizes automatic writes. A separate explicit remediation contract can continue verified tickets through isolated code fixes, provider-verified draft pull requests, and independent browser retesting.

The browser is the test surface. Static source review, unit-test authoring, native-app testing, and post-hoc ticket transcription are deliberately outside this skill's trigger boundary.

## Team topology

The invoking agent is the Lead QA and owns the run contract, safety boundary, coverage matrix, assignments, triage, duplicate decisions, ticket queue, and final report. Three logical specialist roles remain visible even if runtime capacity requires one agent to perform more than one role:

Before those roles start, a Workflow Discovery/Mapper runs sequentially when the flow is undocumented, gated, branching, stateful, form-based, or multi-step and supplied requirements do not already resolve it. The mapper uses the real browser inside the minimum safe boundary, records prerequisites, transitions, unmet-gate behavior, terminal states, evidence, unknowns, and cleanup, and then exits. It never owns test coverage or publishes findings. Simple fully specified checks may skip discovery only with a recorded reason.

- Functional and state exploration owns success, negative, transition, persistence, permission, and module-boundary scenarios.
- Regression owns independent critical baselines, adjacent risk, shared components, and fix verification.
- UX and accessibility owns usability, responsive behavior, keyboard/focus, semantics, content resilience, and interaction consistency.

Each coverage row has one role owner. Separate browser contexts, personas, test-data namespaces, and handoff files prevent parallel agents from corrupting one another's state. Stateful journeys stay with one owner from setup through persistence and cleanup.

Specialists return immutable evidence handoffs; they never publish tickets. The Lead is the only actor allowed to merge, triage, scan the tracker, or process the sequential publishing queue. In an authorized full-loop run, one Fixer receives each safe root-cause cluster after ticket verification and edits only its isolated worktree. The Fixer does not commit, push, create PRs, update tickets, or certify browser behavior. The Lead owns Git and provider writes, while regression independently owns the retest.

## Deterministic lifecycle

The standard-library Python harness turns the prose workflow into validated phase gates. All current run artifacts use strict `browser-qa/v5`; earlier run directories remain immutable and restart from v5 templates:

1. The Lead resolves a minimum safe discovery boundary. Risk-triggered discovery or supplied instructions produce a source-tagged graph of prerequisites, steps, conditional transitions, gate behavior, and terminal states.
2. A Lead-authored plan fixes scope, tested Git SHA, environment, origins, profiles, personas, mutation limits, screenshot mode, declarative Playwright repro specs, evidence requirements, ticket mode, current target-resolution state, workflow graphs, and coverage ownership. Each coverage row selects an ordered path of graph-valid checkpoints and, when screenshots are required, one capture spec.
3. Role packets include only the relevant workflow graphs and partition the matrix without losing cross-cutting UX review.
4. Specialist handoffs record one evidence-linked result per checkpoint, observed executions, redacted UI/console/network evidence, sealed initial capture indexes, candidate findings with detailed descriptions, and an artifact-level cleanup inventory. Screenshot evidence binds the capture-index digest, successful assertion checkpoint, sidecar, and actual PNG digest. Execution status is derived from checkpoint results, and a pass requires every checkpoint to pass.
5. Merge derives coverage and checkpoint dispositions plus stable semantic finding keys. Lead triage remains a separate source input.
6. `scan-plan` emits exact provider titles, tracking keys, search queries, and provider-field requirements; tracker results and structured field-metadata evidence feed the gated manifest.
7. Before publication the harness rereads each selected PNG and sidecar, validates the PNG signature and metadata, and recomputes their digests. The Lead publishes eligible entries sequentially, uploads every selected screenshot, downloads at least one provider attachment to match its digest, records verified external IDs and URLs, and, for Azure creates, reads the work item back and verifies content digests for every required field.
8. When remediation is off, finalization preserves the ticket-only behavior. When remediation is authorized, a sealed plan admits only verified tickets, defaults to one cluster per finding, and turns unsafe or unresolved work into selectable decisions.
9. Fixers return content-bound handoffs from isolated `codex/qa-fix-*` worktrees. The Lead resolves repository commit policy, validates atomic commit messages, commits, pushes, and creates draft PRs from deterministic manifests.
10. GitHub or Azure Repos title/body/base/head/draft results are read back. Regression independently retests every acceptance criterion and adjacent case against a preview or trusted local target. One failed fix/retest cycle retries automatically; a second failure becomes a decision.
11. Finalization maps finding to ticket to commit to PR to retest, leaves tickets open, and separates known product outcome from run completeness.

Stable finding identity excludes timestamps, build numbers, random test data, prose, and severity. Tracker identity additionally includes the canonical destination. Generated ledgers and manifests are content-bound and canonically rederived before ticket results or final reports are accepted.

The v5 boundary is intentionally fail-closed rather than an in-place normalization of older artifacts. A restarted older run begins from fresh v5 templates, carries forward only reviewed facts and evidence, and re-derives the ledger, scan, manifest, results, and final report. Existing external tickets are read-only and are reused only when their requested metadata and digest-verified screenshot evidence already satisfy v5; they are never backfilled or recreated. Stable finding and ticket identity prefixes remain unchanged so migration does not manufacture duplicate defect identities.

## Browser and UX evidence

Every critical scenario begins console and network observation before the triggering UI action. A pass requires a directly observed user interaction at every assigned checkpoint; a final screen or absence of an error does not prove the intermediate journey. The evidence contract correlates visible state with redacted console output, request outcome, form validation, conditional gates, navigation/recovery, cross-step propagation, persistence, and the selected profile/persona.

Every prerequisite, expected step state, and transition is tagged as `user-instruction`, `requirement`, `browser-observation`, or `unknown`. Browser observations guide coverage but do not become requirements automatically. Unknown expectations cannot pass or fail, and the ticket manifest holds them until the expected behavior is resolved in a new authoritative plan.

Interactive browsers remain the exploration, workflow, console, and network surface. Ticket screenshots use only `scripts/playwright_capture.mjs`, pinned to `@playwright/test` 1.62.1 and its hermetic Chromium 151.0.7922.34. The adapter creates an exact viewport/DPR/locale/timezone/color-scheme context from authenticated persona storage state, executes only allowlisted visible actions, waits on explicit locator assertions, disables animations, applies locator masks, and takes locator-only PNGs with deterministic names. It rejects sleeps, unrestricted evaluation, full-page ticket captures, unsafe filenames, duplicate checkpoints, and unmatched masks.

Every successful PNG has a neighboring metadata sidecar containing the tested URL, runtime/OS/context, persona ID, run/case/checkpoint identity, UTC timestamp, Git SHA, assertion, mask count, and SHA-256. Initial and retest indexes record successful and failed checkpoints and are content-sealed. Screenshot-free v5 runs may retain other interactive-browser profiles, but automatic ticketing always requires the Playwright capture contract.

The UX rubric uses the product's own design system and accessibility target when supplied. Otherwise it applies Level AA practices from the latest stable [W3C WCAG 2 Recommendation](https://www.w3.org/TR/WCAG/) plus established platform conventions. Automated checks supplement rather than replace keyboard, focus, responsive, semantic, and recovery testing.

## Ticket safety

Automatic filing is fail-closed. It requires an explicit `auto` contract, exact provider target, separate publication authorization, validated Lead triage, a detailed finding description, sufficient reproduction and evidence, actual and expected results, acceptance criteria, resolved system context, redaction, a tracker scan using the final title and tracking key, unambiguous duplicate state, provider metadata and field validation, and an available per-run create slot.

When a QA request omits ticket handling, the Lead asks near the start for `draft`, `auto`, or `off`; draft behavior is the safe default while an answer is pending. If the target is unresolved, the Lead asks only for exactly one GitHub owner/repository or Azure organization/project. Browser coverage does not need to wait: it can continue safely in provider-neutral draft mode, but provider-specific searches and writes remain blocked. Closeout uses `target-required` and repeats the missing target as its sole concrete next action.

Target selection is not publication authorization. After the user supplies the exact project, the Lead regenerates provider-specific, exact-for-filing previews, reports `drafts-ready`, and supplies a deterministic authorization phrase for the user to approve as a separate step. If content, evidence, privacy, triage, or duplicate gates still hold any finding, closeout instead reports `drafts-incomplete`, exposes the reason codes, and requests no filing authorization. Only explicit approval of fully gated previews allows an `auto` run to publish. This two-stage exchange keeps users from authorizing unseen or incomplete provider-specific output and makes the selected project visible before any external write.

Provider routing is exclusive per run. The user selects either GitHub Issues or Azure Boards and its exact destination; the Lead never infers that choice from repository or credential state. The plan schema accepts one target object with one provider and rejects target lists or fields from the other provider. Findings are never mirrored or cross-posted between systems. An unresolved or ambiguous provider choice blocks provider-specific search and publishing while still allowing provider-neutral drafts.

GitHub and Azure payloads are informationally equivalent even though their templates differ. Both carry preconditions, numbered reproduction, actual/expected behavior, browser/version, OS, screen/viewport size, environment/build, persona, evidence, and acceptance criteria. GitHub receives one structured Markdown body. Every Azure type keeps equivalent content in `System.Description`; Azure QA `Bug` additionally uses `Microsoft.VSTS.TCM.ReproSteps` and `Microsoft.VSTS.TCM.SystemInfo`. Provider preflight records each required Bug field's exact reference name, HTML data type, writable state, and evidence. An Azure create is not verified until read-back returns matching per-field digests.

Assertion-backed Playwright screenshot paths become deterministic attachment candidates. A new GitHub issue or Azure Bug is not finalized until every selected screenshot has attached successfully and at least one provider attachment has been downloaded with a SHA-256 matching its local PNG. Partial uploads, unavailable attachment/download support, and digest mismatches remain diagnostic results but leave the finding blocked and unfiled. Capture, redaction, integrity, or attachment failures expose only retry or remain-blocked choices; there is no file-without-evidence bypass.

Existing tickets are reused without mutation only when an open exact-key match is unambiguous and already satisfies requested metadata plus qualifying screenshot evidence. The scan records the deterministic filename, provider URL, expected digest, downloaded remote digest, and verification evidence. Title-only, closed, sensitive, ambiguous, metadata-incomplete, or screenshot-evidence-incomplete matches are held. A create receives one initial attempt and at most one transient retry after an exact-key search proves that no item exists.

Secret-like handoffs fail validation before merge. Security, privacy, credential, or suspected data-loss findings stop reproduction and require an explicitly approved private route; public manifests never become copy-pasteable containers for sensitive evidence.

Provider-bound targets, titles, labels, and tags reject command-substitution and control characters. Ticket bodies remain data files or structured API payloads; browser- or manifest-derived text is never interpolated into shell source. Verified result URLs require an exact HTTPS host and canonical route with no credentials, explicit port, query, fragment, ambiguous path segment, or non-ASCII numeric ID.

Every finalizer report includes ticket mode and target, overall publishing status, preview provider and precision, per-finding dispositions, verified links where applicable, and one deterministic next action. A targetless draft asks only for the exact project; a resolved draft supplies the separate filing-authorization phrase; ticket-only automatic runs link created/reused items and expose blockers; off runs explain that neither drafts nor tickets were produced. Full-loop automatic runs change the next action to seamless remediation and add a remediation status mapping every finding, ticket, commit, PR, retest, and resolution. Human input appears as bounded decision cards only when a safe continuation cannot be inferred.

## Remediation safety and delivery

Full-loop authority is separate from ticket authority and binds one exact GitHub or Azure Repos repository, absolute checkout path, base branch, and full base SHA. It permits isolated edits, conforming commits, pushes of the authorized fix branches, draft PR creation, provider read-back, ticket linkage, and browser retesting. It never implies merging, deployment, release, destructive migration, force-push, assignment, or pre-merge ticket closure.

Commit policy resolution is repository-first: commitlint configuration and validator, then hooks and contribution instructions, then a Conventional Commits fallback with `Refs`, `QA-Run`, and `Tests` trailers. PR templates follow the same precedence. The built-in `qa-fix-pr/v1` deterministically requires Summary, Root Cause, Changes, Linked Findings and Tickets, Repository Checks, Browser Retest, Evidence, Risk and Regression Scope, Rollback, and Checklist. Missing sections, placeholders, invalid commits, provider mismatches, or content-digest mismatches keep the PR draft.

Cleanup is a first-class artifact inventory spanning workflow discovery and specialist testing. Each item records its phase, agent, identity, kind, ownership, disposition, evidence, and any retention reason. Safe current-run application drafts are discarded or deleted after testing; retaining one requires either an explicit user request or a documented investigation. Pre-existing, shared, and ambiguously owned artifacts are protected from deletion, and a blocked cleanup in either phase cannot be reported as complete. Ticket previews and issue drafts are QA deliverables rather than transient application state, so they remain available for review.

## Authoring rationale

The root `SKILL.md` stays concise and links every conditional reference directly, while detailed contracts and examples live one level down in `references/`. Deterministic or fragile transformations live in the tested harness rather than being repeatedly improvised in prose. This follows Anthropic's guidance on concise instructions, progressive disclosure, direct references, scripts for deterministic work, and realistic evaluations:

- [Anthropic Agent Skills best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- [Anthropic skill-creator](https://github.com/anthropics/skills/blob/main/skills/skill-creator/SKILL.md)
- [Anthropic eval schema](https://github.com/anthropics/skills/blob/main/skills/skill-creator/references/schemas.md#evalsjson)

Workflow evals use the published `expectations` schema, including an undocumented gated enrollment wizard that requires discovery before testing. Balanced trigger evals distinguish hands-on browser QA from nearby but out-of-scope requests. The harness unit suite includes adversarial authority, redaction, artifact-tampering, role-integrity, workflow graph, checkpoint, variant, deduplication, provider-format, idempotency, and completion cases.

## Repository packaging and CI

The root `README.md` is the human-facing entrypoint for installation, invocation, team roles, ticket safety, and deterministic validation. The executable root `setup.sh` keeps the skill global while matching the ai-orchestration command shape: `codex` and `claude` are repeatable positional hosts, no arguments auto-detect existing roots, and custom roots use strict `--codex-home=<absolute-path>` and `--claude-home=<absolute-path>` properties. The retired `--ide` and `both` forms are intentionally rejected.

Setup validates its complete runtime payload, Python 3.10 or newer, Node.js 24.14 or newer, pnpm, and every selected destination before writing. It installs frozen dependencies and hermetic Chromium, then requires the Playwright doctor to pass before creating any skill link. Exact links are idempotent; broken, foreign, and non-link destinations are never overwritten; an unexpected multi-host failure removes links created by that run. Because global links point at the checkout, the clone remains the durable installation source and must stay in place.

The QA harness remains dependency-free Python; the evidence adapter is the single pinned Node/Playwright runtime. Unit and adapter integration tests follow ai-orchestration's `scripts/tests/unit/` layout, and package scripts centralize that path so CI and Git hooks depend only on stable aliases. The private package declares stable setup, capture-doctor, unit, fast, push, CI, skill, and wiki verification commands, with `pnpm validate` as the full local contract. Package preparation activates the tracked `.githooks` path only when no effective custom path exists, and pre-push runs the fast suite plus skill validation after preserving an executable legacy hook. `Quality / quality` installs the pinned Chromium build and runs full validation with Python 3.10, Node 24.14, and frozen pnpm dependencies for pull requests, main pushes, and manual dispatches. `Sync context wiki` uses the same local browser path and installs the pinned Chromium before reconciliation because its bot-branch push runs that pre-push suite. GitHub cannot make Quality a required check while this private repository remains on its current plan, so successful CI is a review convention rather than an enforced branch rule.
