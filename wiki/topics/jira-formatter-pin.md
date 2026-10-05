---
type: topic
issues: [https://github.com/JFusco/qa-team/issues/134]
---

# Consume the standalone Jira formatter

The private [JFusco/jira-ticket-creator](https://github.com/JFusco/jira-ticket-creator) repository owns the provider skill and deterministic formatter. Its initial import preserves the six original skill files from QA Team commit `4b44fc510955f5ef5f06c7c60b2cde684ba62c26`. The formatter contract remains `jira-ticket-v1`.

QA Team consumes a regular file at `scripts/qa_harness_lib/tickets/jira_format.py`. The adjacent `jira_format.pin.json` records repository, exact commit, format version and SHA-256. Normal skill validation rejects modified bytes or a linked source file. Update from committed Git bytes with `python3 -B scripts/pin_jira_formatter.py --upstream /absolute/path/jira-ticket-creator --commit EXACT_COMMIT`; the upstream working tree is never modified.

Self-contained format and CLI checks belong upstream. QA Team retains evidence binding, authorization, selected-payload parity, native field mapping, attachments and read-back checks. Applications own secrets and provider access; the formatter remains credential-free.

## Install before removing the packaged skill

Verify the standalone checkout, then repoint `~/.agents/skills/jira-ticket-creator` to it before pulling the QA Team removal. Existing Codex and Claude skills-directory links discover that installation. This is a breaking packaging change; normal release automation owns the resulting version.

QA Operations retains its active runtime pin and uses a dedicated verified installation at `/Users/joe.fusco/.local/share/qa-operations/harnesses/qa-team-c299727efbbc`. Its current host profile points there independently of the global QA Team installation. A later runtime upgrade requires its own re-pin delivery. Historical runtime archives, saved run profiles and sealed evidence remain unchanged.

Dependent deliveries stop at verified open PRs until the user merges prerequisites. Hosted and live Jira acceptance remain separate from local checks.
