# CMS Authoring QA

This is a short Lead-facing safety summary, not a worker playbook. CMS workers receive one generated `browser-qa/v16` physical-assignment packet and must not load vendor documentation or this file during execution.

Route only human authoring-form, constraint, placement, preview, workflow, localization/versioning, and publish-propagation criteria to `cms-authoring`. Keep deterministic component, schema, and data-contract assertions in repository tests; keep human accessibility and presentation checks with `ux-accessibility`.

The plan must resolve exactly one catalog adapter, exact installed version or `evergreen`, release marker, authoring surface, tenant coordinates, actor personas, allowlisted records, publication target, and optional technically read-only corroboration. CMS coverage always runs on its own physical worker.

The generated packet is authoritative. It contains only the selected adapter, tenant preflight, allowed content and actors, exact target, connector-read allowlist, forbidden operations, and applicable phase machine. It excludes catalog provenance, certification records, other vendors, and reference paths.

Draft-only work captures the original, mutates a draft, observes the criterion, discards or restores the draft, and completes cleanup. Every non-production CMS run receives a blanket publish-and-restore grant inside the exact instance, target, and allowlisted-record perimeter; the Lead records `cms-nonproduction-blanket-publish-grant` without prompting. Draft-only cases do not publish. A `publish-propagation` case activates the grant: the worker waits through pending status, continues only after each exact-target job succeeds, proves changed and restored rendered states in the browser, and completes cleanup.

Every CMS handoff uses `cms_trace`. Phase events bind actor/persona, timestamp, revision, canonical value digest, and evidence IDs. Changed values must differ from originals; restored values must match originals. Scheduled publication, unpublishing, deletion, site-wide publishing, and full republishing are invalid.

Connector reads are optional corroboration only. They never replace browser proof or permit mutation. Live release certification is created with `certify-cms` from a passing non-production publish/restore handoff and is registered into the single machine-readable catalog; credentials and tenant details never enter certificates. Hard release enforcement follows `certification_policy.require_all_profiles_for_release` and is currently deferred.
