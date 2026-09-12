---
status: "implemented"
executed: true
evidence: ["CEC-4 four-field ADF read-back; 74 focused tests; skills/jira-ticket-creator/scripts/jira_format.py"]
source_tool: "repository"
source: "/private/tmp/qa-jira-formatting/executed-plan.md"
topics: ["jira-ticket-delivery"]
digest: "683b3f8641873b2fbc6ea67924b492e8508f5209da9fd66c48de31f1f496c355"
---

# Deterministic Jira ticket formatting

The user requested improved readability for CEC-4 and the same structure and format for every future ticket.

1. Read CEC-4 through the connected Atlassian tools and preserve its current facts and metadata.
2. Add one standalone formatter with a fixed eight-section layout, real ADF lists, bold labels, distinct system-information rows, and deterministic output. Use that same source in QA Team, with previews derived from ADF and native fields sharing section content.
3. Document the global creator's required formatter workflow and the separate authorized existing-ticket formatting flow.
4. Apply the exact four-field formatting edit to CEC-4, then verify the saved ADF documents, unchanged metadata, and browser rendering.
5. Test deterministic repeated output, standalone operation without QA dependencies, native mappings, content preservation, preview consistency, and existing provider/authority behavior. Validate skills, lint, architecture, and wiki; update Graphify.

Execution evidence: CEC-4 verified exact ADF read-back for all four edited fields; 74 focused tests passed; formatter and skill validators passed.
