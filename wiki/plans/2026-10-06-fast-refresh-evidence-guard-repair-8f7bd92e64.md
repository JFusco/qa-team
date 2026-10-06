---
status: "implemented"
executed: true
evidence: ["JFusco/qa-team#141; scripts/qa_harness_lib/orchestration/host_executor.py; scripts/tests/unit/test_companion_host_contracts.py; scripts/tests/browser/test_playwright_host.py"]
source_tool: "repository"
source: "/Users/joe.fusco/.codex/review-inputs/mapper-source-citations-20261006/native-host-repair-plan-v1.md"
topics: ["companion-skills-and-evaluations"]
digest: "8f7bd92e649b9bc75a0e8fab9cbb16a211d5360c095225c8b8164abcc7bdd897"
---

# Fast Refresh evidence guard repair

The shipped v6.0.0 persistence guard rejects ordinary `[Fast Refresh] rebuilding` and `[Fast Refresh] done in 123ms` plaintext console statuses as malformed JSON. A local source fixture proves both false positives, and installed Next.js 16.3.2 source emits these exact formats. The live policy click stopped at the same guard boundary, but its rejected in-memory observation was not persisted; the exact live trigger remains unconfirmed.

Use a separate issue-linked QA Team delivery from updated main. Keep the two Fast Refresh status formats narrowly full-matched, alongside the existing exact HMR exemption. Do not allow arbitrary bracket-prefixed strings, status extensions, serialized credential keys, malformed escaped-key payloads, or credential-bearing parent fields. Retain the separate secret-pattern check and conservative depth limit.

Extend the existing public native queue boundary table for safe status persistence/completion and hostile denial with no evidence persistence. Extend the existing real Chromium queue fixture to emit all three safe development statuses, proving transport and normal queue completion retain the statuses while preserving its absent-text mismatch and teardown semantics. These levels cover distinct persistence and actual browser transport failures; do not add helper-only mirror tests. Run the affected suites, required release preflight/selftest and unchanged full gate. Repeat the changed browser scenario five times with retries off. Use Codex Sol 6.1 xhigh for independent implementation review; address findings, then normal commit/push/PR with hooks enabled. Stop at an open verified PR; no merge, release, consumer pin, or new paid run is authorized by this plan.

Preserve all historical and current native evidence, application cases revision 5, drafts, stashes, shared private configuration, and generation-6 catalog. Do not modify the cancelled attempt or use this fixture to claim live QA passed. Native whole-run cleanup remains pending despite confirmed owned-resource cleanup.

The separate navigation acceptance gap requires explicit per-case fresh trusted intake constraints and a review gate before control-plane setup. Do not add pilot-specific click requirements to the generic Mapper validator or alter legitimate direct-entry workflows.
