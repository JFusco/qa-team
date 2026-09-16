---
status: "implemented"
executed: true
evidence: ["GitHub issue https://github.com/JFusco/qa-team/issues/79 verified with documentation and enhancement labels", "Branch codex/79-canonicalize-github-issue-creator starts at main f4852ff143f4fdeb2f65fdae8a2c51e5c5686a1e", "Implementation commit ad76c56b8db4ddf8daa8f88006b51a1cab8ff6d8", "Pull request https://github.com/JFusco/qa-team/pull/80", "Both canonical creator packages and personal absolute symlinks passed repository and standard skill validation", "pnpm run verify:ci passed all 774 tests after provider-neutral and attachment-boundary follow-up changes", "Final and pre-push unit gates each passed 618 tests", "graphify update . completed"]
source_tool: "repository"
source: "/private/tmp/canonicalize-github-issue-creator-plan.md"
topics: ["qa-team-architecture"]
digest: "f56df740b6e76c21f9842b11677ce462511dd02b439b9389962e24c121f561f3"
---

# Canonicalize and Harden GitHub Issue Creator

## Summary

Create a labeled GitHub tracking issue, branch from `main`, then move `github-issue-creator` into this repository as its canonical source. Preserve its deterministic issue format while aligning authorization, safety, verification, and QA Team integration with the repository’s existing GitHub delivery contract.

## Tracking Issue and Branch

- Restore valid GitHub CLI access before any mutation. Ignore or replace the currently invalid `GH_TOKEN`, confirm access to `JFusco/qa-team`, and validate that `enhancement` and `documentation` still exist.
- Search for an exact existing issue before creating another. Create or reuse:
  - Title: `[Task] Canonicalize and harden GitHub Issue Creator`
  - Labels: `enhancement`, `documentation`
  - Body: the fixed five-section template covering the canonical skill move, reliability hardening, metadata/evals, validation, documentation, symlink migration, and acceptance criteria.
- Write the issue body to a temporary file and use `gh issue create --body-file`; verify the returned issue’s title, body, URL, and exact requested labels.
- Fetch `origin/main` and confirm local `main` still matches it. If they diverge, stop rather than silently rewriting `main`.
- Create the local branch from `main` only after the issue is verified:
  - `codex/<issue-number>-canonicalize-github-issue-creator`
- Record the starting `main` SHA and issue URL. Do not push the branch, create a PR, or make any additional GitHub issues.
- Preserve the existing unstaged `graphify-out/manifest.json` timestamp-only changes; do not stash, reset, overwrite, or accidentally stage them. An issue/authentication failure must leave no new branch behind.

## Implementation Changes

- Build `skills/github-issue-creator` as the repository-owned package with:
  - A polished `SKILL.md`.
  - `agents/openai.yaml` metadata.
  - Updated behavioral evals with explicit expectations.
  - Conditional references for authentication troubleshooting and QA Team handoff behavior.
- Harden the public skill workflow:
  - Distinguish drafts, explicitly authorized standalone filing, and sealed QA Team `FILE` authority.
  - Preserve governed `title`, `body_markdown`, labels, tracking key, and selected attachments exactly.
  - Use temporary files plus `gh issue create --body-file`; never interpolate issue content into shell commands.
  - Preflight repository access and labels, reconcile exact tracking-key/title matches, and never blindly retry uncertain creates.
  - Read back and verify URL, title, body, state, and labels; retain known partial identities on verification failure.
  - Keep issue creation separate from comments, assignment, closure, branches, PRs, fixes, merges, or releases.
- Update repository ownership:
  - Expand the README companion-skill section to document both GitHub and Jira canonical directories and personal symlinks.
  - Refactor `scripts/validate_skill.py` to apply reusable package checks to `skills/*` while retaining root-only QA Team requirements.
  - Validate companion frontmatter, directory names, local links, UI metadata, and included eval schemas; add focused structural tests without matching brittle prose.
  - Leave `setup.sh` unchanged because companion installation remains the manual Jira-style pattern.
- Replace the existing personal GitHub skill directory only after repository validation:
  - Move it to a timestamped recovery location in `~/.Trash`.
  - Create the absolute symlink `~/.agents/skills/github-issue-creator` → `/Users/joe.fusco/Projects/qa-team/skills/github-issue-creator`.
  - Validate through the symlink and restore the original directory if installation fails.
- Archive the executed plan with the tracking issue and validation results as evidence, add a dated journal entry, and update the existing `qa-team-architecture` topic. Rebuild the wiki and refresh Graphify after code changes.

## Test Plan

- Verify the tracking issue with `gh issue view` and confirm exactly one `enhancement` and one `documentation` label.
- Confirm the implementation branch name, recorded starting SHA, and ancestry from `main`.
- Run the repository validator and standard skill validator against both the canonical directory and installed symlink.
- Cover eval scenarios for thin bugs, complete features, draft-only requests, unavailable labels, shell metacharacters, access failures, exact governed payloads, skipped targets, and uncertain-create reconciliation.
- Run focused validator tests, `pnpm run test:unit`, and `pnpm run verify:ci`.
- Run `git diff --check`, `graphify update .`, `node scripts/wiki/build-graph.cjs`, and `node scripts/wiki/check.cjs`.
- Confirm validation creates no GitHub issues beyond the single tracking issue.

## Assumptions

- “`.agnets`” means `~/.agents/skills`; no project-local `.agents` directory will be added.
- The five-section template and four title prefixes remain compatibility contracts.
- The branch is local only; pushing and PR creation are outside scope.
- GitHub authentication must be repaired before execution can create the tracking issue or branch.
- Reliability alignment will not add a new GitHub CLI wrapper.
- The recovery copy remains in Trash until the user chooses to empty it.
