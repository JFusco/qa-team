"""Cross-revision integrity checks for sealed Lead-QA intake artifacts."""
from __future__ import annotations

from typing import Any

from ..core import canonical_json, fail

__all__ = ["validate_intake_lineage"]


_IMMUTABLE_QUESTION_FIELDS = (
    "question_id",
    "stage",
    "topic",
    "prompt",
    "source",
    "response_kind",
    "options",
    "recommended_option_id",
    "impacts",
    "targets",
    "gates",
)


def validate_intake_lineage(
    intake: dict[str, Any],
    previous: dict[str, Any],
    path: str,
) -> None:
    """Bind one revision to its exact predecessor and preserve prior decisions."""

    if previous["run_id"] != intake["run_id"]:
        fail("previous intake belongs to a different run", f"{path}.previous_intake_digest")
    if previous["revision"] + 1 != intake["revision"]:
        fail(
            "intake revisions must be contiguous",
            f"{path}.revision",
            details={"previous": previous["revision"], "current": intake["revision"]},
        )
    if intake["previous_intake_digest"] != previous["content_digest"]:
        fail(
            "previous_intake_digest does not match the supplied predecessor",
            f"{path}.previous_intake_digest",
        )

    current_questions = {item["question_id"]: item for item in intake["questions"]}
    for previous_question in previous["questions"]:
        question_id = previous_question["question_id"]
        current_question = current_questions.get(question_id)
        if current_question is None:
            fail(
                "later intake revisions must retain prior questions",
                f"{path}.questions",
                details={"question_id": question_id},
            )
        for field in _IMMUTABLE_QUESTION_FIELDS:
            if canonical_json(current_question.get(field)) != canonical_json(previous_question.get(field)):
                fail(
                    "later intake revisions must not rewrite prior question context",
                    f"{path}.questions",
                    details={"question_id": question_id, "field": field},
                )
        if previous_question["status"] != "open" and canonical_json(
            {
                key: current_question.get(key)
                for key in ("status", "answer", "answer_source")
            }
        ) != canonical_json(
            {
                key: previous_question.get(key)
                for key in ("status", "answer", "answer_source")
            }
        ):
            fail(
                "later intake revisions must preserve answered decisions and provenance",
                f"{path}.questions",
                details={"question_id": question_id},
            )
