---
status: "implemented"
executed: true
evidence: ["scripts/playwright_host.mjs", "scripts/tests/unit/test_companion_host_contracts.py", "/tmp/mapper-observer-focused.log"]
source_tool: "codex"
source: "/Users/joe.fusco/.codex/review-inputs/mapper-assertion-parameters-20261005/observer-correction-plan.md"
topics: ["companion-skills-and-evaluations"]
digest: "944355785af69c6b235e1a76e8877d8275381cf536a17f21b3288e41b605506c"
---

# Preserve confirmed observations at deadlines

Repair the user-authorized shared-observer prerequisite to native PR132, independently from the completed Mapper schema correction.

The text/value TimeoutError catch currently classifies an unavailable read as confirmed absence. Two hosted attempts failed the unchanged100ms companion mismatch. Controlled offline source proof establishes last-observation loss; the hosted timeout phase remains unknown.

Change only scripts/playwright_host.mjs and meaningful public host-boundary coverage in scripts/tests/unit/test_companion_host_contracts.py. After a text/value timeout, only locator.count() confirming zero matches may yield the existing absence marker. Otherwise propagate the timeout: late polling retains its previous confirmed result through the existing deadline catch, and initial unavailable reads fail closed. Count failures and non-timeout failures must propagate. Preserve genuine empty values and newly confirmed absence. Do not add wire fields, extend deadlines, replay actions, change dependencies or weaken identity, scope, authority, mutation or cleanup guards.

Permanent acceptance tests must exercise the actual host JSONL/module boundary with controlled client/clock dependencies, not extracted source or a copied polling algorithm. Cover both predicates for late and initial unavailable reads, confirmed absence and newly absent targets, genuine empty values, non-timeout/count failures and absence of action replay. Keep both existing browser test files unchanged; run their original100ms companion mismatch and missing-target cases five times in fresh owned fixtures without retries.

Preserve the three frozen Mapper source/test files, archived plans/journals, the52sealed live files and prior review/provider artifacts. Append truthful native wiki history, archive this plan against companion-skills-and-evaluations, rebuild the graph and run integrity checks.

Run focused new/Mapper checks, full pnpm run verify:ci, required release preflight/selftest, wiki and diff checks. Freeze the resulting authorized paths with actual receipts; independently recheck once using Codex Sol6.1xhigh. Hosted Quality must pass on that reviewed revision before ordinary merge and normal release. Then adopt the exact released consumer pin and complete its independent review and required local/hosted checks before merge/closure. Existing merge/release/pin authority persists; no further paid QA attempt is authorized by this source-scope approval.
