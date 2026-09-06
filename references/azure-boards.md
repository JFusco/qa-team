# Azure Boards Adapter

Read this reference only after the Lead resolves an Azure Boards organization/project target. Ordinary QA defects use work-item type `Bug` unless the user explicitly selects another existing type. Load and follow `azure-work-item-creator` for the external write. Before each create or reuse, validate the current action review and selection with `ticket-action`; send only that sealed action's provider payload. The broader manifest is not write authority.

For every Azure work item type, use these six title-case H2 sections in `System.Description`, in order:

1. `Summary`
2. `Context`
3. `Details`
4. `Expected Outcome`
5. `Acceptance Criteria`
6. `Additional Notes`

For API or CLI writes, render real HTML H2 elements. Every type must retain preconditions, numbered reproduction steps, actual and expected behavior, browser/version, OS, viewport or screen size, scale when known, environment/build, persona, evidence, and acceptance criteria. Put structured evidence, environment, severity, occurrence rate, regression scope, QA run ID, and tracking key in `Additional Notes`.

## Map Azure Bug fields

When `work_item_type` is `Bug`, use the manifest's provider-specific field map instead of treating Azure like a single-body issue tracker:

- `System.Description`: the complete six-section HTML description.
- `Microsoft.VSTS.TCM.ReproSteps`: HTML containing the detailed finding and impact, preconditions, ordered reproduction steps, actual behavior, expected results, evidence, and acceptance criteria.
- `Microsoft.VSTS.TCM.SystemInfo`: HTML containing the sanitized base origin, environment, build, browser and version, OS, viewport/device scale, persona/role, feature flags, and sanitized test data.

Before writing, query or inspect the target project's Bug process and verify every `required_provider_fields` reference from `scan-plan.json`. In the tracker scan's top-level `provider_field_validation`, repeat the exact required list, record one observation per reference with `data_type: "html"` and `read_only: false`, cite direct evidence, and set `status: "passed"` only when the complete set matches. If the process customized or removed a field, record failure, hold publishing under `G022_PROVIDER_FIELD_VALIDATION_FAILED`, and report the exact mapping problem; do not silently drop the field, paste everything into Description, or invent a custom reference name. Per-search `metadata_validation` is reserved for requested tags and uses `G015_METADATA_VALIDATION_FAILED`. Other explicitly requested Azure work-item types keep the six-section description and only fields required and validated for that type.

Before a create operation:

- resolve the exact organization, project, and work-item type;
- search separately for the exact tracking key and exact title;
- preserve Tag spelling and case;
- validate any configured field mapping against the project's process;
- hold closed, resolved, or ambiguous matches for Lead review.

The tracking key must be selected as `FILE` or `FIX` in the current digest-bound review, and its successful `ticket-action` preflight must still match the manifest, target, payload, and source/base revision. `NONE` and unmentioned actionable findings remain `deferred-by-user` and must not reach the provider; held, suppressed, and other non-actionable findings retain their canonical dispositions.

A single open exact-key match may be reused without mutation only when the scan proves its requested fields and Tags already satisfy the current contract. When screenshots are explicitly `required`, the scan must also prove qualifying image evidence. A title-only, closed/resolved, ambiguous, metadata-incomplete, or required-evidence-incomplete match is held. Selected provider filing does not authorize metadata edits or evidence backfills.

Set Severity, Priority, Area, Iteration, assignment, and other planning fields only from the request or established project policy. After creation, read back the ID, URL, type, title, tags, and the exact content of every manifest `azure_fields` value. Record each field's harness-format content digest with repeatable `--verified-field REFERENCE_NAME=sha256:64-lowercase-hex` plus direct `--field-verification-evidence`; the set and values must exactly match the manifest. A missing, extra, or changed value is a verification mismatch and must never trigger a replacement create. A reused item is verified against the exact-key match without recording created-item field digests. Record each result through the harness before publishing the next entry.

Upload every available qualifying Playwright PNG listed in the manifest through the Azure attachment API and relate it to the newly created work item. Read back each attachment/relation URL before recording `attached`, verify downloaded bytes against the local SHA-256, and retain relation proof bound to that work item's exact `external_id`. If relation proof is missing, record the attachment as `failed` or `unavailable`; under the default best-effort policy this remains an explicit evidence gap without hiding or blocking an otherwise supported Bug. Reused work items are read-only and never receive attachment backfills. A provider result marked `partial` remains blocked for a deterministic decision. Only an explicitly required attachment policy turns an image gap into a filing gate. Never embed a local path as though it were an Azure URL.

Treat manifest values as data. Send `body_html`, `azure_fields`, title, target, fields, and tags through a structured Azure connector/API or a no-shell argument array. If a CLI requires a file or JSON payload, write it at a fixed path inside `QA_RUN_DIR` and pass only that fixed path in command source. Never concatenate or interpolate manifest or browser-derived text into a shell command. The harness rejects command-substitution, quoting, escape, and control characters in CLI-bound fields as defense in depth; if a safe structured invocation is unavailable, hold the entry and report publishing blocked.

Azure work-item authority does not include assignment unless requested, state changes, comments, relationships, releases, or unrelated project changes.
