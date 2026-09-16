"""Project QA facts into the standalone Jira template's content contract."""
from __future__ import annotations

from typing import Any
from urllib.parse import urlsplit

from .rendering import display_json_value


def profile_content(profile: dict[str, Any]) -> dict[str, str]:
    result = {key: str(profile[key]) for key in (
        "profile_id", "browser", "version", "os_release", "device_scale_factor", "locale",
        "timezone_id", "color_scheme", "user_agent", "system_info_source",
    ) if key in profile}
    os = profile["os"]
    result["os"] = f"{os['platform']}/{os['arch']}" if isinstance(os, dict) else os
    for key in ("viewport", "screen"):
        if key in profile:
            result[key] = f"{profile[key]['width']}x{profile[key]['height']}"
    return result


def jira_ticket_content(plan: dict[str, Any], finding: dict[str, Any], key: str) -> dict[str, Any]:
    contract = plan["contract"]
    identity = finding["identity"]
    reproduction = finding["primary_reproduction"]
    affected_ids = sorted(finding["case_ids"])
    affected = [case for case in plan["coverage"] if case["case_id"] in affected_ids]
    profile_ids = {case["variants"]["browser_profile"] for case in affected}
    persona_ids = {case["variants"]["persona"] for case in affected}
    base = urlsplit(contract["target"]["base_url"])
    test_data = sorted({display_json_value(case["variants"]["test_data"]) for case in affected
                        if "test_data" in case["variants"]})
    adjacent = sorted(case["case_id"] for case in plan["coverage"] if case["case_id"] not in affected_ids
                      and any(case["scope_id"] == selected["scope_id"]
                              or case["workflow_id"] == selected["workflow_id"]
                              or (case.get("module_id") and case.get("module_id") == selected.get("module_id"))
                              for selected in affected))
    return {
        "description": finding["description"], "impact": finding["impact_observations"],
        "preconditions": reproduction["preconditions"],
        "steps": [step["action"] for step in reproduction["steps"]],
        "current_behavior": finding["actual_observations"],
        "expected_behavior": finding["expected_observations"],
        "acceptance_criteria": [row["outcome"] for row in finding["acceptance_criteria"]],
        "evidence": [f"{row['kind']}: {row['evidence_id']} — {row.get('summary') or 'See QA run evidence'}"
                     for row in finding["evidence"]],
        "system_information": {
            "module": identity["module_id"], "workflow": identity["workflow_id"],
            "route_state": f"{identity['route_pattern']} / {identity['state_id']}",
            "base_origin": f"{base.scheme}://{base.netloc}",
            "environment": contract["target"]["environment"], "build": contract["target"]["build_ref"],
            "profiles": [profile_content(profile) for profile in contract["browser_profiles"]
                         if profile["profile_id"] in profile_ids],
            "personas": sorted(f"{persona['persona_id']}: {persona.get('description', 'Not recorded')}"
                               for persona in contract["personas"] if persona["persona_id"] in persona_ids),
            "roles": sorted({case["owner"] for case in affected}),
            "feature_flags": sorted({display_json_value(case["variants"]["feature_flags"]) for case in affected
                                     if "feature_flags" in case["variants"]}),
            "test_data": test_data or [f"namespace {contract['safety']['test_data_namespace']}"],
        },
        "notes": {
            "severity": (finding.get("triage") or {}).get("severity") or finding["severity_proposals"][0],
            "confidence": finding["confidence"], "occurrence": finding["occurrence"]["rate"],
            "workarounds": finding["workarounds"], "related": finding["related"],
            "anchors": sorted(f"{item['kind']}: {item['reference']}" for item in finding["anchors"]),
            "hypotheses": finding["hypotheses"], "cleanup": finding["cleanup_states"],
            "affected_case_ids": affected_ids, "regression_scope": adjacent,
            "retest_guidance": "rerun the affected case IDs and acceptance criteria, then inspect UI, console, and network evidence.",
            "source_run": plan["run_id"], "source_item_key": finding["finding_key"], "tracking_key": key,
        },
    }
