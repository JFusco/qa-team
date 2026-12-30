"""Compile explicit current-request references to sealed recalled procedures.

Only plan authoring is reused. Current coverage, prerequisites, execution guards,
Mapper receipts and browser evidence remain authoritative and are never cached.
"""
from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit, urlunsplit

from ..archive import HISTORICAL_SCHEMA_VERSION
from ..planning.execution import validate_step_execution
from ..planning.assertions import check_urls, url_origin_and_route
from ..core import (
    HarnessError,
    canonical_json, document_digest, expect_keys, expect_list, expect_object,
    expect_string, fail, read_json, seal_artifact, verify_artifact_seal,
)
from .configuration import load_memory_configuration, validate_learning_session
from .lifecycle import (
    _persist_immutable, load_run_learning_session, load_plan_mapper_memory_recall,
)
from .records import validate_memory_record
from .security import timestamp_value

REUSE_SCHEMA = "browser-qa-reuse/v1"
CATALOG_PATH = Path("learning/reuse-catalog.json")
INPUT_PATH = Path("learning/reuse-input.json")
RECEIPT_PATH = Path("learning/reuse-receipt.json")


def build_reuse_catalog(session: dict, intake: dict, results: dict) -> dict:
    """A bounded pre-discovery index, not current observation or permission."""
    rows = []
    for match in results["matches"]:
        record = match["record"]
        if record["memory_kind"] != "workflow":
            continue
        payload = record.get("aggregate_payload") or record["observations"][-1]["payload"]
        workflow = payload["workflow"]
        rows.append({
            "memory_id": record["memory_id"], "record_digest": record["content_digest"],
            "workflow_id": workflow["workflow_id"], "title": workflow["title"],
            "step_ids": [step["step_id"] for step in workflow["steps"]],
            "prerequisites": workflow["prerequisites"],
        })
    return seal_artifact({
        "schema_version": REUSE_SCHEMA, "kind": "workflow-reuse-catalog",
        "run_id": session["run_id"], "session_digest": session["content_digest"],
        "intake_digest": intake["content_digest"], "results_digest": results["content_digest"],
        "recipes": rows, "current_evidence": False,
    })


def materialize_reuse_catalog(run_dir: Path, session: dict, intake: dict, results: dict) -> None:
    if session.get("workflow_reuse") and session["effective_mode"] != "off":
        _persist_immutable(run_dir, [(CATALOG_PATH, build_reuse_catalog(session, intake, results))])


def _with_url_path(value: str, path: str) -> str:
    path_end = len(value.split("#", 1)[0].split("?", 1)[0])
    path_start = path_end - len(urlsplit(value).path)
    return value[:path_start] + path + value[path_end:]


def _route_bind(step: dict, bindings: list, allowed_origins: list[str]) -> None:
    """Bind exact URL paths while preserving their query and fragment."""
    seen = set()
    destinations = set()
    for binding in bindings:
        expect_keys(binding, "route-binding", required={"from", "to"})
        old, new = binding["from"], binding["to"]
        for route in (old, new):
            expect_string(route, "route-binding.path")
            url = urlsplit(route)
            if not route.startswith("/") or route.startswith("//") or url.query or url.fragment or url.scheme or url.netloc or ".." in route.split("/"):
                fail("route binding requires a plain absolute path", "route-binding")
        if old in seen or old in destinations or new in seen:
            fail("ambiguous route binding", "route-binding")
        seen.add(old)
        destinations.add(new)
        count = 0
        for operation in step["execution"]:
            if operation["target"]["kind"] != "url":
                continue
            before = operation["target"]["value"]
            target = urlsplit(before)
            is_current_assertion = operation.get("action") == "assert-url" and HISTORICAL_SCHEMA_VERSION is None
            if (target.path or ("/" if is_current_assertion else "")) != old:
                continue
            if is_current_assertion:
                if "?" in new or "#" in new:
                    fail("route binding requires a plain absolute path", "route-binding")
                origin, _ = url_origin_and_route(before, "route-binding")
                if origin and origin not in {url_origin_and_route(value, "route-binding")[0] for value in allowed_origins}:
                    fail("reused URL is outside current allowed origins", "route-binding")
                after = _with_url_path(before, new)
                operation["expected"]["value"] = _with_url_path(operation["expected"]["value"], new)
            else:
                if target.netloc and f"{target.scheme}://{target.netloc}" not in allowed_origins:
                    fail("reused URL is outside current allowed origins", "route-binding")
                after = urlunsplit((target.scheme, target.netloc, new, target.query, target.fragment))
                if operation["expected"]["predicate"] == "url-equals" and operation["expected"]["value"] == before:
                    operation["expected"]["value"] = after
            operation["target"]["value"] = after
            step["action"] = step["action"].replace(before, after)
            step["expected_state"] = step["expected_state"].replace(before, after)
            count += 1
        if not count:
            fail("route binding does not match a typed URL target", "route-binding")


def compile_reuse_input(value: dict, session: dict, results: dict) -> tuple[dict, list]:
    """Resolve whole workflows or individual steps; leave all coverage untouched."""
    plan = deepcopy(value)
    boundary = plan["contract"]["intake"]["discovery_boundary"]
    matches = {match["record"]["memory_id"]: match["record"] for match in results["matches"]}
    decisions: list[dict[str, Any]] = []

    def expand(raw: dict, *, step: bool, workflow_id: str | None = None) -> dict:
        if "reuse" not in raw:
            return deepcopy(raw)
        expect_keys(raw, "reuse-reference", required={"reuse"}, optional={"fallback"})
        ref = expect_object(raw["reuse"], "reuse-reference.reuse")
        expect_keys(ref, "reuse-reference.reuse", required={"memory_id", "record_digest", "source"} | ({"step_id"} if step else set()), optional={"route_bindings"} if step else set())
        source = ref["source"]
        if source not in boundary["requirement_sources"] or source["kind"] not in {"user-instruction", "requirement"}:
            fail("reuse needs an explicit current requirement source", "reuse-reference.source")
        record = matches.get(ref["memory_id"])
        reason = None
        if record is None:
            reason = "not-recalled"
        else:
            validate_memory_record(record)
            if record["content_digest"] != ref["record_digest"]:
                reason = "record-changed"
            elif record["memory_kind"] != "workflow" or record["status"] != "active":
                reason = "inactive-or-not-workflow"
            elif timestamp_value(record["expires_at"]) <= timestamp_value(session["as_of"]):
                reason = "expired"
            elif any(boundary[key] not in record["selectors"][field] for key, field in (("browser_profile_id", "browser_profiles"), ("persona_id", "personas"))):
                reason = "incompatible-persona-or-browser"
        if reason is None and record is not None and HISTORICAL_SCHEMA_VERSION is None:
            payload = record.get("aggregate_payload") or record["observations"][-1]["payload"]
            selected = [s for s in payload["workflow"]["steps"] if not step or s["step_id"] == ref["step_id"]]
            try:
                for current in selected:
                    validate_step_execution(current["execution"], "recalled.execution")
                check_urls([{"steps": selected}], boundary["target"])
            except HarnessError:
                reason = "incompatible-execution"
        row = {"memory_id": ref["memory_id"], "record_digest": ref["record_digest"], "kind": "segment" if step else "workflow", "target_workflow_id": workflow_id, "source_step_id": ref.get("step_id"), "route_bindings": ref.get("route_bindings", []), "status": "fallback" if reason else "compiled", "reason": reason}
        decisions.append(row)
        if reason:
            if "fallback" not in raw:
                fail("workflow reuse requires targeted discovery", "reuse-reference", details=row)
            if "reuse" in raw["fallback"]:
                fail("reuse fallback must be freshly authored", "reuse-reference.fallback")
            return deepcopy(raw["fallback"])
        assert record is not None
        payload = record.get("aggregate_payload") or record["observations"][-1]["payload"]
        workflow = deepcopy(payload["workflow"])
        if step:
            candidates = [item for item in workflow["steps"] if item["step_id"] == ref["step_id"]]
            if len(candidates) != 1:
                fail("reused step is not uniquely present", "reuse-reference.step_id")
            target_workflow = next(item for item in plan["workflows"] if item.get("workflow_id") == workflow_id)
            supplied = {item["prerequisite_id"]: item["statement"] for item in target_workflow["prerequisites"]}
            if any(supplied.get(item["prerequisite_id"]) != item["statement"] for item in workflow["prerequisites"]):
                fail("shared step requires its remembered prerequisites in the current workflow", "reuse-reference")
            result = candidates[0]
            _route_bind(result, ref.get("route_bindings", []), boundary["target"]["allowed_origins"])
            check_urls([{"steps": [result]}], boundary["target"])
            result["source"] = deepcopy(source)
            row["step_ids"] = [result["step_id"]]
        else:
            result = workflow
            row["target_workflow_id"] = workflow["workflow_id"]
            row["step_ids"] = [item["step_id"] for item in workflow["steps"]]
            for field in ("prerequisites", "steps", "transitions"):
                for item in result[field]:
                    item["source"] = deepcopy(source)
        # Browser/persona variants of every receiving case must also match.
        receiving = [case for case in plan["coverage"] if case["workflow_id"] == row["target_workflow_id"]]
        if not receiving:
            fail("reused workflow has no requested coverage", "reuse-reference")
        for case in receiving:
            for key, field in (("browser_profile", "browser_profiles"), ("persona", "personas")):
                if case["variants"][key] not in record["selectors"][field]:
                    fail("receiving case variant is incompatible with reuse", "reuse-reference")
        row["compiled_digest"] = document_digest(result)
        return result

    def select_reference(raw: dict, *, step: bool, workflow_id: str) -> dict:
        # A current request can name a procedure without reauthoring its body.
        fields = {"step_id", "source"} if step else {"workflow_id", "source"}
        if not fields <= set(raw) or set(raw) - fields - {"route_bindings", "fallback"}:
            return raw
        candidates = []
        for record in matches.values():
            if record["memory_kind"] != "workflow":
                continue
            payload = record.get("aggregate_payload") or record["observations"][-1]["payload"]
            workflow = payload["workflow"]
            if workflow["workflow_id"] == workflow_id and (not step or any(row["step_id"] == raw["step_id"] for row in workflow["steps"])):
                candidates.append(record)
        if len(candidates) != 1:
            fail("automatic reuse requires one exact recalled procedure; discover this portion", "workflow-reuse")
        record = candidates[0]
        reference = {"memory_id":record["memory_id"], "record_digest":record["content_digest"], "source":raw["source"]}
        if step:
            reference["step_id"] = raw["step_id"]
            if "route_bindings" in raw:
                reference["route_bindings"] = raw["route_bindings"]
        return {"reuse":reference, **({"fallback":raw["fallback"]} if "fallback" in raw else {})}

    workflows = []
    for workflow in expect_list(plan["workflows"], "workflows", nonempty=True):
        workflow = select_reference(workflow, step=False, workflow_id=workflow.get("workflow_id", ""))
        if "reuse" in workflow:
            workflows.append(expand(workflow, step=False))
        else:
            item = deepcopy(workflow)
            item["steps"] = [expand(select_reference(row, step=True, workflow_id=item["workflow_id"]), step=True, workflow_id=item["workflow_id"]) for row in item["steps"]]
            workflows.append(item)
    plan["workflows"] = workflows
    return plan, decisions


def prepare_reuse_plan(run_dir: Path, value: dict) -> tuple[dict, dict | None]:
    """Called before plan compilation; receipt is persisted only after all gates."""
    present = any("reuse" in row or "steps" not in row or any("reuse" in step or "execution" not in step for step in row.get("steps", [])) for row in value.get("workflows", []))
    if not present:
        return value, None
    session = load_run_learning_session(run_dir)
    config = load_memory_configuration(run_dir.parents[2])
    validate_learning_session(session, config=config)
    if not session.get("workflow_reuse") or session["effective_mode"] == "off":
        fail("workflow reuse is disabled", "workflow-reuse")
    intake = value["contract"]["intake"]
    lineage = load_plan_mapper_memory_recall(run_dir, intake)
    assert lineage is not None
    plan, decisions = compile_reuse_input(value, session, lineage["results"])
    receipt = {"schema_version": REUSE_SCHEMA, "kind": "workflow-reuse-receipt", "run_id": session["run_id"], "session_digest": session["content_digest"], "results_digest": lineage["results"]["content_digest"], "input_digest": document_digest(value), "coverage_digest": document_digest(value["coverage"]), "decisions": decisions, "current_evidence": False}
    return plan, receipt


def persist_reuse_receipt(run_dir: Path, value: dict, plan: dict, receipt: dict | None) -> None:
    if receipt is not None:
        receipt = seal_artifact({**receipt, "plan_digest": document_digest(plan)})
        _persist_immutable(run_dir, [(INPUT_PATH, value), (RECEIPT_PATH, receipt)])


def validated_reuse_receipt(run_dir: Path, plan: dict) -> dict | None:
    path = run_dir / RECEIPT_PATH
    if not path.exists():
        if (run_dir / INPUT_PATH).exists():
            fail("reuse input has no receipt", str(path))
        return None
    from ..planning.compiler import compile_plan_assignments
    for candidate in (path, run_dir / INPUT_PATH):
        if candidate.is_symlink() or candidate.parent.is_symlink():
            fail("reuse authority must not be a symlink", str(candidate))
    value = read_json(run_dir / INPUT_PATH)
    expanded, expected = prepare_reuse_plan(run_dir, value)
    compiled = compile_plan_assignments(expanded)
    receipt = read_json(path)
    verify_artifact_seal(receipt, str(path))
    if expected is None or canonical_json(compiled) != canonical_json(plan) or canonical_json(receipt) != canonical_json(seal_artifact({**expected, "plan_digest": document_digest(compiled)})):
        fail("reuse receipt does not match current plan authority", str(path))
    return receipt
