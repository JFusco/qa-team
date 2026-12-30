"""Run-backed, immutable authority for pre-plan managed browser discovery."""
from __future__ import annotations

import json
import os
import re
import uuid
from pathlib import Path
from typing import Any
from urllib.parse import urljoin, urlsplit, urlunsplit

from ..archive import HISTORICAL_SCHEMA_VERSION
from ..core import (SCHEMA_VERSION, document_digest, expect_int, expect_keys,
                    expect_list, expect_object, expect_string, expect_string_list,
                    fail, has_secret, seal_artifact, verify_artifact_seal)
from ..planning.intake import blocking_intake_questions
from ..planning.assertions import check_urls
from ..planning.cases import validate_workflows
from ..memory.security import validate_timestamp

ROOT = Path("mapper-discovery")
RESOURCE = ROOT / "resource.json"
MAX_ROUNDS = 3
MAX_ACTIONS = 4
READ_ONLY_ACTIONS = {"navigate", "assert-visible", "assert-hidden", "assert-enabled",
                     "assert-text", "assert-value", "assert-url", "click"}
STOP_REASONS = {"mapper-discovery-blocked", "mapper-discovery-limit-reached",
                "mapper-discovery-reconciliation-required"}


def physical_path(run_dir: Path, relative: Path | str) -> Path:
    run = Path(run_dir)
    if run != run.resolve() or not run.is_dir():
        fail("discovery run must be a physical directory", str(run))
    relative = Path(relative)
    if relative.is_absolute() or ".." in relative.parts:
        fail("discovery path must remain run-local", str(relative))
    path = run / relative
    for parent in [path, *path.parents]:
        if parent.is_symlink():
            fail("discovery paths cannot contain symlinks", str(parent))
        if parent == run:
            break
    if path.resolve() != path:
        fail("discovery path must be physical", str(path))
    return path


def read_native(run_dir: Path, relative: Path | str) -> dict[str, Any]:
    from .mapper_execution import read_mapper_authority
    relative = Path(relative)
    value = expect_object(read_mapper_authority(physical_path(run_dir, relative)), str(relative))
    if HISTORICAL_SCHEMA_VERSION is None and relative.name == "draft.json" and relative.parent.parent == ROOT / "rounds":
        expect_int(value.get("round"), "mapper-draft.round", minimum=1)
    return value


def write_native(run_dir: Path, relative: Path | str, value: Any) -> bool:
    """Publish complete bytes once; identical deterministic retries reuse them."""
    path = physical_path(run_dir, relative)
    encoded = (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    physical_path(run_dir, relative)
    created = False
    temporary = path.parent / f".{path.name}.{uuid.uuid4().hex}.tmp"
    try:
        with temporary.open("xb") as handle:
            handle.write(encoded)
            handle.flush()
            os.fsync(handle.fileno())
        try:
            os.link(temporary, path)
            created = True
            directory_fd = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(directory_fd)
            finally:
                os.close(directory_fd)
        except FileExistsError:
            if path.is_symlink() or not path.is_file() or path.read_bytes() != encoded:
                fail("native discovery artifact is immutable", str(path))
    finally:
        temporary.unlink(missing_ok=True)
    return created


def normalize_url(value: str) -> str:
    parsed = urlsplit(expect_string(value, "url"))
    if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username or parsed.password:
        fail("discovery requires a credential-free http(s) URL", "url")
    if parsed.query or parsed.fragment:
        fail("discovery destinations cannot depend on query or fragment", "url")
    host = parsed.hostname.lower()
    port = parsed.port
    netloc = f"[{host}]" if ":" in host else host
    if port and port != (443 if parsed.scheme == "https" else 80):
        netloc += f":{port}"
    return urlunsplit((parsed.scheme.lower(), netloc, parsed.path or "/", "", ""))


def origin(value: str) -> str:
    parsed = urlsplit(value)
    return f"{parsed.scheme}://{parsed.netloc}"


def packet_context(run_dir: Path) -> dict[str, Any]:
    from .mapper_execution import load_mapper_packet_authority
    intake = read_native(run_dir, "intake.json")
    if blocking_intake_questions(intake)["mapper"]:
        fail("unresolved Mapper gates deny discovery", "intake.questions")
    return {"intake": intake, **load_mapper_packet_authority(run_dir, intake)}


def validate_resource(value: Any, run_dir: Path, *, sealed: bool = True) -> dict[str, Any]:
    resource = expect_object(value, "discovery-resource")
    fields = {"schema_version", "kind", "run_id", "intake_digest", "source_intake_digest",
              "mapper_packet_digest", "endpoint", "endpoint_id", "target_id", "browser_backend",
              "browser_profile", "persona", "target_url", "allowed_origins", "allowed_effects",
              "forbidden_actions", "cleanup"}
    expect_keys(resource, "discovery-resource", required=fields | ({"content_digest"} if sealed else set()))
    if resource["schema_version"] != SCHEMA_VERSION or resource["kind"] != "mapper-discovery-resource":
        fail("unsupported discovery resource contract", "discovery-resource")
    context = packet_context(run_dir)
    packet = context["packet"]
    boundary = packet["discovery_boundary"]
    current = context["intake"]["discovery_boundary"]
    intake_digests = [document_digest(context["intake"])]
    if sealed and context["intake"]["revision"] > 1:
        # packet_context already validated this canonical predecessor's lineage.
        intake_digests.append(document_digest(read_native(run_dir, "intake.previous.json")))
    if resource["intake_digest"] not in intake_digests:
        fail("discovery resource differs from current packet authority", "discovery-resource.intake_digest")
    expected = {"run_id": run_dir.name,
                "source_intake_digest": document_digest(context["source_intake"]),
                "mapper_packet_digest": document_digest(packet),
                "browser_profile": boundary["browser_profile_id"], "persona": boundary["persona_id"],
                "target_url": normalize_url(boundary["target"]["base_url"]),
                "allowed_effects": ["navigate", "inspect-page"],
                "forbidden_actions": boundary["safety"]["forbidden_actions"],
                "cleanup": boundary["safety"]["cleanup"]}
    if normalize_url(current["target"]["base_url"]) != expected["target_url"]:
        fail("current and packet discovery targets differ", "discovery-resource.target_url")
    for key, item in expected.items():
        if resource[key] != item:
            fail("discovery resource differs from current packet authority", f"discovery-resource.{key}")
    endpoint = urlsplit(resource["endpoint"])
    if (endpoint.scheme != "http" or endpoint.hostname != "127.0.0.1" or not endpoint.port
            or endpoint.username or endpoint.password or endpoint.path not in {"", "/"}
            or endpoint.query or endpoint.fragment):
        fail("discovery transport must be credential-free loopback", "discovery-resource.endpoint")
    if not re.fullmatch(r"/devtools/browser/[a-zA-Z0-9-]+", resource["endpoint_id"]):
        fail("exact browser endpoint identity required", "discovery-resource.endpoint_id")
    if not re.fullmatch(r"[a-zA-Z0-9-]+", resource["target_id"]):
        fail("exact browser tab identity required", "discovery-resource.target_id")
    if resource["browser_backend"] not in {"playwright", "agent-browser"}:
        fail("unregistered discovery backend", "discovery-resource.browser_backend")
    origins = expect_string_list(resource["allowed_origins"], "discovery-resource.allowed_origins", nonempty=True)
    if origins != sorted(set(origins)) or any(normalize_url(item).rstrip("/") != item for item in origins):
        fail("discovery origins must be canonical and sorted", "discovery-resource.allowed_origins")
    if (not set(origins).issubset(boundary["target"]["allowed_origins"])
            or not set(origins).issubset(current["target"]["allowed_origins"])
            or origin(resource["target_url"]) not in origins):
        fail("discovery origins exceed intake authority", "discovery-resource.allowed_origins")
    if has_secret(resource):
        fail("discovery resource contains secret-like content", "discovery-resource")
    if sealed:
        verify_artifact_seal(resource, "discovery-resource")
    return resource


def load_resource(run_dir: Path) -> dict[str, Any]:
    return validate_resource(read_native(run_dir, RESOURCE), run_dir)


def round_path(number: int) -> Path:
    expect_int(number, "round", minimum=1)
    if number > MAX_ROUNDS:
        fail("discovery round limit exceeded", "round")
    return ROOT / "rounds" / f"{number:04d}"


def allowed_destinations(resource: dict, observations: list[dict]) -> set[str]:
    destinations = {resource["target_url"]}
    for observation in observations:
        for link in observation.get("links", []):
            if not link["url_parts_removed"] and link["origin"] in resource["allowed_origins"]:
                destinations.add(normalize_url(link["origin"] + link["path"]))
    return destinations


def validate_operations(value: Any, resource: dict, observations: list[dict]) -> list[dict]:
    operations = expect_list(value, "operations", nonempty=True)
    if len(operations) > MAX_ACTIONS:
        fail("at most four discovery operations per round", "operations")
    for operation in operations:
        expect_keys(expect_object(operation, "operation"), "operation",
                    required={"action", "target", "timeout_ms"})
        timeout = expect_int(operation["timeout_ms"], "operation.timeout_ms", minimum=1)
        if timeout > 30000:
            fail("discovery operation timeout exceeds 30000", "operation.timeout_ms")
        if operation["action"] == "inspect-page":
            if operation["target"] != {"kind": "document"}:
                fail("inspection requires document target", "operation.target")
        elif operation["action"] == "navigate":
            expect_keys(expect_object(operation["target"], "target"), "target", required={"kind", "value"})
            destination = normalize_url(urljoin(resource["target_url"], operation["target"]["value"]))
            if (operation["target"]["kind"] != "url" or destination not in allowed_destinations(resource, observations)
                    or origin(destination) not in resource["allowed_origins"]):
                fail("navigation destination has no authorized sealed observation", "operation.target")
        else:
            fail("unsupported discovery operation", "operation.action")
    return operations


def build_actions(resource: dict, number: int, operations: list[dict], *, previous_receipt: str | None) -> dict:
    return seal_artifact({"schema_version": SCHEMA_VERSION, "kind": "mapper-discovery-actions",
                          "run_id": resource["run_id"], "resource_digest": document_digest(resource),
                          "round": number, "previous_receipt_digest": previous_receipt,
                          "operations": operations})


def seed_actions(resource: dict) -> dict:
    return build_actions(resource, 1, [
        {"action": "navigate", "target": {"kind": "url", "value": resource["target_url"]}, "timeout_ms": 30000},
        {"action": "inspect-page", "target": {"kind": "document"}, "timeout_ms": 30000},
    ], previous_receipt=None)


def load_rounds(run_dir: Path, *, through: int | None = None) -> tuple[dict, list[dict], list[dict]]:
    """Check descriptor authority and observation-file digests independently."""
    from .host_executor import _has_unredacted_credential_field
    resource = load_resource(run_dir)
    receipts: list[dict] = []
    observations: list[dict] = []
    prior = None
    for number in range(1, MAX_ROUNDS + 1):
        directory = round_path(number)
        if not physical_path(run_dir, directory / "receipt.json").exists():
            if through is not None and number <= through:
                fail("required discovery receipt missing", str(directory))
            # An admitted unfinished round prevents acceptance, even if earlier rounds sealed.
            starts = physical_path(run_dir, directory / "starts")
            if starts.exists() and any(starts.iterdir()):
                fail("unresolved discovery start requires reconciliation", str(starts))
            continue
        if number != len(receipts) + 1:
            fail("discovery receipts must be contiguous", str(directory))
        actions = read_native(run_dir, directory / "actions.json")
        verify_artifact_seal(actions, "discovery-actions")
        expect_keys(actions, "discovery-actions", required={"schema_version", "kind", "run_id", "resource_digest", "round", "previous_receipt_digest", "operations", "content_digest"})
        if (actions["schema_version"] != SCHEMA_VERSION or actions["kind"] != "mapper-discovery-actions"
                or actions["run_id"] != run_dir.name or actions["round"] != number
                or actions["resource_digest"] != document_digest(resource)
                or actions["previous_receipt_digest"] != prior):
            fail("stale discovery round authority", str(directory))
        validate_operations(actions["operations"], resource, observations)
        if number == 1 and actions != seed_actions(resource):
            fail("seed requires exact navigation and inspection", str(directory))
        if number > 1:
            draft = read_native(run_dir, round_path(number - 1) / "draft.json")
            if draft.get("disposition") != "probe" or draft.get("operations") != actions["operations"] or draft.get("authority_digest") != prior:
                fail("discovery round is not authorized by its prior draft", str(directory))
        receipt = read_native(run_dir, directory / "receipt.json")
        expect_keys(receipt, "discovery-receipt", required={"schema_version", "kind", "run_id", "round", "resource_digest", "actions_digest", "executor", "observed_at", "duration_ms", "cleanup", "evidence", "content_digest"})
        verify_artifact_seal(receipt, "discovery-receipt")
        validate_timestamp(receipt["observed_at"], "discovery-receipt.observed_at")
        expect_int(receipt["duration_ms"], "discovery-receipt.duration_ms", minimum=0)
        if (receipt["schema_version"] != SCHEMA_VERSION or receipt["kind"] != "mapper-discovery-receipt"
                or receipt["run_id"] != run_dir.name or receipt["round"] != number
                or receipt["resource_digest"] != document_digest(resource)
                or receipt["actions_digest"] != document_digest(actions)
                or receipt["executor"] != "worker-host-for-mapper" or receipt["cleanup"] != "confirmed"):
            fail("discovery receipt authority or cleanup invalid", str(directory))
        if len(receipt["evidence"]) != len(actions["operations"]):
            fail("every discovery operation requires evidence", str(directory))
        for index, (row, operation) in enumerate(zip(receipt["evidence"], actions["operations"], strict=True), 1):
            expect_keys(row, "evidence-row", required={"descriptor", "descriptor_digest", "observation_digest"})
            evidence_id = f"mapper-r{number:04d}-o{index:04d}"
            relative = directory / "observations" / f"{index:04d}.json"
            expected = {"evidence_id": evidence_id, "kind": "ui", "redaction_status": "reviewed-safe", "path": relative.as_posix()}
            if row["descriptor"] != expected or row["descriptor_digest"] != document_digest(expected):
                fail("discovery descriptor differs from native authority", str(relative))
            observation = read_native(run_dir, relative)
            start = read_native(run_dir, directory / "starts" / f"{index:04d}.json")
            if start != {"actions_digest": document_digest(actions), "operation": index}:
                fail("discovery start authority differs", str(relative))
            if (document_digest(observation) != row["observation_digest"]
                    or observation.get("evidence_id") != evidence_id or observation.get("operation") != operation
                    or observation.get("target_id") != resource["target_id"]
                    or observation.get("cdp_endpoint_id") != resource["endpoint_id"]
                    or origin(normalize_url(observation["url"])) not in resource["allowed_origins"]
                    or has_secret(observation) or _has_unredacted_credential_field(observation)):
                fail("discovery observation provenance invalid", str(relative))
            observations.append(observation)
            for link in expect_list(observation.get("links"), "observation.links"):
                expect_keys(expect_object(link, "link"), "link", required={"name", "origin", "path", "url_parts_removed", "evidence_id"})
                expect_string(link["name"], "link.name")
                if (link["evidence_id"] != evidence_id or link["origin"] != origin(observation["url"])
                        or link["origin"] not in resource["allowed_origins"] or not isinstance(link["url_parts_removed"], bool)
                        or not link["path"].startswith("/") or normalize_url(link["origin"] + link["path"]) != link["origin"] + link["path"]):
                    fail("link destination is not bound to its native inspection", "observation.links")
                if operation["action"] != "inspect-page":
                    fail("only inspection can record link destinations", "observation.links")
        starts = physical_path(run_dir, directory / "starts")
        if read_native(run_dir, directory / "starts" / "attempt.json") != {"actions_digest": document_digest(actions)}:
            fail("discovery attempt authority differs", str(starts))
        if {p.name for p in starts.iterdir()} != {"attempt.json", *{f"{n:04d}.json" for n in range(1, len(actions["operations"]) + 1)}}:
            fail("unresolved or additional discovery start", str(starts))
        receipts.append(receipt)
        prior = document_digest(receipt)
        if through == number:
            break
    if not receipts:
        fail("native seed discovery evidence required", "mapper-discovery")
    return resource, receipts, observations


def discovery_projection(run_dir: Path) -> tuple[dict, list[dict]]:
    if load_stop(run_dir) is not None:
        fail("stopped discovery cannot produce an accepted result", "mapper-discovery")
    resource, receipts, observations = load_rounds(run_dir)
    context = packet_context(run_dir)
    packet = context["packet"]
    draft = read_native(run_dir, round_path(len(receipts)) / "draft.json")
    if draft["disposition"] != "complete" or draft["authority_digest"] != document_digest(receipts[-1]):
        fail("accepted Mapper result requires a current completed draft", "mapper-draft")
    return {
        "policy": "risk-triggered", "status": "performed", "reasons": draft["reasons"],
        "unknowns": draft["unknowns"], "agent_id": packet["agent_id"],
        "model": packet["model"], "reasoning_effort": packet["reasoning_effort"],
        "observed_at": receipts[-1]["observed_at"], "browser_profile": resource["browser_profile"],
        "persona": resource["persona"],
        "evidence": sorted([row["descriptor"] for receipt in receipts for row in receipt["evidence"]], key=lambda row: row["evidence_id"]),
        "cleanup": {"status": "completed", "evidence": [
            {"evidence_id": f"mapper-r{row['round']:04d}-cleanup", "kind": "text", "redaction_status": "reviewed-safe",
             "path": (round_path(row["round"]) / "receipt.json").as_posix()} for row in receipts], "artifacts": [],
                    "notes": "Every discovery host confirmed teardown; application data was not changed."},
    }, receipts


def load_stop(run_dir: Path) -> dict | None:
    path = physical_path(run_dir, ROOT / "stop.json")
    if not path.exists():
        return None
    value = read_native(run_dir, ROOT / "stop.json")
    expect_keys(value, "discovery-stop", required={"schema_version", "kind", "run_id", "resource_digest", "round", "reason", "reasons", "unknowns", "cleanup", "content_digest"})
    verify_artifact_seal(value, "discovery-stop")
    if (value["schema_version"] != SCHEMA_VERSION or value["kind"] != "mapper-discovery-stop"
            or value["run_id"] != run_dir.name or value["reason"] not in STOP_REASONS
            or value["resource_digest"] != document_digest(load_resource(run_dir))
            or value["cleanup"] not in {"pending", "confirmed"} or has_secret(value)):
        fail("invalid native discovery stop", "discovery-stop")
    round_path(value["round"])
    expect_string_list(value["reasons"], "discovery-stop.reasons", nonempty=True)
    expect_string_list(value["unknowns"], "discovery-stop.unknowns")
    return value


def validate_read_only_workflows(workflows: list[dict], resource: dict, observations: list[dict], packet: dict) -> None:
    validate_workflows({"workflows": workflows}, {row["evidence_id"] for row in observations}, "mapper-draft")
    check_urls(workflows, {"base_url": resource["target_url"], "allowed_origins": resource["allowed_origins"]})
    sources = {(row["kind"], row["reference"]) for row in packet["discovery_boundary"]["requirement_sources"]}
    destinations = allowed_destinations(resource, observations)
    links = [link for row in observations for link in row.get("links", []) if not link["url_parts_removed"]]
    for workflow in workflows:
        for group in ("prerequisites", "steps", "transitions"):
            for item in workflow[group]:
                source = item["source"]
                if source["kind"] in {"requirement", "user-instruction"} and (source["kind"], source["reference"]) not in sources:
                    fail("expectation must identify a supplied instruction or requirement", "workflow.source")
        for step in workflow["steps"]:
            for operation in step["execution"]:
                if operation["mutation"] != "none" or operation["action"] not in READ_ONLY_ACTIONS:
                    fail("Mapper workflows require supported read-only operations", "workflow.execution")
                if operation["action"] == "navigate":
                    destination = normalize_url(urljoin(resource["target_url"], operation["target"]["value"]))
                    if destination not in destinations:
                        fail("workflow navigation must be observed and authorized", "workflow.execution.target")
                if operation["action"] == "click":
                    target = operation["target"]
                    destination = operation["parameters"].get("destination")
                    if not isinstance(destination, str) or not destination:
                        fail("observed link activation requires a destination", "workflow.execution.parameters")
                    href = normalize_url(urljoin(resource["target_url"], destination))
                    if (target.get("kind") != "role" or target.get("role") != "link" or target.get("exact") is not True
                            or not any(link["name"] == target["name"] and link["origin"] + link["path"] == href for link in links)
                            or href not in destinations):
                        fail("click requires an exact observed authorized anchor", "workflow.execution.target")


def validate_setup_identity(run_dir: Path, setup: dict) -> None:
    if not physical_path(run_dir, RESOURCE).exists():
        return
    resource = load_resource(run_dir)
    plan_path = physical_path(run_dir, "plan.json")
    if plan_path.exists():
        plan = read_native(run_dir, "plan.json")
        if plan["contract"].get("browser_backend", "playwright") != resource["browser_backend"]:
            fail("planned browser backend differs from discovery", "orchestration-setup")
        if any(case["variants"]["browser_profile"] != resource["browser_profile"]
               or case["variants"]["persona"] != resource["persona"] for case in plan["coverage"]):
            fail("planned browser profile or persona differs from discovery", "orchestration-setup")
    for row in setup["browser_resources"]:
        if (row["tab_id"] != resource["target_id"]
                or row["browser_identity"].get("cdp_endpoint_id") != resource["endpoint_id"]
                or not set(row["allowed_origins"]).issubset(resource["allowed_origins"])):
            fail("orchestration setup differs from discovery identity or widens scope", "orchestration-setup")
