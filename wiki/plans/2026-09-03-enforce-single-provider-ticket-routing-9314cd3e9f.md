---
status: "implemented"
executed: true
evidence: ["SKILL.md", "references/findings-and-ticketing.md", "references/harness-contract.md", "scripts/test_qa_harness.py", "evals/evals.json"]
source_tool: "repository"
source: "/private/tmp/qa-team-single-provider-plan.md"
topics: ["qa-team-architecture"]
digest: "9314cd3e9f0d4585ce59937ec430fa5ed1d9f6ad68d024e6bd08a5618d014ce5"
---

# Enforce single-provider ticket routing

## Objective

Ensure every QA run uses at most one user-selected ticket provider and never duplicates a finding across GitHub Issues and Azure Boards.

## Delivery plan

1. Make the Lead's provider-selection and no-cross-posting rules explicit in the skill and user-facing README.
2. Document the single-target invariant in the ticketing and harness contracts.
3. Add deterministic tests proving that mixed-provider and multiple-target plan shapes fail validation.
4. Add a workflow evaluation for an ambiguous request that mentions both providers.
5. Record the routing decision in the context wiki and run all validation before committing and pushing.

## Validation

- Run `pnpm validate` and the official skill validator.
- Run the context-wiki installer drift check and rebuild/check the wiki graph.
- Run `git diff --check` and verify the pushed GitHub Actions result.
