"""Namespaced specialist findings retain source evidence and join ordinary Lead triage."""
from __future__ import annotations
from copy import deepcopy
from pathlib import Path
from typing import Any
from ..core import canonical_json, digest, document_digest, fail


def merge_referral_candidates(overlays: list[dict[str, Any]], evidence: dict, candidates: dict) -> list[dict[str, Any]]:
    authority = []
    seen = {}
    for overlay in sorted(overlays, key=lambda item: item["referral_id"]):
        referral_id = overlay["referral_id"]
        fingerprint = document_digest(overlay)
        if referral_id in seen:
            if seen[referral_id] != fingerprint:
                fail("referral result has conflicting authority", "referral_results")
            continue
        seen[referral_id] = fingerprint
        def scoped(kind: str, value: str) -> str:
            return digest(f"referral-{kind}", {"run_id": overlay["child_run_id"], "id": value})
        for key, raw in overlay["evidence"].items():
            item = deepcopy(raw)
            item["evidence_id"] = scoped("evidence", key)
            for container, field in ((item, "path"), (item.get("capture", {}), "sidecar_path")):
                if field in container and not Path(container[field]).is_absolute():
                    container[field] = str(Path(overlay["child_run_dir"]) / container[field])
            if item["evidence_id"] in evidence and canonical_json(evidence[item["evidence_id"]]) != canonical_json(item):
                fail("referral evidence identity conflicts", "referral_results")
            evidence[item["evidence_id"]] = item
        for filename, raw in overlay["candidates"].values():
            item = deepcopy(raw)
            item["candidate_id"] = scoped("candidate", item["candidate_id"])
            for field in ("attempt_ids", "observed_attempt_ids"):
                item[field] = [scoped("attempt", value) for value in item[field]]
            item["evidence_ids"] = [scoped("evidence", value) for value in item["evidence_ids"]]
            key = f"{item['source_agent']}::{item['candidate_id']}"
            candidates[key] = (f"{overlay['child_run_id']}/{filename}", item)
        authority.append({key: overlay[key] for key in (
            "referral_id", "source_handoff_digest", "source_receipt_digest", "child_run_id", "child_ledger_digest"
        )} | {"overlay_digest": fingerprint})
    return authority
