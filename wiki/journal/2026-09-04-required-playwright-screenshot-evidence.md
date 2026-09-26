---
date: "2026-09-04"
topics:
  - qa-team-architecture
plans:
  - 2026-09-04-required-playwright-screenshot-evidence-contract-1c8194d859.md
issue: "https://github.com/jfusco/qa-team/issues/10"
issues: ["https://github.com/jfusco/qa-team/issues/10"]
---
# Required Playwright screenshot evidence

## What changed

The run contract advanced to `browser-qa/v5`. Screenshot-enabled QA now has one ticket-evidence path: a declarative Playwright adapter pinned to `@playwright/test` 1.62.1 and hermetic Chromium 151.0.7922.34. Interactive browsers remain available for exploration and console/network inspection, but their screenshots do not qualify for tickets.

Capture specs bind the run, coverage case, browser profile, repro spec, full tested Git SHA, allowed origins, exact viewport/DPR/locale/timezone/color scheme, expected OS, and authenticated persona storage-state path. Only allowlisted user actions and explicit locator assertions execute. Checkpoints use deterministic names, locator-only screenshots, animation suppression, and required masks; sleeps, unrestricted evaluation, full-page evidence, unsafe paths, duplicate checkpoint names, and unmatched masks fail closed.

Every successful PNG has a metadata sidecar and belongs to a sealed initial or retest capture index. The harness validates the index against the v5 plan, rereads the PNG and sidecar, checks the PNG signature and exact assertion/mask context, and recomputes the SHA-256 values during manifest generation and ticket-result recording. Specialist and retest evidence binds the index digest, checkpoint, sidecar, and image digest.

Automatic ticketing now requires screenshot capture and required attachments. New GitHub issues and Azure Bugs upload every selected screenshot; at least one provider attachment must be downloaded and match the local digest. Partial upload, unsupported attachment verification, and digest mismatch remain diagnostic but cannot finalize the ticket. Existing exact-key tickets remain read-only and qualify for reuse only when their requested metadata and digest-verified screenshot evidence already satisfy v5. Capture or attachment failure produces a retry-or-remain-blocked decision card without a file-without-evidence bypass.

Setup and CI install the frozen dependency graph and pinned Chromium, and the capture doctor verifies the runtime. The post-merge wiki reconciliation workflow also installs Chromium with `PLAYWRIGHT_BROWSERS_PATH=0`: its reconciliation branch push invokes the repository pre-push suite, which includes the adapter integration tests. Documentation, templates, evaluation fixtures, provider guidance, and harness tests now describe the v5 boundary.

## Why

Exploration screenshots can vary by browser state, viewport, timing, animation, and redaction behavior, and a local path does not prove that a tracker received the same bytes. The v5 design makes a screenshot a reproducible assertion artifact with independently checkable metadata and makes attachment verification part of ticket finalization rather than an optional afterthought.

## Evidence

- GitHub issue [JFusco/qa-team#10](https://github.com/JFusco/qa-team/issues/10) records the feature with both `enhancement` and `documentation` labels.
- Branch `codex/issue-10-required-playwright-screenshot-evidence` starts from `origin/main` commit `82ae93d19956fa64346d2950b17d0fb9c3717244`.
- `scripts/playwright_capture.mjs` implements diagnostics, declarative replay, assertion-backed locator capture, animation suppression, masks, sidecars, and sealed indexes.
- `scripts/qa_harness.py` implements v5 schema validation, local byte integrity, evidence binding, exact-key evidence reuse, remote digest checks, and blocked decision cards.
- Adapter, harness, and setup suites cover authenticated state, pinned context, failures, screenshot-free runs, retests, partial uploads, existing evidence, setup diagnostics, and digest mismatch.
- `pnpm run validate` passed the pinned browser doctor, all 140 unit/integration tests, skill validation, and wiki integrity.
- The reconciliation workflow now prepares the same local Playwright browser path before its hook-driven verification, preventing a missing-browser failure when it pushes a wiki bot branch.
- [Executed plan](../plans/2026-09-04-required-playwright-screenshot-evidence-contract-1c8194d859.md) records the requested delivery.
- [QA team architecture](../topics/qa-team-architecture.md) records the durable v5 capture and ticket-gate decisions.
