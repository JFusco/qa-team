---
status: "partial"
executed: true
evidence: ["scripts/qa_harness_lib/cms_catalog.json; scripts/tests/unit/test_cms_subsystem.py; 195 unit tests"]
source_tool: "repository"
source: "/private/tmp/deterministic-cms-v7-plan.md"
topics: ["qa-team-architecture"]
digest: "09da3a5347cdf2ee2973093a5a23d0d3961d835a47c362434e262bd454ae3005"
---

# Deterministic CMS-aware QA subsystem (`browser-qa/v7`)

## Summary

- Retain one logical `cms-authoring` role and shared publication-safety protocol, with a dedicated physical CMS worker that can never be coalesced with other QA roles.
- Resolve exactly one structured adapter per run: Optimizely SaaS, Optimizely PaaS 12/13, Contentstack, SitecoreAI/XM Cloud, or Sitecore on-prem 10.x.
- Generate the selected adapter's rules directly into the agent packet. Do not create vendor Markdown playbooks or ask the model to crawl documentation.
- Keep browser interaction as the proof surface. Permit optional read-only vendor API/MCP corroboration only when write tools are technically excluded.
- Move to strict `browser-qa/v7`; v6 artifacts remain immutable and must restart under v7.

## Deterministic catalog and contract

- Add one `scripts/qa_harness_lib/cms_catalog.json` containing executable profile data, authoritative source provenance, and sanitized certification digests. Extend `cms.py` to validate and project this catalog; create no per-vendor reference files.
- The catalog defines version predicates, supported surfaces, required identity coordinates, publish-target fields, bundle behavior, permitted read operations, lifecycle phases, and certification records. Source URLs and certification metadata are excluded from agent packets.
- Support Optimizely SaaS evergreen; Optimizely PaaS exact CMS 12 and 13; Contentstack evergreen; SitecoreAI evergreen with XM Cloud labels; and Sitecore on-prem exact 10.0 through 10.5, with Horizon restricted to 10.0 through 10.2.
- Recognize SitecoreAI Explorer during identification but do not select it for new coverage because Page Builder Content mode replaces it and retirement is scheduled for 2026-10-01.
- Replace `contract.cms_authoring` with a strict discriminated object for platform identity, CMS base URL, actors, workflow, allowlisted content references, publication, and optional read-only corroboration.
- Add closed `cms_case_kind` and ordered `cms_actor_roles` fields to CMS coverage. Derive publication requirements from `publish-propagation`.
- Include the resolved `cms_adapter_id` in CMS finding identity and calculate the legacy v6 key during tracker scans for Lead review.

## Runtime enforcement

- Reject missing or ambiguous product identity, unsupported versions or surfaces, incomplete coordinates, secrets, production publication, unauthorized targets, unlisted affected records, and CMS assignments mixed with non-CMS roles.
- Emit minimal deterministic packets containing only the selected adapter, normalized tenant/content/target coordinates, referenced actors, optional read-only operations, forbidden operations, and applicable generated phase machine.
- Replace loose publication evidence with `cms_trace`, recording phase, actor/persona, timestamp, revision, canonical digest, and execution-owned evidence IDs.
- Enforce complete draft-only and authorized publish/restore state machines, changed/restored digest invariants, direct browser render evidence, exact-target successful publish jobs, monotonic timestamps, distinct destructive-phase evidence, and truthful last-phase reporting.
- Permit explicit bundles only when direct and implicit records are all allowlisted and completely restored. Reject scheduled publishing, unpublishing, deletion, site-wide publishing, and full republishing.
- Allow Contentstack Profile Hub, SitecoreAI Marketer MCP, Optimizely REST/Graph, or no connector only under exact read-only tool and scoping allowlists; connector absence never weakens browser evidence.

## Tests and certification

- Preserve the 181-test baseline and add table-driven tests for all six resolved profiles plus adversarial identity, actor, target, bundle, lifecycle, connector, packet, legacy-key, and v6 restart cases.
- Add `certify-cms` to emit and optionally register a sealed sanitized certificate from a passing non-production publish/restore handoff.
- Require one valid live certificate per profile at release while retaining tenant identity and capability preflight on ordinary runs.
- Finish with repository validation, live certification artifacts, catalog/source validation, v7 eval updates, and required plan archive, journal/topic update, graph rebuild, and wiki integrity check.

## Clarification applied during implementation

- A non-production `publish-propagation` criterion deterministically gives the dedicated CMS worker exact content-scoped publish-and-restore ownership without prompting the user. Submitted or pending jobs are wait states. The worker continues only after terminal success, restores and republishes, waits again, verifies the restored render, and completes cleanup. Production publishing remains invalid.

## Assumptions

- One QA run targets exactly one CMS product and instance.
- Optimizely 11, Sitecore 9.x, production publishing, scheduled publication, destructive content operations, and unofficial Sitecore on-prem MCP servers are out of scope.
- `references/cms-authoring.md` remains a concise Lead-facing safety overview; workers use generated packet data and do not load vendor documentation.
- Credentials remain in authenticated QA/TA browser sessions and never enter plans, packets, certificates, or the catalog.
