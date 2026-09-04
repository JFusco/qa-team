---
status: "implemented"
executed: true
evidence: ["GitHub JFusco/qa-team#7; branch codex/seamless-qa-fix-flow; scripts/qa_harness.py; pnpm validate"]
source_tool: "repository"
source: "/Users/joe.fusco/Projects/qa-team/seamless-qa-to-fix-plan.md"
topics: ["qa-team-architecture"]
digest: "ac5064725dfc52d962a93212299716038341432587f33fc6e9d14d717a43a0cf"
---

# Seamless QA-to-Fix Workflow

## Tracking and branch

- Reuse or create GitHub issue `[Feature] Add seamless QA-to-ticket-to-fix workflow` in `JFusco/qa-team` with label `enhancement`, verifying its title, body, URL, number, and label.
- Branch `codex/seamless-qa-fix-flow` from the latest `origin/main` only after the issue succeeds.
- Reference the issue from implementation commits with `Refs: #ISSUE` and from an implementation PR with `Closes #ISSUE`.
- Preserve unrelated worktree changes.

## Workflow

- Advance the harness to `browser-qa/v4` while preserving stable finding and tracking identities and leaving older run directories immutable.
- Add a separate explicit remediation contract containing authorization, exact GitHub or Azure Repos source repository and base revision, safe eligibility, `pr-per-root-cause`, at most one automatic retry, and `link-and-leave-open` ticket handling.
- Preserve ticket-only behavior by default. Require authorized automatic ticketing and a verified created or reused ticket before remediation.
- Use one isolated `codex/qa-fix-CLUSTER_ID` worktree per finding unless evidence proves a shared root cause. Fixers edit and return handoffs; the Lead owns commits, pushes, PR creation, and tracker updates.
- Resolve repository commitlint, hooks, and contribution rules first; otherwise use deterministic Conventional Commits with `Refs`, `QA-Run`, and `Tests` trailers.
- Create draft GitHub or Azure Repos PRs from a repository template or deterministic `qa-fix-pr/v1` sections. Bind and read back provider, source/base/head, commit, title/body digests, draft state, URL, and ticket linkage.
- Prefer a PR preview for independent regression-role browser retesting; otherwise use a trusted repository-defined local command. Retry one failed cycle, then surface a decision.
- Promote only after repository checks, commit validation, provider verification, and browser verification pass. Do not merge, deploy, release, force-push, assign, perform destructive migrations, or close tickets before merge.
- Convert ambiguity, sensitivity, destructive/architectural scope, repository/policy uncertainty, unavailable verification, and exhausted retries into persisted selectable decision cards with the recommended action first, at most two alternatives, and batches of at most three.
- Report the complete finding-to-ticket-to-commit-to-PR-to-retest mapping.

## Ticket provider parity and evidence

- GitHub Issues and every Azure work-item type carry equivalent preconditions, numbered reproduction steps, actual/expected behavior, browser/version, OS, screen/viewport size, environment/build, persona, evidence, and acceptance criteria.
- Azure types retain the canonical content in `System.Description`; Azure Bugs additionally use native `Microsoft.VSTS.TCM.ReproSteps` and `Microsoft.VSTS.TCM.SystemInfo` fields and require exact read-back digests.
- Turn safe screenshot/video evidence into attachment candidates. Record each as verified attached or explicitly unavailable/failed; support best-effort and required policies.

## Validation and documentation

- Extend content-bound remediation, fix, PR, retest, resolution, and decision artifacts plus CLI commands in `scripts/qa_harness.py`.
- Add unit and behavioral evaluation coverage for authority, clustering, worktrees, commit policy, PR rendering/read-back, retries, browser fallback, sensitive holds, decision resumption, provider parity, attachments, and idempotency.
- Update skill instructions, references, metadata, README, architecture topic, and journal.
- Run the complete validation suite, an independent forward evaluation, graph rebuild, and wiki integrity checks.
