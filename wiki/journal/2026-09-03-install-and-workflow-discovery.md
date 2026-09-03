---
date: "2026-09-03"
topics:
  - qa-team-architecture
plans:
  - 2026-09-03-installable-qa-skill-with-workflow-discovery-6c7d217799.md
issue: "https://github.com/jfusco/qa-team/issues/1"
issues: ["https://github.com/jfusco/qa-team/issues/1"]
---
# Installable skill and workflow discovery

## What changed

The repository now has an idempotent `setup.sh` that installs the checkout as a global Codex skill, Claude skill, or both. It supports an interactive chooser and `--ide` automation, resolves paths containing spaces, honors `CODEX_HOME`, and preflights all selected destinations before refusing any conflicting target without replacement.

The QA lifecycle now uses a risk-triggered Workflow Discovery/Mapper before the three test specialists when a flow is undocumented, gated, branching, stateful, form-based, or multi-step. The strict `browser-qa/v2` plan stores source-tagged workflow graphs. Coverage rows select ordered graph-valid checkpoints, executions return one evidence-linked result for every checkpoint, and final reports expose checkpoint totals and gaps. Unknown expectations remain product decisions and are held from ticket publishing.

## Why

Manual installation made the skill unnecessarily hard to share across coding agents. More importantly, a final workflow screen did not prove that every prerequisite, conditional gate, intermediate state, recovery path, or persistence boundary had actually been exercised. Sequential discovery separates learning the path from judging it, while the v2 contract makes partial workflow coverage visible and machine-checkable.

## Evidence

- [GitHub issue #1](https://github.com/JFusco/qa-team/issues/1) records the feature and its verified `enhancement` and `documentation` labels.
- `bash -n setup.sh` passes.
- `pnpm validate` passes 74 installer and harness tests, skill validation, and wiki integrity.
- The skill-creator quick validator reports `Skill is valid!`.
- [QA team architecture](../topics/qa-team-architecture.md) records the durable discovery, checkpoint, and installation decisions.
- [Executed plan](../plans/2026-09-03-installable-qa-skill-with-workflow-discovery-6c7d217799.md) records the implemented scope.
