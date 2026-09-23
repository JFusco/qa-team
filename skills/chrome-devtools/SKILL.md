---
name: chrome-devtools
description: Use when a QA Team assignment needs targeted console, network, rendering, or performance evidence on its owned browser target.
---

# Chrome DevTools for QA Team

Read the [pinned upstream tool guidance](upstream/SKILL.md) for the requested
diagnostic. Use the harness diagnostic wrapper attached to the assignment's exact
target. Do not start a separate browser or select a page by URL alone.

Plan an `inspect-console` or `inspect-network` operation before the relevant
workflow action so collection starts in time. Invoke inspection again afterward
and distinguish new events from the baseline, correlating them with that action.
A first inspection after the failure cannot reconstruct earlier network activity. Paginate or
filter large results; keep raw captures local and return sanitized evidence links.

Run performance traces as dedicated cases and serialize them with browser actions.
Stop and record interrupted captures during cleanup. Do not infer a performance
defect from one trace without the case's measurement criteria.

Upstream automation, arbitrary script evaluation, extension installation, parallel
page actions, and `@latest` installation examples do not grant additional execution
authority. Use only the installed pinned tools and operations exposed by the harness.
If attachment or a required capability is unavailable, report the limitation.
