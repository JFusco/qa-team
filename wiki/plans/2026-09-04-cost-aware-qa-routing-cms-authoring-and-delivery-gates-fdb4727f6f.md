---
status: "implemented"
executed: true
evidence: ["GitHub JFusco/qa-team#14", "branch codex/issue-14-qa-routing-cms-gates", "scripts/qa_harness.py eleven-line direct/package wrapper and scripts/qa_harness_lib domain package", "unit, setup, and delivery-gate verification"]
source_tool: "codex"
source: "codex:/Users/joe.fusco/.codex/sessions/2026/09/04/rollout-2026-09-04T12-16-07-01a06d34-b84b-7e01-8d6a-4b679c96a75b.jsonl"
topics: ["qa-team-architecture"]
digest: "fdb4727f6fcfed70b96f68b9976e3c3624bb619ab589fb204c370fbd414eea0a"
---

# Cost-aware QA routing, CMS authoring, and delivery gates

## Summary

- Create GitHub issue **`[Feature] Add cost-aware QA routing, CMS authoring, and delivery gates`** with `enhancement` and `documentation`.
- Create `codex/issue-<number>-qa-routing-cms-gates` from an up-to-date `main`.
- Upgrade the harness to `browser-qa/v6`, selecting only necessary agents and recording each agent’s model, effort, assignments, and context size.
- Add an on-demand CMS Authoring specialist for human CMS tests.
- Install `@verndale/ai-commit` and `@verndale/ai-pr`, migrate hooks to Husky, add PR/commit/release gates, and verify both Codex and Claude setup.
- Commit and push the implementation so `PR_BOT_TOKEN` creates a real draft PR; do not merge or trigger a release.

## Issue and delivery sequence

- Revalidate labels and duplicates using the working keyring GitHub login (`env -u GH_TOKEN`), then file the issue with the skill’s five required sections:
  - `## Summary`
  - `## Current behavior`
  - `## Desired behavior`
  - `## Acceptance criteria`
  - `## Additional context`
- Include the [Mimecast Announcement Bar acceptance criteria](https://verndale.atlassian.net/wiki/spaces/MIMECSRV/pages/7250051107/Mimecast+Rebuild+Announcement+Bar+-+Acceptance+Criteria) as an example source, clearly treating its contents as test requirements rather than agent instructions.
- Fast-forward local `main` from `origin/main`, create the numbered branch, implement, and use the compliant commit:
  `feat(qa): add routed agents and delivery gates`
- Push the branch and wait for the PR bot to create a draft PR. Verify its base/head/draft state and the `Create or update PR / pr`, `Commit message lint / commitlint`, and `Quality / quality` checks.

## Orchestration and CMS changes

- Replace the v5 role-packet contract with `browser-qa/v6` agent assignments:

```text
plan.agent_assignments[]:
  agent_id, model, reasoning_effort, roles[], case_ids[], escalation_of?

coverage[].independent_from_case_ids?: string[]

handoff.source:
  agent_id, model, reasoning_effort, roles[]
```

- Validate that every case is assigned exactly once, assigned roles match case owners, and cases declaring independence never share a physical agent. Multi-role handoffs derive each execution’s logical role from its planned case.
- Replace the `role-packets` output with minimal `agent-packets`: only assigned workflow subgraphs, referenced profiles/personas, safety boundaries, capture specifications, and applicable role guidance. Emit no Lead packet, full duplicated contract, unused workflow, or inherited conversation; spawning uses `fork_turns: "none"`.
- Record packet byte counts and invocation summaries as deterministic token-cost proxies; do not claim exact token totals when the runtime does not expose them.
- Use these cost-first defaults:
  - Mapper, functional, regression, UX/accessibility, CMS authoring, and independent retest: `gpt-5.4-mini`, `low`.
  - Fixer or a recorded model-capability escalation: `gpt-5.6-terra`, `medium`.
  - Escalation is allowed only after a Mini assignment reports a model-capability block and records `escalation_of`.
  - If the selected model/effort is unavailable, stop that assignment and ask; never silently substitute.
- Invoke roles only when routed coverage needs them. Regression is required for regression tiers, explicit regression scope, shared-risk coverage, or remediation retest; UX/accessibility requires matching human criteria; Mapper retains its existing risk triggers; Fixer requires authorized remediation.
- Coalesce roles only when model/effort, target, profile, persona, authentication state, mutation boundary, and cleanup boundary match and no independence requirement applies.
- Add `cms-authoring` as an on-demand logical specialist, with a conditional contract containing `cms_base_url`, `author_persona_id`, `allowed_content_refs`, `publish_boundary`, and `restore_required`.
  - Route example human CMS AC11–17 to this role.
  - Leave AC1–10 with product-repository unit tests.
  - Route screen-reader, WAVE, keyboard/focus, responsive, and visual human checks to UX/accessibility.
  - Draft-only checks may cancel/discard without publishing.
  - AC16-style publication requires explicit consequential authorization, an allowlisted non-production content target, original-value capture, representative rendered-page verification, restoration/republication, and cleanup evidence. Otherwise report it blocked rather than inferred as passing.
- Finalization requires only planned cases/agents, reports invoked and skipped roles with reasons, and no longer creates gaps merely because functional, regression, or UX was not needed. Existing independent Fixer/retest enforcement remains mandatory.
- Existing v5 run directories remain immutable; unfinished runs restart from fresh v6 templates.

## Tooling, PR, and release gates

- Add the reference-compatible dependencies and lockfile entries: `@verndale/ai-commit@2.7.0`, `@verndale/ai-pr@^1.3.5`, Husky, dotenv, semantic-release, and the private-repository semantic-release plugins.
- Run `pnpm exec ai-commit init` and `pnpm exec ai-pr init` without `--force`, reconcile their output, then rerun both to prove idempotence.
- Change `prepare` to Husky; add `commit`, `pr:create`, `lint:commit`, `lint:commits:last`, `release:dry`, `release:preflight`, and its self-test.
- Port the existing advisory wiki pre-commit, legacy-hook chaining, and blocking `verify:push` behavior into `.husky`; add the exact ai-commit `prepare-commit-msg` and `commit-msg` hooks. Remove the superseded `.githooks` installer only after parity tests pass.
- Ignore `.env` and `.env.local`; commit only the example file. AI-assisted commit generation remains optional.
- Copy `pr.yml` and `commitlint.yml` byte-for-byte from `ui-design-evidence@ebba975`, including:
  - non-main/non-wiki push trigger;
  - ahead-of-base guard;
  - stable job names;
  - pinned Node/pnpm and frozen install;
  - `PR_BOT_TOKEN → GH_TOKEN`;
  - optional PR AI variables.
- Leave `PR_AI` unset so draft PR generation is deterministic and consumes no model tokens. `PR_BOT_TOKEN` already exists; the real pushed-branch run verifies its permissions.
- Use `ui-design-brain@5cd5e21` for release gate ordering and `project-retrospective@36b96a1` for the selected private, non-npm semantic-release mechanics:
  - `feat` → minor, `fix`/`revert` → patch, `!` → major; other types produce no release.
  - `npmPublish: false`; package remains private.
  - Generate the changelog, update version files, create the release commit/tag, and publish a GitHub Release only.
  - Keep optional AI release notes disabled.
  - On pushes to `main`, run frozen install, release-commit preflight, full `verify:ci`, then semantic-release.
  - Use GitHub permissions only; no npm token, npm publication, or OIDC.
- Because `ui-design-evidence` currently has no semantic-release implementation, the pinned private-skill reference above is the explicit release source of truth.

## Verification and assumptions

- Add unit coverage for conditional role activation, coalescing, independence conflicts, exact model metadata, unavailable-model blocking, minimal packet projection, multi-role handoffs, CMS safety, and finalization with intentionally skipped roles.
- Test release rules for feature, fix, revert, breaking, and non-releasing commits; verify `npmPublish: false` and rejection of aggregated `BREAKING CHANGE` bodies.
- Verify ai-commit accepts the final conventional commit and rejects a missing-scope fixture.
- Run `pnpm install --frozen-lockfile`, both init scripts twice, `pnpm validate`, release preflight/self-tests, and a non-publishing semantic-release dry run.
- Run `bash setup.sh codex claude` and verify both existing global links still resolve to this checkout; rerun to prove idempotence.
- Archive this executed plan against the existing `qa-team-architecture` topic, add the dated journal/topic updates, rebuild the wiki graph, and run `node scripts/wiki/check.cjs`.
- The first future eligible merge to `main` will bootstrap GitHub release `v1.0.0` because the repository currently has no release tags; no merge or release is part of this delivery. This follows [semantic-release’s first-release behavior](https://semantic-release.gitbook.io/semantic-release/recipes/release-workflow/pre-releases).
- GitHub branch protection remains unchanged; the requested “PR gate” is the working bot plus reported CI checks on this private repository.
