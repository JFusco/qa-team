---
date: "2026-09-04"
topics:
  - qa-team-architecture
plans:
  - 2026-09-04-deterministic-cms-aware-qa-subsystem-browser-qa-v7-09da3a5347.md
---
# Deterministic CMS-aware browser QA v7

## What changed

The QA artifact boundary advanced to strict `browser-qa/v7`. One executable `cms_catalog.json` now carries six resolved profiles, official design-time provenance, exact version and surface predicates, tenant/content/target coordinate shapes, bundle rules, optional read-only connector allowlists, phase machines, and sanitized certification records. Agent packets project only the selected adapter and active run coordinates; they contain no source URLs, alternate vendors, certificate metadata, or vendor playbook paths.

CMS coverage has one logical role and one dedicated physical worker. Closed `cms_case_kind` and ordered actor roles drive deterministic case routing and persona-isolated browser contexts. Plans reject ambiguous identity, unsupported versions and surfaces, secrets, production publication, unauthorized origins and targets, incomplete content coordinates, unlisted direct or implicit records, unsafe bundles, connector writes, and CMS/non-CMS assignment coalescing.

The final publication decision supersedes the narrower criterion-derived interpretation captured while the plan was first archived. Every non-production CMS run now receives the blanket, scoped `cms-nonproduction-blanket-publish-grant` automatically and never prompts the user. The packet records that grant separately from case execution. Draft-only phase machines do not publish; a publish-propagation machine activates the existing authority. The same worker submits the exact-target job, waits through submitted or pending state, continues only after terminal success, verifies changed browser renders, restores the original, republishes, waits again, verifies restored renders, and completes cleanup.

Blocked CMS outcomes now use a closed `cms_blocker_kind`. Missing publication authorization and publish-pending are invalid terminal outcomes. Real identity, capability, actor-context, target, terminal-job, restoration, evidence, forbidden-operation, and other safety failures remain reportable. Structured `cms_trace` events enforce strict phase order, monotonic timestamps, adapter identity, actor/persona ownership, revision and canonical-digest continuity, direct browser evidence, distinct destructive evidence, exact-target job success, per-record bundle restoration, truthful last phase, and cleanup.

CMS findings include the resolved adapter in their stable identity. Tracker scans also calculate the legacy v6 key and hold ambiguous matches for Lead review. `certify-cms` seals a sanitized profile/version/surface/evidence digest from a real non-production publish-and-restore handoff, and release validation is designed to require a current certificate for every profile.

## Validation status

`pnpm validate` passes, including the pinned Chromium doctor, catalog validation, all 195 unit tests, skill/eval validation, and wiki integrity. The six-profile and legacy harness tests cover packet determinism, source/vendor exclusion, identity ambiguity, unsupported versions and surfaces, actor separation, coordinate and target mismatch, bundle expansion and restoration, lifecycle ordering and digests, terminal publication states, connector write attempts, certification sealing, and v6 restart behavior. Live certification artifacts must still be produced by QA/TA staff from authenticated non-production sessions and cannot be simulated or fabricated; hard release enforcement was later deferred until those certificates exist.

## Evidence

- [Executed plan](../plans/2026-09-04-deterministic-cms-aware-qa-subsystem-browser-qa-v7-09da3a5347.md)
- [QA team architecture](../topics/qa-team-architecture.md)
- `scripts/qa_harness_lib/cms_catalog.json`
- `scripts/qa_harness_lib/cms.py`
- `scripts/tests/unit/test_cms_subsystem.py`
