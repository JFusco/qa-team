from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from scripts.validate_skill import validate_package


class SkillPackageValidationTests(unittest.TestCase):
    def write_package(self, root: Path, *, include_evals: bool = True) -> None:
        (root / "agents").mkdir(parents=True)
        (root / "references").mkdir()
        (root / "SKILL.md").write_text(
            "---\n"
            f"name: {root.name}\n"
            "description: Use when a focused sample skill is requested.\n"
            "---\n\n"
            "# Sample Skill\n\n"
            "Read [the reference](references/details.md) when needed.\n",
            encoding="utf-8",
        )
        (root / "references" / "details.md").write_text(
            "# Details\n\nStable package guidance.\n",
            encoding="utf-8",
        )
        (root / "agents" / "openai.yaml").write_text(
            "interface:\n"
            "  display_name: \"Sample Skill\"\n"
            "  short_description: \"Validate a sample package\"\n"
            f"  default_prompt: \"Use ${root.name} for this request.\"\n",
            encoding="utf-8",
        )
        if include_evals:
            (root / "evals").mkdir()
            rows = [
                {
                    "id": index,
                    "prompt": f"Exercise sample case {index}",
                    "expected_output": "The package follows its stable contract.",
                    "expectations": ["Uses the requested package behavior"],
                }
                for index in range(1, 4)
            ]
            (root / "evals" / "evals.json").write_text(
                json.dumps({"skill_name": root.name, "evals": rows}),
                encoding="utf-8",
            )

    def test_accepts_complete_companion_package(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "sample-skill"
            self.write_package(root)

            errors, warnings = validate_package(root, evals_required=True)

        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_companion_evals_are_optional_but_validated_when_present(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "sample-skill"
            self.write_package(root, include_evals=False)

            optional_errors, _ = validate_package(root)
            required_errors, _ = validate_package(root, evals_required=True)

        self.assertEqual(optional_errors, [])
        self.assertIn("evals/evals.json is missing", required_errors)

    def test_rejects_directory_link_and_ui_metadata_mismatches(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "wrong-directory"
            self.write_package(root, include_evals=False)
            outside = Path(directory) / "outside.md"
            outside.write_text("outside\n", encoding="utf-8")
            (root / "SKILL.md").write_text(
                "---\n"
                "name: sample-skill\n"
                "description: Use when validating a broken sample.\n"
                "---\n\n"
                "[Missing](references/missing.md) [Outside](../outside.md)\n",
                encoding="utf-8",
            )
            (root / "agents" / "openai.yaml").write_text(
                "interface:\n"
                "  display_name: \"Sample Skill\"\n"
                "  short_description: \"Validate a sample package\"\n"
                "  default_prompt: \"Use $other-skill.\"\n",
                encoding="utf-8",
            )

            errors, _ = validate_package(root)

        self.assertTrue(any("must match frontmatter name" in error for error in errors))
        self.assertTrue(any("missing linked resource" in error for error in errors))
        self.assertTrue(any("escapes the skill root" in error for error in errors))
        self.assertTrue(any("default prompt" in error for error in errors))

    def test_rejects_eval_without_explicit_expectations(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "sample-skill"
            self.write_package(root)
            evals_path = root / "evals" / "evals.json"
            payload = json.loads(evals_path.read_text(encoding="utf-8"))
            del payload["evals"][1]["expectations"]
            evals_path.write_text(json.dumps(payload), encoding="utf-8")

            errors, _ = validate_package(root)

        self.assertTrue(any("evals[1]" in error and "expectations" in error for error in errors))

    def test_rejects_misplaced_duplicate_and_out_of_bounds_ui_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "sample-skill"
            self.write_package(root, include_evals=False)
            openai_path = root / "agents" / "openai.yaml"
            openai_path.write_text(
                "metadata:\n"
                "  display_name: \"Sample Skill\"\n"
                "  short_description: \"Validate a sample package\"\n"
                "  default_prompt: \"Use $sample-skill.\"\n",
                encoding="utf-8",
            )
            misplaced_errors, _ = validate_package(root)

            openai_path.write_text(
                "interface:\n"
                "  nested:\n"
                "    display_name: \"Sample Skill\"\n"
                "    short_description: \"Validate a sample package\"\n"
                "    default_prompt: \"Use $sample-skill.\"\n",
                encoding="utf-8",
            )
            nested_errors, _ = validate_package(root)

            openai_path.write_text(
                "interface:\n"
                "  display_name: \"Sample Skill\"\n"
                "  short_description: \"Too short\"\n"
                "  default_prompt: \"Use $sample-skill.\"\n"
                "  default_prompt: \"Use $other-skill.\"\n",
                encoding="utf-8",
            )
            duplicate_errors, _ = validate_package(root)

        self.assertTrue(any("top-level interface" in error for error in misplaced_errors))
        self.assertTrue(any("interface.display_name is missing" in error for error in nested_errors))
        self.assertTrue(any("duplicated" in error for error in duplicate_errors))
        self.assertTrue(any("25-64" in error for error in duplicate_errors))

    def test_rejects_duplicate_frontmatter_keys(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "sample-skill"
            self.write_package(root, include_evals=False)
            (root / "SKILL.md").write_text(
                "---\n"
                "name: sample-skill\n"
                "name: shadow-skill\n"
                "description: Use when validating duplicate metadata.\n"
                "---\n",
                encoding="utf-8",
            )

            errors, _ = validate_package(root)

        self.assertTrue(any("duplicate frontmatter key" in error for error in errors))

    def test_rejects_extra_or_nested_frontmatter_keys(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "sample-skill"
            self.write_package(root, include_evals=False)
            skill_path = root / "SKILL.md"
            skill_path.write_text(
                "---\n"
                "name: sample-skill\n"
                "description: Use when validating extra metadata.\n"
                "license: MIT\n"
                "---\n",
                encoding="utf-8",
            )
            extra_errors, _ = validate_package(root)

            skill_path.write_text(
                "---\n"
                "name: sample-skill\n"
                "description: Use when validating nested metadata.\n"
                "  nested: value\n"
                "---\n",
                encoding="utf-8",
            )
            nested_errors, _ = validate_package(root)

        self.assertIn("frontmatter must contain exactly name and description", extra_errors)
        self.assertTrue(any("nested frontmatter" in error for error in nested_errors))

    def test_ticket_creator_packages_exclude_orchestrator_and_attachment_modules(self) -> None:
        repository = Path(__file__).resolve().parents[3]
        forbidden_fragments = ("attachment", "screenshot", "handoff", "cec")
        forbidden_content = ("qa team", "verndale", "qa_run", "finding_key", "handoff")

        for name in ("github-issue-creator", "jira-ticket-creator"):
            package = repository / "skills" / name
            forbidden = [
                path.relative_to(package).as_posix()
                for path in package.rglob("*")
                if path.is_file()
                and any(fragment in path.name.lower() for fragment in forbidden_fragments)
            ]
            self.assertEqual([], forbidden, name)
            leaked = [
                path.relative_to(package).as_posix()
                for path in package.rglob("*")
                if path.is_file()
                and path.suffix in {".md", ".json", ".py", ".yaml"}
                and any(
                    marker in path.read_text(encoding="utf-8").lower()
                    for marker in forbidden_content
                )
            ]
            self.assertEqual([], leaked, name)


if __name__ == "__main__":
    unittest.main()
