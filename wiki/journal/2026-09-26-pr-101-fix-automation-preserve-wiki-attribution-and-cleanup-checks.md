---
pr: "https://github.com/jfusco/qa-team/pull/101"
topics: []
plans: []
draft: github-reconciliation
---

# PR #101: fix(automation): preserve wiki attribution and cleanup checks

## Why

- Auto-drafted from the merged pull request; add durable rationale when the PR does not carry it.

## What changed

- fix(wiki): preserve authored journal attribution
- fix(evals): recheck transient cleanup proof
- fix(browser): wait for native navigation readiness
- fix(evals): allow bounded cleanup convergence

## Files

- scripts/playwright_host.mjs
- scripts/run_skill_evals.py
- scripts/tests/unit/test_skill_evals.py
- scripts/wiki/on-merge-sync.cjs
- scripts/wiki/reconcile-merges.cjs
