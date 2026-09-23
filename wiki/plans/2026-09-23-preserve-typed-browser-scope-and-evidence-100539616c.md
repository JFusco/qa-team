---
status: "implemented"
executed: true
evidence: ["JFusco/qa-team#86; scripts/playwright_host.mjs; scripts/qa_harness_lib/core.py; scripts/tests/browser/test_playwright_host.py"]
source_tool: "repository"
source: "/tmp/qa-team-browser-boundaries-plan.md"
topics: ["native-browser-observation", "qa-team-architecture"]
digest: "100539616cc0b8c903ea8749215ff228b3325093f6c2068b797754c4552b45a6"
---

# Preserve typed browser scope and evidence

Implement JFusco/qa-team#86 from current `origin/main`. Extend the exact-tab Playwright host fence to popup document requests before they can reach an unapproved origin. Preserve bounded console, page-error, response, and request-failure evidence across action boundaries. Return a completed explicit-absence observation for missing text and value targets so the canonical queue can record a deterministic mismatch. Add real-Chromium regressions, update the durable wiki, run the full repository gate, then deliver and merge an issue-linked pull request.
