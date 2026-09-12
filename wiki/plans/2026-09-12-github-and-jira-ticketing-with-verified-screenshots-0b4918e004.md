---
status: "implemented"
executed: true
evidence: ["https://github.com/JFusco/qa-team/issues/48", "docs/github-jira-ticketing-verification.md; GitHub #49 and Jira CEC-7 real two-image delivery receipts"]
source_tool: "codex"
source: "codex:/Users/joe.fusco/.codex/sessions/2026/09/12/rollout-2026-09-12T15-05-22-01a09702-8998-7202-a5cc-ea5ecf4dfdd9.jsonl"
topics: ["qa-team-architecture", "jira-ticket-delivery", "qa-execution-simplification"]
digest: "0b4918e00485ed18bb9114e343f984898e0f29bea03762e0cf8cd13ecd09fff3"
---

# GitHub and Jira ticketing with verified screenshots

## Summary

Remove Azure work-item creation. Support **one destination per QA run: GitHub or Jira**, using their respective creator skills.

Developers should name the destination and request drafts or filing at intake. Explicit instructions to file confirmed findings carry through without another approval pause. Missing destination information blocks filing while safe QA continues.

**Completion requires successful real ticket creation and screenshot delivery in both GitHub and Jira.**

## Tracking issue, branch, and implementation

1. Create the implementation issue in `JFusco/qa-team` using `github-issue-creator`:
   - **Title:** `[Feature] Replace Azure ticketing with GitHub and Jira screenshot delivery`
   - **Labels:** `enhancement`, `documentation`
   - Use the skill’s five-section template, covering this plan’s scope and acceptance criteria.
   - Recheck duplicates and label availability, then verify the created issue and both labels.
2. Fetch current `origin/main` and create the local branch **`codex/github-jira-screenshot-ticketing`** from it. Remote `main` is ahead of the currently inspected local copy. Include the tracking issue URL in the implementation handoff.
3. Remove Azure Boards provider logic, payload fields, CLI options, documentation, installer requirements, and evaluations. Preserve Azure Repos remediation and draft PR support.
4. Keep the QA Lead responsible for triage, deduplication, evidence review, and publishing through `github-issue-creator` or `jira-ticket-creator`.
5. Make upfront filing authorization generate validated `FILE` selections after readiness checks and ticket limits. Preserve explicit finding selections and separate fix authorization.
6. Add `ticketing.github_screenshots: off | finding-evidence` alongside the existing Jira option. Screenshot delivery defaults to off; “with screenshots” enables the chosen provider’s option.
7. Bind selected screenshots, captions, filenames, and hashes through manifests, filing actions, receipts, and final reports.
8. Version changed contracts to reject stale selections and removed Azure payloads. Preserve historical artifacts and regenerate incompatible unfinished runs.

## Screenshot behavior

- **GitHub:** publish the fixed five-section template with `gh issue create --body-file` and repeated `--attach` arguments. Place images in Additional Notes and verify that saved content differs only by the expected replacement of image references with GitHub asset URLs.
- **Jira:** use the deterministic formatter, discovered native fields, existing REST attachment uploader, and saved-attachment verification.
- Reuse an unambiguous matching ticket and add only missing requested screenshots, preserving other content and metadata.
- Persist upload progress and reconcile retries. An existing ticket with missing or unverified screenshots remains partial, with its identity retained. Uncertain outcomes never trigger replacement tickets.

## Required live acceptance tests

Run two separate QA delivery tests against a controlled browser fixture, using clearly identified synthetic test findings and reviewed screenshots. Create a dedicated GitHub test issue in addition to the implementation tracking issue.

| Provider | Destination | Required proof |
|---|---|---|
| GitHub | Private `JFusco/qa-team` repository | Newly created issue, correct template and metadata, uploaded image URL, and image visibly loaded after reloading the saved issue. |
| Jira | `CEC` project on `verndale.atlassian.net`, board `9121` | Newly created Bug, correct Description and native reproduction/actual/expected fields, verified attachment metadata, visible screenshot preview, and backlog visibility with Sprint unset. |

For both providers:

- Exercise the implemented QA-to-creator handoff and record accepted delivery receipts.
- Revalidate access, destination metadata, and upload capabilities before writing.
- Repeat reconciliation to prove it reuses the same ticket and existing screenshot.
- Add one additional reviewed screenshot through the reuse flow; verify it is uploaded once and other content remains intact.
- Retain both test tickets and return their URLs, saved-ticket visual evidence, and per-image verification results.
- Report any unresolved failure precisely; mark completion only after both live tests pass.

Use the already verified GitHub CLI login, omitting the inaccessible environment token only for those subprocesses. Use the configured Jira connection and screenshot-upload credentials.

## Regression checks and delivery

Test provider selection, Azure rejection, preserved Azure Repos support, filing authorization, stale selections, screenshot integrity, missing files, partial uploads, and uncertain retries.

Run affected unit/integration tests and repository validation. Update documentation, evaluations, the executed-plan wiki, and Graphify outputs.

Issue creation, branch creation, implementation, and live tests will occur during execution; none have been performed in Plan mode.
