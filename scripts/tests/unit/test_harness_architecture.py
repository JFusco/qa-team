#!/usr/bin/env python3
"""Guard the QA harness against returning to a monolithic implementation."""

from __future__ import annotations

import ast
import importlib
import subprocess
import sys
import unittest
from pathlib import Path


SCRIPTS_ROOT = Path(__file__).resolve().parents[2]
REPO_ROOT = SCRIPTS_ROOT.parent
HARNESS_ENTRY = SCRIPTS_ROOT / "qa_harness.py"
HARNESS_PACKAGE = SCRIPTS_ROOT / "qa_harness_lib"
EXPECTED_MODULES = {
    "capture.py",
    "cli.py",
    "cli_authority.py",
    "cms.py",
    "cms_execution.py",
    "core.py",
    "finalization.py",
    "handoff.py",
    "intake.py",
    "intake_lineage.py",
    "ledger.py",
    "plan.py",
    "remediation.py",
    "remediation_retest.py",
    "remediation_support.py",
    "routing.py",
    "scan.py",
    "targets.py",
    "templates.py",
    "ticket_rendering.py",
    "ticketing.py",
    "tracking.py",
}


class HarnessArchitectureTests(unittest.TestCase):
    def test_public_entry_point_stays_thin(self) -> None:
        self.assertLessEqual(len(HARNESS_ENTRY.read_text(encoding="utf-8").splitlines()), 30)

    def test_domain_modules_are_present_and_bounded(self) -> None:
        modules = {path.name for path in HARNESS_PACKAGE.glob("*.py") if path.name != "__init__.py"}
        self.assertEqual(EXPECTED_MODULES, modules)
        for path in HARNESS_PACKAGE.glob("*.py"):
            with self.subTest(module=path.name):
                source = path.read_text(encoding="utf-8")
                self.assertLess(
                    len(source.splitlines()),
                    1000,
                    f"{path.name} must stay below 1,000 lines; split its domain before extending it",
                )
                tree = ast.parse(source, filename=str(path))
                for node in ast.walk(tree):
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        function_lines = (node.end_lineno or node.lineno) - node.lineno + 1
                        self.assertLessEqual(
                            function_lines,
                            900,
                            f"{path.name}:{node.lineno} {node.name} is too large; split its validation or command domain",
                        )

    def test_repository_python_files_stay_model_readable(self) -> None:
        python_files = [
            *REPO_ROOT.glob("*.py"),
            *(REPO_ROOT / "scripts").rglob("*.py"),
        ]
        oversized = {
            str(path.relative_to(REPO_ROOT)): len(path.read_text(encoding="utf-8").splitlines())
            for path in python_files
            if len(path.read_text(encoding="utf-8").splitlines()) >= 1000
        }
        self.assertEqual(
            {},
            oversized,
            "Python files must stay below 1,000 lines so their responsibility and context remain bounded",
        )

    def test_implementation_modules_use_explicit_imports(self) -> None:
        for path in HARNESS_PACKAGE.glob("*.py"):
            if path.name == "__init__.py":
                continue
            with self.subTest(module=path.name):
                self.assertNotIn(" import *", path.read_text(encoding="utf-8"))

    def test_public_exports_are_unique_resolvable_and_backward_compatible(self) -> None:
        harness = importlib.import_module("scripts.qa_harness_lib")
        self.assertEqual(len(harness.__all__), len(set(harness.__all__)))
        for symbol in harness.__all__:
            with self.subTest(symbol=symbol):
                self.assertTrue(hasattr(harness, symbol))

        compatibility_exports = {
            "cms": {"validate_cms_cleanup", "validate_cms_execution_trace"},
            "handoff": {
                "validate_ticket_record_against_manifest",
                "validate_ticket_results",
                "validate_tracker_scan",
                "validate_triage",
            },
            "remediation": {
                "build_decision_queue",
                "load_retest_handoffs",
                "validate_decision_results",
                "validate_resolution_results",
                "validate_retest_handoff",
            },
        }
        for module_name, symbols in compatibility_exports.items():
            module = importlib.import_module(f"scripts.qa_harness_lib.{module_name}")
            for symbol in symbols:
                with self.subTest(module=module_name, symbol=symbol):
                    self.assertIn(symbol, module.__all__)
                    self.assertTrue(callable(getattr(module, symbol)))

    def test_wrapper_supports_direct_and_package_invocation(self) -> None:
        commands = (
            [sys.executable, "-B", str(HARNESS_ENTRY), "--help"],
            [sys.executable, "-B", "-m", "scripts.qa_harness", "--help"],
            [
                sys.executable,
                "-B",
                "-c",
                "import scripts.qa_harness as qh; assert callable(qh.main)",
            ],
        )
        for command in commands:
            with self.subTest(command=command):
                completed = subprocess.run(
                    command,
                    cwd=REPO_ROOT,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertEqual(0, completed.returncode, completed.stderr)

    def test_domain_import_graph_is_acyclic(self) -> None:
        module_names = {path.stem for path in HARNESS_PACKAGE.glob("*.py")}
        graph: dict[str, set[str]] = {}
        for path in HARNESS_PACKAGE.glob("*.py"):
            if path.name == "__init__.py":
                continue
            imports: set[str] = set()
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            for node in tree.body:
                if isinstance(node, ast.ImportFrom) and node.level == 1 and node.module:
                    imported_module = node.module.split(".", 1)[0]
                    if imported_module in module_names:
                        imports.add(imported_module)
            graph[path.stem] = imports

        visiting: set[str] = set()
        visited: set[str] = set()

        def visit(module: str, route: tuple[str, ...] = ()) -> None:
            if module in visiting:
                self.fail(f"cyclic harness imports: {' -> '.join((*route, module))}")
            if module in visited:
                return
            visiting.add(module)
            for dependency in sorted(graph.get(module, set())):
                visit(dependency, (*route, module))
            visiting.remove(module)
            visited.add(module)

        for module in sorted(graph):
            visit(module)


if __name__ == "__main__":
    unittest.main()
