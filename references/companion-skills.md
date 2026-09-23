# Companion skills

QA Team retains scheduling, authority, evidence acceptance, and recovery state.
Companions supply focused guidance; they do not create independent agents or loops.
The assignment packet records the selected companion and reason. Read only those
entrypoints and the relevant upstream references.

| Companion | Select when |
| --- | --- |
| `agent-browser` | The assignment explicitly uses the alternative backend |
| `verification` | A critical workflow needs request and persistence checks |
| `investigation-mode` | An observed failure or hang needs bounded diagnosis |
| `chrome-devtools` | Console, network, rendering, or performance evidence is required |
| `memory-leak-debugging` | Memory coverage is requested or degradation is repeatable |
| `qa-session-recovery` | The active run must recover a target, login, or interrupted operation |

`companion-skills.json` records the shipped source revisions and SHA-256 digests.
Runtime versions and npm integrity are pinned in `pnpm-lock.yaml`. Skills ship in
each named folder under `skills/` and are installed alongside `qa-team` for each selected host by
`setup.sh`; the complete Vercel plugin is not required. Existing host configuration
is untouched. A conflicting skill installation is reported before any links change.

Run `node scripts/toolchain_doctor.mjs --json` to check integrity, pinned runtime
versions, and attachment capabilities against a disposable local browser fixture.
`--static` checks package integrity only and explicitly reports browser checks as
not run; it is not a substitute for setup's full doctor.

The Vercel verification and official browser/DevTools guidance is preserved under
each package's `upstream/` with attribution and license. The original Vercel
investigation skill was removed before that repository added its license, so the
shipped `investigation-mode` is a QA Team-authored bounded workflow with a source
reference, not a redistributed copy.

Keep Playwright as the default and accepted screenshot path. Attach alternative
tools to the exact owned target; do not replay uncertain mutations or implicitly
switch backends. Authentication recovery is isolated to the active run and removed
on cleanup. Diagnostics remain read-only unless remediation is independently
authorized. Report unavailable evidence and infrastructure honestly.
