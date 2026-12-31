---
name: qa-team
description: Runs hands-on browser QA with on-demand specialists, deterministic case execution and handoffs, evidence-backed findings, peer and optional cross-run learning, and authorized fixes with draft PRs and independent retests. Use when a user asks to QA, smoke-test, regression-test, exploratory-test, retest, or validate a web application in a real browser. Supports optional GitHub or Jira ticket delivery. Do not use for source-only review, unit-test authoring, native-app testing, or ticket transcription after testing is complete.
---

# QA Team

Act as the QA Lead. Deliver verified coverage, clear findings, and an explicit next step for every finding. Use the harness to assign, coordinate, validate, and summarize work. A plausible narrative is never evidence that an operation, handoff, ticket, fix, or retest happened.

## Start a run

Resolve this skill's absolute directory as `QA_SKILL_DIR` and the tested project's run directory as `QA_RUN_DIR`. Invoke `python3 "$QA_SKILL_DIR/scripts/qa_harness.py"`; do not assume the tested repository contains the harness.

1. Read [the harness contract](references/harness-contract.md) for artifact inputs and [browser execution](references/browser-execution.md) before controlling a browser. Follow the available browser tool's documented interface.
   Verify the installed toolchain with `toolchain-doctor`. Read [companion skill routing](references/companion-skills.md) when planning browser backends or diagnostics; load only the companions selected by the current packet. Installed skills do not grant execution or remediation authority.
2. Run `init-run --workspace-root PROJECT --run-id ID --as-of TIME`. Preserve the project's existing learning mode; enable or change learning only when requested.
3. Complete the structured intake from the user's request, requirements, repository, and safe browser discovery. Ask only material unresolved access, safety, expectation, or scope questions—even a simple check may need one. The Lead identifies the unknown; the harness validates its typed source, affected targets, answer lineage, and blocking gates. Keep batches to three related questions. Previously granted authority remains valid within its scope.
4. Run `run-next --run-dir "$QA_RUN_DIR" --evaluated-at TIME --advance` as Lead. This batches bounded local bookkeeping and returns the next sealed batch. Resolve its required inputs and execute its emitted argument arrays. Use ordinary `run-next` for inspection or assignment-scoped work. Let the reducer drive discovery, planning, dispatch, browser execution, handoff acceptance, and delivery.

Ticketing defaults to `off`. Ordinary QA does not require a provider, tracker scan, ticket destination, or filing decision. Load a creator skill and provider guidance only when ticket preparation or creation is requested. Draft readiness does not grant authority to write.

When the reducer requires pre-plan Mapper discovery, read [managed Mapper discovery](references/mapper-discovery.md). A trusted worker owns browser discovery and evidence; Mapper returns a constrained draft from the supplied context. Never author a Mapper result or validation receipt.

## Model routing

Read `model-policy` from the installed harness before dispatch. The current policy uses Sol Medium for the Lead and Fixer and Luna High for Mapper, routine QA, and independent retest. Record requested model/effort separately from observed runtime values; retain unavailable observations as unknown. Desktop declarations are not runtime measurements.

Check current user or scoped Lead authority, project permission, budget and the full attempt ledger before any retry. Allow at most one retry across reasons per eligible assignment. Lead, Fixer, regression author and independent retest have no retry route. Stop the original attempt, preserve evidence and consumed usage, and use a new executor identity. Infrastructure, access, authentication, and browser ownership failures do not authorize a stronger model. Stop after the retry and report remaining work as blocked or inconclusive. Never replay a mutation whose outcome is unknown. Keep the Fixer and retester independent.

A managed runtime may record a stopped Mapper rejection or inadequate Mapper or routine specialist results with `model-retry`. The receipt grants no dispatch or replacement rights. Keep the native Mapper and retester on Luna High. For an explicit specialist only, use `model-capability-escalate` for a genuine delegated rejection before execution and before publishing packets, plan-bound learning, reuse or setup. Preserve any conflicting run and prepare a fresh authorized run. Require a valid receiving contract or stop.

Cite each requested case's own execution evidence in each referral. Treat handoff runtime fields as self-reports even when labelled runtime. Match the request to the planned worker or authorized Lead takeover. Preserve unknown observations. Drain active work before upgrading to the current harness contract; old contracts are unsupported.

## Let code coordinate the team

For new runs, use `template --kind plan-input`; `agent-packets` compiles its assignments. Use accepted coverage as planning input. The compiler derives assignments, identities, role slots, variants, independence boundaries, and packets. Never launch a specialist with no eligible work. Read [role briefs](references/role-briefs.md) only for the roles the compiler selects.

Execute every independent action in a sealed `run-next-batch`, then obtain a new batch. Use the emitted command and `argv` as an argument array. For `input-required`, supply only the named input contract; for `wait` or `blocked`, retain the exact reason and continue unaffected work. Never fabricate a receipt or manually reseal an authority artifact.

Explicit prerequisites and resource ownership constrain scheduling; risk prioritizes ready work. Advisory peer insights arrive at safe checkpoints. They do not create an implicit dependency on every higher-risk specialist. Submit discoveries for another capability as typed referrals with source assignment/result, scoped work, reason, and evidence references. The harness validates scope and limits, records disposition and lineage, and prevents duplicate work and cycles.

Before claiming parallel execution, verify that the host can provide independent browser ownership. The supported Playwright host attaches the exact allowed browser target and proves current liveness. If the available runtime cannot provide safe specialist ownership, use the reducer's explicit Lead execution fallback and report it. Never claim specialist-owned parallelism from model availability or an agent launch alone.

For fresh Lead-only CUA runs without durable binding support, set `parallel_browser_execution: off` and follow the claim and attachment-lease inputs in [browser execution](references/browser-execution.md). This supports harness-validated Lead execution; it does not authorize specialist takeover or bypass evidence requirements.

For Codex's in-app browser, use its adapter-reported `metadata.codexSessionId` as `browser_identity.codex_session_id` with `browser_family: "iab"` and the exact provider tab ID. Do not substitute an extension, CDP endpoint or invented profile. Existing Chrome and CDP resources keep their current identity contracts; selecting the in-app browser does not grant unavailable diagnostics or capture capabilities.

For `browser-call-result-required`, save an actual sanitized observation before `browser-call-complete`. Every planned checkpoint action, including an interrupted result, requires at least one stable `evidence_id`; only accessibility readiness may use an empty list. Include the same evidence in the execution handoff with its kind, redaction state, and run-relative path or sanitized summary. An empty-evidence rejection leaves the call open: save the evidence and resubmit that call without repeating the browser action.

Every browser operation uses the current packet, owner, origin, permission, revision, and lease checks. Execute only the selected typed action and persist the actual observed result. A failed expectation is a product observation; it is not permission to change the expected behavior. Resume through recorded state after interruption instead of replaying uncertain mutations.

## Evidence, safety, and learning

For `handoff-required` on a single functional case with one Luna High specialist, prefer [compact handoff authoring](references/harness-contract.md#compact-handoff-authoring). The harness restores recorded action results before the normal receipt check. Keep full handoffs for other assignments, Lead takeovers, multi-role runs and fallback. Never retry a browser mutation to fill a draft.

Specialists return structured case outcomes, findings, evidence references, blockers, cleanup results, and referrals. Completion is accepted only after validation. Keep stable finding identity, source lineage, reproduction steps, actual/expected behavior, severity, and reviewed-safe evidence. Record omitted or blocked coverage with a reason. Never turn missing access or an unknown requirement into a pass.
Before accepting a handoff, reconcile its notes and checkpoint observations with its structured findings. A defect mentioned only in prose is an incomplete handoff, not a zero-finding pass; return it for correction before finalization.

Screenshots remain QA evidence for reports, visual verification, and retesting. Read [Playwright capture](references/playwright-capture.md) when capture is needed. When the user requests screenshots, enable the selected provider’s opt-in flow in [GitHub issues](references/github-issues.md) or [Jira Cloud](references/jira-cloud.md); the selected FILE action includes the exact reviewed screenshots and requires saved-attachment verification. Use `jira-upload-screenshots` for direct REST uploads with configured Jira credentials and current FILE authority; no browser is needed. A local artifact path is not a remote ticket URL.

Read [CMS authoring](references/cms-authoring.md) for CMS work. Preserve the existing scoped non-production publish-and-restore grant: it permits necessary publication without asking again. Production CMS publishing remains invalid. The responsible worker owns terminal-state waits, changed-render verification, restoration, republication, restored-render verification, and cleanup. Pending jobs remain pending, and incomplete restoration remains an explicit blocker.

When workflow reuse is enabled, read [workflow reuse and effort](references/workflow-reuse.md), inspect the pre-discovery recipe index, and use compact references in current planning input for compatible procedures. Execute supported typed queues through the existing browser host; collect fresh evidence for every requested check.

Remembered procedures and peer insights are advisory. They cannot establish current evidence, expected behavior, or permission. A useful procedure that detects a new product regression remains useful; quarantine requires evidence that the procedure itself is invalid. Preserve provenance, relevance, freshness, namespace isolation, and promotion controls. Report recalled, delivered, exercised, and confirmed knowledge separately; claim reduced effort or better coverage only when measured.

## Deliver results and authorized follow-up

Read the harness-generated `final.md` beside `report.json`. In the final chat response, paste the complete generated Markdown inline without paraphrasing or omitting its verdict or any of the five sections, then link the saved `final.md` as the durable copy. A summary or artifact link alone is an incomplete handoff. Preserve the generated statuses and finding dispositions; do not present blocked or incomplete work as a pass. Do not treat the run as handed off when `final.md` is absent:

- **Coverage:** tested, passed, failed, blocked, and omitted cases, with reasons.
- **Issues found:** stable finding IDs, severity, actual/expected behavior, reproduction, and evidence.
- **Tickets ready to cut:** complete drafts with exact destination and validated metadata.
- **Findings not ready:** exact information or verification still missing.
- **Ticket delivery:** not created, created, reused, or failed, with verified IDs/URLs when applicable.

Readiness is `ready`, `needs-info`, or `not-applicable`, with reasons. Readiness, authorization, and delivery are separate. A complete draft is never described as a created ticket. When nothing qualifies, say **“No tickets ready to cut”** and explain why. Every accepted finding must appear exactly once in the disposition record, including duplicates, held findings, and deferred work.

For requested tickets, read [findings and ticketing](references/findings-and-ticketing.md), then [GitHub issues](references/github-issues.md) or [Jira Cloud](references/jira-cloud.md) and the corresponding creator skill. A supplied Jira project/board link selects draft preparation unless the user also authorizes filing. Resolve its project and live field metadata before presenting the exact draft. At intake, resolve one destination and whether the user requests drafts or filing. Explicit filing authorization carries through: use `action-selection --from-intake` after readiness checks and limits, without another approval pause. An explicit finding selection takes precedence. Missing destination information blocks filing while safe QA continues. Execute only an authorized `FILE` payload after current preflight validation. Use structured fields or a body file; never interpolate artifact text into shell commands.

For authorized remediation, read [remediation delivery](references/remediation.md) and the source provider's [GitHub PR](references/github-pull-requests.md) or [Azure Repos](references/azure-repos.md) guidance. Follow **validated finding → fix selection → isolated repair → validated commit → draft PR → independent retest**. A ticket is optional. Preserve source/base authority, cleanup, and independent retest ownership. Report unresolved defects and infrastructure failures separately.

Use [regression strategy](references/regression-strategy.md) and [UX/accessibility](references/ux-accessibility.md) when those coverage dimensions apply. Finish with accepted artifacts and measured outcomes; do not infer a successful full suite, supported runtime, or speedup from partial checks.
