"""Controlled host fixture: exercises native execution; never claims a live browser."""
from __future__ import annotations

import copy
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import qa_harness as qh
from qa_harness_lib.cli.mapper_discovery_commands import apply_mapper_draft, validate_discovery_resource_command
from qa_harness_lib.orchestration.mapper_discovery import ROOT, packet_context, read_native, round_path, write_native
from qa_harness_lib.orchestration.mapper_discovery_executor import execute_mapper_discovery


class ControlledDiscoveryHost:
    teardown_confirmed = False
    def __init__(self, resource: dict, *, cleanup=True, fail=False):
        self.resource = resource
        self.url = resource["target_url"]
        self.calls = []
        self.cleanup = cleanup
        self.fail = fail

    def call(self, method, **payload):
        from qa_harness_lib.orchestration.host_executor import HostFailure
        self.calls.append((method, payload))
        if method == "attach":
            return {"attached": True}
        if method == "preflight":
            return {"supported": True}
        if self.fail:
            raise HostFailure("controlled-attachment-failure")
        operation = payload["action"]
        if operation["action"] == "navigate":
            self.url = operation["target"]["value"]
        from qa_harness_lib.orchestration.mapper_discovery import origin
        return {"target_id": self.resource["target_id"], "cdp_endpoint_id": self.resource["endpoint_id"],
                "url": self.url, "snapshot": '- heading "Learning authority"\n- text: read-write',
                "links": [{"name": "Open project", "origin": origin(self.url), "path": "/project", "url_parts_removed": False}] if operation["action"] == "inspect-page" else [],
                "mutation_outcome": "not-applicable"}

    def close(self):
        from qa_harness_lib.orchestration.host_executor import HostFailure
        self.teardown_confirmed = self.cleanup
        if not self.cleanup:
            raise HostFailure("controlled-cleanup-uncertain")


def prepare_resource(run: Path, intake: dict) -> dict:
    context = packet_context(run)
    packet = context["packet"]
    boundary = packet["discovery_boundary"]
    from qa_harness_lib.orchestration.mapper_discovery import normalize_url
    resource = {"schema_version": qh.SCHEMA_VERSION, "kind": "mapper-discovery-resource", "run_id": run.name,
        "intake_digest": qh.document_digest(intake), "source_intake_digest": qh.document_digest(context["source_intake"]),
        "mapper_packet_digest": qh.document_digest(packet), "endpoint": "http://127.0.0.1:9222/",
        "endpoint_id": "/devtools/browser/local-fixture", "target_id": "fixture-tab", "browser_backend": "playwright",
        "browser_profile": boundary["browser_profile_id"], "persona": boundary["persona_id"],
        "target_url": normalize_url(boundary["target"]["base_url"]), "allowed_origins": sorted(boundary["target"]["allowed_origins"]),
        "allowed_effects": ["navigate", "inspect-page"], "forbidden_actions": boundary["safety"]["forbidden_actions"], "cleanup": boundary["safety"]["cleanup"]}
    write_native(run, ROOT / "resource-input.json", resource)
    validate_discovery_resource_command(SimpleNamespace(run_dir=run, input=run/ROOT/"resource-input.json", receipt_out=run/ROOT/"resource.json"), lambda _: None)
    return read_native(run, ROOT / "resource.json")


def execute_round(run: Path, resource: dict, number=1, *, cleanup=True, fail=False):
    host = ControlledDiscoveryHost(resource, cleanup=cleanup, fail=fail)
    output = []
    with patch('qa_harness_lib.orchestration.mapper_discovery_executor.make_browser_host', return_value=host):
        execute_mapper_discovery(SimpleNamespace(run_dir=run, round=number, cdp_endpoint=resource["endpoint"], max_actions=4), output.append)
    return host, output[-1]


def submit_draft(run: Path, workflows: list, *, number=1, disposition="complete", operations=None, reasons=None, unknowns=None):
    receipt = read_native(run, round_path(number)/"receipt.json")
    draft = {"round": number, "authority_digest": qh.document_digest(receipt), "disposition": disposition,
             "operations": operations or [], "workflows": workflows,
             "reasons": ["Controlled native host fixture discovery."] if reasons is None else reasons,
             "unknowns": [] if unknowns is None else unknowns}
    write_native(run, round_path(number)/"draft.json", draft)
    output = []
    apply_mapper_draft(SimpleNamespace(run_dir=run, round=number, input=run/round_path(number)/"draft.json"), output.append)
    return output[-1]


def materialize_mapper_discovery(run: Path, plan: dict, intake: dict) -> dict:
    resource = prepare_resource(run, intake)
    execute_round(run, resource)
    workflows = copy.deepcopy(plan["workflows"])
    # Old fixtures used prose checkout steps. The new native fixture maps read-only observations.
    for workflow in workflows:
        for step in workflow["steps"]:
            for operation in step["execution"]:
                operation.update(action="assert-visible", target={"kind": "document"}, parameters={},
                                 expected={"predicate": "visible", "value": True}, mutation="none")
            if step["source"]["kind"] == "browser-observation":
                step["source"]["reference"] = "mapper-r0001-o0002"
        for group in ("prerequisites", "transitions"):
            for item in workflow[group]:
                if item["source"]["kind"] == "browser-observation":
                    item["source"]["reference"] = "mapper-r0001-o0002"
    submit_draft(run, workflows)
    result = read_native(run, "mapper-result.json")
    plan["contract"]["discovery"] = result["discovery"]
    plan["workflows"] = result["workflows"]
    return result
