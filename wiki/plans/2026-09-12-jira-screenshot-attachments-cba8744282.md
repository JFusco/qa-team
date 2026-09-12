---
status: "implemented"
executed: true
evidence: ["CEC-4 attachment 1125898; scripts/tests/unit/test_jira_attachments.py; /private/tmp/qa-jira-attachments/verification-summary.json"]
source_tool: "repository"
source: "/private/tmp/qa-jira-attachments/executed-plan.md"
topics: ["jira-ticket-delivery"]
digest: "cba8744282ea254d6f433bae804f3e97a64de6b6db3b2573ea7b76de089a6667"
---

# Jira screenshot attachments

Implement optional screenshot delivery in the globally installed Jira ticket creator and QA Team's selected Jira filing flow.

- Prepare only explicitly supplied or finding-bound reviewed images, preserving bytes and assigning deterministic evidence/hash filenames and captions.
- Seal QA screenshot selection through manifest, action review, and FILE payload; include filename/caption Evidence references for creation.
- Stage inside an explicit artifacts root and verify capture hashes before upload. Preserve other providers' existing behavior.
- Prefer discovered authenticated upload tools; use the Jira browser picker when the connection lacks upload. Reconcile issue metadata before retries and require every requested attachment for successful delivery, including reuse.
- Verify standalone helper behavior, QA authority and receipts, meaningful failure cases, and the existing harness checks.
- Upload the user-provided duplicate-Description screenshot to the retained CEC-4 mock, add a factual Evidence caption, read metadata and Description back, and confirm duplicate reconciliation emits zero pending uploads.
- Update global/QA guidance and durable wiki history, then regenerate the repository graph and validate.
