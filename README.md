# QA Team

`qa-team` is a reusable Codex skill for evidence-backed browser QA. It coordinates a Lead QA and specialist agents across functional behavior, regression risk, UX, accessibility, console output, and network activity.

It is designed for hands-on testing of web applications. It does not replace unit testing, source-only review, native-app testing, or product-code fixes.

## What it does

- Exercises real user workflows in an interactive browser.
- Maps undocumented, gated, branching, form-based, and multi-step workflows before assigning test coverage.
- Covers success, alternate, negative, permission, state-transition, persistence, and cross-module cases.
- Builds risk-based regression coverage around critical and adjacent paths.
- Reviews responsive UX, keyboard and focus behavior, semantics, content clarity, and accessibility.
- Correlates visible behavior with redacted console and network evidence.
- Produces deterministic run artifacts, finding identities, ticket manifests, and final verdicts.
- Drafts or safely files deduplicated issues to the user-selected GitHub or Azure destination.

## Team roles

| Role | Responsibility |
| --- | --- |
| Lead QA | Resolves scope and safety boundaries, assigns coverage, triages findings, controls deduplication and ticket publishing, and owns the final verdict. |
| Workflow Discovery/Mapper | Runs first when risk-triggered, mapping source-tagged prerequisites, gates, branches, terminal states, and unknowns without filing defects. |
| Functional and state explorer | Tests primary, alternate, negative, permission, transition, persistence, and cross-module behavior. |
| Regression tester | Independently checks critical baselines, adjacent risk, shared components, and fix verification. |
| UX and accessibility tester | Reviews usability, responsive behavior, keyboard and focus flow, semantics, content, and interaction consistency. |

The mapper finishes before the three test specialists begin, so it does not consume a concurrent specialist slot. Specialists return immutable evidence handoffs. Only the Lead may merge findings, make duplicate decisions, or publish tickets.

## Ticket modes

| Mode | Behavior |
| --- | --- |
| `draft` | Default. Produces provider-neutral ticket drafts without external writes. |
| `auto` | Files sequentially only after explicit authorization, an exact destination, redaction review, duplicate search, evidence gates, and a per-run creation cap. |
| `off` | Produces no ticket-formatted output and performs no tracker search or write. |

Each run uses at most one ticket provider. The user chooses GitHub Issues or Azure Boards and supplies its exact destination; the Lead never infers a provider or mirrors a finding into both systems. If both are available but neither is selected, the Lead asks which one to use before provider-specific search, formatting, or filing. Ticket authority does not include assignment, closure, comments, branches, pull requests, or unrelated tracker changes.

## Install

Clone the project, then run the installer and choose Codex, Claude, or both:

```bash
git clone https://github.com/JFusco/qa-team.git
cd qa-team
./setup.sh
```

For a repeatable non-interactive install, use one of:

```bash
./setup.sh --ide codex
./setup.sh --ide claude
./setup.sh --ide both
```

Codex is linked at `${CODEX_HOME:-$HOME/.codex}/skills/qa-team`; Claude is linked at `$HOME/.claude/skills/qa-team`. Matching links are accepted as already installed. Conflicting files, directories, broken links, or links to another checkout are never replaced, and all selected destinations are checked before any link is created. Reload the selected IDEs after installation.

The QA harness requires Python 3.10 or newer and uses only the standard library. Browser execution requires a Codex environment with subagents and an interactive browser that exposes console and network evidence. Authenticated GitHub or Azure tooling is required only for automatic ticket filing.

## Use

Invoke the skill by name and provide the target, scope, safety limits, and desired ticket mode:

```text
Use $qa-team to smoke-test checkout at https://staging.example.test
with the QA buyer account. Do not place real orders. Cover Chrome desktop
and keyboard accessibility, and use draft ticket mode.
```

The Lead asks only for unresolved facts that affect safe execution, such as authentication, expected behavior, consequential actions, or an automatic ticket destination. For an insufficiently documented complex workflow, it first runs a browser discovery mapper to learn the reachable path without treating observed behavior as an unstated requirement.

## Deterministic harness

The harness validates run records and phase transitions. It does not control the browser or publish tickets itself.

```text
safe discovery boundary -> source-tagged workflow map -> browser-qa/v2 plan
     -> role packets -> checkpointed specialist handoffs -> merge and Lead triage
     -> tracker scan (auto only) -> ticket manifest
     -> verified ticket results (auto only) -> final report
```

Each coverage case follows an ordered path through its workflow graph. Every execution records one evidence-linked result per checkpoint, so a final screen cannot stand in for untested intermediate gates, validation, branches, recovery, or persistence.

Start a run with absolute paths:

```bash
export QA_SKILL_DIR=/Users/joe.fusco/Projects/qa-team
export QA_RUN_DIR=/absolute/path/to/qa-run

python3 "$QA_SKILL_DIR/scripts/qa_harness.py" --help
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" \
  template --kind plan --run-id checkout-smoke-001 \
  --out "$QA_RUN_DIR/plan.json"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" \
  validate --kind plan --input "$QA_RUN_DIR/plan.json"
python3 "$QA_SKILL_DIR/scripts/qa_harness.py" \
  role-packets --plan "$QA_RUN_DIR/plan.json" \
  --out "$QA_RUN_DIR/role-packets.json"
```

See [the harness contract](references/harness-contract.md) for artifact schemas, phase commands, ticket gates, stable identity rules, and exit codes.

## Validate the repository

The managed wiki workflows use Node.js 24.14 or newer and the pnpm version declared in `package.json`.

```bash
corepack enable
corepack install
pnpm install --frozen-lockfile
pnpm validate
```

`pnpm validate` runs the adversarial Python harness tests, validates the skill package, and verifies wiki integrity.

## Repository layout

```text
SKILL.md                    Skill entrypoint and orchestration rules
agents/openai.yaml          Codex-facing skill metadata
references/                 Role, browser, regression, UX, and ticket guidance
scripts/qa_harness.py       Deterministic run and publishing-gate harness
scripts/test_qa_harness.py  Harness contract tests
scripts/test_setup.py       Installer isolation and collision tests
scripts/validate_skill.py   Skill structure validation
setup.sh                    Codex/Claude global-skill installer
evals/                      Workflow and trigger evaluations
wiki/                       Durable project decisions and delivery history
.github/workflows/          Wiki integrity and synchronization automation
```

## Project wiki

The repository wiki records why the project changed; current behavior remains defined by the skill, references, and harness. Start with [the wiki index](wiki/INDEX.md).
