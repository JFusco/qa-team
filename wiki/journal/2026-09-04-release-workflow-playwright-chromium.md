---
date: "2026-09-04"
topics:
  - qa-team-architecture
---
# Release workflow installs pinned Chromium

## What changed

The main-branch `Release / release` workflow now sets `PLAYWRIGHT_BROWSERS_PATH=0` and installs the pinned Chromium build after the frozen dependency install, matching `Quality / quality` and `Sync context wiki`. Full `verify:ci` still runs the capture doctor, so the release job can launch the hermetic browser instead of failing on a missing executable.

## Why

The first eligible main merge ran release-policy preflight successfully, then `pnpm run verify:ci` failed in `capture:doctor` with `CAPTURE_INTERNAL_ERROR` because Playwright could not find `chrome-headless-shell`. Quality already installed that browser; Release did not, so a green quality check on main was not enough for semantic-release to run.

## Evidence

- `.github/workflows/release.yml` now installs Chromium with the same local browser path used by Quality and wiki reconciliation.
- `scripts/tests/unit/test_delivery_gates.py` requires that install to precede release preflight and `verify:ci`.
- [QA team architecture](../topics/qa-team-architecture.md) records the durable release-gate order.
