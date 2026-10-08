---
title: Deployment identity
---

# Deployment identity

QA requests need to test a URL even when the site does not expose its deployed commit. [Issue #144](https://github.com/JFusco/qa-team/issues/144) adds explicit verified and unverified observations to native intake, plans, reports and capture artifacts.

New execution uses browser-qa/v17 and capture v3. An unverified target has no identifier and a null Git SHA. Verified opaque build identifiers remain separate from commits. Capture artifacts bind the exact plan observation, including its URL and time. Host observation provenance remains distinct from native structural validation.

Preserved v16 artifacts retain strict full-SHA and capture v2 validation in a separate read-only process. This admitted dialect also binds the original QA Team 6.0.1 skill version, independently of the installed package version. Other sealed runtime versions are refused. Historical mode cannot execute or write native artifacts. It supports archival and learning-validation reads without rewriting sealed evidence.

[Issue #147](https://github.com/JFusco/qa-team/issues/147) corrects the initial v7 reader's installed-version mismatch. Its regression fixture vendors hash-verified 6.0.1 source to produce genuine old-format local evidence; no saved run or observation is shipped. See the [archival version journal](../journal/2026-10-08-archival-runtime-version.md).

The [native reference](../../references/deployment-identity.md) defines fields and the historical process boundary. QA Operations must adopt this native change and an immutable runtime revision before enabling guided QA requests. Local fixtures do not establish connected deployment or provider acceptance.
