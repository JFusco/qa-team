---
status: "implemented"
executed: true
evidence: ["README.md", "package.json", "pnpm-lock.yaml", "Corepack and repository validation"]
source_tool: "repository"
source: "/private/tmp/qa-team-readme-ci-plan.md"
topics: ["qa-team-architecture"]
digest: "334dceffb810fcbe9484ec6ad4757e62c251c89efbbf6a8c51bb3bd36721ca63"
---

# Add repository README and repair Corepack CI

## Objective

Add a useful public landing page for the QA team skill and repair the canonical wiki workflows without changing their managed definitions.

## Delivery plan

1. Add a root README that explains capabilities, roles, ticket-safety modes, installation, invocation, deterministic harness use, validation, and repository navigation.
2. Add minimal Node package metadata declaring the pnpm and Node versions expected by the canonical wiki workflows.
3. Commit a frozen pnpm lockfile and expose deterministic test, skill-validation, and wiki-integrity scripts.
4. Record the packaging decision in the project wiki and regenerate the graph.
5. Reproduce the Corepack and frozen-install path locally, run all repository and skill checks, then commit and push the repair.

## Validation

- Run `corepack install` from the repository root.
- Run `pnpm install --frozen-lockfile` and `pnpm validate`.
- Run the official skill validator and the repository wiki installer drift check.
- Run `git diff --check`, verify the installed symlink, and verify the pushed branch and CI result.
