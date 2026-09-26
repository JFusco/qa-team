---
date: "2026-09-22"
topics:
  - qa-team-architecture
issue: "https://github.com/jfusco/qa-team/issues/83"
issues: ["https://github.com/jfusco/qa-team/issues/83"]
---
# Sol and Luna model policy

QA Team now generates and validates the current browser-qa/v14 contract with Luna High routine assignments and Sol Medium remediation. The model-policy command supplies role defaults, and model-retry validates a stopped original attempt, new identity, reason, scoped grant, budget availability, preserved evidence and usage. Runtime provenance distinguishes requested settings from observations or declarations.

The user excluded backward compatibility. Existing stored data and published Git history are not deleted. Unsupported contracts fail with the existing fresh-template guidance. QA Operations must pin a verified release before rollout; catalog availability alone is not a live QA result.

Implementation and acceptance are tracked in [JFusco/qa-team#83](https://github.com/JFusco/qa-team/issues/83), with platform integration in [JFusco/qa-operations#96](https://github.com/JFusco/qa-operations/issues/96). The full local `pnpm run verify:ci` gate passed: 781 unit, integration and browser tests, skill validation, and wiki integrity. Focused policy, routing and architecture tests passed (23 tests). Python lint and the changed module type checks passed. CMS certification enforcement remains disabled by the existing catalog; these checks do not claim a certified live CMS run. GitHub checks and the released commit must be verified before downstream pinning.
