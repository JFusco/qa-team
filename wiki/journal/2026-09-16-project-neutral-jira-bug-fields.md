---
slug: project-neutral-jira-bug-fields
topics: [jira-ticket-delivery, qa-team-architecture]
plans: [2026-09-16-make-jira-bug-fields-project-neutral-8bdeae6a20.md]
issue: "https://github.com/jfusco/qa-team/issues/79"
issues: ["https://github.com/jfusco/qa-team/issues/79"]
---
# Project-neutral Jira Bug fields

A follow-up review of the globally usable ticket creators found one remaining
project-specific operational cue: the root Jira adapter linked a CEC acceptance
fixture as conditional input. CEC was only the project used for prior live
acceptance. It is not the source of the Jira Bug field contract.

The operational fixture was removed. Reproduction, actual result, expected result,
and system information are now documented as semantic requirements of every Bug,
independent of project. Each request still resolves the selected project's current
Bug create metadata because Jira field IDs, schemas, operations, and option values
remain provider data and must not be copied across projects. Description retains
the complete facts even when a dedicated writable field is absent.

The global Jira skill and its field-mapping reference now state this boundary
directly. A new behavioral evaluation switches from one sample project to another,
and the root adapter regression substitutes a second project's IDs for all four
semantic fields to prove that live metadata—not project identity or historical
CEC data—drives the mapping. Historical CEC results remain in the dated acceptance
records only.

## Verification

- The Jira ticketing, deterministic formatting, and skill-validator suites passed
  31 focused tests.
- The repository validator and standard skill validator passed for both the
  canonical Jira package and its installed symlink.
- `pnpm run verify:ci` passed the Chromium doctor, all 775 tests, skill
  validation, and wiki integrity. The sandboxed first attempt could not register
  Chromium's macOS Mach port; the approved host run completed successfully.
- No Jira or GitHub ticket was created by this correction.
