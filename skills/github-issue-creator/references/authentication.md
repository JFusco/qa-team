# GitHub Authentication Troubleshooting

Read this reference when repository access, label discovery, creation, or
read-back fails because GitHub authentication or its execution environment may
be unavailable or incomplete.

## Diagnose without exposing credentials

1. Run `gh auth status --hostname github.com` and note the active account and
   credential source. Treat an invalid-token report as inconclusive until
   network and credential-store access have been checked.
2. Query the authenticated viewer with `gh api user --jq .login`. DNS,
   connection, timeout, sandbox, or Keychain errors do not establish that a
   credential is invalid. If execution restrictions caused the failure, obtain
   any required execution permission and retry the same read-only checks in a
   context with network and credential-store access before requesting login,
   token replacement, or additional scopes. Do not disable sandbox protections
   or repeatedly retry an unchanged failure.
3. A successful viewer query confirms account authentication, not access to the
   target repository. An actual GitHub `401` supports a credential diagnosis;
   a `403` or `404` requires checking repository access and organization policy
   rather than assuming the login expired. A `404` is not proof that a private
   repository does not exist.
4. When organization membership matters, inspect accessible organizations with
   `gh api user/orgs` without assuming private membership will be visible.
5. Read the exact repository with `gh repo view OWNER/REPOSITORY` or
   `gh api repos/OWNER/REPOSITORY`, then confirm Issues are enabled.
6. Perform a read-only label listing before any mutation.

Do not print environment variable values, tokens, credential-store contents, or
request headers. If the checks remain blocked by execution restrictions, report
that limitation and preserve the draft; do not prescribe reauthentication as a
fix for an unverified credential problem.

## Resolve the active credential source

`GH_TOKEN` takes precedence over `GITHUB_TOKEN`, and both take precedence over
the saved `gh` login. A stale or narrowly scoped environment token can therefore
shadow a valid saved login. Inspect only whether those names are set, never their
values. Repeating `gh auth login` does not remove an environment override.

If the user has authorized use of the saved login, omit both token variables
from that individual `gh` process and rerun the read-only checks. For example:

```sh
env -u GH_TOKEN -u GITHUB_TOKEN gh auth status --hostname github.com
env -u GH_TOKEN -u GITHUB_TOKEN gh api user --jq .login
```

Use the selected credential source consistently for repository checks, issue
creation, and read-back. Do not validate the saved login and then accidentally
restore an overriding token for a later operation.

For a fine-grained token, confirm the resource owner and repository are included,
Issues permission allows the intended operation, and any organization approval
or SAML SSO grant is complete. Fine-grained permissions differ from classic
OAuth scopes; do not infer missing repository permissions solely from an absent
classic scope list. For a classic token, confirm the necessary repository scope
and SSO authorization. Do not broaden or replace credentials without user
authorization.

For a user-requested persistent desktop setup, prefer the saved system
credential-store login and remove unwanted global token exports at their source.
Existing processes may need a restart to clear inherited values. A valid saved
login does not require reauthentication. Changing shell startup files or global
credentials requires authorization beyond an ordinary issue-creation request.

After remediation, repeat repository and label reads before creating anything.
An authentication failure authorizes no issue, branch, pull request, or other
downstream action. Preserve the completed draft while access is blocked.
