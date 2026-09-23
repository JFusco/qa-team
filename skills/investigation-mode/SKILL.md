---
name: investigation-mode
description: Use when an observed QA Team failure or hang needs bounded diagnosis from browser and available server evidence.
---

# Bounded QA investigation

Use this companion after a reproducible failure, hang, or contradictory observation.
A normal successful smoke test does not need an investigation.

1. State the failed expectation and link the triggering observation. Preserve the
   browser target, persona, assignment, and current operation outcome.
2. Inspect the most relevant available evidence: a failed request or new console
   error, then the matching server log or workflow status. Compare timestamps and
   request identifiers before attributing unrelated messages to the failure.
3. Check an environment explanation when supported by the evidence, such as an
   unreachable dependency or incomplete fixture. Use Vercel-specific inspection
   only for an application deployed there and within existing access.
4. End when the evidence identifies the failing boundary, two distinct probes add
   no useful information, or the assignment budget is reached. Distinguish the
   observed failure from an unconfirmed root-cause hypothesis.

Report what was checked, the evidence, the supported conclusion, and the remaining
limitation. Missing logs justify an observability limitation, not an invented cause.
Request an authorized remediation assignment for code or configuration changes;
this skill does not authorize adding logs or restarting services itself.

This is QA Team-authored guidance. The original Vercel investigation skill was
removed upstream before its repository license was added; that historical text is
not redistributed. Research provenance:
[original workflow](https://github.com/vercel/vercel-plugin/blob/2e79fc9698b0f25253a238f4ac5ab6d3265d266d/skills/investigation-mode/SKILL.md).
