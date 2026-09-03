---
date: "2026-09-03"
topics:
  - qa-team-architecture
plans:
  - 2026-09-03-align-qa-team-setup-and-quality-gates-with-ai-orchestration-ee1d58fb25.md
issue: "https://github.com/JFusco/qa-team/issues/4"
issues: ["https://github.com/JFusco/qa-team/issues/4"]
---
# Setup and quality parity

## What changed

The global installer now follows the ai-orchestration command structure with positional `codex` and `claude` hosts, no-argument root detection, and strict equals-style absolute home properties. It validates all runtime assets, Python and harness startup, and every destination before creating links; matching links remain idempotent, conflicts remain non-destructive, and unexpected multi-host failures roll back links created during that run.

Repository validation now has stable package aliases, a safe tracked-hook bootstrap, a pre-push verification hook, and a `Quality / quality` workflow covering pull requests, pushes to `main`, and manual runs. Installation, migration, persistent-checkout, update, uninstall, troubleshooting, and contributor guidance are documented in the README.

## Why

The original installer was safe but used a QA-specific `--ide` interface and could link an incomplete checkout. The repository also had 74 useful local tests without a GitHub workflow that ran them. Aligning the public invocation and quality lanes with ai-orchestration makes installation more predictable while retaining the stronger global-destination safety appropriate for this standalone skill.

## Evidence

- [GitHub issue #4](https://github.com/JFusco/qa-team/issues/4) records the task with verified `enhancement` and `documentation` labels.
- `pnpm install --frozen-lockfile` confirms idempotent `.githooks` activation.
- `pnpm run verify:ci` passes 106 installer, hook, and harness tests, skill validation, and wiki integrity.
- `bash -n setup.sh`, Node syntax, pre-push shell syntax, and `git diff --check` pass.
- [QA team architecture](../topics/qa-team-architecture.md) records the durable installation and quality decisions.
- [Executed plan](../plans/2026-09-03-align-qa-team-setup-and-quality-gates-with-ai-orchestration-ee1d58fb25.md) records the implemented scope.
