---
status: "implemented"
executed: true
evidence: ["scripts/qa_harness.py; scripts/tests/unit/test_qa_harness.py; SKILL.md; references/findings-and-ticketing.md; references/harness-contract.md"]
source_tool: "repository"
source: "/Users/joe.fusco/Projects/qa-team/.codex-plan-draft-and-discovery-closeout-hardening.md"
topics: ["qa-team-architecture"]
digest: "8b2c3df52378b9d5bb8c976679c8a71413964cb237971eadddf5e77d251730b6"
---

# Harden draft authorization and discovery cleanup closeout

## Summary

Close the final QA-report gaps found during independent verification so incomplete ticket drafts cannot solicit write authorization and workflow-discovery artifacts cannot disappear from cleanup reporting.

## Changes

- Treat unresolved target `G008` as the only non-blocking gate for a provider-neutral draft.
- Hold drafts with content, evidence, privacy, triage, or duplicate blockers and report `drafts-incomplete` with `resolve-draft-blockers` instead of a filing phrase.
- Keep the overall run incomplete while draft ticket handling remains held.
- Include discovery-phase artifacts alongside specialist artifacts in final cleanup counts and inventory.
- Keep pending or blocked discovery cleanup incomplete and surface retained discovery artifacts as residual risk.
- Add harness regression tests and update the public contract, references, evaluations, journal, and architecture topic.

## Verification

- Run the harness and full unit suites.
- Rebuild and check the wiki graph.
- Run `pnpm run verify:ci` and repository syntax/diff checks.
