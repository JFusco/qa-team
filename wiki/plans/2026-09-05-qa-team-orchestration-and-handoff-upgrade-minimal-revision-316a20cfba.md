---
status: "implemented"
executed: true
evidence: ["pnpm run test:unit: 342 tests passed; focused upgrade suite: 186 tests passed; pnpm run validate:skill passed; pnpm run check:setup: 36 tests passed; pnpm run cms:catalog passed; pnpm run capture:doctor passed"]
source_tool: "repository"
source: "/private/tmp/qa-team-v9-orchestration-plan.md"
topics: ["qa-team-architecture"]
digest: "316a20cfba9c87554989ea327015ec5f43f9974ab79daa95035d0fa8317a6ab5"
---

# QA Team Orchestration and Handoff Upgrade — Minimal Revision

## Objective

Upgrade the QA Team skill and deterministic harness so browser ownership, recovery, evidence, handoff validation, network findings, screenshots, and developer ticket selection remain explicit, bounded, and easy to continue.

## Implemented scope

- Keep new artifacts under version-neutral `.qa/references/<reference-set-id>/` and `.qa/runs/<run-id>/` paths, with schema and skill versions inside sealed artifacts.
- Give each physical specialist one sealed packet and serialize work that shares browser or mutable state.
- Enforce the complete tab claim/release handshake, exact post-claim accessibility readiness, 30-second browser-call ceilings, and immutable before/after sidecars.
- Treat exact authorized confirmation states as intermediate; reject ambiguous, broader, forbidden, inaccessible, or off-origin confirmations.
- Allow one 10-second, same-tab, non-mutating access-recovery probe before fencing the specialist and transferring the same lineage to the Lead.
- Preserve one lineage, effective handoff tip, and cleanup identity through specialist recovery and Lead takeover.
- Save the exact specialist validator output as a digest-bound receipt and require independent Lead revalidation before merge.
- Track every network anomaly through an explicit terminal disposition, including a named defect candidate for a user-visible recovered 404.
- Capture screenshots best-effort from the observing session, never create a replacement session solely for an image, and preserve exact failure reasons without suppressing supported defects.
- Render one developer action board and accept one sealed `FILE`/`FIX` selection; revalidate it immediately before any provider call.
- Report product verdict, QA orchestration status, and completion status independently and execute the deterministic next action before returning routine progress.
- Add focused, regression, determinism, installed-skill, browser-doctor, and end-to-end recovery coverage.

## Delivery

Update the durable QA architecture topic, archive this executed plan, rebuild the wiki graph, and run the repository validation suite.
