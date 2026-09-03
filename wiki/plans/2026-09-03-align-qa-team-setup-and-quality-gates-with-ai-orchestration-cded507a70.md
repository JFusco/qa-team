---
status: "implemented"
executed: true
evidence: ["PR #5 branch codex/setup-quality-parity merge 068e5455403d"]
source_tool: "codex"
source: "codex:/Users/joe.fusco/.codex/sessions/2026/09/03/rollout-2026-09-03T14-33-58-01a0688c-8e05-7b02-bb43-1be9fa2cd557.jsonl"
topics: ["qa-team-architecture"]
digest: "cded507a703511eb7121fa2599858a7eca1f5537e924aa8cce04b0939cc97bdd"
---

# Align QA-team setup and quality gates with ai-orchestration

## Summary

Preserve QA-team’s global installation model while adopting ai-orchestration’s positional CLI, `--key=value` properties, preflight structure, package-script conventions, CI quality workflow, and pre-push validation.

## Delivery sequence

1. Following the GitHub issue-creator workflow, validate `enhancement` and `documentation`, confirm no exact duplicate, then create and verify:
   - Title: `[Task] Align setup and quality gates with ai-orchestration`
   - Summary/context: Relate to closed issue #1; explain the installer-interface mismatch and missing non-wiki CI coverage.
   - Details: Positional installer, destination properties, safety preflights, documentation, package verification scripts, CI, and hook activation.
   - Expected outcome: Simple global installation with regression checks covering setup, unit tests, skill validation, and wiki integrity.
   - Additional notes: Reference `verndale/ai-orchestration`, branch `codex/setup-quality-parity`, and the current branch-protection limitation.
2. Only after successful issue creation, fetch `origin/main`, fast-forward the currently two-commit-behind local `main`, and create local branch `codex/setup-quality-parity`.
3. Do not commit, push, or open a pull request unless separately requested.

## Installer changes

- Replace `--ide codex|claude|both` with positional hosts:
  - `bash setup.sh codex`
  - `bash setup.sh claude codex`
  - No arguments auto-detect existing Codex/Claude configuration roots; if neither exists, exit with actionable usage.
- Add equals-only properties:
  - `--codex-home=<absolute-path>`, overriding `CODEX_HOME` and then `$HOME/.codex`.
  - `--claude-home=<absolute-path>`, overriding `$HOME/.claude`.
  - Reject bare, empty, duplicate, relative, unused, or unknown properties before writing.
- Retain `--help`; reject legacy `--ide`, `both`, duplicate hosts, and unsupported `cursor`.
- Before creating links, verify Python 3.10+, all runtime-required skill assets, destination ancestry/writeability, and every selected target.
- Preserve matching-link idempotency and refusal to overwrite wrong/broken links or real content. Roll back links created during the current run if an unexpected later target fails.
- Update README installation, migration, custom-path, update, uninstall, and troubleshooting guidance, including that the cloned checkout must remain in place.

## Quality automation and hooks

- Add canonical package scripts: `check:setup`, `test:unit`, `test:fast`, `verify:push`, and `verify:ci`; keep `pnpm validate` as the full setup syntax, unit test, skill validation, and wiki-integrity check.
- Add `Quality / quality` for pull requests, pushes to `main`, and manual runs. Use Python 3.10, Node 24.14, the declared pnpm version, frozen installation, read-only permissions, concurrency cancellation, and `pnpm run verify:ci`.
- Keep the existing plain `.githooks` model. Add an executable pre-push hook that preserves any legacy hook and runs `pnpm run verify:push`.
- Add a safe package `prepare` bootstrap that activates `.githooks` when no custom hook path exists, remains idempotent, and warns without overwriting a user-defined hook path.
- Do not port Husky, commitlint/AI commit tooling, release or auto-PR workflows, frontend scaffolding, or ai-orchestration’s product-specific hooks.
- Leave checksum-managed wiki workflows unchanged.

## Tests and repository records

- Extend installer tests for positional single/multi-host installs, autodetection, path properties, help, rejected legacy/invalid inputs, required-payload and Python preflight, paths with spaces, idempotency, conflicts, and no-partial-install rollback.
- Add hook-bootstrap and pre-push tests covering unset, already-correct, and custom `core.hooksPath` states.
- Run `bash -n setup.sh` and `pnpm verify:ci`; baseline before changes is 74 passing tests with valid skill and wiki checks.
- Archive this executed plan, add the dated journal entry, update `qa-team-architecture`, rebuild the wiki graph, and rerun wiki integrity checks.

## Assumptions

- Installation remains a global symlink from a persistent clone.
- Only Codex and Claude are supported.
- The CLI change is intentionally breaking; no `--ide` compatibility alias remains.
- No installer downloads, forced replacement, or automated uninstall behavior is added.
- GitHub’s current plan does not support required checks for this private repository, so the Quality workflow provides CI evidence but cannot yet be enforced through branch protection.
