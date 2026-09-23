"""Small, deterministic companion projection; selection never grants authority."""
from __future__ import annotations

from typing import Any
from pathlib import Path

from ..core import document_digest, expect_enum, expect_keys, expect_list, expect_object, expect_string, expect_string_list, fail, read_json

COMPANION_SKILLS = {
    "agent-browser", "verification", "investigation-mode", "chrome-devtools",
    "memory-leak-debugging", "qa-session-recovery",
}
DIAGNOSTIC_ACTIONS = {
    "inspect-console", "inspect-network", "performance-start", "performance-stop",
    "heap-snapshot", "heap-compare",
}


def validate_companion_requests(contract: dict[str, Any], case_ids: set[str]) -> None:
    expect_enum(contract.get("browser_backend", "playwright"), "contract.browser_backend", {"playwright", "agent-browser"})
    rows = expect_list(contract.get("companion_requests", []), "contract.companion_requests")
    for index, raw in enumerate(rows):
        path = f"contract.companion_requests[{index}]"
        row = expect_object(raw, path)
        expect_keys(row, path, required={"skill", "reason", "case_ids"})
        expect_enum(row["skill"], f"{path}.skill", COMPANION_SKILLS)
        expect_string(row["reason"], f"{path}.reason")
        selected = expect_string_list(row["case_ids"], f"{path}.case_ids", nonempty=True)
        if not set(selected) <= case_ids:
            fail("companion request references an unknown case", path)


def project_companions(contract: dict[str, Any], case_ids: list[str], actions: list[dict[str, Any]]) -> list[dict[str, str]]:
    """Include explicit scoped expertise and tools needed by selected operations."""
    reasons: dict[str, list[str]] = {}

    def include(skill: str, reason: str) -> None:
        if reason not in reasons.setdefault(skill, []):
            reasons[skill].append(reason)

    if contract.get("browser_backend", "playwright") == "agent-browser":
        include("agent-browser", "Selected browser backend")
    for row in contract.get("companion_requests", []):
        if set(row["case_ids"]) & set(case_ids):
            include(row["skill"], row["reason"])
    operations = {action["action"] for action in actions}
    if operations & DIAGNOSTIC_ACTIONS:
        include("chrome-devtools", "Planned diagnostic operation")
    if operations & {"heap-snapshot", "heap-compare"}:
        include("memory-leak-debugging", "Planned heap investigation")
    if operations & {"session-save", "session-restore", "session-forget"}:
        include("qa-session-recovery", "Planned within-run session recovery")
    if not reasons:
        return []
    manifest = read_json(Path(__file__).resolve().parents[3] / "companion-skills.json")
    definitions = {row["name"]: row for row in manifest["skills"]}
    return [{"skill": skill, "reason": "; ".join(sorted(reasons[skill])),
             "source_path": f"skills/{skill}/SKILL.md", "revision": document_digest(definitions[skill])}
            for skill in sorted(reasons)]
