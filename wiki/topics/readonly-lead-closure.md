---
title: Read-only Lead failure closure
---

# Read-only Lead failure closure

A sealed Lead tool failure in a queue with no mutation actions may close as incomplete when all earlier calls completed, the final result is an access interruption/tool failure with mutation outcome not-applicable, and normal claim, owner, lease and no-open-call checks pass. Both `interrupted` and `error` terminal results use this same existing prefix closure. See [issue 160](https://github.com/JFusco/qa-team/issues/160).

Closure preserves every before/after record and leaves the unexecuted suffix not-run. It authorizes ordinary release and a truthful interrupted handoff; it never retries a failed assertion, changes an error to success, or supplies absent acceptance evidence. Any queue containing a mutation action remains fenced by the original rules. A replacement acceptance effort needs its own explicit authority and complete plan.

The CEC-154 observation was an ambiguous locator on a locked fixture, with incomplete feature coverage. That is separate from the deterministic release predicate defect. The fix repairs the latter only. The [final handoff contract](./final-human-handoff.md) still exposes incomplete work.
