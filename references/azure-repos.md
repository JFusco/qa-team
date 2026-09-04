# Azure Repos Pull Requests

Read this reference only when `contract.remediation.source_repository.provider` is `azure-repos`.

- Use the exact organization, project, repository, base branch, full base commit, and head branch from the run contract and sealed manifest.
- Create the pull request as a draft. Do not enable completion, merge, deployment, or release behavior.
- Prefer an unambiguous repository template; otherwise use every `qa-fix-pr/v1` section in deterministic order.
- Link affected Azure Boards or GitHub tickets without changing their state. Ticket closure remains merge-automation work.
- Read the PR back from Azure Repos and record the numeric PR ID, canonical `dev.azure.com/ORGANIZATION/PROJECT/_git/REPOSITORY/pullrequest/ID` URL, base/head, commit SHA, draft state, title digest, and description digest.
- A provider, repository, ref, commit, template, content, or draft-state mismatch keeps the PR draft.
- Prefer a PR preview deployment for independent browser retesting. Use a trusted repository-defined local command only when no preview exists; otherwise surface a selectable decision.
