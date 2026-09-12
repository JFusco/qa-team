"""Deterministic tracker duplicate-scan planning."""
from __future__ import annotations

from typing import Any
import json

from ..core import (
    EXIT_GATE,
    HarnessError,
    SCHEMA_VERSION,
    canonical_text,
    document_digest,
    finding_key,
    required_provider_fields,
    seal_artifact,
    tracking_key,
)
from ..cms.contract import cms_legacy_finding_identity
from .ledger import validate_ledger
from ..tickets.jira import jira_summary_query

__all__ = [
    "build_scan_plan",
]

def build_scan_plan(plan: dict[str, Any], ledger: dict[str, Any]) -> dict[str, Any]:
    validate_ledger(ledger, plan, "ledger:$")
    target = plan["contract"]["ticketing"].get("target")
    if target is None:
        raise HarnessError(EXIT_GATE, "TARGET_UNRESOLVED", "scan-plan requires an exact ticket target")
    provider_fields = required_provider_fields(target)
    searches = []
    for finding in ledger["findings"]:
        key = tracking_key(target, finding["finding_key"])
        legacy_finding_key = finding_key(cms_legacy_finding_identity(finding["identity"]))
        legacy_key = (
            tracking_key(target, legacy_finding_key)
            if target["provider"] != "jira" and legacy_finding_key != finding["finding_key"]
            else None
        )
        plain_title = canonical_text(finding["title"])
        title = f"[Bug] {plain_title}" if target["provider"] == "github" and not plain_title.startswith("[Bug] ") else plain_title
        searches.append(
            {
                "finding_key": finding["finding_key"],
                "tracking_key": key,
                "exact_title": title,
                "tracking_key_query": f'"Tracking key: {key}"',
                "legacy_finding_key": legacy_finding_key if legacy_key else None,
                "legacy_tracking_key": legacy_key,
                "legacy_tracking_key_query": f'"Tracking key: {legacy_key}"' if legacy_key else None,
                "title_query": title,
            }
        )
    searches.sort(key=lambda item: item["tracking_key"])
    if target["provider"] == "jira":
        for item in searches:
            item["tracking_key_query"] = f"project = {target['project_id']} AND labels = {json.dumps(item['tracking_key'])}"
            item["title_query"] = jira_summary_query(target["project_id"], item["exact_title"])
    return seal_artifact(
        {
            "schema_version": SCHEMA_VERSION,
            "kind": "scan-plan",
            "run_id": plan["run_id"],
            "plan_digest": document_digest(plan),
            "ledger_digest": document_digest(ledger),
            "target": target,
            "required_provider_fields": provider_fields,
            "searches": searches,
        }
    )
