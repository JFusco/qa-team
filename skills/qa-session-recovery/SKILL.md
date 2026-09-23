---
name: qa-session-recovery
description: Recover an interrupted QA Team browser assignment or expired login within its current run. Use for lost handles, stale leases, persona checks, or run-owned authentication cleanup; not for cross-run profile reuse.
---

# QA Session Recovery

Use QA Team's current packet, reducer, ownership, and evidence contracts. This skill does not create a second session manager or grant permission to replay work.

1. Read the next harness action and identify whether the blocker is a lost target, expired lease, expired login, or unresolved browser operation.
2. Reconcile any started operation without a completion receipt before continuing. Never resubmit an uncertain mutation or switch backend to avoid reconciliation.
3. Reacquire the exact browser target and renew its attachment lease from fresh observed evidence. A different tab with the same URL is not the original target.
4. Verify the current environment and persona through a visible identity check. Renew an expired login through the normal UI; login/logout tests always exercise that UI.
5. Use planned `session-save`, `session-restore`, and `session-forget` actions only for this run. Save/restore require an isolated context, the case's persona, and a visible `persona_check`. They bind to the exact page URL and origin, even when several environments are allowed. For a tenant-scoped application, also supply `tenant_check` with its visible tenant identity; if that identity is unavailable, use normal login instead of restoring state. An unavailable or mismatched encrypted snapshot requires normal login, not another profile's state.
6. Add `session-forget` after the final check for that persona. Confirm keys and encrypted state are removed before reporting cleanup complete. A crash leaves cleanup pending and a recovery lock requires inspection; do not delete a live owner's lock.

Session state stays in the run's private `.session-recovery` directory with restrictive permissions. Never attach it, print it, include it in findings, or promote it to cross-run memory. The encrypted state is scoped to run, persona, exact URL, and the same visible identity and tenant checks; reusing a persona label in another run or allowed environment does not permit decryption.

Resume through the existing QA Team browser execution instructions. Report unresolved authentication, identity, or mutation outcomes as blocked; missing evidence is never a pass.
