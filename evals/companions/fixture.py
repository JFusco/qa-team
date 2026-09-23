"""Synthetic inputs for live trials; only the shipped harness produces receipts."""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import platform
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from qa_harness_lib.core import SCHEMA_VERSION, atomic_write_json, read_json, seal_artifact
from qa_harness_lib.planning.intake import build_intake_template
from qa_harness_lib.planning.plan_templates import build_plan_template


def operation(name, *, value=None, artifact_id=None):
    action = {"operation_id": name, "action": name, "target": {"kind": "document"},
              "parameters": {}, "expected": {"predicate": "diagnostic-status", "value": "captured"},
              "mutation": "none", "timeout_ms": 5000}
    if name == "navigate":
        action.update(target={"kind": "url", "value": "/"}, expected={"predicate": "url-equals", "value": "/"})
    elif name == "read":
        action.update(action="assert-text", target={"kind": "css", "value": "#readback"}, parameters={"value": "Real fixture"}, expected={"predicate": "text-equals", "value": "Real fixture"})
    elif name.startswith("click-"):
        action.update(action="click", target={"kind": "css", "value": "#" + name[6:]}, expected={"predicate": "url-equals", "value": "/"})
        if name == "click-save":
            action["mutation"] = "create"
    elif name == "read-records":
        action.update(action="assert-text", target={"kind": "css", "value": "#records"}, parameters={"value": value}, expected={"predicate": "text-equals", "value": value})
    elif name == "performance-start":
        action["expected"]["value"] = "running"
    elif name == "performance-stop":
        action["expected"]["value"] = "complete"
    elif name == "heap-compare":
        action["parameters"] = {"baseline_id": "before", "target_id": "after"}
        action["expected"]["value"] = "complete"
    elif name in {"session-save", "session-restore", "session-forget"}:
        action["parameters"] = {"persona_id": "default-user"}
        if name != "session-forget":
            action["parameters"]["persona_check"] = {"target": {"kind": "test-id", "value": "signed-in-user"}, "value": "qa-user"}
        action["expected"] = {"predicate": "session-status", "value": {"session-save": "saved", "session-restore": "restored", "session-forget": "forgotten"}[name]}
    if artifact_id:
        action["parameters"]["artifact_id"] = artifact_id
    return action


def case_operations(case):
    actions = [operation("navigate"), operation("read")]
    for item in case["operations"]:
        action = operation(item["action"], value=item.get("value"), artifact_id=item.get("artifact_id"))
        action["operation_id"] = f"operation-{len(actions)}"
        actions.append(action)
    return actions


def prepare(workspace, connection, case):
    """Bootstrap real reducer authority up to the first browser assignment."""
    run_id, origin = "companion-trial", connection["origin"]
    now = lambda: datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    def cli(argv):
        result = subprocess.run([sys.executable, "-B", str(ROOT / "scripts/qa_harness.py"), *argv], capture_output=True, text=True, timeout=40)
        if result.returncode:
            raise RuntimeError(result.stderr[-2000:])
        return json.loads(result.stdout)

    run = Path(cli(["init-run", "--workspace-root", str(workspace), "--run-id", run_id, "--as-of", now(), "--learning-mode", "off"])["run_dir"])
    objective = "Exercise one explicitly synthetic local companion-skill fixture."
    intake = build_intake_template(run_id, objective=objective, base_url=origin, environment="Disposable fixture", environment_class="local", allowed_origins=[origin], mutation_policy="test-data-only", cleanup="not-required")
    source = {"kind": "user-instruction", "reference": "Synthetic companion evaluation; never production evidence."}
    intake["discovery_boundary"]["authentication_boundary"] = "Fresh fixture profile, qa-user persona, no real credentials."
    intake["discovery_boundary"]["requirement_sources"] = [source]
    for role in intake["role_assessments"]:
        if role["role"] == "ux-accessibility":
            role.update(status="not-needed", reasons=["This isolated case evaluates browser execution and diagnostics."])
    intake = seal_artifact(intake)
    atomic_write_json(run / "intake.json", intake)
    contract = build_plan_template(run_id)["contract"]
    contract.update(objective=objective, intake=intake, capture={"screenshots": "off"}, safety=intake["discovery_boundary"]["safety"], browser_backend=case["backend"])
    contract["target"] = {**intake["discovery_boundary"]["target"], "build_ref": "Synthetic companion fixture", "git_sha": "0" * 40}
    contract["browser_profiles"] = [{"profile_id": "chrome-desktop", "browser": "chromium", "version": connection["browser_version"].split("/")[-1], "os": {"platform": platform.system().lower(), "arch": platform.machine()}, "viewport": {"width": 1280, "height": 720}}]
    contract["personas"] = [{"persona_id": "default-user", "test_account_ref": "Synthetic qa-user, no external authentication."}]
    contract["scope"] = [{"scope_id": "fixture", "kind": "workflow", "critical": False, "includes": [objective], "excludes": []}]
    steps = [{"step_id": f"step-{index}", "action": action["action"], "expected_state": "The declared fixture requirement is observed.", "source": source, "execution": [action]} for index, action in enumerate(case_operations(case))]
    transitions = [{"transition_id": f"transition-{i}", "from_step_id": steps[i-1]["step_id"], "to_step_id": steps[i]["step_id"], "condition": "Prior checkpoint completed.", "unmet_behavior": "Retain the mismatch and stop dependent work.", "source": source} for i in range(1, len(steps))]
    flow = {"workflow_id": "fixture", "title": objective, "prerequisites": [{"prerequisite_id": "server", "statement": "The disposable fixture is running.", "source": source}], "entry_step_ids": [steps[0]["step_id"]], "terminal_step_ids": [steps[-1]["step_id"]], "steps": steps, "transitions": transitions}
    checkpoints = [{"checkpoint_id": step["step_id"], "workflow_step_id": step["step_id"], **({"via_transition_id": f"transition-{i}"} if i else {})} for i, step in enumerate(steps)]
    coverage = [{"case_id": f"fixture.{role}", "scope_id": "fixture", "module_id": "fixture", "workflow_id": "fixture", "scenario_id": "exercise", "title": objective, "risk": "medium", "critical": False, "owner": role, "variants": {"browser_profile": "chrome-desktop", "persona": "default-user"}, "expected_invariants": ["fixture-requirement"], "required_evidence": ["ui", "console"], "checkpoints": checkpoints} for role in ("functional", "regression")]
    if case["routing"]:
        contract["companion_requests"] = [{"skill": case["skill"], "reason": "Focused companion evaluation requested.", "case_ids": [row["case_id"] for row in coverage]}]
    atomic_write_json(run / "plan-input.json", {"schema_version": SCHEMA_VERSION, "kind": "plan", "run_id": run_id, "knowledge_policy": "explicit", "contract": contract, "workflows": [flow], "coverage": coverage})
    for _ in range(20):
        action = cli(["run-next", "--run-dir", str(run), "--evaluated-at", now()])["actions"][0]
        reason = action["reason_code"]
        if reason in {"browser-binding-open-required", "claim-request-required"}:
            return run, action["assignment"]["assignment_id"]
        if reason == "orchestration-setup-required":
            plan = read_json(run / "plan.json")
            assignments = [{"assignment_id": a["agent_id"], "title": a["title"], "roster_slot": a["roster_slot"], "task_label": a["task_label"], "role": a["roles"][0], "browser_resource_id": "fixture-browser", "authentication_state_id": "fixture-anonymous", "mutation_keys": [], "namespace_keys": [], "depends_on_assignment_ids": [], "execution_wave": i} for i, a in enumerate(plan["agent_assignments"])]
            resource = {"resource_id": "fixture-browser", "browser_id": "fixture-chromium", "tab_id": connection["target_id"], "tab_id_source": "provider-tab-id", "browser_identity": connection["browser_identity"], "session_aliases": [{"agent_id": "lead", "session_browser_id": "fixture-chromium"}], "authentication_state_id": "fixture-anonymous", "allowed_origins": [origin], "capture_capability": "unavailable"}
            atomic_write_json(Path(action["required_input"]["path"]), {"lead_agent_id": "lead", "lead": {"agent_id": "lead", "title": "QA Lead", "role": "lead"}, "browser_resources": [resource], "assignments": assignments, "parallel_browser_execution": "off"})
        elif reason == "browser-bootstrap-observation-required":
            atomic_write_json(Path(action["required_input"]["path"]), {"allocations": [], "coordination": {"checked_before_allocation": True, "mid_turn_coordinate_handoff": False, "same_turn_resume": False, "collaboration_channel": False, "max_concurrent_bindings": 0, "evidence_ids": ["live-fixture-browser"]}})
        elif action["action_kind"] == "command" or reason == "plan-required":
            cli(action["argv"][1:])
        else:
            raise RuntimeError(reason)
    raise RuntimeError("Fixture bootstrap exceeded its action budget")
