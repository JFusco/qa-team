---
status: "partial"
executed: true
evidence: ["https://github.com/JFusco/qa-team/issues/147; scripts/tests/integration/test_archival_version.py: 3 focused regressions pass; full native gate pending"]
source_tool: "repository"
source: "/Users/joe.fusco/.codex/review-inputs/qa-requests-archival-version-147.md"
topics: ["deployment-identity"]
digest: "8ffa00ca4d8656bea89f53f9e64826e0dca496b62452f7106d9a5f91ce23ff95"
---

# Preserve QA Team archival runtime identity

Issue: https://github.com/JFusco/qa-team/issues/147

Bind the explicitly admitted read-only `browser-qa/v16` dialect to QA Team
6.0.1 alongside its existing schema and capture-version bindings. Normal
execution continues to read the installed package version. Neither artifact
content nor an additional version override may select execution authority.

Add a regression that generates controlled local report and learning artifacts
using the exact hash-verified 6.0.1 source archive, then reconstructs them with
the newer reader. Preserve original seals and every workspace file byte.
Reject a separately resealed mismatched-version fixture and retain current-mode,
unsupported-schema, execution and write denials.

Record the rationale and evidence in the deployment-identity wiki topic and a
dated journal. Run the native full gate, Python static checks, release-policy
preflight and self-tests. Open and verify an issue-linked PR, then stop for
separate user merge authorization. Release versioning remains automatic.
