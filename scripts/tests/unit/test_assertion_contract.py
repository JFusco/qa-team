"""An independently enumerated author, plan and compiled-action contract."""

import copy
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from qa_harness_lib.core import HarnessError, digest, seal_artifact
from qa_harness_lib.planning.execution import (
    build_assignment_execution_queue,
    validate_execution_queue,
    validate_step_execution,
)
from scripts.tests.unit.harness_plan_fixtures import plan_fixture

# This table is an oracle, independent of the contract and the author schema.
PAIRS = {
    "assert-visible": "visible",
    "assert-hidden": "hidden",
    "assert-enabled": "enabled",
    "assert-text": "text-equals",
    "assert-value": "value-equals",
    "assert-url": "url-equals",
}
VALUES = dict(zip((*PAIRS.values(), "count-equals"), (True, True, True, "Ready", "Ready", "/next", 1)))


def op(action, predicate=None):
    pred = predicate or PAIRS[action]
    return dict(
        operation_id="probe",
        action=action,
        target={"kind": "url", "value": "/next"} if action == "assert-url" else {"kind": "css", "value": "#status"},
        parameters={"value": "Ready"} if action in {"assert-text", "assert-value"} else {},
        expected={"predicate": pred, "value": VALUES[pred]},
        mutation="none",
        timeout_ms=1000,
    )


def validate_author(objects):
    js = """
const Ajv = require('ajv');
const check = new Ajv({strict:true, useDefaults:false, coerceTypes:false, removeAdditional:false})
  .compile(require('./scripts/schemas/mapper-draft.v17.json'));
console.log(JSON.stringify(JSON.parse(require('node:fs').readFileSync(0,'utf8')).map(row => check(row))));
"""
    return json.loads(subprocess.check_output(["node", "-e", js], cwd=ROOT, input=json.dumps(objects), text=True))


class AssertionContract(unittest.TestCase):
    def test_independent_matrix(self):
        samples = [(op(a, p), p == PAIRS[a], p == PAIRS[a]) for a in PAIRS for p in VALUES]
        for a in PAIRS:
            wrong = op(a)
            wrong["expected"]["value"] = 1
            samples.append((wrong, False, False))
            bad = op(a)
            bad["target"] = {"kind": "css", "value": "a"} if a == "assert-url" else {"kind": "url", "value": "/next"}
            samples.append((bad, False, False))
        for a in ("assert-text", "assert-value"):
            samples.append(({**op(a), "parameters": {"value": "Other"}}, True, False))
            samples.append(({**op(a), "target": {"kind": "label", "value": "Name"}}, False, True))
        for a in ("assert-visible", "assert-hidden", "assert-enabled"):
            item = op(a)
            item["expected"]["value"] = False
            samples.append((item, a == "assert-enabled", a == "assert-enabled"))
        samples.append(
            (
                {**op("assert-text"), "expected": {"predicate": "text-equals", "present": False, "value": ""}},
                False,
                False,
            )
        )
        for a in ("navigate", "click"):
            samples.append(
                (
                    {
                        **op("assert-url" if a == "navigate" else "assert-visible"),
                        "action": a,
                        "expected": {"predicate": "count-equals", "value": 1},
                        **(
                            {
                                "parameters": {"destination": "https://example.test/next"},
                                "target": {"kind": "role", "role": "link", "name": "Go", "exact": True},
                            }
                            if a == "click"
                            else {}
                        ),
                    },
                    True,
                    True,
                )
            )
        js = """
const Ajv = require('ajv');
const s = require('./scripts/schemas/mapper-draft.v17.json');
const item = s.properties.workflows.items.properties.steps.items.properties.execution.items;
const check = new Ajv({strict:true, useDefaults:false, coerceTypes:false, removeAdditional:false}).compile({...item, $defs:s.$defs || {}});
console.log(JSON.stringify(JSON.parse(require('node:fs').readFileSync(0,'utf8')).map(row => check(row))));
"""
        shape = json.loads(
            subprocess.check_output(["node", "-e", js], cwd=ROOT, input=json.dumps([v[0] for v in samples]), text=True)
        )
        for (item, schema_ok, native_ok), actual in zip(samples, shape, strict=True):
            with self.subTest(item=item):
                self.assertEqual(actual, schema_ok)
                if native_ok:
                    validate_step_execution([item], "item")
                else:
                    with self.assertRaises(HarnessError):
                        validate_step_execution([item], "item")

    def test_forged_compiled_assertions(self):
        plan = plan_fixture(mode="off")
        aid = plan["agent_assignments"][0]["agent_id"]
        queue = build_assignment_execution_queue(plan, aid)
        for a in PAIRS:
            bad = copy.deepcopy(queue)
            item = bad["actions"][1]
            item.update(op(a, "visible" if a != "assert-visible" else "hidden"))
            item.pop("content_digest")
            item.pop("action_id")
            item["action_id"] = digest("qaxa", item)
            bad["actions"][1] = seal_artifact(item)
            bad.pop("content_digest")
            with self.subTest(action=a), self.assertRaisesRegex(HarnessError, "requires"):
                validate_execution_queue(seal_artifact(bad))

    def test_url_authority_and_rebinding(self):
        from qa_harness_lib.memory.reuse import _route_bind
        from qa_harness_lib.planning.assertions import resolve_url

        origin = "https://shop.example"
        route = "/a%2Fb/?cart=one#next"
        authority = {"base_url": origin + "/home", "allowed_origins": [origin, "https://other.example"]}
        item = op("assert-url")
        for left, right in (
            (route, route),
            (origin + route, route),
            (origin + ":443" + route, origin + route),
            (route, origin + route),
        ):
            item["target"]["value"], item["expected"]["value"] = left, right
            self.assertEqual(origin + route, resolve_url(item, "url", authority))
        for invalid in (
            route.replace("one", "two"),
            route[:-1],
            route.replace("b/", "b"),
            "//shop.example" + route,
            "https://other.example" + route,
            "https://user@shop.example" + route,
            "/../a",
            "/%2E/x",
            "/a\\b",
        ):
            item["expected"]["value"] = invalid
            with self.subTest(url=invalid), self.assertRaises(HarnessError):
                resolve_url(item, "url", authority)
        for invalid in (
            "https://blocked.example/",
            "/a/../b",
            "/a/%2e./b",
            "https://x:65536/",
            "//x/",
            "next",
            "https:next",
        ):
            item["target"]["value"] = item["expected"]["value"] = invalid
            with self.subTest(url=invalid), self.assertRaises(HarnessError):
                resolve_url(item, "url", authority)
        item["target"]["value"], item["expected"]["value"] = origin + route, route
        step = {"action": "go", "expected_state": "route", "execution": [item]}
        _route_bind(step, [{"from": "/a%2Fb/", "to": "/next"}], authority["allowed_origins"])
        self.assertEqual("/next?cart=one#next", item["expected"]["value"])
        self.assertEqual(origin + "/next?cart=one#next", resolve_url(item, "url", authority))

    def test_url_compilation_keeps_relative_plan_unchanged(self):
        plan = plan_fixture(mode="off")
        origin = plan["contract"]["target"]["base_url"].rstrip("/")
        aid = plan["agent_assignments"][0]["agent_id"]
        item = op("assert-url")
        plan["workflows"][0]["steps"][0]["execution"] = [item]
        queue = build_assignment_execution_queue(plan, aid)
        validate_execution_queue(queue, plan=plan)
        action = queue["actions"][1]
        self.assertEqual(origin + "/next", action["expected"]["value"])
        self.assertEqual(action["target"]["value"], action["expected"]["value"])
        self.assertEqual("/next", item["expected"]["value"])

    def test_schema_tracks_runtime_and_keeps_archived_schema_independent(self):
        from qa_harness_lib.planning.assertions import PREDICATES

        self.assertEqual(PAIRS, PREDICATES)

        def branches(version):
            schema = json.loads((ROOT / f"scripts/schemas/mapper-draft.{version}.json").read_text())
            return schema["properties"]["workflows"]["items"]["properties"]["steps"]["items"]["properties"][
                "execution"
            ]["items"]["anyOf"]

        for branch in branches("v17"):
            props = branch["properties"]
            (a,) = props["action"]["enum"]
            if a in PAIRS:
                self.assertEqual([PAIRS[a]], props["expected"]["properties"]["predicate"]["enum"])
        self.assertIn("assert-text", branches("v16")[0]["properties"]["action"]["enum"])
