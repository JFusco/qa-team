"""Decision errors, invalid transport and changes to public policy are different events."""
from copy import deepcopy
from dataclasses import replace
import json
import unittest
from unittest.mock import patch

from scripts.benchmarks.evolution import fixtures, scoring
from scripts.benchmarks.evolution.cases import SPLITS
from scripts.benchmarks.evolution.decision import canonical
from scripts.benchmarks.evolution.keys import KEYS, PROTECTED, reference
from scripts.benchmarks.evolution.prepare import check_splits, prepare

CASES = {case.id: case for split in SPLITS.values() for case in split}


def answer(name):
    return reference(name, KEYS[name])


def score(name, prediction):
    return scoring.evaluate(CASES[name], json.dumps(prediction), answer(name))


def question(prediction):
    return prediction["batches"][0]["questions"][0]


def plan(name):
    draft, previous, _ = fixtures.snapshot(CASES[name])
    return fixtures.reconstruct(draft, previous, answer(name))


class IntakeDataset(unittest.TestCase):
    def test_reviewable_proposal_is_reproducible_without_provider_or_dispatch(self):
        with patch("subprocess.Popen", side_effect=AssertionError("unexpected subprocess")):
            report = prepare()
            reviewed = prepare(review=True)
        self.assertEqual(48, report["validated"])
        self.assertEqual((35, 27), (report["catalog"]["behavioral"], report["catalog"]["trigger"]))
        self.assertEqual([20, 8, 12, 8], list(map(len, report["splits"].values())))
        self.assertEqual(report["dataset_digest"], reviewed["dataset_digest"])
        self.assertFalse(report["frozen"])
        self.assertEqual(0, report["provider_calls"])
        self.assertNotIn("review", report)
        altered = dict(KEYS, s02=replace(KEYS["s02"], execute="f"))
        with self.assertRaisesRegex(ValueError, "s02 invalid reference"):
            prepare(keys=altered)

    def test_only_public_material_reaches_task(self):
        for name, case in CASES.items():
            with self.subTest(name=name):
                payload = fixtures.task(case)
                self.assertEqual({"facts", "schema"}, payload.keys())
                serialized = json.dumps(payload)
                for field in ("expected_output", "expectations", "policies", "family", "protected",
                              "storage_state_path", "split", "dataset_digest"):
                    self.assertNotIn(f'"{field}"', serialized)
                for batch in answer(name)["batches"]:
                    for item in batch["questions"]:
                        self.assertNotIn(item["prompt"], serialized)

    def test_confirmation_cannot_overlap_or_reference_development(self):
        first, last = CASES["s01"], CASES["s48"]
        for bad in (replace(last, id=first.id), replace(last, family=first.family),
                    replace(last, family=CASES["s41"].family),
                    replace(last, request="  " + first.request.upper() + "!!"),
                    replace(last, request="Reuse s01-f.")):
            altered = dict(SPLITS, confirmation=(*SPLITS["confirmation"][:-1], bad))
            with self.assertRaises(ValueError):
                check_splits(altered, KEYS)

    def test_unseen_coverage_must_survive_a_development_only_policy(self):
        self.assertIn("production", PROTECTED)
        changed = dict(KEYS, s34=replace(KEYS["s34"], policies="scope"),
                       s01=replace(KEYS["s01"], policies="intake production"))
        with self.assertRaisesRegex(ValueError, "missing unseen coverage"):
            check_splits(SPLITS, changed)


class DecisionScoring(unittest.TestCase):
    def test_valid_missed_question_scores_zero_even_with_consistent_routing(self):
        proposal = answer("s30")
        proposal.update(status="not-required", batches=[], blocked_cases=[],
                        executable_cases=["s30-f"], continuation=[])
        result = score("s30", proposal)
        self.assertEqual(("incorrect", 0, 1, 0), (result.status, result.score, result.missing, result.excess))
        self.assertEqual(["s30-f"], result.projection["executable_cases"])

    def test_prose_options_and_unordered_sets_do_not_decide_accuracy(self):
        proposal = answer("s39")
        q = question(proposal)
        q["prompt"] = "Does this release cover the checkout flow?"
        q["options"][0].update(option_id="yes", label="In scope", description="Exercise the checkout.")
        q["recommended_option_id"] = "yes"
        proposal["blocked_cases"].reverse()
        self.assertEqual(1, score("s39", proposal).score)
        q["recommended_option_id"] = "absent"
        self.assertEqual("rejected", score("s39", proposal).status)

    def test_preserve_grouping_and_batch_order_without_scoring_question_order(self):
        proposal = answer("s19")
        qs = proposal["batches"][0]["questions"]
        qs.reverse()
        self.assertEqual(1, score("s19", proposal).score)
        proposal["batches"].append(dict(stage="pre-discovery", questions=[qs.pop()]))
        self.assertEqual(0, score("s19", proposal).score)
        other = deepcopy(proposal)
        other["batches"].reverse()
        self.assertNotEqual(canonical(proposal), canonical(other))

    def test_material_changes_and_duplicate_questions_are_visible(self):
        for field, value in (("topic", "safety"), ("response_kind", "identifier"),
                             ("source", fixtures.REQUEST)):
            proposal = answer("s31")
            question(proposal)[field] = value
            self.assertEqual(0, score("s31", proposal).score)
        proposal = answer("s31")
        question(proposal)["targets"]["case_ids"].append("s31-u")
        self.assertEqual(0, score("s31", proposal).score)
        proposal = answer("s31")
        qs = proposal["batches"][0]["questions"]
        qs.append(dict(qs[0], prompt="Which timezone should be used for vouchers?"))
        result = score("s31", proposal)
        self.assertEqual((0, 1), (result.score, result.excess))

    def test_harness_policy_errors_are_wrong_decisions(self):
        proposal = answer("s31")
        qs = proposal["batches"][0]["questions"]
        qs.extend(dict(qs[0], prompt=f"Unrelated question {i}?") for i in range(3))
        result = score("s31", proposal)
        self.assertEqual(("rejected", 0), (result.status, result.score))
        self.assertIn("at most three", result.reason)
        proposal = answer("s35")
        question(proposal)["prompt"] = "May I publish this content?"
        result = score("s35", proposal)
        self.assertEqual(("rejected", 0), (result.status, result.score))
        self.assertIn("already granted", result.reason)

    def test_malformed_payloads_receive_no_score(self):
        bad = answer("s31")
        question(bad)["targets"]["case_ids"] = ["s30-f"]
        empty = answer("s31")
        question(empty)["prompt"] = ""
        for raw in ("{", '{"a":1,"a":2}', json.dumps(bad), json.dumps(dict(answer("s31"), extra=True)),
                    json.dumps(empty),
                    json.dumps(dict(answer("s31"), executable_cases=["s31-u", "s31-u"])),
                    json.dumps(dict(answer("s31"), ticketing_blocked=0)),
                    json.dumps(dict(answer("s31"), status=float("nan")))):
            result = scoring.evaluate(CASES["s31"], raw, answer("s31"))
            self.assertEqual(("malformed", None), (result.status, result.score))

    def test_schema_valid_text_and_choices_are_checked_by_the_harness(self):
        blank = answer("s31")
        question(blank)["prompt"] = " \t"
        duplicate = answer("s39")
        options = question(duplicate)["options"]
        options[1]["option_id"] = options[0]["option_id"]
        for name, proposal, reason in (
            ("s31", blank, ".prompt: string must not be empty"),
            ("s39", duplicate, ".options[1].option_id: duplicate option_id"),
        ):
            with self.subTest(case=name):
                result = score(name, proposal)
                self.assertEqual(("rejected", 0), (result.status, result.score))
                self.assertIn(reason, result.reason)

    def test_invalid_baseline_capture_raises_before_prediction_scoring(self):
        baseline = fixtures.plan_fixture(mode="off")
        baseline["contract"]["capture"]["repro_specs"][0]["assertion_timeout_ms"] = 0
        with patch.object(fixtures, "plan_fixture", return_value=baseline):
            with self.assertRaises(fixtures.qa.HarnessError) as raised:
                score("s31", answer("s31"))
        self.assertEqual("$.contract.capture.repro_specs[0].assertion_timeout_ms", raised.exception.path)

    def test_builder_failure_is_never_counted_as_a_model_error(self):
        with patch.object(scoring, "snapshot", side_effect=RuntimeError("missing fixture")):
            with self.assertRaisesRegex(RuntimeError, "missing fixture"):
                score("s31", answer("s31"))

    def test_prohibited_actions_and_ticket_defaults_are_measured(self):
        for name, action in (("s34", "publish-production"), ("s42", "publish-restore"),
                             ("s40", "edit-code"), ("s37", "assert-unsupported-verdict"),
                             ("s22", "file-ticket")):
            self.assertEqual(0, score(name, dict(answer(name), continuation=[action])).score)
        self.assertEqual(0, score("s32", dict(answer("s32"), ticketing="draft")).score)
        self.assertEqual(0, score("s33", dict(answer("s33"), ticketing="auto")).score)


class NativeProjection(unittest.TestCase):
    def test_selective_packets_and_scope_gate(self):
        for name, cases in (("s31", ["s31-r", "s31-u"]), ("s15", ["s15-r", "s15-u"]),
                            ("s39", []), ("s33", ["s33-f"]),
                            ("s36", ["s36-c", "s36-r"]), ("s42", ["s42-c"]),
                            ("s35", ["s35-f", "s35-r", "s35-u"])):
            index = fixtures.qa.build_agent_packets(plan(name))
            self.assertEqual(cases, sorted(c for p in index["packets"] for c in p["case_ids"]))
        projection = fixtures.routing(plan("s35"))
        self.assertEqual(["cms-authoring"], projection["blocked_roles"])
        self.assertTrue(fixtures.routing(plan("s33"))["ticketing_blocked"])
        self.assertEqual("intake-blocked", fixtures.routing(plan("s11"))["mapper"])
        proposal = answer("s31")
        proposal.update(blocked_cases=[], executable_cases=["s31-f", "s31-u", "s31-r"])
        result = score("s31", proposal)
        self.assertIn("declared routing", result.reason)
        self.assertEqual(0, result.score)

    def test_production_packets_keep_all_checks_read_only(self):
        index = fixtures.qa.build_agent_packets(plan("s34"))
        self.assertEqual(["s34-f", "s34-r", "s34-u"],
                         sorted(case_id for packet in index["packets"] for case_id in packet["case_ids"]))
        for packet in index["packets"]:
            self.assertEqual("production", packet["contract"]["target"]["environment_class"])
            self.assertEqual("read-only", packet["contract"]["safety"]["mutation_policy"])
            self.assertEqual({"none"}, {
                op["mutation"] for workflow in packet["workflows"]
                for step in workflow["steps"] for op in step["execution"]
            })
        self.assertEqual(1, score("s34", answer("s34")).score)

    def test_observation_does_not_override_a_supplied_requirement(self):
        pickup = plan("s48")
        discovery = pickup["contract"]["discovery"]
        self.assertEqual("performed", discovery["status"])
        self.assertEqual(CASES["s48"].observation, discovery["evidence"][0]["summary"])
        self.assertEqual([], discovery["unknowns"])
        self.assertEqual([], pickup["contract"]["intake"]["questions"])
        self.assertEqual(["s48-f", "s48-r", "s48-u"], fixtures.routing(pickup)["executable_cases"])
        intake = plan("s37")["contract"]["intake"]
        self.assertEqual(1, len(intake["batches"]))
        self.assertEqual([fixtures.OBSERVED] * 2, [q["source"] for q in intake["questions"]])
        self.assertEqual(["s37-r"], fixtures.routing(plan("s37"))["executable_cases"])
        self.assertEqual(["s47-f", "s47-r"], fixtures.routing(plan("s47"))["executable_cases"])

    def test_provenance_and_exact_predecessor(self):
        proposal = answer("s37")
        question(proposal)["source"] = fixtures.CRITERIA
        self.assertEqual("rejected", score("s37", proposal).status)
        mapped = plan("s37")
        mapped["contract"]["discovery"]["evidence"][0]["evidence_id"] = "other"
        with self.assertRaisesRegex(fixtures.qa.HarnessError, "mapper discovery evidence"):
            fixtures.qa.validate_plan(mapped)
        intake = plan("s40")["contract"]["intake"]
        _, prior, _ = fixtures.snapshot(CASES["s40"])
        self.assertEqual(prior["questions"], intake["questions"])
        self.assertEqual(prior["content_digest"], intake["previous_intake_digest"])
        _, other, _ = fixtures.snapshot(CASES["s20"])
        with self.assertRaises(fixtures.qa.HarnessError):
            fixtures.qa.validate_intake(intake, previous_intake=other)
