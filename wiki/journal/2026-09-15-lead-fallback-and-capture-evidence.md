---
topics: [workflow-reuse-and-effort]
plans: [2026-09-15-repair-lead-fallback-and-capture-evidence-validation-77da598378.md]
issue: "https://github.com/jfusco/qa-team/issues/74"
issues: ["https://github.com/jfusco/qa-team/issues/74"]
---

# Repair Lead fallback and capture evidence validation

[JFusco/qa-team#74](https://github.com/JFusco/qa-team/issues/74) addresses two validated tooling failures: an invalid fallback projection followed by unsupported mid-queue recovery, and capture admission that could not detect a changed checkpoint locator. The work uses branch `codex/fix-qa-fallback-capture-evidence`, created from the current `main` after the issue and its `bug` and `documentation` labels were verified.

## Decisions and implementation

- Preserve the existing fallback command and strict execution-authority boundary. A fenced Lead can retry one interrupted compiled read-only, repeat-safe, non-mutating action after fresh attachment and readiness. A small pure queue helper joins the successful specialist prefix with the Lead replacement and remaining actions; original receipts remain intact. Failed retries, unsafe actions and premature release remain blocked.
- The end-to-end regression exposed a later blocker: downstream execution changes the whole-run digest and previously invalidated an accepted Lead handoff. Keep the original digest as an audit reference, and validate current terminal identities and exact execution proof. Preserve accepted handoffs, receipts and peer digests rather than regenerating them after dependent work.
- Capture schema v2 records the exact locator in successful index entries and sidecars. Shared admission binds index to plan and sidecar to index, including initial and retest handoffs. Run schema v13 is unchanged. Old captures require recapture; no locators are inferred from historical plans.
- Capture guidance demonstrates the existing assertion action for a generic session marker and explains isolated storage-state authentication. Additional browser retries, manual outcome APIs and diagnostic lifecycle phases remain outside this change; provider navigation reliability remains tracked by [JFusco/qa-team#71](https://github.com/JFusco/qa-team/issues/71).

## Verification

Six new recovery regressions pass, including dependent scheduling, unchanged accepted Lead receipts, final merge/finalization, unsafe replay rejection and failed-final-retry protection. Capture and downstream consumer checks passed 117 tests, including four real Chromium fixture tests for locator emission and login redirects. Existing takeover, queue, contract and architecture checks also pass. Independent review found no outstanding authority or queue-progression issues; the pinned Ruff and configured mypy checks pass.

The complete `pnpm validate` gate passed all 761 tests, including browser fixtures, followed by clean skill validation and wiki integrity checks. Graphify was updated through its AST-only workflow and resolves the new queue helper and its callers.

The original application run artifacts were inspected as evidence and were not rewritten. Learning health, accepted QA outcomes and retention eligibility remain distinct.
