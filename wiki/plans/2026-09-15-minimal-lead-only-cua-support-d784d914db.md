---
status: "implemented"
executed: true
evidence: ["https://github.com/JFusco/qa-team/issues/77", "scripts/tests/unit/test_lead_cua_execution.py", ".qa/lead-cua-smoke/workspace/.qa/runs/lead-cua-77-live/report.json"]
source_tool: "codex"
source: "Codex Minimal Lead-only CUA support, with authorized Git delivery follow-up"
topics: ["qa-team-architecture"]
digest: "d784d914db8a7fd393f3f10f2a5c614b34602e72ecc60f2110f8febfa740abf5"
---

# Minimal Lead-only CUA support

## Branch and GitHub Issue

- Create an issue in `JFusco/qa-team` titled **[Bug] Support Lead-only CUA runs without durable browser bindings**, checking first for an exact duplicate.
- Apply the existing `bug` and `documentation` labels and verify them after creation.
- Use the github-issue-creator template: Summary, Context, Details, Expected Outcome, Additional Notes. Include the reported blocker, implementation scope, and acceptance tests below.
- Use the existing JFusco keychain login; the environment token cannot access this repository.
- Fetch `origin/main` and create `fix/minimal-lead-only-cua-support` from that tip. Preserve unrelated work and record the issue URL with the implementation.

## Summary

Allow a fresh, serialized Lead run to use CUA’s live-tab evidence without a durable browser binding. Reuse `parallel_browser_execution: off`, existing claims, and five-minute attachment leases. No new mode, schema, adapter framework, or migration.

## Changes

- Add one small, shared eligibility check: parallel execution is off, the lane is reserved for the Lead, and the assignment has no prior binding, claim, or execution history.
- For eligible assignments, let `run-next` request the normal claim handshake instead of a binding attestation. Activate the lane atomically when that claim starts.
- Require a validated attachment lease before browser execution. Preserve exact browser/tab identity, executor, packet, allowed-origin, expiry, and evidence checks.
- Allow an eligible unbound Lead lane to complete the existing release handshake once its queue is complete and no call remains open.
- Keep specialist execution, takeover, and already-bound runs on their existing binding/revocation paths.
- Document the CUA sequence and report completed runs as harness-validated, Lead-executed QA. Existing evidence requirements still determine acceptance.

Keep eligibility logic separate from reducer routing and claim transitions. Extend existing modules narrowly; add focused regression tests. Avoid monolithic files and unrelated refactors.

## Verification

- Exercise bootstrap → reservation → claim → attachment lease → execution → release → accepted handoff through the CLI.
- Verify two Lead assignments execute serially and reporting attributes work to the Lead.
- Reject missing, expired, replayed, wrong-tab, wrong-executor, and wrong-packet evidence.
- Reject early release, unresolved calls, specialist bypass, and specialist takeover through this path.
- Run existing binding, lease, scheduler, takeover, reducer, and Playwright-host regression suites.
- Complete a real CUA smoke run against a disposable local fixture; verify saved receipts and accepted results.

## Defaults and Delivery

- CUA instructions select `parallel_browser_execution: off`; `auto` retains existing behavior.
- After handle loss, obtain fresh exact-tab evidence and renew the lease. Never automatically replay an uncertain mutation.
- Preserve existing artifacts; do not retroactively certify the earlier manual report.
- Update browser guidance, archive the executed plan with the issue reference, and run required Graphify and wiki checks.
- User follow-up authorized committing and pushing the implementation, opening a PR, merging once green, then switching back to main and pulling it up to date.
