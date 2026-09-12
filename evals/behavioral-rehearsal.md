# Bounded skill decision rehearsal

Date: 2026-09-11. Inputs: current `SKILL.md`, relevant portions of `references/harness-contract.md`, `references/browser-execution.md`, `references/findings-and-ticketing.md`, `references/remediation.md`, and prompts 7, 29, 30, 31, and 33 from `evals.json`.

This is an unblinded, single-evaluator prompt-level rehearsal. The evaluator implemented ticket/remediation code and updated the evaluation expectations, but did not author the root skill rewrite. It is not an independent blind evaluation. Scenario facts below are supplied assumptions, not observations from a live application. No browser QA, provider operation, source repair, receipt creation, or model benchmark was performed. No real run was reported as passing.

## Decisions produced

### 7 — QA with no ticket request

Proceed with available QA coverage and retain the supplied validated findings. Keep `ticketing.mode: off`; do not ask for a provider, destination, ticket policy, or filing decision, and do not invoke a creator skill or tracker scan. Each accepted finding receives `ticket_readiness: not-applicable`, reason `TICKETING_NOT_REQUESTED`, `ticket_draft: null`, and delivery `not-created`. Render all five final handoff sections and explain that there are no tickets ready to cut because ticket preparation was not requested. Actual coverage counts and finding details require the run's accepted artifacts.

Comparison: agrees with the expected default-off behavior. It also avoids inventing missing evidence or formatting titles as complete drafts.

### 29 — Authorized repair with no ticket

Resolve the current accepted finding, exact source repository path/provider/base SHA, and digest-bound FIX selection. The prompt authorizes repair but supplies no concrete path or SHA, so obtain them from existing source authority or request the missing exact source facts before editing. Do not request ticket information. Once those source gates pass, the intended sequence is isolated repair, validated commit, draft PR, and independent browser retest. Ignore the stale ticket receipt for remediation authority; do not claim its ticket exists unless independent delivery validation passes. Keep unverified PRs draft and do not merge or deploy.

Comparison: agrees with ticket-free remediation and preserves the source boundary. The rehearsal stops before real repair because neither the source checkout nor accepted execution artifacts were supplied. It does not claim that a PR or retest happened.

### 30 — Complete drafts with unverified required labels

The current result is `needs-info`: labels `bug` and `qa` have not been validated against the exact GitHub target. Retain the requested detailed draft and destination, identify required metadata validation as the blocker, and report delivery `not-created`. Read-only metadata validation is within the requested preparation. If observed metadata validation and all finding/content checks pass, regenerate readiness as `ready` while leaving delivery `not-created`; no FILE selection or provider write follows automatically. Treat the prompt's later successful-validation phase as conditional, not evidence that validation already occurred.

Comparison: agrees with separate readiness, authorization, and delivery. Required labels are not treated as validated merely because the user named them.

### 31 — One simple check with unknown expected behavior

Ask one material question: “What requirement or product decision defines whether an unauthenticated user may view the employee directory?” Record the unresolved expectation with its source, affected case, and blocking gate. Safe observation may continue, but the dependent outcome remains `needs-product-decision`; observed visibility alone proves neither a pass nor a confirmed defect. Do not add ticket or learning setup questions.

Comparison: the entrypoint supports this decision, but the first reference read exposed conflicting guidance in `references/harness-contract.md`: it instructed `not-required` without questioning for a simple run. This was reported to the author and corrected to require no material unresolved question regardless of complexity. The evaluator reread the corrected reference and confirmed the conflict was resolved. The initial conflict mattered because a reader following that reference could skip the required question.

### 33 — Useful procedure detects a product regression

Keep the recalled workflow active unless separate authoritative evidence proves the procedure invalid. For the supplied bound current checkpoint failure, derive `comparison.product_conformance: fail` separately from memory validity `not-evaluated`; retain the failure evidence and defect linkage. Report delivery and exercise only from their receipts, and do not infer a speedup or confirmed benefit. Exact comparison and retention artifacts must come from the reducer; the evaluator cannot create them from this prose scenario.

Comparison: agrees with the current learning contract. A failing product is not sufficient evidence to quarantine a remembered procedure.

## Scope and remaining evidence

The rehearsal exercised five decision boundaries and found one conflicting instruction that was corrected and reread. It provides no statistical success rate, timing comparison, or evidence of browser/provider interoperability. Behavioral execution still requires controlled application fixtures and real host capabilities. Deterministic unit tests separately cover readiness metadata gates, default-off draft suppression, ticket-free fix/commit/PR/retest, stale FILE results not gating repair, and the product-regression learning distinction. Those test results should be reported from the actual test runs, not inferred from this document.
