"""Require an exact browser record even when v3 cannot retain that observation."""

from pathlib import Path
import copy
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import qa_harness as qh
from qa_harness_lib.memory.candidates import _observed_workflow_candidates, has_browser_observed_workflow_candidate
from qa_harness_lib.memory.operations import forget_memory
from qa_harness_lib.memory.reuse import compile_reuse_input
from qa_harness_lib.memory.security import reject_forbidden_memory_data
from qa_harness_lib.memory.store import MemoryStore
from qa_harness_lib.planning.execution import build_assignment_execution_queue
from scripts.tests.unit.harness_result_fixtures import checkpoint_result_fixture
from scripts.tests.unit.test_memory_retrieval import memory_record
from scripts.tests.unit.test_memory_delivery_v2 import _plan
from scripts.tests.unit.memory_run_finalization_fixtures import (
    prepared_finalization_run,
    finalize_prepared_run,
    EVALUATED_AT,
)
from scripts.tests.unit.test_assertion_contract import op


class AssertionMemoryTests(unittest.TestCase):
    def test_old_recipe_stays_readable_but_is_never_executable(self):
        plan = _plan()
        weak = copy.deepcopy(plan)
        weak["workflows"][0]["steps"][0]["execution"] = [op("assert-text", "visible")]
        bad = memory_record("workflow", weak, suffix="old")
        good = memory_record("workflow", plan, suffix="current")

        def seed_mixed_catalog(store, seed):
            def add_records(catalog):
                catalog["records"] = sorted(
                    [seed, good, bad], key=lambda record: (record["memory_kind"], record["memory_id"])
                )
                catalog["generation"] += 1
                return catalog

            store.compare_and_swap(add_records)

        with tempfile.TemporaryDirectory() as tmp:
            with patch("scripts.tests.unit.memory_run_finalization_fixtures.insert_record", seed_mixed_catalog):
                run = prepared_finalization_run(Path(tmp))
            store = run["store"]
            self.assertEqual({good["memory_id"], bad["memory_id"], run["record"]["memory_id"]},
                             {record["memory_id"] for record in store.load()["records"]})
            session = run["session"]
            results = qh.recall_mapper_memory(run["run_dir"], plan["contract"]["intake"])
            self.assertEqual({good["memory_id"], bad["memory_id"]},
                             {match["record"]["memory_id"] for match in results["matches"]})
            source = plan["contract"]["intake"]["discovery_boundary"]["requirement_sources"][0]
            for record in (good, bad):
                ref = {"memory_id": record["memory_id"], "record_digest": record["content_digest"], "source": source}
                data = copy.deepcopy(plan)
                data["workflows"][0] = {"reuse": ref, "fallback": plan["workflows"][0]}
                current, decisions = compile_reuse_input(data, session, results)
                self.assertEqual("fallback" if record == bad else "compiled", decisions[0]["status"])
                self.assertEqual("incompatible-execution" if record == bad else None, decisions[0]["reason"])
                qh.validate_plan(current)
            data = copy.deepcopy(plan)
            data["workflows"][0] = {"workflow_id": "place-order", "source": source}
            with self.assertRaisesRegex(qh.HarnessError, "targeted discovery"):
                compile_reuse_input(data, session, {**results, "matches": [
                    match for match in results["matches"] if match["record"]["memory_id"] == bad["memory_id"]
                ]})
            learning = finalize_prepared_run(run)
            self.assertIsNotNone(learning)
            after = MemoryStore(store.root, session["namespace"]).load()
            retained = {record["memory_id"]: record for record in after["records"]}
            self.assertEqual(good, retained[good["memory_id"]])
            self.assertEqual(bad, retained[bad["memory_id"]])
            forget_memory(str(store.root), store.namespace_id, bad["memory_id"], bad["content_digest"])
            self.assertEqual([record for record in after["records"] if record != bad], store.load()["records"])

    def test_recalled_url_segment_preserves_empty_delimiters(self):
        plan = _plan()
        origin = plan["contract"]["target"]["base_url"]
        step = plan["workflows"][0]["steps"][0]
        operation = op("assert-url")
        step["execution"] = [operation]
        source = plan["contract"]["intake"]["discovery_boundary"]["requirement_sources"][0]
        current = copy.deepcopy(plan)
        for target, expected, suffix in (
            (origin + ":443/a?", "/a?", "?"),
            (origin + ":443/a#", "/a#", "#"),
            (origin + ":443/a?", "/a", None),
            ("https://unapproved.example/a?", "/a?", None),
        ):
            with self.subTest(target=target, expected=expected):
                operation["target"]["value"] = target
                operation["expected"]["value"] = expected
                record = memory_record("workflow", plan)
                current["workflows"][0]["steps"][0] = {"reuse": {
                    "memory_id": record["memory_id"], "record_digest": record["content_digest"],
                    "step_id": step["step_id"], "source": source, "route_bindings": [{"from": "/a", "to": "/b"}],
                }}
                session, results = {"as_of": EVALUATED_AT}, {"matches": [{"record": record}]}
                if suffix is None:
                    with self.assertRaisesRegex(qh.HarnessError, "targeted discovery"):
                        compile_reuse_input(current, session, results)
                    continue
                bound, decisions = compile_reuse_input(current, session, results)
                self.assertEqual("compiled", decisions[0]["status"])
                qh.validate_plan(bound)
                rebound = bound["workflows"][0]["steps"][0]["execution"][0]
                self.assertEqual(origin + ":443/b" + suffix, rebound["target"]["value"])
                self.assertEqual("/b" + suffix, rebound["expected"]["value"])
                queue = build_assignment_execution_queue(bound, bound["agent_assignments"][0]["agent_id"])
                compiled = next(action for action in queue["actions"] if action["action"] == "assert-url")
                self.assertEqual(origin + "/b" + suffix, compiled["target"]["value"])
                self.assertEqual(origin + "/b" + suffix, compiled["expected"]["value"])

    def test_projection_and_retention(self):
        original = qh.complete_browser_call
        for value in ("", "   ", "/checkout?flow=trial", "/checkout#section", "redirect"):
            with self.subTest(value=value), tempfile.TemporaryDirectory() as tmp:
                plan = _plan()
                url = bool(value.strip())
                mixed = not url or value == "redirect"
                safe_case = plan["coverage"][1]
                if mixed:
                    safe_case["variants"]["theme"] = "dark"
                action = op("assert-url" if url else "assert-text")
                target = "/checkout" if value == "redirect" else value
                if url:
                    action["expected"]["value"] = action["target"]["value"] = target
                # The fixture fails the final functional checkpoint and passes the other cases.
                steps = plan["workflows"][0]["steps"]
                index = 0 if url and value != "redirect" else -1
                action["operation_id"] = steps[index]["execution"][0]["operation_id"]
                steps[index]["execution"] = [action]
                base = plan["contract"]["target"]["base_url"]
                expected = base + ("/checkout?flow=trial" if value == "redirect" else value) if url else value

                def complete(state, result):
                    current = state["browser_calls"][-1]["before"]["execution_action"]
                    if current["action"] == action["action"] and current["case_id"] == plan["coverage"][0]["case_id"]:
                        result = {**result, "observed": dict(predicate=action["expected"]["predicate"], value=expected)}
                    return original(state, result)

                with (
                    patch("scripts.tests.unit.test_memory_delivery_v2._plan", return_value=plan),
                    patch.object(qh, "complete_browser_call", complete),
                ):
                    run = prepared_finalization_run(Path(tmp))
                ledger = run["ledger"]
                before = qh.document_digest(ledger)
                affected = next(row for row in ledger["coverage"] if row["case"]["case_id"] == plan["coverage"][0]["case_id"])
                rows = [row for attempt in affected["executions"] for cp in attempt["checkpoint_results"]
                        for row in cp["action_results"]]
                observation = {"predicate": action["expected"]["predicate"], "value": expected}
                observed_result, = [row for row in rows if row["observed"] == observation]
                self.assertEqual("matched" if url and value != "redirect" else "mismatched", observed_result["expectation_outcome"])
                proof = [row for source in ledger["sources"] for row in source["execution_proof"]["action_results"]]
                self.assertIn(observed_result, proof)
                self.assertIsNotNone(finalize_prepared_run(run))
                run_dir = run["run_dir"]
                self.assertEqual(before, qh.document_digest(qh.read_json(run_dir / "ledger.json")))
                learning = qh.read_json(run_dir / "report.json")["learning"]
                self.assertIn(learning["status"], {"complete", "partial"})
                self.assertEqual(mixed, "observational-workflow" in learning["review_reason_codes"])
                candidates = qh.read_json(run_dir / "learning/candidates.json")["candidates"]
                observed = [row for row in candidates if row["promotion_basis"] == "browser-observed-workflow"]
                self.assertEqual([[safe_case["case_id"]]] if mixed else [],
                                 [row["record"]["selectors"]["case_ids"] for row in observed])
                queue = qh.read_json(run_dir / "learning/review-queue.json")
                self.assertLessEqual({row["candidate_id"] for row in observed}, {row["candidate_id"] for row in queue["held"]})
                authored, = [row for row in candidates if row["promotion_basis"] == "source-backed-workflow"]
                records = MemoryStore(run["store"].root, run["session"]["namespace"]).load()["records"]
                self.assertIn(authored["memory_id"], {record["memory_id"] for record in records})

    def test_url_omission_only_applies_to_absolute_assertion_observations(self):
        for action_name, value, eligible, forbidden in (
            ("navigate", "//[draft", True, False),
            ("navigate", "https://staging.example.test/checkout?x", True, True),
            ("assert-url", "https:checkout?x", True, False),
            ("assert-url", "https://staging.example.test/checkout", True, False),
            ("assert-url", "https://staging.example.test/checkout?x", False, False),
            ("assert-url", "https://user@localhost/checkout?x", True, True),
        ):
            with self.subTest(action=action_name, value=value):
                plan = _plan()
                case = plan["coverage"][0]
                plan["coverage"] = [case]
                if action_name == "assert-url":
                    plan["workflows"][0]["steps"][0]["execution"] = [op("assert-url")]
                queue = build_assignment_execution_queue(plan, plan["agent_assignments"][0]["agent_id"])
                action = next(row for row in queue["actions"] if row["action"] == action_name)
                checkpoint = checkpoint_result_fixture(
                    case_id=case["case_id"], checkpoint_id="open", sequence=2, status="fail",
                    observed={"predicate": "url-equals", "value": value}, evidence_ids=["observed-url"],
                )
                checkpoint["action_results"][0]["action_id"] = action["action_id"]
                ledger = {"coverage": [{"case": case, "executions": [{
                    "attempt_id": "attempt-url", "observed_at": EVALUATED_AT, "checkpoint_results": [checkpoint],
                }]}]}
                self.assertEqual(eligible, has_browser_observed_workflow_candidate(plan, ledger))
                authority = {"plan": qh.document_digest(plan)}
                if forbidden:
                    with self.assertRaisesRegex(qh.HarnessError, "memory URLs must exclude"):
                        _observed_workflow_candidates(plan, ledger, EVALUATED_AT, authority)
                else:
                    candidates = _observed_workflow_candidates(plan, ledger, EVALUATED_AT, authority)
                    self.assertEqual(int(eligible), len(candidates))

    def test_unsafe_absolute_urls_remain_forbidden(self):
        for url in (
            "https://user@qa.example.test/",
            "https://qa.example.test/?flow=trial",
            "https://qa.example.test/#section",
        ):
            with self.assertRaises(qh.HarnessError):
                reject_forbidden_memory_data(url)
