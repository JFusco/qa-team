---
slug: github-cli-authentication-reuse
topics: [qa-team-architecture]
plans: [2026-09-23-reuse-saved-github-cli-authentication-41b328996c.md]
issue: "https://github.com/jfusco/qa-team/issues/92"
issues: ["https://github.com/jfusco/qa-team/issues/92"]
---
# Reuse saved GitHub CLI authentication

Repeated issue-creator authentication repairs were traced to a persistent `GH_TOKEN` shell override taking precedence over an existing system-credential-store login. The local override was removed after the saved account was verified. This host configuration change is local; the repository records the reusable troubleshooting decision.

The [GitHub issue creator](../../skills/github-issue-creator/SKILL.md) and its [authentication reference](../../skills/github-issue-creator/references/authentication.md) now separate network and credential-store execution restrictions from invalid credentials and repository permissions. Agents first identify the credential source and verify read access in an allowed execution context, then request login or a permission change only when evidence requires it. A fine-grained token's missing classic OAuth scope header does not prove missing issue permissions. This keeps issue filing dependent on current repository access while avoiding unnecessary replacement of a working login.

The [architecture topic](../topics/qa-team-architecture.md) records the durable decision. The linked plan is explicitly reconstructed from the user-approved conversation because no earlier plan file existed. Validation covered read-only authentication, shell syntax, skill documentation, and wiki integrity. The user separately requested [JFusco/qa-team#92](https://github.com/JFusco/qa-team/issues/92), which was created using the saved login and verified by read-back.
