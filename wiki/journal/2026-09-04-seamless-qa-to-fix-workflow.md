---
date: "2026-09-04"
topics:
  - qa-team-architecture
plans:
  - 2026-09-04-seamless-qa-to-fix-workflow-ac5064725d.md
issue: "https://github.com/JFusco/qa-team/issues/7"
issues: ["https://github.com/JFusco/qa-team/issues/7", "https://github.com/jfusco/qa-team/issues/7"]
---
# Seamless QA-to-fix workflow

## What changed

The run contract advanced to `browser-qa/v4` and now separates ticket authority from full-loop remediation authority. Ticket-only QA remains the default and cannot modify product code. An explicit full-loop contract binds one exact GitHub or Azure Repos source repository and base commit, requires verified automatic ticketing, limits fix/retest attempts, uses one cluster per finding unless root-cause evidence supports grouping, and keeps tickets open for merge automation.

The deterministic harness now carries a verified ticket into a remediation plan, isolated Fixer handoffs, Lead-owned commit results, draft PR manifests/results, independent regression retests, resolution results, and persisted decision queues. Actual commit SHA, parent, message, and patch are content-bound before PR creation. Repository commitlint, hooks, contribution rules, and PR templates take precedence; the built-in fallback uses Conventional Commits and `qa-fix-pr/v1`. GitHub and Azure Repos PRs require exact provider/repository/ref/content read-back. Retests must come from a regression agent different from the Fixer, and promotion requires a second provider read-back proving ready state.

Unsafe or unresolved work becomes an evidence-bearing decision card with a recommended option and at most two alternatives. The harness batches at most three related questions, records selections against the sealed queue, and continues unaffected clusters. One failed fix/retest cycle retries automatically; exhausted attempts generate a selectable decision.

Ticket rendering is now explicitly provider-equivalent. GitHub Issues and every Azure work-item type carry preconditions, numbered reproduction, actual and expected results, browser/version, OS, screen or viewport size, environment/build, persona, evidence, and acceptance criteria. Azure Bugs additionally populate native Repro Steps and System Info fields and require exact field read-back. Safe screenshot/video paths become attachment candidates; every created-ticket result records each as verified attached or explicitly unavailable/failed under best-effort or required policy.

## Why

The prior workflow stopped after ticket publication and left the user to guess how to initiate remediation, choose repository policy, verify a PR, and request a retest. It also allowed different provider templates to obscure whether equivalent reproduction and system context survived creation. The v4 lifecycle makes the safe path automatic, keeps authority explicit, and turns genuine uncertainty into a small selectable decision rather than an open-ended handoff.

## Evidence

- GitHub issue [JFusco/qa-team#7](https://github.com/JFusco/qa-team/issues/7) tracks the feature with the `enhancement` label.
- Branch `codex/seamless-qa-fix-flow` starts from `origin/main` commit `2bc0e6522cdc538da039a8964452a1adf8d46e16`.
- `scripts/tests/unit/test_qa_harness.py` covers provider field parity, attachments, canonical remediation binding, commit/PR mapping, template rendering, retries, independent retest, promotion state, and URL safety.
- `pnpm validate` covers the full unit, skill, and wiki integrity suite.
- An independent forward evaluation found authorization, promotion, template, independence, retry/decision, clustering, commit-binding, and URL weaknesses; the implementation was tightened and re-evaluated before delivery.
- [Executed plan](../plans/2026-09-04-seamless-qa-to-fix-workflow-ac5064725d.md) records the requested scope.
- [QA team architecture](../topics/qa-team-architecture.md) records the durable v4 authority and lifecycle decisions.
