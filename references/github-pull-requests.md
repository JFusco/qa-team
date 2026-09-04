# GitHub Pull Requests

Read this reference only when `contract.remediation.source_repository.provider` is `github`.

- Use the exact owner/repository, base branch, full base commit, head branch, title, and body from the sealed PR manifest.
- Create a draft pull request. Never enable auto-merge or merge it.
- Prefer an unambiguous repository PR template. Otherwise render `qa-fix-pr/v1` with all ten required sections and no placeholders.
- Include every affected finding and verified ticket. The implementation PR for a tracked repository change uses `Closes #ISSUE`; QA fix PR ticket semantics follow the bound tracker lifecycle.
- Read the created PR back through GitHub and record its numeric ID, canonical URL, base/head, commit SHA, draft state, exact title digest, and exact body digest.
- Missing sections, an invalid commit, a provider mismatch, or a read-back mismatch keeps the PR draft.
- Upload every manifest-selected Playwright screenshot through a supported GitHub upload/API surface, read it back, and verify a downloaded attachment digest against the local PNG. If the authenticated path cannot upload and download the evidence, keep the finding blocked and preserve the explicit failure result rather than fabricating a link.
