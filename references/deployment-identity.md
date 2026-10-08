# Attribute QA to the observed deployment

New runs use `browser-qa/v17`. Intake and plan targets carry the same `deployment_identity`; the final report preserves that observation. Capture v3 indexes and sidecars bind the identical observation. Changing its identity or timestamp invalidates that capture binding.

Every identity uses `qa-deployment-identity/v1`, its exact target URL and an RFC3339 `observed_at` with timezone. Set `status` to `unverified` when no reliable identifier is available. This variant has no identifier, type or source fields, and the target's `git_sha` is null. Templates require an actual observation time before validation.

For `verified` identity, supply `identifier_type` (`git-sha` or `build-id`), `value` and the observation `source`. A Git identity requires a full lowercase commit SHA; the all-zero placeholder is rejected. An opaque build ID is bounded to 256 characters and never populates `git_sha`. The target's `build_ref` remains a descriptive label and cannot establish deployment identity.

The host owns fresh observation and trust in its source. A valid native document establishes consistent attribution; it does not independently prove what a remote server deployed. User labels, source checkouts, model assertions and source content cannot grant execution authority. When no identifier is available, present **Deployed version unverified**. Do not claim deployment drift detection between observations or on an unidentified deployment.

## Read preserved v16 evidence

Start a separate validation process with `QA_HARNESS_READ_SCHEMA=browser-qa/v16`. This finite read dialect binds the preserved QA Team 6.0.1 runtime version, full-SHA target and capture v2 validators. It never adds missing fields, modifies seals or upgrades historical evidence. A record sealed by another runtime version is refused; normal execution still uses the installed package version.

```sh
QA_HARNESS_READ_SCHEMA=browser-qa/v16 \
  python3 -B scripts/qa_harness.py validate \
  --kind plan --input /absolute/archive/plan.json
```

Trusted integrations can use the same process environment for native pure report reconstruction and learning validation. Restrict that process to read operations. The native CLI refuses commands other than validation without receipt output; shared writes, browser execution and capture also refuse historical mode. Normal execution always uses the current schema and rejects v16 plans. Unsupported historical schemas fail before validation.

Run historical learning review through the integration's explicit authorization flow. Historical validation does not authorize new browser work, catalog changes, provider writes or current-request approval.
