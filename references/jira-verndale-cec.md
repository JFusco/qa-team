# Verndale CEC Jira acceptance fixture

This repository-specific reference is not part of the globally installed Jira
ticket creator. Read it only when QA Team is explicitly targeting
`https://verndale.atlassian.net`, project `CEC`, board `9121`.

The authenticated Bug create form and all 20 live create-metadata fields were
verified on 2026-09-12. Cloud ID is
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
Development, QA, UAT, Staging, Client Environment, Pre-Prod, and Production;
discover the option IDs rather than guessing them. Severity, Root Cause, Logged
Against, and Bug Type also appeared; set only supplied values or established
project policy.

Live metadata confirmed that the three native text fields use ADF textarea schemas
and are writable on create. Description is required. Project Environment is
optional; its QA option ID was `11501`. Priority is required but had a configured
Medium default (`3`), so an unspecified priority could use the project default.

Use the [acceptance backlog](https://verndale.atlassian.net/jira/software/c/projects/CEC/boards/9121/backlog)
for the existing fixture.
A mock titled `[QA Team Mock] Jira filing integration verification` must clearly
identify synthetic data, leave Sprint unset, and remain available for inspection.
This fixture does not independently authorize creating another ticket.
