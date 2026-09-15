---
status: "implemented"
executed: true
evidence: ["https://github.com/JFusco/qa-team/issues/74", "scripts/tests/unit/test_lead_mid_queue_fallback.py: six passing recovery regressions", "scripts/tests/unit/test_capture_locator_binding.py and test_playwright_capture.py: passing locator and browser regressions"]
source_tool: "codex"
source: "01a0a4e7-f1a2-7f81-aeb6-17ed0c411568"
topics: ["workflow-reuse-and-effort"]
digest: "77da598378cdefecdab6c274d0f8094a4864e0103a4143698d4465bbcd23596d"
---

# Repair Lead fallback and capture evidence validation

## Summary

Fix the two confirmed P1 bugs in `qa-team`: interrupted-action recovery and capture checkpoints that no longer match the plan. Add a short authentication clarification.

Keep the work focused: reuse existing commands, receipts, ownership controls, and handoffs. Defer additional browser retries, manual-results APIs, partial-completion mechanics, and diagnostic phases. COS application code and historical run artifacts are outside this change.

## GitHub issue and branch

When executing this plan:

1. Create one issue in **`JFusco/qa-team`**:
   - **Title:** `[Bug] Repair Lead fallback and bind capture evidence to planned checkpoints`
   - **Labels:** `bug`, `documentation` — both verified existing.
   - **Priority:** P1, recorded in the body; no priority label currently exists.
   - Use the standard Summary, Context, Details, Expected Outcome, and Additional Notes sections, with sanitized reproductions and the acceptance criteria below.
   - Reference [issue #71](https://github.com/JFusco/qa-team/issues/71) as the separate browser-navigation investigation.
2. Verify the issue and labels.
3. Fetch the latest `origin/main`, fast-forward local `main`, and create **`codex/fix-qa-fallback-capture-evidence`** from it.

## Implementation

### 1. Restore safe Lead fallback

- Remove the browser execution payload from the `lead-fallback-required` projection. Preserve the strict `run-next` validator.
- Keep the existing fallback command and input fields.
- Extend takeover eligibility to interrupted compiled actions marked **read-only, repeat-safe, non-mutating**, with `mutation_outcome: not-applicable`. Preserve existing readiness fallback and mutation protections.
- Validate the original interrupted observation as recorded; a failed fill must not be rewritten as an accessibility observation.
- Require confirmed specialist revocation, a fresh Lead binding and lease, and successful Lead readiness before retrying.
- Retry the exact interrupted action once through existing execution commands, using the existing replay link and a distinct call ID derived from the appended call sequence. Continue with the next action only after that retry completes.
- Preserve earlier successful work and the original interruption. A failed retry remains unresolved.

Add **one small, pure queue-projection helper** shared by action selection, execution-start checks, queue validation, and handoff proof. It will account for Lead readiness and the linked retry without skipping or double-counting actions. It introduces no persisted cursor or new state store.

Update handoff proof to accept the verified specialist prefix followed by the Lead replacement and remaining actions. Preserve actual executor receipts and digests, with exactly one effective result per planned action and the Lead as final handoff author.

### 2. Bind capture evidence to its planned locator

- Add the exact existing `locator` object to every successful capture-index entry and its sidecar.
- Reuse the existing locator validator.
- Require index locator equality with the planned checkpoint, and sidecar locator equality with the index. Preserve existing assertion and integrity checks.
- Apply this through shared validation so initial handoffs, retests, and file validation all reject locator substitutions.

Advance only the capture schema to **`browser-qa-capture/v2`**; retain run schema `browser-qa/v13`. Update capture examples, templates, and fixtures. Existing v1 captures require recapture for authoritative evidence; do not infer or backfill their missing locators.

### 3. Clarify authentication setup

Document that structurally valid storage state does not prove authentication. Show how to use the existing assertion action against an application-specific session marker after protected navigation, while preserving planned checkpoint locators.

Keep the clarification in capture guidance; add no COS-specific authentication logic or global login-route blacklist.

## Validation and completion

Add focused regression modules rather than expanding large test files.

- **Recovery:** readiness → navigation → interrupted fill → revocation → fresh Lead readiness → fill retry → remaining actions → validated handoff → dependent scheduling → finalization.
- Assert no repeated navigation, skipped fill, duplicate retry, or fabricated Lead receipts.
- Preserve initial-readiness fallback; reject stale authority, changed actions/resources, unsafe replay, and early release.
- **Capture:** reject specific-text → `body` substitution even with recomputed digests; reject missing locators, sidecar/index differences, and v1 evidence. Accept matching meaningful visibility assertions.
- Verify rejection through both initial and retest handoffs.
- Extend the local Playwright fixture to verify locator emission and an unauthenticated redirect scenario.
- Run targeted regressions, then `pnpm validate`, including browser fixtures with localhost access.
- Update Graphify, archive the executed plan, add the required wiki journal/topic updates, and run wiki integrity checks.

Success means safe fallback completes through the normal pipeline and altered capture checkpoints cannot pass evidence admission.
