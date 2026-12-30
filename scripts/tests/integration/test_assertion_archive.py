"""Exercise the two archive eligibility paths in separate reader processes."""

import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]


def observe():
    import qa_harness as qh
    from qa_harness_lib.archive import HISTORICAL_SCHEMA_VERSION
    from qa_harness_lib.cli.finalization_learning import blocked_post_finalization_report
    from qa_harness_lib.memory.candidates import has_browser_observed_workflow_candidate
    from qa_harness_lib.memory.configuration import build_learning_session, build_memory_configuration
    from qa_harness_lib.memory.feedback import build_memory_feedback
    from qa_harness_lib.memory.run_finalization import plan_memory_promotion, project_final_report_learning
    from scripts.tests.unit.harness_plan_fixtures import plan_fixture, refresh_plan_intake
    from scripts.tests.unit.harness_result_fixtures import _orchestration_authority_fixture, handoff_fixture, triage_fixture
    from scripts.tests.unit.test_memory_delivery_v2 import NAMESPACE, _selection

    plan = plan_fixture(mode="off")
    plan["contract"]["completion_tier"] = "focused"
    plan["contract"]["capture"] = {"screenshots": "off"}
    plan["contract"]["safety"]["mutation_policy"] = "read-only"
    plan["contract"]["safety"]["cleanup"] = "not-required"
    plan["contract"]["scope"][0]["critical"] = False
    case = plan["coverage"][0]
    case.pop("capture_spec_id")
    case.update(critical=False, risk="low", required_evidence=["ui"])
    plan["coverage"] = [case]
    case["checkpoints"] = case["checkpoints"][:1]
    workflow = plan["workflows"][0]
    plan["workflows"] = [workflow]
    workflow.update(
        prerequisites=[], transitions=[], terminal_step_ids=workflow["entry_step_ids"], steps=workflow["steps"][:1]
    )
    source = {"kind": "requirement", "reference": "checkout-route"}
    step = workflow["steps"][0]
    step["source"] = source
    base = "https://staging.example.test/checkout"
    step["execution"][0].update(
        action="assert-url", target={"kind": "url", "value": base}, expected={"predicate": "url-equals", "value": base}
    )
    assignment = next(a for a in plan["agent_assignments"] if case["case_id"] in a["case_ids"])
    assignment["case_ids"] = [case["case_id"]]
    plan["agent_assignments"] = [assignment]
    refresh_plan_intake(plan)
    if HISTORICAL_SCHEMA_VERSION:
        plan["contract"]["target"].pop("deployment_identity")
        intake = plan["contract"]["intake"]
        intake["discovery_boundary"]["target"].pop("deployment_identity")
        plan["contract"]["intake"] = qh.seal_artifact(intake)
    qh.validate_plan(plan)
    config = build_memory_configuration(ROOT, mode="read-write", **NAMESPACE)
    clock = "2026-09-02T15:10:00Z"
    write_session = build_learning_session(config, plan["run_id"], as_of=clock)
    read_session = build_learning_session(config, plan["run_id"], as_of=clock, requested_mode="read-only")
    catalog = qh.seal_artifact({
        "schema_version": qh.MEMORY_SCHEMA_VERSION, "kind": "memory-catalog",
        "namespace": write_session["namespace"], "generation": 0, "records": [], "tombstones": [],
    })
    qh.validate_memory_artifact(catalog, "memory-catalog")
    selection = _selection(plan, {})
    packets = qh.build_agent_packets(plan, selection)
    packet, = packets["packets"]
    index = qh.build_agent_packet_index(plan, packets)
    observed = {"predicate": "url-equals", "value": base + "?flow=trial"}
    checkpoint = dict(checkpoint_id="open", status="fail", action_results=[], evidence_ids=["redirect"])
    handoff = handoff_fixture()
    handoff.pop("capture_indexes")
    handoff.update(packet_digest=packet["content_digest"], attempt_lineage_id=packet["attempt_lineage_id"])
    execution, = handoff["executions"]
    execution.pop("capture_index_digests")
    execution.update(observed_at=clock, checkpoint_results=[checkpoint], evidence=[
        {"evidence_id": "redirect", "kind": "ui", "summary": "Observed checkout redirect.", "redaction_status": "reviewed-safe"},
    ])
    finding, = handoff["findings"]
    finding["identity"].update(action_id=step["step_id"], failure_code="unexpected-redirect")
    finding.update(
        title="Checkout redirects to an unexpected URL", description="Checkout adds an unexpected query string.",
        preconditions=[], steps=[{"step": 1, "action": "Read the checkout URL after navigation."}],
        actual=observed["value"], expected=base, impact="The browser opens a different checkout route.",
        anchor=source, evidence_ids=["redirect"],
        acceptance_criteria=[{"criterion_id": "expected-route", "outcome": "Checkout opens the query-free URL."}],
    )
    triage = triage_fixture()
    triage["decisions"][0].update(finding_key=qh.finding_key(finding["identity"]),
                                  canonical_title=finding["title"], ticket_target_id=None)
    handoffs = [("functional.json", handoff)]
    complete = qh.complete_browser_call

    def complete_fixture_observation(state, result):
        if state["browser_calls"][-1]["before"]["execution_action"]["action"] == "assert-url":
            result = {**result, "observed": observed}
        return complete(state, result)

    # Reduce synthetic inputs in memory to get genuine sealed proof in each dialect.
    with patch.object(qh, "complete_browser_call", complete_fixture_observation):
        state, *_ = _orchestration_authority_fixture(plan, handoffs, packets, write_session)
    assert checkpoint["action_results"][0]["observed"] == observed
    receipts = {packet["attempt_lineage_id"]: qh.build_handoff_validation_receipt(plan, handoff, orchestration_state=state)}
    ledger = qh.merge_run(plan, handoffs, triage, receipts, orchestration_state=state)
    manifest = qh.build_manifest(plan, ledger, None)
    feedback = build_memory_feedback(
        plan=plan, memory_selection=selection, packet_index=index, packets=packets,
        validation_receipts=receipts, ledger=ledger,
    )
    evidence = (plan, state, handoffs, receipts, ledger, catalog)
    before = qh.document_digest(evidence)
    delivery = dict(memory_selection=selection, agent_packet_index=index, agent_packets=packets,
                    handoff_validation_receipts=receipts, memory_feedback=feedback)
    read_report, _ = qh.finalize_run(
        plan, ledger, manifest, None, learning_effective_mode=read_session["effective_mode"], **delivery,
    )
    initial, _ = qh.finalize_run(
        plan, ledger, manifest, None, learning_effective_mode=write_session["effective_mode"], **delivery,
    )
    assert read_report["completion_status"] == initial["completion_status"] == "complete"
    with patch("qa_harness_lib.memory.run_finalization.plan_memory_promotion", wraps=plan_memory_promotion) as promote:
        try:
            report = project_final_report_learning(
                session=write_session, plan=plan, ledger=ledger, handoffs=handoffs, triage=triage,
                final_report=initial, feedback=feedback, console_observations=[], catalog_before=catalog,
                evaluated_at="2026-09-02T15:15:00Z",
            )
        except qh.HarnessError as error:
            report = blocked_post_finalization_report(initial, error)
        workflow_bases = [
            row["promotion_basis"] for row in promote.call_args.args[0]["candidates"]
            if row["memory_kind"] == "workflow"
        ] if promote.called else []
    return dict(
        read=read_report["learning"],
        write=report["learning"],
        verdicts=[item["product_verdict"] for item in (read_report, initial, report)],
        workflow_bases=workflow_bases,
        intact=before == qh.document_digest(evidence),
        reachable=has_browser_observed_workflow_candidate(plan, ledger),
    )


class AssertionArchiveTests(unittest.TestCase):
    def test_process_bound_learning_rules(self):
        for historical in (True, False):
            with self.subTest(historical=historical):
                env = dict(os.environ, PYTHONPATH=os.pathsep.join(map(str, (ROOT, ROOT / "scripts"))))
                env.pop("QA_HARNESS_READ_SCHEMA", None)
                if historical:
                    env["QA_HARNESS_READ_SCHEMA"] = "browser-qa/v16"
                run = subprocess.run(
                    [sys.executable, "-B", __file__], env=env, capture_output=True, text=True, timeout=30
                )
                self.assertEqual(0, run.returncode, run.stderr)
                result = json.loads(run.stdout)
                self.assertTrue(result["intact"])
                self.assertEqual([] if historical else ["source-backed-workflow"], result["workflow_bases"])
                self.assertEqual(["fail", "fail", "fail"], result["verdicts"])
                self.assertEqual(historical, result["reachable"])
                self.assertEqual("complete", result["read"]["status"])
                self.assertEqual(0, result["read"]["contradiction_count"])
                self.assertEqual(
                    ["observational-workflow"] if historical else [], result["read"]["review_reason_codes"]
                )
                self.assertEqual("blocked" if historical else "complete", result["write"]["status"])
                if historical:
                    blocked = result["write"]
                    self.assertEqual("memory-doctor", blocked["next_action"])
                    self.assertEqual("VALIDATION_ERROR", blocked["failure"]["code"])
                    self.assertEqual(
                        "$.candidates[0].record.observations[0].payload.checkpoint_reachability[0].action_results[0].observed.value",
                        blocked["failure"]["path"],
                    )
                else:
                    self.assertEqual([], result["write"]["review_reason_codes"])


if __name__ == "__main__":
    print(json.dumps(observe()))
