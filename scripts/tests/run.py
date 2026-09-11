#!/usr/bin/env python3
"""Run explicit unittest layers without collecting imported test classes twice."""
from __future__ import annotations

import argparse
import importlib
import inspect
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts"), str(ROOT / "scripts/tests/unit")]
# Historical module locations are retained to avoid changing fixture imports.
# New integration/browser tests can live in their named suite directories.
BROWSER_MODULES = {"test_playwright_capture", "test_playwright_host"}
INTEGRATION_MODULES = {
    "test_browser_binding_cli", "test_delivery_gates", "test_git_hooks",
    "test_harness_architecture", "test_memory_cli", "test_memory_e2e",
    "test_memory_learning_loop_e2e", "test_memory_review_cli_v2",
    "test_memory_run_finalization_v2", "test_memory_storage_security",
    "test_memory_retention", "test_orchestration_cli", "test_setup",
    "test_screenshot_outcomes_cli", "test_run_next", "test_run_next_batch",
    "test_run_next_coordination", "test_run_next_delivery_tail",
    "test_run_next_tail_contracts", "test_worker_turn", "test_referrals",
    "test_execution_simplification_e2e",
}


def layer(path: Path) -> str:
    if path.parent.name in {"browser", "integration"}:
        return path.parent.name
    if path.stem in BROWSER_MODULES:
        return "browser"
    return "integration" if path.stem in INTEGRATION_MODULES else "unit"


def collect(selected: str) -> unittest.TestSuite:
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    seen: set[str] = set()
    for path in sorted((ROOT / "scripts/tests").glob("*/test_*.py")):
        if selected != "all" and layer(path) != selected:
            continue
        module = importlib.import_module(".".join(path.relative_to(ROOT).with_suffix("").parts))
        for _, cls in inspect.getmembers(module, inspect.isclass):
            if not issubclass(cls, unittest.TestCase) or cls.__module__ != module.__name__:
                continue
            for test in loader.loadTestsFromTestCase(cls):
                assert isinstance(test, unittest.TestCase)
                if test.id() not in seen:
                    suite.addTest(test)
                    seen.add(test.id())
    return suite


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suite", choices=("unit", "integration", "browser", "all"), default="all")
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args()
    suite = collect(args.suite)
    if args.list:
        print("\n".join(test.id() for test in suite if isinstance(test, unittest.TestCase)))
        return 0
    print(f"Running {suite.countTestCases()} {args.suite} tests", flush=True)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    raise SystemExit(main())
