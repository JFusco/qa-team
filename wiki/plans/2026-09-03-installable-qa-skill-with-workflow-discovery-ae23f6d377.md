---
status: "implemented"
executed: true
evidence: ["PR #2 branch codex/setup-and-workflow-testing merge 5fb2fd152ca2"]
source_tool: "codex"
source: "codex:/Users/joe.fusco/.codex/sessions/2026/09/03/rollout-2026-09-03T11-56-52-01a067fc-bbb0-74b2-a5b9-1de868d017fb.jsonl"
topics: ["qa-team-architecture"]
digest: "ae23f6d3778172cee0167987522025f047569757365beb41f145ff73bbaa5ca9"
---

# Installable QA Skill with Workflow Discovery

## Summary

Add a self-service installer for Codex, Claude, or both, then extend QA orchestration with a risk-triggered discovery agent and a strict `browser-qa/v2` contract for gated, branching, form-based, and multi-step workflows.

## Delivery Sequence

1. Create `[Feature] Add cross-agent setup and enforce workflow discovery` in `JFusco/qa-team` with `enhancement` and `documentation`.
   - Use the required five-section issue template.
   - Describe the current manual Codex-only installation and the v1 harness’s lack of ordered workflow/checkpoint enforcement.
   - Include acceptance criteria covering selectable installation, safe/idempotent symlinking, discovery-first orchestration, source-tagged workflow maps, and evidence-linked checkpoints.
   - Run GitHub commands with the existing keyring authentication via `env -u GH_TOKEN`; the active fine-grained `GH_TOKEN` cannot see this repository.
   - Verify both labels after creation.
2. Only after successful issue creation, create local branch `codex/setup-and-workflow-testing` from the clean, synchronized `main`. Do not push, commit, or open a PR unless separately requested.
3. Implement and validate the changes, then archive this plan and update the `qa-team-architecture` wiki topic and dated journal per `wiki/MECHANICS.md`.

## Key Changes

### Installer

- Add executable root `setup.sh`.
- With no arguments, prompt for `Codex`, `Claude`, or `Both`; also support `--ide codex|claude|both` and `--help`.
- Create these symlinks:
  - Codex: `${CODEX_HOME:-$HOME/.codex}/skills/qa-team`
  - Claude: `$HOME/.claude/skills/qa-team`
- Resolve the repository from the script’s own location so paths containing spaces work.
- Preflight every selected destination before changing anything:
  - Matching symlink: report already installed and succeed.
  - Missing destination: create its parent and symlink the repository.
  - Existing file, directory, broken link, or link to another target: abort without overwriting or partially installing.
- Update the README install section with interactive and non-interactive examples plus reload guidance.

### Discovery-first orchestration

- Add a sequential Workflow Discovery/Mapper role before the functional, regression, and UX/accessibility specialists.
- Require discovery for undocumented, gated, branching, stateful, form-based, or multi-step workflows. Permit a skip only for a simple, well-specified flow with a recorded reason.
- Discovery uses the real browser within the resolved origin, authentication, mutation, and forbidden-action boundaries. It produces no defects or tickets.
- Record prerequisites, steps, transitions, gate conditions, unmet-gate behavior, terminal states, unknowns, cleanup, and evidence.
- Tag every expectation or transition source as `user-instruction`, `requirement`, `browser-observation`, or `unknown`. Browser observations guide coverage but are not automatically treated as product requirements; unknown expectations cannot become confirmed defects.

### Harness contract

Update [scripts/qa_harness.py](/Users/joe.fusco/Projects/qa-team/scripts/qa_harness.py) to strict `browser-qa/v2`; v1 artifacts receive a clear version error.

- Add required `contract.discovery` metadata: policy, status (`performed`, `not-required`, or `blocked`), reasons, discovery agent/context when performed, evidence, unknowns, and cleanup.
- Add source-tagged workflow graphs containing:
  - stable workflow, step, and transition IDs;
  - prerequisites and entry/terminal steps;
  - each step’s visible action and expected state;
  - directed transitions with gate condition and expected unmet behavior.
- Add ordered coverage checkpoints. Each checkpoint has a unique checkpoint ID and references a workflow step plus the transition used to reach it, allowing branches, retries, and repeated steps.
- Add execution `checkpoint_results` in the same order, containing status, observed state, and referenced evidence IDs.
- Enforce graph-valid paths, complete checkpoint accounting, valid evidence references, and consistency between checkpoint results and overall execution status. A case can pass only when every checkpoint passes.
- Treat blocked, not-run, or unknown-expectation checkpoints as incomplete residual coverage. Validate finding `action_id` values against failed workflow steps.
- Include relevant workflow maps in role packets and checkpoint totals/gaps in ledgers and final reports.
- Update [SKILL.md](/Users/joe.fusco/Projects/qa-team/SKILL.md), role briefs, browser execution, regression strategy, harness contract, and README with form validation, conditional fields, back/forward navigation, interruption/resume, branching, repeated submission, cross-step propagation, and final persistence guidance.

## Test Plan

- Add isolated installer tests using temporary home/config directories for Codex, Claude, both, interactive selection, flags, idempotency, paths with spaces, invalid input, and collision refusal; include `bash -n setup.sh`.
- Extend harness fixtures and tests for v2 workflow graphs, valid branches/retries, invalid transitions, missing or reordered checkpoints, unknown evidence, inconsistent overall status, source-tag enforcement, blocked discovery, and final checkpoint totals.
- Add a behavioral eval for an initially undocumented gated multi-step form, verifying discovery runs first and testers receive source-tagged paths and prerequisites.
- Run `pnpm validate`, the skill-creator validator, wiki graph rebuild, and wiki integrity check.

## Assumptions

- Installation targets Bash-compatible macOS/Linux environments; Windows users run through WSL.
- The installer has no `--force` or uninstall behavior and never replaces existing destinations.
- The existing three test specialist roles remain unchanged; the discovery agent finishes before they are spawned, avoiding an extra concurrent slot.
- `browser-qa/v2` intentionally has no v1 compatibility reader.
- GitHub labels are exactly `enhancement` and `documentation`, and the branch is exactly `codex/setup-and-workflow-testing`.
