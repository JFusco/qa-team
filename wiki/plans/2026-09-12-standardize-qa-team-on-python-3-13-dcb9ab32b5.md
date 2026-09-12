---
status: "implemented"
executed: true
evidence: ["36 installer tests; workflow structure validation; bash syntax, Ruff and mypy checks"]
source_tool: "repository"
source: "/private/tmp/qa-python313-plan.md"
topics: ["qa-team-architecture"]
digest: "dcb9ab32b575cf4e1066b86afac300fefb3da0a30e9392bfa7d27d87842b9c3d"
---

# Standardize QA Team on Python 3.13

The user requested one Python Quality job, using Python 3.13 or newer rather than
maintaining a Python 3.10 compatibility lane.

1. Replace the Quality version matrix with one pinned Python 3.13 job, preserving
   its existing check name and all lint, type, browser, and repository checks.
2. Explicitly use Python 3.13 in Release and the wiki writer workflows, whose
   Git pushes run the Python pre-push test hook.
3. Raise the installer minimum and Ruff/mypy targets to Python 3.13; document the
   pinned CI version and acceptance of newer local runtimes.
4. Exercise the installer version boundary, validate workflow structure, run
   lint/types and required push checks, refresh graphs, and commit/push the update.

Executed evidence: 36 installer tests pass, including actual guard execution with
simulated Python 3.10/3.12 rejection and 3.13/3.14 acceptance. Workflow inspection
confirms one Quality job and retained verification. Bash syntax, Ruff, and mypy pass.
