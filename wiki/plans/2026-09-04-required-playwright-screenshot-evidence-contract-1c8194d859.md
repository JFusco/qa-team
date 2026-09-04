---
status: "implemented"
executed: true
evidence: ["GitHub JFusco/qa-team#10; branch codex/issue-10-required-playwright-screenshot-evidence; scripts/playwright_capture.mjs; scripts/qa_harness.py; adapter, harness, and setup tests"]
source_tool: "repository"
source: "/private/tmp/required-playwright-screenshot-evidence-contract.md"
topics: ["qa-team-architecture"]
digest: "1c8194d859828b9e75e9b3b2e06b6a3e6caf194e3677a3820e173d5772e2fe22"
---

# Required Playwright Screenshot Evidence Contract

## Summary

Upgrade the QA contract to `browser-qa/v5`, making Playwright the mandatory evidence-capture adapter whenever a QA run requires screenshots. Interactive browsers remain available for exploration, but only assertion-backed Playwright locator captures qualify as ticket evidence.

A new ticket cannot be finalized until at least one screenshot has passed local integrity checks and its provider attachment has been verified. Capture failures leave the finding blocked and produce a decision card.

## Contract and Adapter Changes

- Pin `@playwright/test` at `1.62.1` and install its hermetic Chromium build through setup and CI.
- Add `scripts/playwright_capture.mjs` with:
  - `doctor --json` for dependency/browser diagnostics.
  - `run --spec <path> --output-dir <path>` for declarative capture execution.
- Require pinned context configuration: Chromium version, viewport, DPR, locale, timezone, color scheme, and authenticated persona storage-state path. Record persona identity but never authentication secrets.
- Add required `contract.capture` fields for screenshot-enabled runs:
  - browser/context configuration;
  - tested Git SHA;
  - fixed repro actions and explicit readiness assertions;
  - named checkpoints with subject locator, assertion, masks, and output filename.
- Reject arbitrary sleeps, unrestricted script evaluation, duplicate checkpoint names, unsafe paths, full-page ticket evidence, and screenshots not tied to a successful assertion.
- Disable animations and transitions before capture. Apply configured locator masks/redactions to sensitive fields.
- Support filenames such as:
  - `01-repro-start.png`
  - `02-observed-bug.png`
  - `03-console-or-network-evidence.png`
  - `04-retest-passed.png`
- Console and network data remain structured artifacts; the third PNG is permitted only when that evidence is rendered in an asserted page locator.
- Write `<checkpoint>.png.json` beside every successful image with URL, Playwright/package and browser versions, OS, viewport, DPR, locale, timezone, color scheme, persona ID, run ID, UTC timestamp, Git SHA, and SHA-256 digest.
- Generate capture indexes for initial testing and retesting, recording successful and failed checkpoints and binding each finding to its qualifying evidence.

## Ticket and Failure Gates

- Add a v5 gate that requires at least one PNG whose sidecar validates and whose SHA-256 matches the actual file.
- For new GitHub issues and Azure Bugs:
  - upload every qualifying screenshot selected for the finding;
  - verify at least one remote attachment by downloading it and matching its digest;
  - record its provider URL/identifier, filename, and digest before marking the ticket finalized.
- A provider path without attachment and verification support is blocked.
- Existing exact-key tickets remain read-only: they may be reused only when the existing evidence and requested metadata already satisfy the contract.
- Partial uploads do not qualify. Preserve their results for diagnosis, but leave the finding unfiled.
- Capture, redaction, integrity, or attachment failures produce a decision card offering:
  - retry the failed capture or attachment stage;
  - keep the finding blocked and unfiled.
- Do not offer a “file without evidence” bypass.

## GitHub Issue and Branch Delivery

1. Restore GitHub access interactively with `gh auth login -h github.com`, then verify authentication, repository visibility, issue support, and the default branch for `JFusco/qa-team`.
2. Validate that the exact labels `enhancement` and `documentation` exist. If either is absent, do not invent or omit a label; stop with the available-label list for a replacement decision.
3. Search for an existing issue with the exact title and body. Reuse only one unambiguous open match that already has both labels; otherwise stop on closed, ambiguous, or metadata-incomplete matches.
4. If no match exists, create and verify the issue `[Feature] Require Playwright screenshot evidence for QA tickets` with labels `enhancement` and `documentation` and the specified five-heading body.
5. After the issue is verified, fetch `origin/main`, require a clean worktree, and create the local branch `codex/issue-<issue-number>-required-playwright-screenshot-evidence`.
6. Do not create the branch if authentication, label validation, duplicate resolution, or issue creation fails. Do not overwrite an existing branch with that name.
7. Do not push, commit, or open a pull request.

## Test Plan

- Adapter integration tests cover pinned context metadata, authenticated storage state, explicit readiness, animation suppression, masking, locator-only screenshots, deterministic names, PNG validity, sidecars, hashes, and expected capture failures.
- Harness tests cover v5 validation, screenshot-required versus screenshot-free runs, finding-to-evidence binding, retest evidence, partial uploads, remote digest verification, exact-key reuse, and blocked decision cards.
- Setup and CI tests verify Playwright and Chromium installation and fail clearly when the pinned browser is unavailable.
- Update documentation, examples, evaluation fixtures, and all version assertions from v4 to v5.
- After implementation, archive the executed plan, update the architecture topic and journal, rebuild the wiki graph, and run the wiki consistency check.

## Assumptions and Defaults

- `browser-qa/v5` replaces v4 for newly generated runs; no non-Playwright screenshot fallback is retained.
- GitHub authentication currently needs repair and will use the selected interactive login flow.
- The issue is created before the branch so its number is part of the branch name.
- The branch is based on the then-current `origin/main`, not today's cached local commit.
