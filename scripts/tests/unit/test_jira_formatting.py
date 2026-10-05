"""Verify deterministic rich-text structure, fact preservation and shared delivery."""
from __future__ import annotations

import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import qa_harness as qh
from qa_harness_lib.tickets.jira import jira_readback_fields, render_jira_fields, resolve_jira_target, validate_adf
from qa_harness_lib.tickets.jira_content import jira_ticket_content
from qa_harness_lib.tickets.jira_format import markdown, plain_text, render_ticket
from scripts.tests.unit.test_jira_ticketing import URL, jira_fixture, jira_metadata

ROOT = Path(__file__).resolve().parents[3]


def descendants(node: dict):
    yield node
    for child in node.get("content", []):
        yield from descendants(child)


class JiraFormattingTests(unittest.TestCase):

    def test_preview_native_fields_and_numbered_steps_share_facts(self) -> None:
        plan, ledger, _, manifest = jira_fixture()
        entry = manifest["entries"][0]
        finding = ledger["findings"][0]
        fields = entry["jira_fields"]
        self.assertEqual(entry["body_markdown"], markdown(fields["description"]))
        steps = [node for node in descendants(fields["customfield_101"]) if node["type"] == "orderedList"]
        self.assertEqual(1, len(steps))
        actions = [plain_text({"content": item["content"]}) for item in steps[0]["content"]]
        self.assertEqual([step["action"] for step in finding["primary_reproduction"]["steps"]], actions)
        current = fields["customfield_103"]
        self.assertEqual("bulletList", current["content"][0]["type"])
        rendered = render_ticket(jira_ticket_content(plan, finding, entry["tracking_key"]))
        for semantic, mapping in plan["contract"]["ticketing"]["target"]["field_map"].items():
            native = rendered["native_fields"][semantic]
            self.assertEqual(native, fields[mapping["field_id"]])
            for block in native["content"]:
                self.assertIn(block, fields["description"]["content"])

    def test_identical_facts_have_identical_bytes_without_input_mutation(self) -> None:
        plan, ledger, _, manifest = jira_fixture()
        content = jira_ticket_content(plan, ledger["findings"][0], manifest["entries"][0]["tracking_key"])
        content["system_information"]["profiles"].append({"profile_id": "another-profile", "browser": "Firefox"})
        original = copy.deepcopy(content)
        first = render_ticket(content)
        self.assertEqual(original, content)
        permuted = dict(reversed(list(content.items())))
        permuted = copy.deepcopy(permuted)
        permuted["system_information"]["profiles"].reverse()
        self.assertEqual(qh.canonical_json(first), qh.canonical_json(render_ticket(permuted)))

    def test_standalone_cli_runs_without_qa_checkout_and_matches_harness(self) -> None:
        plan, ledger, _, manifest = jira_fixture()
        entry = manifest["entries"][0]
        content = jira_ticket_content(plan, ledger["findings"][0], entry["tracking_key"])
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "skill/scripts").mkdir(parents=True)
            shutil.copyfile(ROOT / "scripts/qa_harness_lib/tickets/jira_format.py", root / "skill/scripts/jira_format.py")
            (root / "content.json").write_text(json.dumps(content))
            command = [sys.executable, "-I", "-B", str(root / "skill/scripts/jira_format.py"),
                       "--input", str(root / "content.json"), "--out", str(root / "rendered.json"),
                       "--preview", str(root / "preview.md")]
            result = subprocess.run(command, cwd=root, text=True, capture_output=True, check=False)
            self.assertEqual(0, result.returncode, result.stderr)
            rendered = json.loads((root / "rendered.json").read_text())
            self.assertEqual(entry["jira_fields"]["description"], rendered["description"])
            self.assertEqual(entry["body_markdown"] + "\n", (root / "preview.md").read_text())
            first_bytes = (root / "rendered.json").read_bytes()
            subprocess.run(command, cwd=root, check=True, capture_output=True)
            self.assertEqual(first_bytes, (root / "rendered.json").read_bytes())


    def test_native_string_and_system_mapping_preserve_template_content(self) -> None:
        metadata = jira_metadata()
        metadata["fields"][5]["schema"].pop("custom")
        metadata["fields"].append({"fieldId": "customfield_105", "name": "System Information", "required": False,
                                   "operations": ["set"], "schema": {"type": "string", "custom": "jira:textarea"}})
        target = resolve_jira_target(URL, metadata)
        plan, ledger, _, manifest = jira_fixture()
        plan["contract"]["ticketing"]["target"] = target
        finding = ledger["findings"][0]
        key = manifest["entries"][0]["tracking_key"]
        fields = render_jira_fields(plan, finding, key)
        rendered = render_ticket(jira_ticket_content(plan, finding, key))
        self.assertEqual(rendered["native_strings"]["steps_to_reproduce"], fields["customfield_101"])
        self.assertIn("1. ", fields["customfield_101"])
        self.assertEqual(rendered["native_fields"]["system_information"], fields["customfield_105"])

    def test_lost_formatting_and_preview_divergence_fail_verification(self) -> None:
        plan, ledger, scan, manifest = jira_fixture()
        entry = manifest["entries"][0]
        issue = {"fields": copy.deepcopy(entry["jira_fields"])}
        for node in descendants(issue["fields"]["description"]):
            node.pop("marks", None)
        with self.assertRaises(qh.HarnessError):
            jira_readback_fields(entry["jira_fields"], issue)
        entry["body_markdown"] += "\n\nUnexpected preview content"
        with self.assertRaises(qh.HarnessError):
            qh.validate_manifest(qh.seal_artifact(manifest), plan, ledger, scan)



if __name__ == "__main__":
    unittest.main()
