#!/usr/bin/env python3
"""Guard the QA harness against returning to a monolithic implementation."""

from __future__ import annotations

import ast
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
    "cms.py",
    "core.py",
    "finalization.py",
    "handoff.py",
    "ledger.py",
    "plan.py",
    "remediation.py",
    "routing.py",
    "scan.py",
    "targets.py",
    "templates.py",
    "ticketing.py",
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
                self.assertLessEqual(
                    len(source.splitlines()),
                    1500,
                    f"{path.name} has grown too large; split its domain before extending it",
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

    def test_implementation_modules_use_explicit_imports(self) -> None:
        for path in HARNESS_PACKAGE.glob("*.py"):
            if path.name == "__init__.py":
                continue
            with self.subTest(module=path.name):
                self.assertNotIn(" import *", path.read_text(encoding="utf-8"))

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
            for node in ast.walk(tree):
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
