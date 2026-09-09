---
date: "2026-09-09"
topics:
  - qa-team-architecture
plans:
  - 2026-09-09-qa-team-cross-agent-browser-identity-and-lead-fallback-45bd0b9db0.md
issue: "https://github.com/jfusco/qa-team/issues/31"
issues: ["https://github.com/jfusco/qa-team/issues/31"]
---
# Cross-agent browser identity and Lead fallback

## What changed

Extension-backed browser resources now carry a stable browser-family, profile, extension-instance, and provider-tab identity while recording each executor's numeric CUA browser ID only as a session-local alias. The new `browser-alias-bind` command validates and appends an agent's exact observation, permits byte-stable exact retries, and rejects a different browser instance, missing tab, or changed alias.

The new `browser-lead-fallback` command closes the previously stranded transition in one validation boundary. It seals the open specialist readiness interruption against its immutable before-sidecar, confirms specialist termination, revokes the old claim, increments the lease, creates the Lead claim handshake, and persists a fresh Lead readiness before-sidecar. The failed specialist result remains historical evidence and is never relabeled as product evidence.

## Why

[JFusco/qa-team#31](https://github.com/JFusco/qa-team/issues/31) showed that two isolated agent sessions can assign browser IDs `2` and `1` to the same Chrome profile, extension instance, and tab. Treating those aliases as portable stranded valid delegation. The existing recovery validator then correctly required Lead fallback but exposed no producer capable of creating the required fenced transition without first persisting an invalid intermediate state.

## Evidence

- [Executed cross-agent identity plan](../plans/2026-09-09-qa-team-cross-agent-browser-identity-and-lead-fallback-45bd0b9db0.md)
- [QA Team architecture](../topics/qa-team-architecture.md)
- Focused cross-agent identity tests: 4 passed
- Focused orchestration regression suite: 40 passed
- Full unit suite: 364 tests passed
- Skill validation passed with no errors or warnings; setup validation passed all 36 tests
