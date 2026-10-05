---
title: Extract the shared Jira skill and preserve consumers
topics: [jira-formatter-pin]
plans: [2026-10-05-jira-integration-with-ticket-context-for-human-qa-f72f8a9595.md]
issues: ['https://github.com/jfusco/qa-team/issues/134']
issue: 'https://github.com/jfusco/qa-team/issues/134'
---

# Extract the shared Jira skill and preserve consumers

The user prioritized shared-skill extraction after comparing the focused Jira plan with the context-expanded specification. The entire Phase 2 specification was already carried forward. QA Operations Phase 1 work is preserved separately; its requirement capture remains authorized.

The private [standalone repository](https://github.com/JFusco/jira-ticket-creator) was bootstrapped at `028b57323cafd36f94d434527f5e90caf17fa2c7`. All six skill files retain exact committed bytes from the specified QA Team source. Its six tests pass in an isolated checkout, and [hosted Quality](https://github.com/JFusco/jira-ticket-creator/actions/runs/37335616553) passed. Global Agent, Codex and Claude skill discovery resolves the permanent standalone checkout.

QA Team now vendors the unchanged formatter with an adjacent provenance manifest. Normal validation checks its checksum and regular-file boundary; tampering is rejected. Three self-contained tests moved upstream, while QA Team's selected-payload, native-field mapping, authorization, attachment and read-back checks remain. Installation references describe the replacement and link-before-removal ordering.

QA Operations' dedicated harness at `/Users/joe.fusco/.local/share/qa-operations/harnesses/qa-team-c299727efbbc` matches all active runtime hashes. A local worker integration check passed without browser, model or hosted calls. The current host profile's root was updated, with exact prior bytes preserved privately; saved run profiles and historical pins/archives remain unchanged. The global QA Team checkout remains unchanged pending user merge and normal release delivery.

Focused QA Team checks passed 14 cases and normal skill validation passed. The required `release:preflight`, `release:preflight:selftest` and `pnpm run verify:ci` gates passed locally, including the complete integration/browser suite. Ruff and Mypy passed. No Jira provider call, hosted migration, release, merge or live acceptance ran in this delivery.
