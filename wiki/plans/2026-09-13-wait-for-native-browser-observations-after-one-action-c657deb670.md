---
status: "implemented"
executed: true
evidence: ["scripts/playwright_host.mjs; scripts/tests/browser/test_playwright_host.py: six real browser regressions pass, navigation regression failed before the fix"]
source_tool: "repository"
source: "/private/tmp/qa-team-native-host-plan.md"
topics: ["native-browser-observation"]
digest: "c657deb6701cbd9dd618f469ff3248bcac4fc52343433c6c36a45dda8b71af54"
---

# Wait for native browser observations after one action

Fix the real QA Operations native run failure where a Next.js navigation click returned before the destination URL settled. Execute each typed action once, then poll only its read-only predicate within the original operation deadline. Preserve exact target/origin checks, collect real evidence throughout the wait, and return the last observed mismatch when the expectation does not arrive.

Add real Chromium regressions for delayed client navigation with an exact-once click counter and bounded unmet expectations. Preserve the pinned native receipt and ownership implementations. Document the live reproduction and validation, refresh the code graph, and provide a reviewable runtime commit for the QA Operations integration.
