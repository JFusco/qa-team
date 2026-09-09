---
status: "implemented"
executed: true
evidence: ["GitHub JFusco/qa-team#34; scripts/tests/unit/test_browser_bootstrap.py"]
source_tool: "repository"
source: "/private/tmp/qa-team-issue-34-plan.md"
topics: ["qa-team-architecture"]
digest: "d766747960edf94df03d3650148e1aa7a846e6557d4e7a45bc0d1e7749791997"
---

# QA Team Safe Browser Bootstrap and Lead-Owned Fallback

## Goal

Fix GitHub issue 34 by proving live specialist handoff/resume capability before browser allocation, bounding allocation and cleanup, rejecting expired bindings before orchestration, and recording a truthful Lead-owned degraded execution mode when the runtime cannot resume specialist browser turns.

## Delivery

- Add a sealed pre-orchestration browser bootstrap decision and CLI command.
- Allow at most one direct target allocation per specialist and forbid about:blank retry loops.
- Require cleanup and evidence for failed, timed-out, expired, or unresumable allocations.
- Route browser claims and evidence to a Lead-only lineage when coordination is unavailable.
- Keep legacy sealed non-extension orchestration artifacts readable.
- Add focused tests, documentation, wiki history, and full validation.
