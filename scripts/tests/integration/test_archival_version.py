"""Read genuine earlier-release evidence without rewriting it or executing QA."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
FIXTURES = ROOT / "scripts/tests/fixtures"
SOURCE = "qa-team-source-v6.0.1-a1a1174a17dc"


class ArchivalVersionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.directory = Path(cls.temporary.name)
        old = cls.directory / "v16-source"
        archive = FIXTURES / f"{SOURCE}.tar.gz"
        manifest_path = FIXTURES / f"{SOURCE}.manifest.json"
        if hashlib.sha256(archive.read_bytes()).hexdigest() != "a0fab99385bb195100785943b75a5d61d43746fc72cf894a7f524c00e677c1bd":
            raise AssertionError("Historical source archive changed")
        if hashlib.sha256(manifest_path.read_bytes()).hexdigest() != "af554ba3fa835eb0fedb8feee11828eff8e43d8b6849c884fe57ed399501e371":
            raise AssertionError("Historical source manifest changed")
        with tarfile.open(archive) as stream:
            stream.extractall(old, filter="data")
        manifest = json.loads(manifest_path.read_text())
        if manifest["commit"] != "a1a1174a17dce7d33aec1c710c610b58ab090538":
            raise AssertionError("Historical source commit changed")
        for name, digest in manifest["files"].items():
            if hashlib.sha256((old / name).read_bytes()).hexdigest() != digest:
                raise AssertionError(f"Historical source file changed: {name}")
        cls.workspace = cls.directory / "workspace"
        producer = """
import json, sys
from pathlib import Path
root, workspace = map(Path, sys.argv[1:])
sys.path[:0] = [str(root), str(root / 'scripts')]
from scripts.tests.unit.test_memory_cli import enable_learning_workspace
from scripts.tests.unit.test_memory_retrieval import initialize_catalog
from scripts.tests.unit.test_memory_learning_loop_e2e import _scenario_plan
from scripts.tests.unit.test_memory_e2e import QUERY_AS_OF
from scripts.tests.unit.learning_loop_e2e_fixtures import drive_run_next_learning_run
initialize_catalog(enable_learning_workspace(workspace))
run = drive_run_next_learning_run(workspace, _scenario_plan("fixture-archived-601"), as_of=QUERY_AS_OF, evaluated_at=QUERY_AS_OF, functional_pass=False)
report = run["report_value"]
print(json.dumps({'run': str(run['run_dir']), 'digest': report['content_digest']}))
"""
        result = subprocess.run([sys.executable, "-B", "-c", producer, str(old), str(cls.workspace)],
                                env={key: value for key, value in os.environ.items() if key != "QA_HARNESS_READ_SCHEMA"},
                                capture_output=True, text=True, timeout=90)
        if result.returncode:
            raise AssertionError(result.stderr)
        cls.saved = json.loads(result.stdout)
        cls.run_dir = Path(cls.saved["run"])

    def reader(self, code, schema="browser-qa/v16"):
        env = {**os.environ, "PYTHONPATH": str(ROOT / "scripts")}
        if schema is None:
            env.pop("QA_HARNESS_READ_SCHEMA", None)
        else:
            env["QA_HARNESS_READ_SCHEMA"] = schema
        return subprocess.run([sys.executable, "-B", "-c", code, str(self.run_dir)],
                              env=env, capture_output=True, text=True, timeout=30)

    def evidence_hashes(self):
        return {str(path.relative_to(self.workspace)): hashlib.sha256(path.read_bytes()).hexdigest()
                for path in self.workspace.rglob("*") if path.is_file()}

    def test_old_report_and_learning_authority_reconstruct_with_original_seals(self):
        before = self.evidence_hashes()
        result = self.reader("""
import json, sys
from pathlib import Path
from qa_harness_lib.core import read_json, canonical_json
from qa_harness_lib.cli.authority import canonical_run_finalization_args
from qa_harness_lib.cli.finalization_learning import rederive_persisted_final_report
from qa_harness_lib.memory.configuration import validate_learning_session
run = Path(sys.argv[1])
session = validate_learning_session(read_json(run / 'learning/session.json'))
report = rederive_persisted_final_report(canonical_run_finalization_args(run, evaluated_at=session['as_of']))
assert canonical_json(report) == canonical_json(read_json(run / 'report.json'))
assert report['completion_status'] == 'complete'
print(json.dumps({'digest': report['content_digest'], 'learning': report['learning']['effective_mode']}))
""")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(self.saved["digest"], json.loads(result.stdout)["digest"])
        self.assertEqual("read-write", json.loads(result.stdout)["learning"])
        self.assertEqual(before, self.evidence_hashes())

    def test_current_mode_rejects_earlier_version_and_archival_mode_cannot_execute_or_write(self):
        before = self.evidence_hashes()
        result = self.reader("""
import sys
from pathlib import Path
from qa_harness_lib.orchestration.storage import validate_run_layout
run = Path(sys.argv[1]); validate_run_layout(run.parents[2], run.name)
""", schema=None)
        self.assertNotEqual(0, result.returncode)
        self.assertIn("run schema_version does not match", result.stderr)
        for code in (
            "from qa_harness_lib.archive import require_current_execution; require_current_execution()",
            "from pathlib import Path; import sys; from qa_harness_lib.core import atomic_write_json; atomic_write_json(Path(sys.argv[1]) / 'forbidden.json', {})",
        ):
            result = self.reader(code)
            self.assertNotEqual(0, result.returncode)
            self.assertIn("read-only", result.stderr)
        result = self.reader("import qa_harness_lib.constants", schema="browser-qa/v99")
        self.assertNotEqual(0, result.returncode)
        self.assertIn("unsupported historical QA schema", result.stderr)
        self.assertEqual(before, self.evidence_hashes())

    def test_archival_mode_refuses_a_different_sealed_runtime_version(self):
        before = self.evidence_hashes()
        workspace = self.directory / "unsupported-version"
        variant = workspace / ".qa/runs" / self.run_dir.name
        shutil.copytree(self.workspace, workspace)
        code = """
import sys
from pathlib import Path
from qa_harness_lib.core import read_json, atomic_write_json, seal_artifact
run = Path(sys.argv[1])
value = read_json(run / 'run.json')
value.pop('content_digest')
value['skill_version'] = '6.0.0'
atomic_write_json(run / 'run.json', seal_artifact(value))
"""
        environment = {**os.environ, "PYTHONPATH": str(ROOT / "scripts")}
        environment.pop("QA_HARNESS_READ_SCHEMA", None)
        authored = subprocess.run([sys.executable, "-B", "-c", code, str(variant)],
                                  env=environment, capture_output=True, text=True, timeout=30)
        self.assertEqual(0, authored.returncode, authored.stderr)
        environment["QA_HARNESS_READ_SCHEMA"] = "browser-qa/v16"
        read = subprocess.run([sys.executable, "-B", "-c",
                               "import sys; from pathlib import Path; from qa_harness_lib.orchestration.storage import validate_run_layout; run=Path(sys.argv[1]); validate_run_layout(run.parents[2],run.name)",
                               str(variant)], env=environment, capture_output=True, text=True, timeout=30)
        self.assertNotEqual(0, read.returncode)
        self.assertIn("run skill_version does not match", read.stderr)
        self.assertEqual(before, self.evidence_hashes())


if __name__ == "__main__":
    unittest.main()
