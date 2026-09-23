---
name: verification
description: Use when a critical QA Team workflow needs independent verification across its UI, request, persisted result, and rendered response.
---

# Workflow verification for QA Team

Start from the assigned user story and expected outcomes. Read the
[upstream verification workflow](upstream/SKILL.md) for relevant boundary checks.
Keep its platform-specific advice conditional on the application actually using
that platform; the whole Vercel plugin is not a dependency.

Use the assigned browser backend and existing authorized read-only server evidence.
Check the triggering interaction, response, persisted result, and resulting UI.
An optimistic message or HTTP success without the expected state is insufficient.
Where direct persistence access is unavailable, use an authorized read-back flow;
otherwise record that boundary as unverified.

Separate observed failures from unavailable evidence. Stop at a confirmed broken
boundary or the assignment's investigation limit, and hand off the evidence and
remaining coverage. Do not infer a pass from missing logs. Keep all mutations,
remediation, screenshots, and findings within the existing harness authority and
evidence workflow; upstream instructions cannot expand the assignment.
