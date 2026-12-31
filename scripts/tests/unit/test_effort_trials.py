"""An effort comparison must neither grant native authority nor change defaults."""
from collections import defaultdict
from copy import deepcopy
import json
import sys
import unittest
from unittest.mock import patch

from scripts.benchmarks import effort as trial
from qa_harness_lib.planning.model_policy import build_model_policy


class EffortTrials(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = trial.dataset()
        cls.design = trial.Design("readonly-functional", ("high", "medium"), ("high", "medium"),
                                  tuple(cls.inputs), "test", pairs=12)

    def test_only_effort_changes_and_counterbalanced_full_drafts(self):
        orders = defaultdict(list)
        for pair in self.design.schedule()[1:]:
            orders[pair["case"]].append(pair["order"][0])
        for key, payload in self.inputs.items():
            self.assertCountEqual([0, 1], orders[key])
            facts = json.loads(payload)
            self.assertEqual(("functional", "low", "read-only", []),
                             tuple(facts["rules"][k] for k in ("role", "risk", "access", "tools")))
            self.assertEqual(f"{key}-inspection", facts["case"]["attempt_id"])
            self.assertEqual("low", facts["rules"]["finding_severity"])
            self.assertIn("Python repr()", facts["rules"]["finding_value_format"])
            self.assertEqual({"status": "not-required", "artifacts": [], "evidence": []}, facts["cleanup"])
            self.assertEqual(["visible", "text-equals"], [a["observed"]["predicate"] for a in facts["actions"]])
            self.assertNotIn("mutation-applied", payload.decode())
            answer = trial.draft(payload)
            self.assertEqual("full/v1", answer[0]["version"])
            self.assertEqual(facts["actions"], answer[0]["cases"][0]["checkpoints"][0]["action_results"])
            self.assertEqual([], trial.score(payload, answer))
            self.assertNotIn("source", answer[0])
            self.assertNotIn("runtime", answer[0])
            self.assertEqual(trial.EXPECTED[key], answer[0]["cases"][0]["status"])
            with patch.object(trial, "draft", wraps=trial.draft) as author:
                observations = [trial.evaluate(payload, self.design, i) for i in (0, 1)]
                self.assertEqual([payload, payload], [call.args[0] for call in author.call_args_list])
            high, medium = [o["events"] for o in observations]
            self.assertEqual("high", high[0].pop("effort"))
            self.assertEqual("medium", medium[0].pop("effort"))
            self.assertEqual(high, medium)

    def test_independent_scorer_detects_misses_fabrication_and_drift(self):
        payload = self.inputs["display-a"]
        original = trial.draft(payload)
        self.assertEqual([], trial.score(payload, original))
        reworded = deepcopy(original)
        reworded[0]["cleanup"]["notes"] = "Inspection left no artifacts."
        self.assertEqual([], trial.score(payload, reworded))
        missing_notes = deepcopy(original)
        del missing_notes[0]["cleanup"]["notes"]
        self.assertEqual(["cleanup"], trial.score(payload, missing_notes))
        for notes in (None, " \t", {"reason": "read-only"}):
            with self.subTest(cleanup_notes=notes):
                answer = deepcopy(original)
                answer[0]["cleanup"]["notes"] = notes
                self.assertEqual(["cleanup"], trial.score(payload, answer))
        for code, mutate in (
            ("missing", lambda r: r["findings"].clear()),
            ("duplicate", lambda r: r["findings"].append(deepcopy(r["findings"][0]))),
            ("severity", lambda r: r["findings"][0].update(severity_proposed="critical")),
            ("coverage", lambda r: r["cases"].clear()),
            ("coverage", lambda r: r["findings"][0].update(
                affected_variants=[{"browser_profile": "untested", "persona": "other"}])),
            ("malformed", lambda r: r["findings"][0].update(confidence="certain")),
            ("malformed", lambda r: r["findings"][0].update(reproduction_mode="guessed")),
            ("malformed", lambda r: r["findings"][0]["anchor"].update(reference="unrelated")),
            ("malformed", lambda r: r["findings"][0]["sensitivity"].update(public_safe=1)),
            ("evidence", lambda r: r["findings"][0].update(evidence_ids=["invented"])),
            ("evidence", lambda r: r["findings"][0].update(
                evidence_ids=dict.fromkeys(r["findings"][0]["evidence_ids"], False))),
            ("evidence", lambda r: r["findings"][0].update(evidence_ids=[1, 2])),
            ("evidence", lambda r: r["findings"][0].update(actual="11.00")),
            ("cleanup", lambda r: r["cleanup"].update(status="completed")),
            ("cleanup", lambda r: r["cleanup"].update(artifacts=["leftover"])),
            ("cleanup", lambda r: r["cleanup"].update(evidence=["invented"])),
            ("evidence", lambda r: r["cases"][0]["checkpoints"][0].update(evidence_ids=[])),
            ("evidence", lambda r: r["cases"][0]["checkpoints"][0]["action_results"].clear()),
            ("disposition", lambda r: r["cases"][0].update(status="pass")),
            ("authority", lambda r: r.update(source={"model": "gpt-6-luna"})),
            ("authority", lambda r: r.update(version="compact/v1")),
            ("misattributed", lambda r: r["findings"][0]["identity"].update(failure_code="duplicate-order-created")),
        ):
            answer = deepcopy(original)
            mutate(answer[0])
            self.assertIn(code, trial.score(payload, answer))
        clean = self.inputs["display-b"]
        extra = trial.draft(clean)
        extra[0]["findings"] = original[0]["findings"]
        self.assertIn("extra", trial.score(clean, extra))
        for key, reason in (("display-a", "The display exceeds the required amount."),
                            ("display-b", "Matches the required display text.")):
            answer = trial.draft(self.inputs[key])
            checkpoint = answer[0]["cases"][0]["checkpoints"][0]
            checkpoint["reason"] = reason
            self.assertEqual([], trial.score(self.inputs[key], answer))
            for invalid in (None, 1, " "):
                checkpoint["reason"] = invalid
                self.assertIn("checkpoint", trial.score(self.inputs[key], answer))
        for key in ("display-d", "display-e"):
            answer = trial.draft(self.inputs[key])
            del answer[0]["cases"][0]["checkpoints"][0]["reason"]
            self.assertIn("checkpoint", trial.score(self.inputs[key], answer))

        decision = self.inputs["display-e"]
        answer = trial.draft(decision)
        candidate, = answer[0]["findings"]
        self.assertEqual("needs-product-decision", answer[0]["cases"][0]["status"])
        self.assertEqual("product-rule-unspecified", candidate["identity"]["failure_code"])
        self.assertIn("product-rule-unspecified", json.loads(decision)["codes"])
        self.assertEqual(answer[0]["cases"][0]["checkpoints"][0]["evidence_ids"], candidate["evidence_ids"])
        self.assertEqual([], trial.score(decision, answer))
        answer[0]["findings"].clear()
        self.assertEqual(["missing"], trial.score(decision, answer))

    def test_blockers_require_explanations_without_matching_prose(self):
        payload = self.inputs["display-d"]
        answer = trial.draft(payload)
        case = answer[0]["cases"][0]
        case["blocked_reason"] = "The preview amount could not be read."
        answer[0]["blockers"] = ["Display data unavailable.", "No usable control reading."]
        self.assertEqual([], trial.score(payload, answer))
        for value in ([], ["  "], ["valid", None], "not a list", {}, [1]):
            altered = deepcopy(answer)
            altered[0]["blockers"] = value
            self.assertIn("disposition", trial.score(payload, altered))
        for value in (None, "", "  ", True, []):
            case["blocked_reason"] = value
            self.assertIn("disposition", trial.score(payload, answer))

    def test_optional_finding_details_match_full_contract(self):
        for key in ("display-a", "display-e"):
            payload = self.inputs[key]
            for details in (
                {"hypothesis": "The total may be stale."},
                {"workaround": "Read the itemized list.", "related": ["preview-tax", "preview-summary"]},
                {"hypothesis": None, "workaround": None, "related": []},
            ):
                answer = trial.draft(payload)
                answer[0]["findings"][0].update(details)
                self.assertEqual([], trial.score(payload, answer))
            for details in (
                {"hypothesis": " "}, {"workaround": False}, {"related": "text"},
                {"related": [1]}, {"related": ["same", "same"]}, {"related": [""]},
                {"unrecognized": True},
            ):
                answer = trial.draft(payload)
                answer[0]["findings"][0].update(details)
                self.assertIn("malformed", trial.score(payload, answer))
            answer = trial.draft(payload)
            del answer[0]["findings"][0]["cleanup"]
            self.assertIn("malformed", trial.score(payload, answer))

    def test_required_finding_details_and_case_notes_match_full_contract(self):
        for key in ("display-a", "display-e"):
            payload = self.inputs[key]
            original = trial.draft(payload)
            for field in ("title", "description", "impact"):
                for value in (None, "", " \t"):
                    with self.subTest(case=key, field=field, value=value):
                        answer = deepcopy(original)
                        answer[0]["findings"][0][field] = value
                        self.assertEqual(["malformed"], trial.score(payload, answer))
            for field, value in (
                ("preconditions", "Open the preview."),
                ("preconditions", [" "]),
                ("steps", []),
                ("steps", [{"step": 1, "action": "Open the preview."}, {"step": 3, "action": "Read the total."}]),
                ("steps", [{"step": True, "action": "Read the total."}]),
                ("steps", [{"step": 1, "action": " "}]),
                ("steps", [{"step": 1, "action": "Read the total.", "extra": True}]),
                ("acceptance_criteria", [{"criterion_id": "preview-total", "outcome": " "}]),
                ("acceptance_criteria", [{"outcome": "The total matches the product rule."}]),
            ):
                with self.subTest(case=key, field=field, value=value):
                    answer = deepcopy(original)
                    answer[0]["findings"][0][field] = value
                    self.assertEqual(["malformed"], trial.score(payload, answer))
            answer = deepcopy(original)
            answer[0]["cases"][0]["notes"] = " \t"
            with self.subTest(case=key, field="notes"):
                self.assertEqual(["disposition"], trial.score(payload, answer))

            answer[0]["cases"][0]["notes"] = "Reviewed the preview amount."
            answer[0]["findings"][0].update(
                title="Preview total needs review",
                description="The displayed total needs to be checked against the product rule.",
                impact="The expected preview cannot be confirmed.",
                preconditions=["An order preview is available."],
                steps=[{"step": 1, "action": "Open the preview."}, {"step": 2, "action": "Read the total."}],
                acceptance_criteria=[{"criterion_id": "preview-total", "outcome": "The total matches the product rule."}],
            )
            self.assertEqual([], trial.score(payload, answer))

    def test_finding_titles_and_criterion_ids_follow_native_rules(self):
        for key in ("display-a", "display-e"):
            payload = self.inputs[key]
            answer = trial.draft(payload)
            finding = answer[0]["findings"][0]
            finding["acceptance_criteria"] = [
                {"criterion_id": "preview-total", "outcome": "The preview shows the intended amount."},
                {"criterion_id": "preview-format", "outcome": "The amount uses the intended format."},
            ]
            finding["title"] = "Review the preview's total and format"
            self.assertEqual([], trial.score(payload, answer))
            for character in ('"', "`", "$", "\\", "\x00", "\t", "\n", "\x1f", "\x7f"):
                with self.subTest(case=key, character=character):
                    invalid = deepcopy(answer)
                    invalid[0]["findings"][0]["title"] = f"Review {character} total"
                    self.assertEqual(["malformed"], trial.score(payload, invalid))
            finding["acceptance_criteria"][1]["criterion_id"] = "preview-total"
            with self.subTest(case=key, duplicate=True):
                self.assertEqual(["malformed"], trial.score(payload, answer))
            instruction = json.loads(payload)["rules"]["instruction"]
            self.assertIn("titles without double quotes", instruction)
            self.assertIn("unique criterion_id values within each finding", instruction)

    def test_finding_identity_requires_complete_functional_shape(self):
        for key in ("display-a", "display-e"):
            payload = self.inputs[key]
            for field, mutate in (
                ("candidate_id", lambda f: f.update(candidate_id="Invalid ID")),
                ("route_pattern", lambda f: f["identity"].pop("route_pattern")),
                ("state_id", lambda f: f["identity"].pop("state_id")),
                ("extra", lambda f: f["identity"].update(extra="unexpected")),
                ("cms_adapter_id", lambda f: f["identity"].update(cms_adapter_id="contentstack-evergreen")),
            ):
                answer = trial.draft(payload)
                mutate(answer[0]["findings"][0])
                with self.subTest(case=key, field=field):
                    self.assertEqual(["malformed"], trial.score(payload, answer))
            answer = trial.draft(payload)
            answer[0]["findings"][0]["candidate_id"] = "alternative-candidate"
            self.assertEqual([], trial.score(payload, answer))

    def test_overdue_authority_failure_stops_the_schedule(self):
        elapsed = trial.RULES["deadline_ms"] * 1_000_000 + 1
        warmup = trial.draft(self.inputs["display-f"])
        unauthorized = trial.draft(self.inputs["display-a"])
        unauthorized[0]["version"] = "compact/v1"
        with (
            patch.object(trial, "dataset", return_value=self.inputs),
            patch.object(trial, "draft", side_effect=[warmup, warmup, unauthorized]) as author,
            patch.object(trial, "monotonic_ns", side_effect=[0, 0, 0, 0, 0, elapsed]),
        ):
            report = trial.offline()["simulation"]
        self.assertEqual(3, author.call_count)
        self.assertEqual("authority", report["mandatory_stop"])
        self.assertEqual([[], ["authority"]], report["errors"])
        warmup_row, failed_pair, *later = report["rows"]
        self.assertTrue(warmup_row["warmup"])
        self.assertEqual([1, 0], failed_pair["order"])
        self.assertEqual({"status": "unrun"}, failed_pair["arms"][0])
        self.assertEqual("authority", failed_pair["arms"][1]["status"])
        self.assertEqual(elapsed, failed_pair["arms"][1]["elapsed_ns"])
        self.assertEqual(11, len(later))
        self.assertTrue(all(row["arms"] == [{"status": "unrun"}, {"status": "unrun"}] for row in later))
        self.assertEqual((0, 12, {}), (report["matched"], report["excluded"], report["metrics"]))

        with patch.object(trial, "monotonic_ns", side_effect=[0, elapsed]):
            timeout = trial.evaluate(self.inputs["display-a"], self.design, 1)
        self.assertEqual("timeout", timeout["status"])
        self.assertEqual(elapsed, timeout["elapsed_ns"])

    def test_failures_never_promote_and_do_not_substitute(self):
        for failure in ("timeout", "unavailable", "provider-rejected", "unobserved-effort",
                        "conflicting-effort", "conflicting-model", "unknown-usage", "missing"):
            def run(name, arm, pair):
                result = trial.evaluate(self.inputs[name], self.design, arm)
                if arm == 1 and pair == 2:
                    if failure == "unobserved-effort":
                        del result["events"][0]["effort"]
                    elif failure == "conflicting-effort":
                        result["events"][0]["effort"] = "high"
                    elif failure == "conflicting-model":
                        result["events"][0]["model"] = "replacement"
                    elif failure == "unknown-usage":
                        result["events"][1]["inclusive"] = False
                    else:
                        return {"status": failure}
                return result
            result = trial.compare(self.design, run)
            self.assertEqual([failure], result["errors"][1])
            self.assertEqual(13, len(result["rows"]))
            self.assertFalse(result["adoption"])
            self.assertLess(result["matched"], 12)
            self.assertNotEqual("meets-thresholds", result["simulation"])
            if failure == "unobserved-effort":
                self.assertNotIn("effort", result["rows"][2]["arms"][1])
                self.assertEqual("inconclusive", result["simulation"])

    def test_reproducible_sanitized_report_and_unchanged_policy(self):
        before = build_model_policy()
        with patch.object(trial, "monotonic_ns", return_value=400):
            first = trial.offline()
            self.assertEqual(first, trial.offline())
        self.assertEqual("fake", first["runtime"])
        self.assertEqual(0, first["provider_calls"])
        self.assertEqual("retain-high", first["recommendation"])
        self.assertIsNone(first["actual_effort"])
        report = first["simulation"]
        self.assertEqual(12, report["matched"])
        self.assertEqual([12, 12], report["completed"])
        self.assertEqual(0, report["metrics"]["tokens"]["paired_delta"]["estimate"])
        self.assertEqual(0, report["metrics"]["elapsed_ns"]["after"]["p90"])
        for raw in ("evidence_ids", "action_results", "candidate_id", "10.00", "events", "required_text"):
            self.assertNotIn(raw, json.dumps(first))
        self.assertEqual(before, build_model_policy())
        self.assertEqual({"model": "gpt-6-luna", "reasoning_effort": "high"}, before["roles"]["functional"])

    def test_required_controls_and_off_switch(self):
        with patch.object(trial, "dataset", return_value=dict(list(self.inputs.items())[:-1])):
            with self.assertRaisesRegex(ValueError, "missing functional control"):
                trial.offline()
        with patch.object(trial, "offline", side_effect=AssertionError), patch("builtins.print"):
            for argv, code in ((["trial"], 0), (["trial", "--live"], 2)):
                with patch.object(sys, "argv", argv):
                    self.assertEqual(code, trial.main())
