---
date: "2026-09-03"
topics:
  - qa-team-architecture
plans:
  - 2026-09-03-add-repository-readme-and-repair-corepack-ci-334dceffb8.md
---
# README and Corepack CI fix

## What changed

The repository now has a public README covering the QA team's capabilities, role boundaries, ticket modes, installation, invocation, deterministic harness lifecycle, validation commands, and project layout.

A minimal private Node package now declares pnpm 10.33.0 and Node 24.14.0 or newer, commits a frozen lockfile, and exposes test, skill-validation, and wiki-integrity commands. This supplies the project contract expected by all three canonical context-wiki workflows.

## Why

The initial delivery contained the complete skill but no human-facing repository entrypoint. It also installed checksum-managed wiki workflows whose Corepack step requires a root package manifest with a declared package manager. Without that manifest, `corepack install` stopped before any repository check ran; without a lockfile and `wiki:check` script, later workflow steps would also have failed.

The workflows remain unchanged so the context-wiki installer can continue verifying them byte-for-byte. The package layer is intentionally minimal and adds no JavaScript runtime dependency to the Python QA harness.

## Evidence

- `corepack install` resolves the repository's declared pnpm release.
- `pnpm install --frozen-lockfile` accepts the committed lockfile.
- `pnpm validate` runs the harness tests, skill validator, and wiki integrity check.
- The official skill validator and context-wiki installer dry-run verify package and managed-workflow integrity.
- [QA team architecture](../topics/qa-team-architecture.md) records the durable packaging decision.
- [Executed repair plan](../plans/2026-09-03-add-repository-readme-and-repair-corepack-ci-334dceffb8.md) records the implemented scope.
