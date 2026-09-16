# GitHub Authentication Troubleshooting

Read this reference only when repository access, label discovery, creation, or
read-back fails because GitHub authentication may be invalid or incomplete.

## Diagnose without exposing credentials

1. Run `gh auth status --hostname github.com` and note the active account and
   whether the saved login is valid.
2. Query the authenticated viewer with `gh api user`.
3. When organization membership matters, inspect accessible organizations with
   `gh api user/orgs` without assuming private membership will be visible.
4. Read the exact repository with `gh repo view OWNER/REPOSITORY` or
   `gh api repos/OWNER/REPOSITORY`, then confirm Issues are enabled.
5. Perform a read-only label listing before any mutation.

Do not print environment variables, tokens, credential-store contents, or request
headers. A `404` can represent a private-repository permission failure and is not
proof that the repository does not exist.

## Resolve the active credential source

`GH_TOKEN` and `GITHUB_TOKEN` take precedence over the saved `gh` login. A stale
or narrowly scoped environment token can therefore shadow a valid saved login.
Inspect only whether those names are set, never their values. If the user has
authorized use of the saved login, omit the token variables from that individual
`gh` process and rerun the read-only checks.

For a fine-grained token, confirm the repository is included, Issues permission
allows the intended operation, and any organization approval or SAML SSO grant is
complete. For a classic token, confirm the necessary repository scope and SSO
authorization. Do not broaden or replace credentials without user authorization.

After remediation, repeat repository and label reads before creating anything.
An authentication failure authorizes no issue, branch, pull request, or other
downstream action. Preserve the completed draft while access is blocked.
