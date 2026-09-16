---
status: "implemented"
executed: true
evidence: ["skills/jira-ticket-creator; scripts/tests/unit/test_jira_ticketing.py; repository and standard skill validators"]
source_tool: "repository"
source: "/private/tmp/project-neutral-jira-bug-fields.md"
topics: ["jira-ticket-delivery", "qa-team-architecture"]
digest: "8bdeae6a200788e84562c1efbad0f49709e1a676e374269435aeaa0f0e55b7d3"
---

# Make Jira Bug fields project-neutral

1. Remove the operational CEC fixture and keep prior CEC activity only as historical acceptance evidence.
2. Define reproduction, actual result, expected result, and system information as Bug semantics for every Jira project while discovering each target's writable IDs and schemas from live create metadata.
3. Add behavioral and unit coverage proving a second project resolves its own field IDs without inheriting a prior project's mapping.
4. Validate the canonical Jira skill, installed symlink, focused tests, repository checks, wiki, and Graphify outputs.
