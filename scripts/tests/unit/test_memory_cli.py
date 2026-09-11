#!/usr/bin/env python3
"""Black-box CLI coverage for cross-run QA memory."""

from __future__ import annotations

import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import qa_harness as qh
import qa_harness_lib.cli as cli_module

from scripts.tests.unit.harness_plan_fixtures import plan_fixture


AS_OF = "2026-09-05T12:00:00Z"


def run_cli(*arguments: str) -> tuple[int, list[dict[str, Any]], list[dict[str, Any]]]:
    """Run the public Python CLI boundary and decode its JSON-line output."""

    stdout: list[dict[str, Any]] = []
    stderr: list[dict[str, Any]] = []

    def emit(value: Any, *, stream: Any = None) -> None:
        target = stderr if stream is not None else stdout
        target.append(value)

    with mock.patch.object(cli_module, "print_json", side_effect=emit):
        exit_code = cli_module.main(list(arguments))
    return exit_code, stdout, stderr


def write_json(path: Path, value: Any) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, sort_keys=True) + "\n", encoding="utf-8")
    return path


def cli_json_bytes(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode(
        "utf-8"
    )


def initialize_run_for_plan(
    workspace: Path,
    plan: dict[str, Any],
    *,
    as_of: str = AS_OF,
) -> Path:
    workspace.mkdir(parents=True, exist_ok=True)
    code, output, error = run_cli(
        "init-run",
        "--workspace-root",
        str(workspace),
        "--run-id",
        plan["run_id"],
        "--as-of",
        as_of,
    )
    if code != qh.EXIT_OK:
        raise AssertionError(error)
    return Path(output[-1]["run_dir"])


def enable_learning_workspace(workspace: Path, *, mode: str = "read-write") -> Path:
    workspace.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["git", "init", "--quiet", str(workspace)],
        check=True,
        capture_output=True,
        text=True,
    )
    (workspace / ".gitignore").write_text(".qa/\n", encoding="utf-8")
    code, output, error = run_cli(
        "memory-enable",
        "--workspace-root",
        str(workspace),
        "--mode",
        mode,
        "--namespace-id",
        "checkout-staging",
        "--application",
        "storefront",
        "--environment-class",
        "staging",
        "--tenant",
        "shop-staging",
    )
    if code != qh.EXIT_OK:
        raise AssertionError(error)
    return Path(output[-1]["memory_dir"])


def read_physical_packets(run_dir: Path) -> list[dict[str, Any]]:
    return [
        json.loads(path.read_text(encoding="utf-8"))
        for path in sorted((run_dir / "packets").glob("*/packet.json"))
    ]


class MemoryCliSurfaceTests(unittest.TestCase):
    def test_public_memory_commands_require_explicit_paths_and_namespaces(self) -> None:
        parser = qh.build_parser()
        commands = {
            "memory-init": [
                "--memory-dir",
                "memory",
                "--namespace-id",
                "shop-staging",
                "--application",
                "shop",
                "--environment-class",
                "staging",
            ],
            "memory-query": [
                "--intake",
                "intake.json",
                "--memory-dir",
                "memory",
                "--namespace-id",
                "shop-staging",
                "--as-of",
                "2026-09-05T12:00:00Z",
                "--out",
                "query.json",
            ],
            "memory-retrieve": [
                "--query",
                "query.json",
                "--memory-dir",
                "memory",
                "--out",
                "results.json",
            ],
            "memory-bind": [
                "--plan",
                "plan.json",
                "--results",
                "results.json",
                "--out",
                "selection.json",
            ],
            "memory-candidates": [
                "--memory-dir",
                "memory",
                "--namespace-id",
                "shop-staging",
                "--plan",
                "plan.json",
                "--ledger",
                "ledger.json",
                "--handoffs-dir",
                "handoffs",
                "--manifest",
                "manifest.json",
                "--report",
                "report.json",
                "--evaluated-at",
                AS_OF,
                "--out",
                "candidates.json",
            ],
            "memory-promote": [
                "--candidates",
                "candidates.json",
                "--memory-dir",
                "memory",
                "--plan",
                "plan.json",
                "--ledger",
                "ledger.json",
                "--handoffs-dir",
                "handoffs",
                "--manifest",
                "manifest.json",
                "--report",
                "report.json",
                "--approval-file",
                "approvals.json",
                "--evaluated-at",
                AS_OF,
                "--out",
                "promotion.json",
            ],
            "memory-inspect": [
                "--memory-dir",
                "memory",
                "--namespace-id",
                "shop-staging",
            ],
            "memory-forget": [
                "--memory-dir",
                "memory",
                "--namespace-id",
                "shop-staging",
                "--memory-id",
                "mem-workflow-example",
                "--expected-digest",
                "sha256:" + "a" * 64,
                "--out",
                "forgotten.json",
            ],
            "memory-prune": [
                "--memory-dir",
                "memory",
                "--namespace-id",
                "shop-staging",
                "--as-of",
                "2026-09-05T12:00:00Z",
                "--out",
                "pruned.json",
            ],
        }
        for command, arguments in commands.items():
            with self.subTest(command=command):
                parsed = parser.parse_args([command, *arguments])
                self.assertEqual(command, parsed.command)

        candidate_args = parser.parse_args(
            ["memory-candidates", *commands["memory-candidates"]]
        )
        self.assertEqual("shop-staging", candidate_args.namespace_id)
        self.assertEqual(Path("memory"), candidate_args.memory_dir)
        self.assertEqual(AS_OF, candidate_args.evaluated_at)
        promotion_args = parser.parse_args(
            ["memory-promote", *commands["memory-promote"]]
        )
        self.assertEqual(AS_OF, promotion_args.evaluated_at)
        prune_args = parser.parse_args(["memory-prune", *commands["memory-prune"]])
        self.assertEqual("2026-09-05T12:00:00Z", prune_args.as_of)

    def test_memory_artifacts_are_validation_only_cli_choices(self) -> None:
        parser = qh.build_parser()
        kinds = (
            "memory-query",
            "memory-results",
            "memory-selection",
            "memory-candidates",
            "memory-promotion",
            "memory-catalog",
            "console-observations",
        )
        for kind in kinds:
            with self.subTest(kind=kind):
                validate = parser.parse_args(
                    ["validate", "--kind", kind, "--input", "artifact.json"]
                )
                self.assertEqual(kind, validate.kind)
                with self.assertRaises(qh.HarnessError) as caught:
                    parser.parse_args(["template", "--kind", kind])
                self.assertEqual(qh.EXIT_USAGE, caught.exception.exit_code)

    def test_off_learning_preserves_ordinary_packet_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            plan = plan_fixture(mode="draft")
            plan_path = write_json(root / "plan.json", plan)
            run_dir = initialize_run_for_plan(root / "workspace", plan)
            code, stdout, stderr = run_cli(
                "agent-packets",
                "--plan",
                str(plan_path),
                "--run-dir",
                str(run_dir),
            )
            self.assertEqual(qh.EXIT_OK, code, stderr)
            self.assertEqual("agent-packets", stdout[-1]["command"])
            expected_packets = qh.build_agent_packets(qh.validate_plan(plan))
            self.assertEqual(expected_packets["packets"], read_physical_packets(run_dir))
            index = json.loads((run_dir / "packets" / "index.json").read_text())
            self.assertEqual(qh.build_agent_packet_index(plan, expected_packets), index)
            self.assertFalse(any("memory" in packet for packet in expected_packets["packets"]))

            intake = copy.deepcopy(plan["contract"]["intake"])
            intake.pop("content_digest")
            mapper = next(
                item for item in intake["role_assessments"] if item["role"] == "mapper"
            )
            mapper.update(
                {
                    "status": "required",
                    "reasons": ["Observable workflow gaps require browser discovery."],
                }
            )
            intake = qh.seal_artifact(intake)
            intake_path = write_json(root / "intake.json", intake)
            mapper_path = root / "mapper.json"
            code, stdout, stderr = run_cli(
                "mapper-packet",
                "--intake",
                str(intake_path),
                "--run-dir",
                str(run_dir),
                "--out",
                str(mapper_path),
            )
            self.assertEqual(qh.EXIT_OK, code, stderr)
            self.assertEqual("mapper-packet", stdout[-1]["command"])
            expected_mapper = qh.build_mapper_packet(qh.validate_intake(intake))
            self.assertEqual(expected_mapper, json.loads(mapper_path.read_text(encoding="utf-8")))
            self.assertEqual(cli_json_bytes(expected_mapper), mapper_path.read_bytes())
            self.assertNotIn("memory", expected_mapper)


if __name__ == "__main__":
    unittest.main()
