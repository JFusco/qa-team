"""Behavioral checks for companion integrity validation without launching browsers."""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[3]
DOCTOR = ROOT / "scripts/toolchain_doctor.mjs"


class CompanionIntegrityTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory(prefix="qa-companion-integrity-")
        self.root = Path(self.temp.name)
        shutil.copy2(ROOT / "companion-skills.json", self.root)
        shutil.copytree(ROOT / "skills", self.root / "skills")

    def tearDown(self) -> None:
        self.temp.cleanup()

    def check_bundle(self) -> subprocess.CompletedProcess[str]:
        program = (
            "const {validateBundle}=await import(process.argv[1]);"
            "try{await validateBundle(process.argv[2]);console.log('verified')}"
            "catch(error){console.error(error.message);process.exitCode=1}"
        )
        return subprocess.run(
            ["node", "--input-type=module", "-e", program, DOCTOR.as_uri(), str(self.root)],
            text=True, capture_output=True, check=False,
        )

    def edit_manifest(self, change) -> None:
        target = self.root / "companion-skills.json"
        manifest = json.loads(target.read_text())
        change(manifest)
        target.write_text(json.dumps(manifest))

    def test_shipped_bundle_is_verified(self) -> None:
        result = self.check_bundle()
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_changed_upstream_content_is_rejected(self) -> None:
        target = self.root / "skills/agent-browser/upstream/SKILL.md"
        target.write_text(target.read_text() + "\nUnverified modification\n")
        result = self.check_bundle()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("integrity mismatch", result.stderr)

    def test_missing_local_entrypoint_is_rejected(self) -> None:
        (self.root / "skills/qa-session-recovery/SKILL.md").unlink()
        self.assertNotEqual(self.check_bundle().returncode, 0)

    def test_duplicate_skill_cannot_satisfy_required_set(self) -> None:
        self.edit_manifest(lambda m: m["skills"].__setitem__(1, m["skills"][0]))
        result = self.check_bundle()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("six supported skills", result.stderr)

    def test_required_license_inventory_cannot_be_omitted(self) -> None:
        self.edit_manifest(lambda m: m["skills"][0]["files"].pop("LICENSE"))
        result = self.check_bundle()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("integrity inventory", result.stderr)

    def test_inventory_cannot_read_outside_skill(self) -> None:
        self.edit_manifest(lambda m: m["skills"][0]["files"].update({"../../private": "a" * 64}))
        result = self.check_bundle()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Unsafe companion file path", result.stderr)

    def test_unknown_cli_option_does_not_run_fixture(self) -> None:
        result = subprocess.run(["node", str(DOCTOR), "--unknown"], text=True, capture_output=True, check=False)
        self.assertEqual(result.returncode, 2)
        self.assertIn("Usage:", result.stderr)


if __name__ == "__main__":
    unittest.main()
