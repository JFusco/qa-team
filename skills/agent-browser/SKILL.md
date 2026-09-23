---
name: agent-browser
description: Use when a QA Team assignment explicitly selects agent-browser for browser interactions and snapshots on its owned target.
---

# Agent-browser for QA Team

Use this companion when the assignment's browser backend is `agent-browser`.
Read [the pinned upstream workflow](upstream/SKILL.md) for snapshot and interaction
techniques; open its command references only for the operation being investigated.

Execute through QA Team's typed browser operations. Its assignment, lease, allowed
origins, persona, and exact target remain authoritative. Upstream examples of
launching a browser, selecting an arbitrary tab, direct shell actions, profile reuse,
or standalone screenshots do not replace these checks. Playwright remains the
default backend and the accepted screenshot path.

Refresh a stale snapshot before selecting a new element reference. After an
interrupted submission, reconcile its outcome before retrying or switching backend.
Keep credentials within the run's recovery workflow; do not save cross-run profiles.

For an unavailable operation, report the capability limitation to the Lead rather
than falling back to an untracked command. Successful tool execution is an
observation, not proof that the case passed.
