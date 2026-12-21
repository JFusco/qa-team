---
title: Add the real Codex in-app browser identity
topics: [companion-skills-and-evaluations]
issue: 'https://github.com/jfusco/qa-team/issues/150'
issues: ['https://github.com/jfusco/qa-team/issues/150']
---

# Add the real Codex in-app browser identity

The official Codex in-app adapter exposes a session UUID and provider tab IDs, but no extension instance, profile name or CDP endpoint. QA Team previously refused those complete observed coordinates. The resource validator now accepts a separate `iab` identity containing only the canonical adapter-reported `codex_session_id`. In-app resources require a provider tab ID. The existing extension/CDP paths retain their shapes and serialization coordinates.

The identity change stays in the resource owner. The attachment validator also accepts the in-app adapter's read-only `dom-snapshot` probe; unreadable or mutating probes are refused, and Chrome/CDP retain their accessibility-tree requirement. Bootstrap, claims, aliases, leases, origin guards, completion and handoff validation keep their existing authority. Mixed, incomplete, noncanonical and substituted identities remain invalid. No browser executor, evidence waiver, schema bump, runtime pin upgrade or history migration is introduced.

Validation includes in-app public CLI initialization, alias binding, mismatched-session refusal without state changes, claims and attachment leases, duplicate-coordinate fencing and the existing Chrome/CDP regressions. QA Operations' `node --import tsx scripts/verify-runtime.mjs` passes its existing vendored runtime and worker rejection checks without modifying its checkout or pins. Live product acceptance is recorded in the private Prototype/COS QA return artifacts and remains separate from these harness checks.

Live Lead execution exposed a distinct lease boundary: a valid receipt could expire before the declared call timeout. The attachment owner now decides whether the full timeout fits. Run-next requests an append-only renewal before start when it does not; the call producer refuses a direct insufficient-time start without opening a sidecar. Public CLI coverage proves both the renewal projection and unchanged state on refusal. This does not retry or rewrite previously interrupted native mutations. Tracked by [QA Team issue150](https://github.com/JFusco/qa-team/issues/150).
