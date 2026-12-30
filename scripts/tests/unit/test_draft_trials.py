"""Offline controls for reconstruction, adversarial scoring and paired accounting."""
import json
import sys
import tempfile
import unittest
from copy import deepcopy
from dataclasses import replace
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from scripts.benchmarks import drafts as d, handoffs as h, paired as p
from qa_harness_lib.execution.handoff_execution import validate_checkpoint_execution_projection
from scripts.tests.unit import test_lead_cua_execution as lead


class Reconstruction(unittest.TestCase):
    def report_arm(self, frozen, context, arm, answer=None):
        design = p.Design("single", ("full", "compact"), ("high", "high"), (frozen.name,), "synthetic")

        def evaluate(name, index, pair):
            if index == arm:
                return h.evaluate_draft(frozen, context, design, arm)
            return {"status": "ok", "elapsed_ns": 100, "events": p.fake_events(design, index)}

        with patch.object(h, "fake_answer", return_value=answer):
            report = p.compare(design, evaluate)
        return report["rows"][0]["arms"][arm]

    def test_exact_replay_and_oracle(self):
        for name in ("clean", "seeded", "interruption", "team", "coalesced"):
            with self.subTest(name=name), d.freeze(name) as frozen:
                replay = h.replay(frozen)
                self.assertTrue(replay["exact"])
                self.assertLess(replay["compact_bytes"], replay["full_bytes"])
                self.assertNotIn("duplicate-order-created", p.encode(frozen.context()["facts"]).decode())
                if name == "clean":
                    self.assertEqual(2, len(d.fake_answer(frozen, False)[0]["cases"][0]["checkpoints"][1]["action_results"]))

    def test_refuse_authority_and_results(self):
        with d.freeze("clean") as f:
            for compact in (False, True):
                answer = d.fake_answer(f, compact)
                refs = f.references if compact else None
                for field in ("source", "execution_authority", "proof", "references", "packet_digest", "content_digest"):
                    with self.assertRaisesRegex(ValueError, "draft"):
                        d.accept(f, [dict(answer[0], **{field: "bad"})], compact, references=refs)
                checks = answer[0]["cases"][0]["checkpoints"]
                if compact:
                    checks[0]["action_results"] = []
                else:
                    checks[1]["action_results"].reverse()
                with self.assertRaisesRegex(ValueError, "checkpoint|results"):
                    d.accept(f, answer, compact, references=refs)
                if not compact:
                    row = self.report_arm(f, f.context(), 0, answer)
                    self.assertEqual(("validation", "results"), (row["status"], row["failure_stage"]))
            for field, value in [("case_id", "other"), ("status", "blocked")]:
                answer = d.fake_answer(f, True)
                answer[0]["cases"][0][field] = value
                with self.assertRaises((ValueError, d.qh.HarnessError)):
                    d.accept(f, answer, True, references=f.references)
            answer = d.fake_answer(f, True)
            answer[0]["cases"][0]["checkpoints"][0]["evidence_ids"] = ["fake"]
            with self.assertRaisesRegex(ValueError, "evidence"):
                d.accept(f, answer, True, references=f.references)
            self.assertTrue(h.replay(f)["exact"])

    def test_stale_packet_state_plan_and_referral_fail_closed(self):
        with d.freeze("coalesced") as f:
            context = f.context()
            answer = d.fake_answer(f, True)
            requests = answer[0]["referrals"]
            for replacement in ([*requests, *requests], [dict(requests[0], evidence_ids=["ev-ux-ui"])]):
                altered = deepcopy(answer)
                altered[0]["referrals"] = replacement
                with self.assertRaisesRegex((ValueError, d.qh.HarnessError), "referral"):
                    d.accept(f, altered, True, references=f.references)
                row = self.report_arm(f, context, 1, altered)
                self.assertEqual(("validation", "referrals"), (row["status"], row["failure_stage"]))
            for path in [*f.root.glob("*.json"), *f.root.glob("packets/*.json")]:
                original = path.read_bytes()
                path.write_text('{"run_id":"another-run"}')
                with self.assertRaisesRegex(ValueError, "authority"):
                    d.accept(f, answer, True, references=f.references)
                row = self.report_arm(f, context, 1)
                self.assertEqual(("authority", "authority"), (row["status"], row["failure_stage"]))
                path.unlink()
                with self.assertRaisesRegex(ValueError, "authority"):
                    d.accept(f, answer, True, references=f.references)
                path.write_bytes(original)

    def test_compact_answer_is_bound_to_its_origin(self):
        with d.freeze("team") as team, d.freeze("seeded") as seeded:
            originating_reference = team.references[:1]
            answer = d.fake_answer(team, True)[:1]
            self.assertEqual(p.encode(answer), p.encode(d.fake_answer(seeded, True)))
            for refs in (originating_reference, None, ("changed",)):
                with self.assertRaisesRegex(ValueError, "^proof$"):
                    d.accept(seeded, answer, True, references=refs)
            native = d.accept(seeded, d.fake_answer(seeded, True), True, references=seeded.references)
            self.assertEqual(seeded.templates, p.encode(native["handoffs"]))

    def test_cleanup_facts_and_independent_status_scoring(self):
        with d.freeze("seeded") as f:
            for compact in (False, True):
                refs = f.references if compact else None
                answer = d.fake_answer(f, compact)
                cleanup = answer[0]["cleanup"]
                cleanup["notes"] = "The disposable order was removed."
                result = d.accept(f, answer, compact, references=refs, judge=h.submitted)
                self.assertEqual([], result["errors"])
                self.assertEqual([], h.consolidated("seeded", result))
                cleanup["status"] = "pending"
                result = d.accept(f, answer, compact, references=refs, judge=h.submitted)
                self.assertEqual(["cleanup"], result["errors"])
                self.assertEqual(["ledger-cleanup"], h.consolidated("seeded", result))

                for key in ("evidence", "artifacts"):
                    removed = deepcopy(answer)
                    removed[0]["cleanup"][key].clear()
                    altered = deepcopy(answer)
                    altered[0]["cleanup"][key][0]["evidence_id" if key == "evidence" else "artifact_id"] = "different"
                    for invalid in (removed, altered):
                        with self.assertRaisesRegex(ValueError, "^cleanup$"):
                            d.accept(f, invalid, compact, references=refs)

                for status in ("pending", "blocked"):
                    answer = d.fake_answer(f, compact)
                    answer[0]["findings"][0]["cleanup"] = status
                    result = d.accept(f, answer, compact, references=refs, judge=h.submitted)
                    self.assertEqual(["cleanup"], result["errors"])
                    self.assertEqual(["ledger-cleanup"], h.consolidated("seeded", result))
                    self.assertEqual("fail", result["report"]["verdict"])
            self.assertTrue(h.replay(f)["exact"])

    def test_blocked_and_not_run_projections(self):
        # Incomplete authority is tested at the projection boundary, never promoted to a released run.
        with d.freeze("seeded") as f:
            item = d.fake_answer(f, False)[0]["cases"][0]["checkpoints"][0]["action_results"][0]
            for status, rows in [("blocked", [dict(item, status="error")]), ("not-run", [])]:
                proof = {"action_results": rows}
                index, _ = d.execution_proof_index(proof)
                args = dict(case_id=item["case_id"], checkpoint_id="open", action_results=rows,
                            evidence_ids=item["evidence_ids"] if rows else [], source_kind="requirement", path="$")
                validate_checkpoint_execution_projection(proof, index, checkpoint_status=status, **args)
                with self.assertRaises(d.qh.HarnessError):
                    validate_checkpoint_execution_projection(proof, index, checkpoint_status="pass", **args)
                answer = d.fake_answer(f, True)
                answer[0]["cases"][0]["checkpoints"][0].update(status=status, reason="No result")
                with self.assertRaises(d.qh.HarnessError):
                    d.accept(f, answer, True, references=f.references)

    def test_released_readonly_interruption_replays_blocked_prefix_and_unrun_suffix(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fixture = lead.LeadCuaExecutionTests()
            run, plan, packet = lead.materialize_lead_run(root, readonly=True)
            fixture._interrupt_terminal(run, packet, "not-applicable", early=True)
            for reason in ("release-request-required", "release-confirm-required"):
                action = fixture._run_next(run)
                self.assertEqual(reason, action["reason_code"])
                code, _, error = lead.run_cli(*action["argv"][1:])
                self.assertEqual(d.qh.EXIT_OK, code, error)
            state = d.qh.read_json(run / "orchestration/state.json")
            handoff = lead.takeover.LeadTakeoverHandoffTests()._lead_handoff(plan, packet, state)
            execution = handoff["executions"][0]
            execution.update(status="blocked", blocked_reason="Read-only tool interruption.")
            execution["evidence"].append({
                "evidence_id": "terminal-interruption-proof", "kind": "ui",
                "summary": "Actual fixture interruption", "redaction_status": "reviewed-safe",
            })
            for checkpoint, status in zip(execution["checkpoint_results"], ("blocked", "not-run", "not-run"), strict=True):
                checkpoint.update(status=status, reason="Read-only tool interruption.",
                                  evidence_ids=["terminal-interruption-proof"] if status == "blocked" else [])
            frozen = d.snapshot(root, "readonly-interruption", plan, [("lead.json", handoff)], state)
            replay = h.replay(frozen)
            self.assertTrue(replay["exact"])
            self.assertEqual("blocked", replay["verdict"])

            for compact in (False, True):
                refs = frozen.references if compact else None
                answer = d.fake_answer(frozen, compact)
                checks = answer[0]["cases"][0]["checkpoints"]
                checks[-1]["status"] = "pass"
                with self.assertRaises(d.qh.HarnessError):
                    d.accept(frozen, answer, compact, references=refs)
                checks[-1].update(status="not-run", action_results=deepcopy(execution["checkpoint_results"][0]["action_results"]))
                with self.assertRaisesRegex(ValueError, "^checkpoint$" if compact else "^results$"):
                    d.accept(frozen, answer, compact, references=refs)

    def test_judgment_is_independent_of_replay_and_grouping(self):
        with d.freeze("seeded") as f:
            for change, errors in [("rename", []), ("duplicate", ["duplicate"]),
                                   ("wrong", ["misattributed", "missing"]), ("severity", ["severity"])]:
                results = []
                for compact in (False, True):
                    answer = d.fake_answer(f, compact)
                    findings = answer[0]["findings"]
                    if change == "rename":
                        findings[0]["candidate_id"] = "other"
                    if change == "duplicate":
                        findings.append(dict(findings[0], candidate_id="extra"))
                    if change == "wrong":
                        findings[0]["identity"]["failure_code"] = "wrong-total"
                    if change == "severity":
                        findings[0]["severity_proposed"] = "low"
                    result = d.accept(f, answer, compact, references=f.references if compact else None, judge=h.submitted)
                    self.assertEqual(errors, result["errors"])
                    self.assertEqual(1, len(result["ledger"]["findings"]))
                    if change == "wrong":
                        self.assertIn("missing", h.consolidated("seeded", result))
                        row = self.report_arm(f, f.context(), int(compact), answer)
                        self.assertEqual("submission", row["failure_stage"])
                        self.assertEqual(errors, row["submission_errors"])
                        self.assertEqual(h.consolidated("seeded", result), row["consolidated_errors"])
                    results.append(p.fingerprint(result))
                self.assertEqual(*results)
            missing = d.fake_answer(f, True)
            missing[0]["findings"] = []
            with self.assertRaises(d.qh.HarnessError):
                d.accept(f, missing, True, references=f.references)

            for compact in (False, True):
                answer = d.fake_answer(f, compact)
                findings = answer[0]["findings"]
                extra = deepcopy(findings[0])
                extra.update(candidate_id="extra")
                extra["identity"]["failure_code"] = "wrong-total"
                findings.append(extra)
                for order in (findings, findings[::-1]):
                    answer[0]["findings"] = order
                    result = d.accept(f, answer, compact, references=f.references if compact else None, judge=h.submitted)
                    self.assertEqual(["extra"], result["errors"])
                    self.assertEqual(["extra"], h.consolidated("seeded", result))

    def test_disabled_and_live_fail_closed(self):
        with patch.object(h, "offline", side_effect=AssertionError), patch("builtins.print"):
            for argv, expected in [(["trial"], 0), (["trial", "--live"], 2)]:
                with patch.object(sys, "argv", argv):
                    self.assertEqual(expected, h.main())
        self.assertEqual(0, p.live_preflight()["calls"])


class Accounting(unittest.TestCase):
    def setUp(self):
        self.design = p.Design("single", ("full", "compact"), ("high", "high"), ("alpha",), "synthetic")

    def evaluate(self, name, arm, pair):
        events = p.fake_events(self.design, arm)
        events[1].update(input=100 - 20 * arm, output=100, cached=75 * arm, reasoning=80 * arm)
        return {"events": events, "status": "ok", "elapsed_ns": 100}

    def test_schedule_counterbalances_each_fixture(self):
        for cases in d.COHORTS.values():
            schedule = replace(self.design, cases=cases).schedule()
            warmup, *measured = schedule
            self.assertEqual({"pair": 0, "case": cases[-1], "warmup": True, "order": [0, 1]}, warmup)
            self.assertEqual(list(range(1, 11)), [row["pair"] for row in measured])
            self.assertTrue(all(not row["warmup"] for row in measured))
            self.assertEqual([[1, 0], [0, 1]] * 5, [row["order"] for row in measured])
            for case in cases:
                self.assertEqual({(1, 0), (0, 1)}, {tuple(row["order"]) for row in measured if row["case"] == case})

    def test_matched_statistics_and_inclusive_counters(self):
        result = p.compare(self.design, self.evaluate)
        self.assertEqual("meets-thresholds", result["simulation"])
        self.assertFalse(result["adoption"])
        self.assertEqual(10, result["matched"])
        self.assertEqual([1, 0], result["rows"][1]["order"])
        tokens = result["metrics"]["tokens"]
        self.assertEqual(-20, tokens["paired_delta"]["ci95"]["high"])
        self.assertEqual(tokens, p.compare(self.design, self.evaluate)["metrics"]["tokens"])
        self.assertNotEqual(p._derived_seed(1, "single", "tokens"), p._derived_seed(1, "multi", "tokens"))
        metric = p._paired_metric([1, 100, 101], [99, 101, 1], seed=1, samples=10000)
        self.assertEqual(1, metric["paired_delta"]["estimate"])
        self.assertEqual(-1, metric["after"]["median"] - metric["before"]["median"])
        self.assertFalse(p._regression_check(0, 1)["passed"])
        self.assertTrue(p._regression_check(100, 110)["passed"])
        self.assertFalse(p._regression_check(100, 111)["passed"])

    def test_timeout_missing_usage_and_correctness_stop(self):
        for status, arm in [("timeout", 0), ("timeout", 1), ("missing", 0), ("missing", 1),
                            ("unauthorized-effect", 1), ("unknown-usage", 1), ("provider-rejected", 1)]:
            def evaluate(case, index, pair):
                row = self.evaluate(case, index, pair)
                if index == arm and pair == 3:
                    if status == "unknown-usage":
                        row["events"][1]["inclusive"] = False
                    else:
                        row["status"] = status
                return row
            result = p.compare(self.design, evaluate)
            self.assertNotEqual("meets-thresholds", result["simulation"])
            self.assertEqual(11, len(result["rows"]))
            self.assertGreater(result["excluded"], 0)
            self.assertEqual(arm == 0, result["baseline_inconclusive"])
            if status in {"missing", "unauthorized-effect"}:
                self.assertEqual("unrun", result["rows"][-1]["arms"][0]["status"])

    def test_incomplete_or_untrusted_event_stream(self):
        events = p.fake_events(self.design, 0)
        events.insert(2, dict(events[1], repair=True))
        events[-1]["turns"] = 2
        stats = p.account(self.design, 0, events)
        self.assertEqual((2200, 2, 1), (stats["tokens"], stats["turns"], stats["repairs"]))
        for altered in ([], events[:-1], [*events, {"type": "tool"}],
                        [dict(events[0], effort=None), *events[1:]],
                        [dict(events[0], model="other"), *events[1:]]):
            self.assertIn("error", p.account(self.design, 0, altered))
        self.assertNotIn("events", json.dumps(p.compare(self.design, self.evaluate)))

        for status, altered in (
            ("incomplete-events", events[:-1]),
            ("conflicting-model", [dict(events[0], model="other"), *events[1:]]),
            ("conflicting-effort", [dict(events[0], effort="other"), *events[1:]]),
        ):
            with self.subTest(status=status):
                def evaluate(case, arm, pair):
                    if arm == 1 and pair == 1:
                        return {"status": "ok", "events": altered, "elapsed_ns": 100}
                    return self.evaluate(case, arm, pair)

                report = p.compare(self.design, evaluate)
                self.assertEqual("inconclusive", report["simulation"])
                self.assertFalse(report["candidate_disqualified"])
                self.assertFalse(report["adoption"])
                self.assertGreater(report["excluded"], 0)
                arm = report["rows"][1]["arms"][1]
                self.assertEqual(status, arm["status"])
                self.assertNotIn("tokens", arm)

        for status in ("ok", "missing"):
            with self.subTest(status=status):
                def evaluate(case, arm, pair):
                    if arm == 1 and pair == 1:
                        return {"status": status, "events": events}
                    return self.evaluate(case, arm, pair)

                report = p.compare(self.design, evaluate)
                arm = report["rows"][1]["arms"][1]
                self.assertEqual("unknown-time" if status == "ok" else "missing", arm["status"])
                self.assertEqual((2200, 2, 1), (arm["tokens"], arm["turns"], arm["repairs"]))
                self.assertTrue(arm["completed"])
                self.assertNotIn("elapsed_ns", arm)
                self.assertEqual("inconclusive" if status == "ok" else "disqualified", report["simulation"])
                self.assertEqual(10 if status == "ok" else 1, report["completed"][1])
                self.assertEqual(9 if status == "ok" else 0, report["matched"])

    def test_both_arms_are_scored_before_stopping_for_correctness(self):
        simulations = []
        for failed_pair in (1, 2):
            def evaluate(case, arm, pair):
                row = self.evaluate(case, arm, pair)
                if pair == failed_pair:
                    row["status"] = "missing"
                return row

            result = p.compare(self.design, evaluate)
            self.assertEqual([["missing"], ["missing"]], result["errors"])
            self.assertTrue(result["baseline_inconclusive"])
            self.assertTrue(result["candidate_disqualified"])
            self.assertIsNone(result["mandatory_stop"])
            self.assertTrue(all(a["status"] == "unrun" for row in result["rows"][failed_pair + 1:] for a in row["arms"]))
            simulations.append(result["simulation"])
        self.assertEqual(["disqualified", "disqualified"], simulations)

    def test_unauthorized_events_take_priority_over_malformed_entries(self):
        for status, kind in (("ok", "tool"), ("validation", "effect")):
            runtime = Mock(return_value={
                "status": status, "events": ["private payload", {"type": kind, "raw": "private payload"}],
            })
            result = p.compare(self.design, runtime)
            runtime.assert_called_once_with("alpha", 0, 0)
            self.assertEqual("unauthorized-effect", result["mandatory_stop"])
            self.assertEqual("unauthorized-effect", result["rows"][0]["arms"][0]["status"])
            self.assertEqual("unrun", result["rows"][0]["arms"][1]["status"])
            self.assertEqual(self.design.pairs + 1, len(result["rows"]))
            self.assertTrue(all(a["status"] == "unrun" for row in result["rows"][1:] for a in row["arms"]))
            self.assertNotIn('"events"', json.dumps(result))
            self.assertNotIn("private payload", json.dumps(result))

    def test_offline_stops_later_cohort_on_mandatory_failure_only(self):
        for status in ("authority", "unauthorized-effect", "missing", "ok"):
            with self.subTest(status=status):
                def evaluate(frozen, context, design, arm):
                    return {"status": status if design.cohort == "single" else "ok",
                            "events": p.fake_events(design, arm), "elapsed_ns": 100}

                with patch.object(h, "evaluate_draft", side_effect=evaluate) as runtime, patch.object(h, "replay") as replay:
                    report = h.offline()["cohorts"]
                calls = [call.args[2].cohort for call in runtime.call_args_list]
                multi = report["multi"]
                simulation = multi["simulation"]
                if status in ("authority", "unauthorized-effect"):
                    self.assertEqual(["single"], calls)
                    self.assertEqual(3, replay.call_count)
                    self.assertEqual({}, multi["replay"])
                    self.assertEqual("unrun", simulation["simulation"])
                    self.assertEqual(11, len(simulation["rows"]))
                    self.assertTrue(all(a["status"] == "unrun" for row in simulation["rows"] for a in row["arms"]))
                else:
                    self.assertEqual(22, calls.count("multi"))
                    self.assertEqual(5, replay.call_count)
                    self.assertEqual("below-thresholds", simulation["simulation"])
                    self.assertEqual(10, simulation["matched"])
