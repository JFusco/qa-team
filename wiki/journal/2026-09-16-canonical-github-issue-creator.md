---
slug: canonical-github-issue-creator
topics: [qa-team-architecture]
plans: [2026-09-16-canonicalize-and-harden-github-issue-creator-f56df740b6.md]
issue: "https://github.com/jfusco/qa-team/issues/79"
issues: ["https://github.com/jfusco/qa-team/issues/79"]
---
# Canonical GitHub issue creator

[JFusco/qa-team#79](https://github.com/JFusco/qa-team/issues/79) tracks the repository ownership and reliability work. The implementation branch `codex/79-canonicalize-github-issue-creator` starts from the verified `main` SHA `f4852ff143f4fdeb2f65fdae8a2c51e5c5686a1e`. Follow-up delivery authorization produced commit `ad76c56b8db4ddf8daa8f88006b51a1cab8ff6d8` and [JFusco/qa-team#80](https://github.com/JFusco/qa-team/pull/80).

`skills/github-issue-creator` is now the canonical package. Its public contract keeps the four title prefixes and fixed five-section body while treating ordinary direct requests as the default and optional exact caller payloads as provider-neutral constraints. It does not require a QA Team handoff, selection file, run directory, or tracking key unless one is actually supplied. The creation path preflights access and labels, reconciles exact tracking-key and title candidates, passes content through `gh issue create --body-file`, reads the saved issue back, and retains known identities when transport or verification is partial. Creation still authorizes no comments, attachment uploads, assignment, state changes, branches, pull requests, fixes, merges, or releases.

The package adds OpenAI UI metadata, nine expectation-backed behavioral evals, and conditional authentication guidance. The Jira companion received its own global-use evals, while QA-specific handoff rules stayed in the root adapter and project-specific Jira acceptance data remained historical evidence rather than an operational fixture. Attachment transport code moved out of the Jira companion and into the root QA harness. Its formatter now exposes provider-neutral roles and source trace keys, with the root QA projector translating run and finding identities into that generic contract. `scripts/validate_skill.py` now applies shared frontmatter, directory-name, local-link, UI-metadata, and included-eval checks to every repository-owned companion under `skills/`; root setup, required evals, trigger evals, and strict root reference rules remain QA Team-only. Focused structural tests cover metadata bypasses and ensure orchestrator, customer, screenshot, and attachment modules or vocabulary do not re-enter the global creator packages.

The personal installation is an absolute symlink from `~/.agents/skills/github-issue-creator` to this checkout. The replaced directory remains recoverable at `~/.Trash/github-issue-creator-pre-repo-20260916-issue-79`. Companion installation stays manual and `setup.sh` is unchanged, matching the Jira pattern documented in the README.

## Verification

- The tracking issue was read back with its exact title, body, open state, URL, and exactly the `enhancement` and `documentation` labels.
- The repository validator and the standard skill validator passed for the canonical package and installed symlink.
- The focused provider, formatter, and relocated-transport suite passed 58 tests; the validator module passed eight structural tests.
- `pnpm run verify:ci` passed the Chromium doctor, all 774 unit/integration/browser tests, skill validation, and wiki integrity. One unrelated temporary-workspace Git timeout failed on an earlier run; the exact memory test passed in isolation and the complete clean rerun passed.
- The final local and pre-push unit gates each passed all 618 tests, and the repository validator passed again during push.
- GitHub-hosted PR jobs did not start: every job reported zero steps and the check-run annotation identified the account payment/spending limit. This was an external Actions availability failure rather than a test result.
- `graphify update .` completed after the code changes. The original unstaged manifest timestamp changes were never stashed, reset, or staged.

No validation command created a GitHub issue; only tracking issue #79 was created.
