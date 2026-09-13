---
status: "implemented"
executed: true
evidence: ["scripts/tests/browser/test_playwright_host.py: full lifecycle regression failed with exit 3 before the fix; all seven real browser tests pass afterward"]
source_tool: "repository"
source: "/private/tmp/qa-native-host-lifecycle-plan.md"
topics: ["native-browser-observation"]
digest: "50d290186c82953c3950a16de1a5f9f1529866f38543785f3523fcf5997ee628"
---

# Return the native browser lane release

Fix execute-browser-queue requesting an already completed assignment after it has confirmed browser release. Emit an explicit released response immediately after the native release-confirm command succeeds; do not request or replay another action for that finished lane.

Add a full real Chromium lifecycle regression using authored synthetic inputs and native init/plan/bootstrap/claims/call/revocation/release commands. Assert the successful status, exact observed call count, paired before/after receipts, completed lane, and absence of an active binding or open call. Preserve all native authority guards and document the live discovery in QA Operations.
