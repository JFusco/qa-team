---
status: "implemented"
executed: true
evidence: ["GitHub issue https://github.com/JFusco/qa-team/issues/4; branch codex/setup-quality-parity; pnpm run verify:ci (106 tests); setup.sh; .github/workflows/quality.yml; .githooks/pre-push"]
source_tool: "repository"
source: "/Users/joe.fusco/Projects/qa-team/.codex-plan-setup-quality-parity.md"
topics: ["qa-team-architecture"]
digest: "ee1d58fb259eb9d61a970f468dd5a5a21aa1b2c561b4dcc5c463a80415808dbb"
---

# Align QA-team setup and quality gates with ai-orchestration

## Summary

Preserve QA-team's global installation model while adopting ai-orchestration's positional CLI, `--key=value` properties, preflight structure, package-script conventions, CI quality workflow, and pre-push validation.

## Delivery sequence

1. Create `[Task] Align setup and quality gates with ai-orchestration` in `JFusco/qa-team` with verified `enhancement` and `documentation` labels.
2. After successful issue creation, fast-forward `main` and create local branch `codex/setup-quality-parity`.
3. Do not commit, push, or open a pull request.

## Installer changes

- Preserve global symlink installation while replacing `--ide codex|claude|both` with repeatable positional `codex` and `claude` hosts.
- Auto-detect existing host roots when no hosts are supplied, and add equals-only absolute `--codex-home=<path>` and `--claude-home=<path>` properties.
- Validate all arguments, Python 3.10+, runtime assets, and destinations before writes. Keep exact-link idempotency, refuse unsafe conflicts, and roll back links created by a partially failed run.
- Document the breaking migration, custom paths, checkout persistence, updates, uninstall, and troubleshooting.

## Quality automation and hooks

- Add canonical setup, unit, fast, push, and CI package scripts while retaining `pnpm validate` as the full repository check.
- Add `Quality / quality` for pull requests, main pushes, and manual runs with Python 3.10, Node 24.14, frozen pnpm install, and read-only permissions.
- Keep plain `.githooks`, add safe hook-path activation and a pre-push validation hook, and preserve custom hook paths.
- Do not port Husky, commitlint, release, auto-PR, frontend scaffolding, or product-specific orchestration hooks.

## Tests and repository records

- Expand installer and hook tests for the new public contract and safety boundaries.
- Run shell syntax and full CI validation.
- Archive this plan, add a journal entry, update `qa-team-architecture`, rebuild the graph, and verify wiki integrity.

## Assumptions

- Only Codex and Claude are supported, installation remains a global symlink from a persistent clone, and the CLI break is intentional.
- No downloads, forced replacement, automated uninstall, commit, push, or pull request are included.
- The private repository cannot currently enforce required checks through GitHub branch protection.
