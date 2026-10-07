"""Explicit synthetic deployment observations for native contract tests."""

def deployment_identity(url="https://staging.example.test", *, sha="a" * 40):
    value = {"schema_version": "qa-deployment-identity/v1", "status": "unverified" if sha is None else "verified",
             "url": url, "observed_at": "2026-09-04T14:00:00Z"}
    if sha is not None:
        value.update(identifier_type="git-sha", value=sha, source="synthetic-fixture")
    return value
