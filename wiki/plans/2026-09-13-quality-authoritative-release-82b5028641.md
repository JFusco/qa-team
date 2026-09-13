---
status: "implemented"
executed: true
evidence: ["JFusco/qa-team#60; workflow contract tests"]
source_tool: "codex"
source: "/private/tmp/qa-team-ci-gate-plan.md"
topics: ["qa-team-architecture"]
digest: "82b5028641e963609b66571b19e87ebadba233183bb82000abfdc6dc6ecd74dd"
---

# Quality-authoritative release

1. Replace the direct `main` push trigger with a completed Quality workflow trigger.
2. Admit only successful push-triggered Quality runs on `main` and check out their exact tested commit.
3. Keep release preflight, live CMS certification, and semantic-release while removing duplicate repository verification and Chromium setup.
4. Add regression coverage for the event, conclusion, branch, SHA, and duplicate-gate guards.
5. Update the repository wiki and validate the full delivery before merge.
