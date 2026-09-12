# Remediation Delivery

Read this reference only for an explicitly authorized full-loop run. Runs without remediation authorization never enter this stage. Ticket mode may independently be `off`, `draft`, or `auto`.

## Authority boundary

The `browser-qa/v13` plan must set `contract.remediation.mode` to `auto`, identify the authorization source, and bind one exact GitHub or Azure Repos repository path, provider identity, base branch, and full base commit. Ticket creation is optional and has separate authority. Within the user's explicit scope, full-loop authority covers isolated source edits, conforming commits, pushes of `codex/qa-fix-*` branches, draft PR creation, provider read-back, ticket linkage, and browser retesting. Fixer assignments use `gpt-5.6-terra` with `medium` effort; independent regression retests use `gpt-5.6-luna` with `low` effort and must run on a different physical agent.

It does not cover merge, deployment, release, destructive migrations, force-pushing published branches, assignment, or pre-merge ticket closure. Convert any such need into a decision rather than expanding authority.

## Execution order

1. Require a confirmed validated finding, ready fix source, and digest-bound `FIX` selection before code work. Ticket results are optional.
2. Use one cluster per finding unless direct evidence supports a shared root cause.
3. Create `codex/qa-fix-CLUSTER_ID` from the bound base commit in an isolated worktree. A Fixer edits only that worktree and returns a `fix-handoff`.
4. Resolve commit policy in this order: repository commitlint configuration and validator; commit hooks and contribution instructions; built-in Conventional Commits fallback.
5. The Lead validates the handoff, runs trusted project checks, commits atomically, and records an attempt-keyed exact commit SHA/parent/message/patch read-back plus the immutable fix-handoff digest in `commit-results.json`. The first committed attempt parents the cluster base; a later committed attempt parents the latest prior committed attempt.
6. Create the first fixed attempt as a draft PR and update that same verified PR identity for a later fixed attempt. Bind every manifest/result row by cluster and attempt, then read the PR back and prove provider, repository, base/head, commit, draft state, URL, title digest, and body digest in `pr-results.json`.
7. Prefer a PR preview deployment for retest. Otherwise use a trusted repository-defined local startup command. If neither exists, keep the PR draft and surface `verification-target-unavailable` choices.
8. The regression role independently reruns every cluster acceptance criterion plus planned adjacent coverage. The Fixer cannot certify its own browser result. Bind the retest to the immutable same-attempt PR entry/result, verified PR head SHA, and exact HTTPS preview origin or trusted loopback origin; re-read all referenced PNG and sidecar bytes.
9. Retry automatically only when the immediately prior fix failed without a commit or its same-attempt retest failed. Attempts are contiguous and capped at two; a passing retest forbids another attempt. A second failure becomes `fix-attempts-exhausted` and remains draft.
10. When the user has authorized a ready-state transition, promote from draft only after commit validation, repository checks, provider read-back, browser retest, and linkage verification for any existing linked tickets all pass. Read the PR back again after promotion and require verified ready state. Leave tickets open for merge automation.

## Commit fallback

When the repository has no stronger policy, use:

```text
fix(SCOPE): IMPERATIVE_SUMMARY

WHAT_CHANGED_AND_WHY

Refs: FINDING_KEY (and #TICKET only when one exists)
QA-Run: RUN_ID
Tests: COMMANDS_AND_OUTCOMES
```

Keep the subject at or below the configured limit (72 characters by default), prefer atomic commits, and never rewrite published history. Post-PR corrections use conforming follow-up commits.

## Selectable decisions

Unsafe or unresolved remediation is not a prose dead end. Persist a decision card that includes the evidence, one recommended choice first, and one or two alternatives. Batch at most three related questions and continue unaffected clusters. Decision blockers include ambiguous expected behavior, sensitive findings, destructive or architectural scope, unresolved source repositories, commit-policy failure, ambiguous PR templates, unavailable verification targets, and exhausted fix attempts.

## Final mapping

For every eligible cluster, report:

```text
finding -> fix selection -> validated commit -> draft PR -> independent retest -> resolution
          optional verified ticket link
```

Missing nodes remain explicit `pending`, `held`, `draft`, or `failed` outcomes; never imply completion from a ticket or commit alone.
