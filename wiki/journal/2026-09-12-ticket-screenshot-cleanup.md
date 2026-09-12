---
title: Remove ticket screenshot remnants
topics: [qa-execution-simplification]
plans: [2026-09-12-remove-ticket-screenshot-remnants-06cf66625f.md]
---

# Remove ticket screenshot remnants

The first simplification release stopped provider uploads but retained a ticket-local screenshot outcome module, attachment policy fields, empty attachment arrays, screenshot-specific tracker compatibility fields, and screenshot status in ticket drafts and action boards. That made the implementation broader and more coupled than the documented ticket boundary.

The corrective change deletes the screenshot outcome module and command. Ticket plans, manifests, reviews, results, tracker matches, and provider payloads now reject screenshot and attachment-specific fields. GitHub and Azure drafts no longer render a dedicated screenshot section. Screenshot capture remains validated once through the specialist handoff and again through independent retest evidence when applicable.

The breaking artifact change advances the run schema to `browser-qa/v12` and the action-review schema to `browser-qa-action-review/v3`. Behavioral coverage proves that removed fields fail closed, ticket creation requires no attachment state, missing screenshots do not create a ticket gate, local PNG integrity remains enforced, and ticket drafts contain no screenshot section.

Verification passed 491 unit tests, 136 integration tests, 9 browser tests, configured Ruff, gradual mypy, skill validation, and the CMS catalog check. See the [executed plan](../plans/2026-09-12-remove-ticket-screenshot-remnants-06cf66625f.md) and [durable topic](../topics/qa-execution-simplification.md).

All six existing [Glean operator artifacts](https://app.glean.com/projects/16) were updated in place from 06 back to 01. Their saved project list was read back in ascending 01-through-06 order. The artifacts record the deleted ticket screenshot lifecycle, retained QA capture/retest evidence, v12/v3 schemas, 636-test corrective result, and pending cleanup branch without creating replacement artifacts.
