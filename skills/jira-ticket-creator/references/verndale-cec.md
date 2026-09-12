# Verndale CEC Bug mapping

Scope: `https://verndale.atlassian.net`, project `CEC`, board `9121`.
Observed in the authenticated Bug create form and verified through all 20 live
create-metadata fields on 2026-09-12. Cloud ID is
`895a2f07-b050-4db4-aee9-c895c5c6113e`, project ID `33103`, and Bug type ID `1`.
Revalidate field IDs, formats, options, and required status before later writes.

| Content | Observed field |
| --- | --- |
| Description and System Information | `description` |
| Steps to Reproduce | `customfield_14103` |
| Expected Results | `customfield_14104` |
| Actual Results | `customfield_14105` |
| Project Environment | `customfield_11901` |

The full Bug form did not expose a dedicated OS/browser/screen field. The user
selected a System Information section in Description. Project Environment offered
Development, QA, UAT, Staging, Client Environment, Pre-Prod, and Production; discover
the option IDs rather than guessing them. Severity, Root Cause, Logged Against,
and Bug Type also appeared; set only supplied values or established project policy.
Live metadata confirms the three native text fields use ADF textarea schemas
and are writable on create. Description is required. Project Environment is
optional; its QA option ID is `11501`. Priority is required but has a configured
Medium default (`3`), so an unspecified priority can use the project default.

Test backlog:
<https://verndale.atlassian.net/jira/software/c/projects/CEC/boards/9121/backlog>.
A mock titled `[QA Team Mock] Jira filing integration verification` must clearly
identify synthetic data, leave Sprint unset, and remain available for inspection.
This reference describes the fixture; it does not independently authorize creating
one on future runs.
