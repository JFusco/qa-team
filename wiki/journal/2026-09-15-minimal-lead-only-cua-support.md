---
slug: minimal-lead-only-cua-support
topics: [qa-team-architecture]
plans: [2026-09-15-minimal-lead-only-cua-support-d784d914db.md]
---
# Minimal Lead-only CUA support

[JFusco/qa-team#77](https://github.com/JFusco/qa-team/issues/77) tracks the case where CUA controls a real browser tab but cannot supply a durable specialist binding. The branch starts from `origin/main` at `b9cbfa5`.

Fresh reserved Lead assignments with `parallel_browser_execution: off` now enter the normal claim handshake without a durable binding. A small eligibility module excludes prior bindings, live specialist allocations, and specialist/takeover history. Claim activation and release remain atomic lane transitions; execution still requires the existing exact-tab attachment lease and canonical queue. No modes, schemas, adapter framework, or migration were added. `auto`, bound execution, and specialist takeover retain their existing behavior.

## Verification

- Unit, integration, and browser suites passed, along with Ruff, mypy, and skill validation. Focused coverage checks stale/missing/mismatched leases, repeated claims, early release, and preservation of the binding paths.
- The real Playwright regression now executes two Lead assignments serially on one tab and verifies release precedes the next claim.
- A real CUA Chrome smoke run completed two read-only fixture cases using six browser calls and two attachment leases, with zero durable bindings. Both handoffs were accepted; the final report has `product_verdict: pass`, `completion_status: complete`, and `qa_orchestration_status: complete`.
- Local evidence: `.qa/lead-cua-smoke/workspace/.qa/runs/lead-cua-77-live/report.json`, digest `sha256:7440b16137c898e96e1722a89db091ceb25b202b142407b4ca2db15befb4c714`. Raw CUA observations and immutable lease/call/handoff receipts remain in that run directory. It is ignored run data, not committed product evidence.
- Console inspection recorded an extension-owned `No Listener` error as baseline, with its source and occurrence counts in the handoffs. The fixture was static HTML with no scripts. Screenshot capture was off, and this bounded read-only charter did not require network evidence. The fixture tab was closed and its local HTTP server stopped.

This verifies the harness compatibility fix, not Page Type remediation or retroactive acceptance of earlier manual reports. Future CUA runs must select the Lead-only setting and supply fresh evidence normally.
