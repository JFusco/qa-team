#!/usr/bin/env python3
"""Guard the QA harness against monoliths and accidental package coupling."""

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
EXPECTED_FILES = {
    "__init__.py",
    "constants.py",
    "core.py",
    "benchmark.py",
    "handoff.py",
    "cli/__init__.py",
    "cli/authority.py",
    "cli/browser_state_commands.py",
    "cli/commands.py",
    "cli/finalization_learning.py",
    "cli/learning_commands.py",
    "cli/mapper_commands.py",
    "cli/memory_commands.py",
    "cli/orchestration_commands.py",
    "cli/parser.py",
    "cli/performance_commands.py",
    "cli/peer_authority.py",
    "cli/validation.py",
    "cms/__init__.py",
    "cms/catalog.py",
    "cms/certification.py",
    "cms/contract.py",
    "cms/execution.py",
    "execution/__init__.py",
    "execution/agent_summary.py",
    "execution/capture.py",
    "execution/finalization.py",
    "execution/handoff.py",
    "execution/handoff_execution.py",
    "execution/handoff_receipts.py",
    "execution/ledger.py",
    "execution/ledger_checkpoints.py",
    "execution/ledger_sources.py",
    "execution/observations.py",
    "execution/outcomes.py",
    "execution/report_context.py",
    "execution/scan.py",
    "memory/__init__.py",
    "memory/artifacts.py",
    "memory/candidates.py",
    "memory/configuration.py",
    "memory/console.py",
    "memory/constants.py",
    "memory/contradiction_transition.py",
    "memory/doctor.py",
    "memory/doctor_retention.py",
    "memory/delivery.py",
    "memory/effects.py",
    "memory/feedback.py",
    "memory/feedback_comparison.py",
    "memory/finalization_failure.py",
    "memory/lifecycle.py",
    "memory/learning_identity.py",
    "memory/learning_summary.py",
    "memory/mapper_receipts.py",
    "memory/run_finalization.py",
    "memory/run_finalization_artifacts.py",
    "memory/operations.py",
    "memory/peer.py",
    "memory/peer_classification.py",
    "memory/peer_predecessors.py",
    "memory/plan_impact.py",
    "memory/promotion_policy.py",
    "memory/records.py",
    "memory/record_binding.py",
    "memory/retrieval.py",
    "memory/review.py",
    "memory/review_decisions.py",
    "memory/review_transaction.py",
    "memory/security.py",
    "memory/store.py",
    "memory/templates.py",
    "orchestration/__init__.py",
    "orchestration/aliases.py",
    "orchestration/attachment_lease.py",
    "orchestration/blockers.py",
    "orchestration/bootstrap.py",
    "orchestration/browser.py",
    "orchestration/browser_after.py",
    "orchestration/browser_bindings.py",
    "orchestration/browser_capabilities.py",
    "orchestration/browser_completion.py",
    "orchestration/claims.py",
    "orchestration/contract.py",
    "orchestration/contract_cross_validation.py",
    "orchestration/fallback.py",
    "orchestration/lineage.py",
    "orchestration/lanes.py",
    "orchestration/mapper_execution.py",
    "orchestration/knowledge.py",
    "orchestration/persistence.py",
    "orchestration/reducer.py",
    "orchestration/resources.py",
    "orchestration/run_next.py",
    "orchestration/run_next_authority.py",
    "orchestration/run_next_batch.py",
    "orchestration/run_next_bootstrap.py",
    "orchestration/run_next_contract.py",
    "orchestration/run_next_delivery.py",
    "orchestration/run_next_execution.py",
    "orchestration/run_next_learning.py",
    "orchestration/run_next_preplan.py",
    "orchestration/run_next_remediation.py",
    "orchestration/run_next_review.py",
    "orchestration/scheduler.py",
    "orchestration/state_store.py",
    "orchestration/storage.py",
    "orchestration/worker_turn.py",
    "orchestration/workflow.py",
    "performance.py",
    "performance_summary.py",
    "planning/__init__.py",
    "planning/agents.py",
    "planning/cases.py",
    "planning/contract.py",
    "planning/execution.py",
    "planning/escalation.py",
    "planning/execution_templates.py",
    "planning/intake.py",
    "planning/intake_lineage.py",
    "planning/intake_validation.py",
    "planning/plan.py",
    "planning/plan_templates.py",
    "planning/result_templates.py",
    "planning/routing.py",
    "planning/templates.py",
    "remediation/__init__.py",
    "remediation/pr.py",
    "remediation/retest.py",
    "remediation/support.py",
    "remediation/workflow.py",
    "tickets/__init__.py",
    "tickets/manifest.py",
    "tickets/manifest_build.py",
    "tickets/action_review.py",
    "tickets/rendering.py",
    "tickets/screenshots.py",
    "tickets/summary.py",
    "tickets/targets.py",
    "tickets/ticket_action.py",
    "tickets/tracking.py",
}
MAX_MODULE_LINES = 800
MAX_LINE_LENGTH = 200
MAX_FUNCTION_LINES = 250
MAX_BRANCH_NODES = 60
MAX_STATEMENT_NESTING = 6
BRANCH_NODES = (ast.BoolOp, ast.For, ast.If, ast.Match, ast.Try, ast.While, ast.With)
NESTING_NODES = (ast.For, ast.If, ast.Match, ast.Try, ast.While, ast.With)


def _module_name(path: Path) -> str:
    relative = path.relative_to(HARNESS_PACKAGE)
    parts = list(relative.with_suffix("").parts)
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def _implementation_files() -> list[Path]:
    return [
        path
        for path in HARNESS_PACKAGE.rglob("*.py")
        if path.name != "__init__.py" and path.relative_to(HARNESS_PACKAGE).as_posix() != "handoff.py"
    ]


def _is_declarative_builder(node: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    body = node.body[1:] if ast.get_docstring(node) else node.body
    return len(body) == 1 and isinstance(body[0], ast.Return)


def _statement_nesting(node: ast.AST, depth: int = 0) -> int:
    if node is not None and depth and isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return depth
    next_depth = depth + 1 if isinstance(node, NESTING_NODES) else depth
    return max([next_depth, *(_statement_nesting(child, next_depth) for child in ast.iter_child_nodes(node))])


def _relative_dependency(module: str, node: ast.ImportFrom) -> str | None:
    if not node.level:
        return None
    package = module.split(".")[:-1]
    keep = len(package) - (node.level - 1)
    if keep < 0:
        return None
    parts = package[:keep]
    if node.module:
        parts.extend(node.module.split("."))
    return ".".join(parts)


class HarnessArchitectureTests(unittest.TestCase):
    def test_browser_contract_has_no_identity_free_lease_bypass(self) -> None:
        contract = (REPO_ROOT / "references" / "harness-contract.md").read_text()
        stale_bypass = "legacy non-extension resources " + "remain valid"
        stale_get_tab_only = "requires a fresh exact `getTab` " + "attachment observation"
        self.assertNotIn(stale_bypass, contract)
        self.assertNotIn(stale_get_tab_only, contract)
        self.assertIn("exactly 300 seconds", contract)
        self.assertIn("adapter-reported attachment attestation", contract)
        self.assertIn("`existing-tab-handle`", contract)
        self.assertIn("`create-browser-tab`", contract)
        self.assertIn("`tab_id_source`", contract)

    def test_public_entry_point_stays_thin(self) -> None:
        self.assertLessEqual(len(HARNESS_ENTRY.read_text(encoding="utf-8").splitlines()), 30)

    def test_shallow_domain_package_is_exact_and_bounded(self) -> None:
        paths = sorted(HARNESS_PACKAGE.rglob("*.py"))
        relative = {path.relative_to(HARNESS_PACKAGE).as_posix() for path in paths}
        self.assertEqual(EXPECTED_FILES, relative)
        self.assertEqual(
            {
                "cli",
                "cms",
                "execution",
                "memory",
                "orchestration",
                "planning",
                "remediation",
                "tickets",
            },
            {path.name for path in HARNESS_PACKAGE.iterdir() if path.is_dir() and path.name != "__pycache__"},
        )
        for path in paths:
            with self.subTest(module=path.relative_to(HARNESS_PACKAGE)):
                self.assertLess(len(path.read_text(encoding="utf-8").splitlines()), MAX_MODULE_LINES)

    def test_production_functions_have_bounded_control_flow(self) -> None:
        for path in _implementation_files():
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            for node in ast.walk(tree):
                if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                label = f"{path.relative_to(HARNESS_PACKAGE)}:{node.lineno} {node.name}"
                lines = (node.end_lineno or node.lineno) - node.lineno + 1
                if not _is_declarative_builder(node):
                    self.assertLessEqual(lines, MAX_FUNCTION_LINES, f"{label} is too large")
                branches = sum(isinstance(child, BRANCH_NODES) for child in ast.walk(node))
                self.assertLessEqual(branches, MAX_BRANCH_NODES, f"{label} has too many decision paths")
                self.assertLessEqual(_statement_nesting(node), MAX_STATEMENT_NESTING, f"{label} is nested too deeply")

    def test_repository_python_files_stay_model_readable(self) -> None:
        python_files = [*REPO_ROOT.glob("*.py"), *(REPO_ROOT / "scripts").rglob("*.py")]
        oversized = {
            str(path.relative_to(REPO_ROOT)): len(path.read_text(encoding="utf-8").splitlines())
            for path in python_files
            if len(path.read_text(encoding="utf-8").splitlines()) >= MAX_MODULE_LINES
        }
        self.assertEqual({}, oversized)
        long_lines = {
            f"{path.relative_to(REPO_ROOT)}:{line_number}": len(line)
            for path in python_files
            for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1)
            if len(line) > MAX_LINE_LENGTH
        }
        self.assertEqual({}, long_lines)

    def test_implementation_modules_use_explicit_imports(self) -> None:
        for path in _implementation_files():
            with self.subTest(module=path.relative_to(HARNESS_PACKAGE)):
                self.assertNotIn(" import *", path.read_text(encoding="utf-8"))

    def test_public_exports_are_unique_resolvable_and_backward_compatible(self) -> None:
        harness = importlib.import_module("scripts.qa_harness_lib")
        self.assertEqual(len(harness.__all__), len(set(harness.__all__)))
        for symbol in harness.__all__:
            self.assertTrue(hasattr(harness, symbol), symbol)
        compatibility = {
            "cms": {"validate_cms_cleanup", "validate_cms_execution_trace"},
            "handoff": {"validate_ticket_record_against_manifest", "validate_ticket_results", "validate_tracker_scan", "validate_triage"},
            "remediation": {"build_decision_queue", "load_retest_handoffs", "validate_decision_results", "validate_resolution_results", "validate_retest_handoff"},
        }
        for module_name, symbols in compatibility.items():
            module = importlib.import_module(f"scripts.qa_harness_lib.{module_name}")
            for symbol in symbols:
                self.assertIn(symbol, module.__all__)
                self.assertTrue(callable(getattr(module, symbol)))

    def test_wrapper_supports_direct_and_package_invocation(self) -> None:
        commands = (
            [sys.executable, "-B", str(HARNESS_ENTRY), "--help"],
            [sys.executable, "-B", "-m", "scripts.qa_harness", "--help"],
            [sys.executable, "-B", "-c", "import scripts.qa_harness as qh; assert callable(qh.main)"],
        )
        for command in commands:
            completed = subprocess.run(command, cwd=REPO_ROOT, text=True, capture_output=True, check=False)
            self.assertEqual(0, completed.returncode, completed.stderr)

    def test_complete_implementation_import_graph_is_acyclic(self) -> None:
        files = _implementation_files()
        modules = {_module_name(path) for path in files}
        graph: dict[str, set[str]] = {module: set() for module in modules}
        for path in files:
            module = _module_name(path)
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom):
                    dependency = _relative_dependency(module, node)
                    if dependency in modules:
                        graph[module].add(dependency)
        visiting: set[str] = set()
        visited: set[str] = set()
        def visit(module: str, route: tuple[str, ...] = ()) -> None:
            if module in visiting:
                self.fail(f"cyclic harness imports: {' -> '.join((*route, module))}")
            if module in visited:
                return
            visiting.add(module)
            for dependency in sorted(graph[module]):
                visit(dependency, (*route, module))
            visiting.remove(module)
            visited.add(module)
        for module in sorted(graph):
            visit(module)


if __name__ == "__main__":
    unittest.main()
