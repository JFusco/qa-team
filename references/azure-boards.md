# Azure Boards Adapter

Read this reference only after the Lead resolves an Azure Boards target. Load and follow `azure-work-item-creator` for the external write; use the harness manifest as its deterministic source.

Use these six title-case H2 sections in order:

1. `Summary`
2. `Context`
3. `Details`
4. `Expected Outcome`
5. `Acceptance Criteria`
6. `Additional Notes`

For API or CLI writes, render real HTML H2 elements. Put structured evidence, environment, severity, occurrence rate, regression scope, QA run ID, and tracking key in `Additional Notes`.

Before a create operation:

- resolve the exact organization, project, and work-item type;
- search separately for the exact tracking key and exact title;
- preserve Tag spelling and case;
- validate any configured field mapping against the project's process;
- hold closed, resolved, or ambiguous matches for Lead review.

A single open exact-key match may be reused without mutation. A title-only, closed/resolved, or ambiguous match is held. If a reused item lacks requested fields or Tags, hold it unless the user explicitly authorizes an update.

Set Severity, Priority, Area, Iteration, assignment, and other planning fields only from the request or established project policy. After creation or reuse, verify the ID, URL, type, title, headings, fields, and tags, then record the result through the harness before publishing the next entry.

Treat manifest values as data. Send `body_html`, title, target, fields, and tags through a structured Azure connector/API or a no-shell argument array. If a CLI requires a file or JSON payload, write it at a fixed path inside `QA_RUN_DIR` and pass only that fixed path in command source. Never concatenate or interpolate manifest or browser-derived text into a shell command. The harness rejects command-substitution, quoting, escape, and control characters in CLI-bound fields as defense in depth; if a safe structured invocation is unavailable, hold the entry and report publishing blocked.

Azure work-item authority does not include assignment unless requested, state changes, comments, relationships, releases, or unrelated project changes.
