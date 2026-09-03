---
slug: qa-team-architecture
---
# QA team architecture

## Purpose

`qa-team` is a reusable orchestration skill for hands-on browser QA across a feature, one or many modules, a release, or an end-to-end workflow. It produces an evidence-backed test verdict and can file confirmed findings to an exact GitHub Issues or Azure Boards destination when the run contract explicitly authorizes automatic writes.

The browser is the test surface. Static source review, unit-test authoring, native-app testing, and post-hoc ticket transcription are deliberately outside this skill's trigger boundary.

## Team topology

The invoking agent is the Lead QA and owns the run contract, safety boundary, coverage matrix, assignments, triage, duplicate decisions, ticket queue, and final report. Three logical specialist roles remain visible even if runtime capacity requires one agent to perform more than one role:

- Functional and state exploration owns success, negative, transition, persistence, permission, and module-boundary scenarios.
- Regression owns independent critical baselines, adjacent risk, shared components, and fix verification.
- UX and accessibility owns usability, responsive behavior, keyboard/focus, semantics, content resilience, and interaction consistency.

Each coverage row has one role owner. Separate browser contexts, personas, test-data namespaces, and handoff files prevent parallel agents from corrupting one another's state. Stateful journeys stay with one owner from setup through persistence and cleanup.

Specialists return immutable evidence handoffs; they never publish tickets. The Lead is the only actor allowed to merge, triage, scan the tracker, or process the sequential publishing queue.

## Deterministic lifecycle

The standard-library Python harness turns the prose workflow into validated phase gates:

1. A Lead-authored plan fixes scope, environment, origins, profiles, personas, mutation limits, evidence requirements, ticket mode, exact destination, and coverage ownership.
2. Role packets partition that matrix without losing cross-cutting UX review.
3. Specialist handoffs record observed executions, redacted UI/console/network evidence, candidate findings, and cleanup.
4. Merge derives coverage dispositions and stable semantic finding keys. Lead triage remains a separate source input.
5. `scan-plan` emits exact provider titles, tracking keys, and search queries; tracker results feed the gated manifest.
6. The Lead publishes eligible entries sequentially and records verified external IDs and URLs.
7. Finalization separates known product outcome from run completeness, then reports cleanup gaps and residual risk.

Stable finding identity excludes timestamps, build numbers, random test data, prose, and severity. Tracker identity additionally includes the canonical destination. Generated ledgers and manifests are content-bound and canonically rederived before ticket results or final reports are accepted.

## Browser and UX evidence

Every critical scenario begins console and network observation before the triggering UI action. A pass requires a directly observed user interaction; absence of an error does not prove execution. The evidence contract correlates visible state with redacted console output, request outcome, persistence, and the selected profile/persona.

The UX rubric uses the product's own design system and accessibility target when supplied. Otherwise it applies Level AA practices from the latest stable [W3C WCAG 2 Recommendation](https://www.w3.org/TR/WCAG/) plus established platform conventions. Automated checks supplement rather than replace keyboard, focus, responsive, semantic, and recovery testing.

## Ticket safety

Automatic filing is fail-closed. It requires an explicit `auto` contract, exact provider target, authorization source, validated Lead triage, sufficient reproduction and evidence, redaction, a tracker scan using the final title and tracking key, unambiguous duplicate state, provider metadata validation, and an available per-run create slot.

Provider routing is exclusive per run. The user selects either GitHub Issues or Azure Boards and its exact destination; the Lead never infers that choice from repository or credential state. The plan schema accepts one target object with one provider and rejects target lists or fields from the other provider. Findings are never mirrored or cross-posted between systems. An unresolved or ambiguous provider choice blocks provider-specific search and publishing while still allowing provider-neutral drafts.

GitHub uses the provider skill's five-section Markdown structure. Azure uses six real HTML H2 sections. Both include exact UI reproduction, actual and expected behavior, acceptance criteria, resolved environment/profile/persona context, evidence, impact, anchors, cleanup, retest status, and regression scope.

Existing tickets are reused without mutation only when an open exact-key match is unambiguous and already satisfies requested metadata. Title-only, closed, sensitive, ambiguous, or metadata-incomplete matches are held. A create receives one initial attempt and at most one transient retry after an exact-key search proves that no item exists.

Secret-like handoffs fail validation before merge. Security, privacy, credential, or suspected data-loss findings stop reproduction and require an explicitly approved private route; public manifests never become copy-pasteable containers for sensitive evidence.

Provider-bound targets, titles, labels, and tags reject command-substitution and control characters. Ticket bodies remain data files or structured API payloads; browser- or manifest-derived text is never interpolated into shell source. Verified result URLs require an exact HTTPS host and canonical route with no credentials, explicit port, query, fragment, ambiguous path segment, or non-ASCII numeric ID.

## Authoring rationale

The root `SKILL.md` stays concise and links every conditional reference directly, while detailed contracts and examples live one level down in `references/`. Deterministic or fragile transformations live in the tested harness rather than being repeatedly improvised in prose. This follows Anthropic's guidance on concise instructions, progressive disclosure, direct references, scripts for deterministic work, and realistic evaluations:

- [Anthropic Agent Skills best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)
- [Anthropic skill-creator](https://github.com/anthropics/skills/blob/main/skills/skill-creator/SKILL.md)
- [Anthropic eval schema](https://github.com/anthropics/skills/blob/main/skills/skill-creator/references/schemas.md#evalsjson)

Workflow evals use the published `expectations` schema. Balanced trigger evals distinguish hands-on browser QA from nearby but out-of-scope requests. The harness unit suite includes adversarial authority, redaction, artifact-tampering, role-integrity, variant, deduplication, provider-format, idempotency, and completion cases.

## Repository packaging and CI

The root `README.md` is the human-facing entrypoint for installation, invocation, team roles, ticket safety, and deterministic validation. It summarizes rather than replaces `SKILL.md`; agent behavior continues to be governed by the skill and its directly linked references.

The QA runtime remains a dependency-free Python harness. A minimal private `package.json` and frozen `pnpm-lock.yaml` exist to satisfy the canonical context-wiki GitHub workflows, which deliberately install the declared package manager before running repository checks. The package declares the same pnpm and Node versions as the wiki kit and exposes `wiki:check` plus a single `pnpm validate` entrypoint for harness tests, skill validation, and wiki integrity. Keeping this compatibility layer in repository scaffolding allows checksum-managed workflow assets to remain unmodified and drift-detectable.
