"""Reject modified or globally linked formatter bytes at the normal validation gate."""
from pathlib import Path
import shutil
import tempfile
import unittest

from scripts.qa_harness_lib.tickets.formatter_pin import verify_formatter


class FormatterPinTests(unittest.TestCase):
    def test_committed_formatter_verifies_and_tampering_is_rejected(self):
        source = Path(__file__).resolve().parents[2] / "qa_harness_lib/tickets"
        self.assertEqual("jira-ticket-v1", verify_formatter(source)["formatVersion"])
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for name in ("jira_format.py", "jira_format.pin.json"):
                shutil.copyfile(source / name, root / name)
            self.assertEqual(verify_formatter(source), verify_formatter(root))
            (root / "jira_format.py").write_text("# altered formatter\n")
            with self.assertRaisesRegex(ValueError, "standalone pin"):
                verify_formatter(root)
            (root / "jira_format.py").unlink()
            (root / "jira_format.py").symlink_to(source / "jira_format.py")
            with self.assertRaisesRegex(ValueError, "standalone pin"):
                verify_formatter(root)


if __name__ == "__main__":
    unittest.main()
