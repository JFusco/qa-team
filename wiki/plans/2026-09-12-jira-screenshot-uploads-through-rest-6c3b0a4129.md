---
status: "implemented"
executed: true
evidence: ["54 focused Jira/architecture tests; CEC-4 REST attachment 1125901 and duplicate-free repeat; /private/tmp/qa-jira-api/live-proof.json"]
source_tool: "repository"
source: "/private/tmp/qa-jira-api/executed-plan.md"
topics: ["jira-ticket-delivery"]
digest: "6c3b0a41297d7a152de04f90382062825721b09bdeaa8a8dce315479c2b78b63"
---

# Jira screenshot uploads through REST

The user requested direct API screenshot uploads after the connector did not expose
an upload tool and the first mock attachment required browser interaction.

1. Reuse the configured same-site Jira environment credentials without exposing or
   storing them in arguments, logs, or QA artifacts.
2. Add a standalone multipart Jira REST client and upload command to the global
   ticket creator. Verify destination, account, permissions, image bytes, remote
   attachment metadata, and durable recovery without blindly repeating uploads.
3. Add a QA command that revalidates the current FILE authority and exact selected
   screenshot bundle before invoking the shared REST companion.
4. Make direct API uploads the documented path, preserve explicit alternate
   transports, and retain deterministic ticket formatting and field mappings.
5. Verify one actual API upload on retained mock CEC-4, repeat it without creating
   another attachment, and read back its Evidence caption and unchanged native fields.
6. Run targeted and regression checks, update the code graph, and record the
   executed plan and decisions in the context wiki.

Implemented evidence: `skills/jira-ticket-creator/scripts/jira_api.py`,
`skills/jira-ticket-creator/scripts/jira_upload.py`,
`scripts/qa_harness_lib/tickets/jira_upload.py`, and
`scripts/tests/unit/test_jira_api_upload.py`. The live API proof is at
`/private/tmp/qa-jira-api/live-proof.json`; CEC-4 attachment 1125901 was uploaded and
verified by REST, and the repeat created zero attachments. All 54 focused Jira and
architecture tests passed. Broader regression logs are in the same temporary directory.
