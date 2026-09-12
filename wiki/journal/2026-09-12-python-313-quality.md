---
topics: [qa-team-architecture]
plans: [2026-09-12-standardize-qa-team-on-python-3-13-dcb9ab32b5.md]
---
# One Python 3.13 Quality job

The user chose Python 3.13 or newer instead of maintaining two Python compatibility
lanes. Quality now runs once, pinned to the 3.13 minor line, with the surviving
`quality (3.13)` check name. Its lint, type, Chromium, and full repository checks
are retained. CI does not automatically advance to a floating latest minor release.

Setup now requires Python 3.13 or newer before creating any installation links.
Ruff and mypy target 3.13, and README requirements agree. Release explicitly
installs 3.13 instead of inheriting the runner default. Both wiki writer workflows
also install 3.13 because their Git pushes execute the repository's Python test
hook. No new Quality jobs or changes to branch protection are introduced.

Validation: all 36 installer tests pass. The version-boundary test executes the
real installer guard with simulated version information: 3.10 and 3.12 are rejected
before installation; 3.13 and 3.14 are accepted. This checks the installer policy,
not full application compatibility on the simulated newer interpreter. The local
tests run on Python 3.13.3. Workflow parsing verifies one Quality job, explicit
3.13 setup, and retained repository validation. Bash syntax, Ruff, and configured
mypy checks pass. The required unit suite and skill validator run on push.

See [repository packaging and CI](../topics/qa-team-architecture.md#repository-packaging-and-ci),
[Quality](../../.github/workflows/quality.yml), and [setup tests](../../scripts/tests/unit/test_setup.py).
