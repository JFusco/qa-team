---
status: "implemented"
executed: true
evidence: ["GitHub issue https://github.com/JFusco/qa-team/issues/1; branch codex/setup-and-workflow-testing; pnpm validate (74 tests); skill-creator quick validation passed"]
source_tool: "repository"
source: "/private/tmp/qa-team-install-workflow-discovery-plan.md"
topics: ["qa-team-architecture"]
digest: "6c7d217799f43a43d1fce036ba4c257f5b6435a83952279c1625c3a438a27679"
---

# Installable QA Skill with Workflow Discovery

## Summary

Add a self-service installer for Codex, Claude, or both, then extend QA orchestration with a risk-triggered discovery agent and a strict `browser-qa/v2` contract for gated, branching, form-based, and multi-step workflows.

## Delivery Sequence

1. Create `[Feature] Add cross-agent setup and enforce workflow discovery` in `JFusco/qa-team` with `enhancement` and `documentation`, using the deterministic five-section issue template and verifying both labels.
2. After successful issue creation, create local branch `codex/setup-and-workflow-testing` from clean, synchronized `main`; do not push, commit, or open a PR.
3. Implement and validate the changes, then archive this plan and update the `qa-team-architecture` wiki topic and dated journal.

## Installer

- Add executable root `setup.sh`.
- Prompt for Codex, Claude, or both with no arguments; support `--ide codex|claude|both` and `--help`.
- Link Codex at `${CODEX_HOME:-$HOME/.codex}/skills/qa-team` and Claude at `$HOME/.claude/skills/qa-team`.
- Resolve the repository from the script location, preserve paths containing spaces, accept a matching symlink idempotently, and preflight all selected destinations before refusing any conflict without replacement.
- Update README installation instructions.

## Discovery-first orchestration

- Run a sequential Workflow Discovery/Mapper before test specialists for undocumented, gated, branching, stateful, form-based, or multi-step workflows; allow simple well-specified checks to skip with a reason.
- Restrict discovery to the resolved browser safety boundary and prohibit findings or tickets.
- Record prerequisites, steps, transitions, gate and unmet-gate behavior, terminal states, unknowns, cleanup, and evidence.
- Tag expectations and transitions as `user-instruction`, `requirement`, `browser-observation`, or `unknown`; observed behavior is not automatically a requirement, and unknown behavior is not a confirmed defect.

## Harness contract

- Move the harness to strict `browser-qa/v2` with no v1 reader.
- Add discovery metadata and source-tagged workflow graphs to plans.
- Add graph-valid ordered checkpoints to coverage and evidence-linked checkpoint results to executions.
- Derive execution status from complete checkpoint results; incomplete or unknown checkpoints cannot pass.
- Validate finding actions against failed workflow steps, include relevant graphs in role packets, and report checkpoint totals and gaps in ledgers and final reports.
- Update the skill entrypoint, role briefs, browser and regression guidance, harness contract, README, metadata, and evals for forms, gates, branches, navigation, recovery, repeated submission, propagation, and persistence.

## Tests

- Add isolated installer tests for each target, prompting, flags, idempotency, paths with spaces, invalid input, and collision refusal; run `bash -n`.
- Extend harness tests for v2 graphs, retries, invalid transitions, checkpoint completeness/order/evidence, status derivation, source tags, blocked discovery, unknown expectations, and final checkpoint totals.
- Add a gated multi-step form behavioral eval.
- Run repository validation, the skill-creator validator, wiki graph rebuild, and wiki integrity check.

## Assumptions

- Bash-compatible macOS/Linux or WSL.
- No force or uninstall behavior.
- The discovery mapper runs and exits before the existing three specialists.
- GitHub labels are `enhancement` and `documentation`; the branch is `codex/setup-and-workflow-testing`.
