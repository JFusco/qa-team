"""Adaptive Lead-QA intake validation and pre-plan routing gates."""
from __future__ import annotations

import copy
import re
from typing import Any
from urllib.parse import urlsplit

from .core import (
    ROLES,
    ROUTINE_MODEL,
    ROUTINE_REASONING_EFFORT,
    SCHEMA_VERSION,
    SPECIALIST_ROLE_VALUES,
    canonical_json,
    canonical_text,
    digest,
    expect_bool,
    expect_digest,
    expect_enum,
    expect_id_list,
    expect_int,
    expect_keys,
    expect_list,
    expect_object,
    expect_stable_id,
    expect_string,
    expect_string_list,
    expect_url,
    fail,
    has_secret,
    seal_artifact,
    validate_top,
    verify_artifact_seal,
)
from .intake_lineage import validate_intake_lineage

__all__ = [
    "bind_intake",
    "blocking_intake_questions",
    "build_intake_template",
    "build_mapper_packet",
    "validate_intake",
    "validate_plan_intake",
]


COMPLEXITY_SIGNALS = {
    "cms",
    "branching",
    "gated",
    "stateful",
    "form-based",
    "multi-step",
    "cross-module",
    "multi-persona",
}
INTAKE_STATUS_VALUES = {"not-required", "open", "resolved"}
QUESTION_STAGE_VALUES = {"pre-discovery", "post-discovery"}
QUESTION_TOPIC_VALUES = {
    "scope",
    "expected-behavior",
    "access",
    "safety",
    "test-data",
    "variants",
    "cms-boundary",
    "ticketing",
    "completion",
}
RESPONSE_KIND_VALUES = {"choice", "identifier", "free-text"}
QUESTION_STATUS_VALUES = {"open", "answered", "inferred", "not-applicable"}
INTAKE_SOURCE_VALUES = {
    "user-instruction",
    "requirement",
    "repository-observation",
    "browser-observation",
}
INTAKE_IMPACT_VALUES = {
    "scope",
    "workflow",
    "expected-behavior",
    "safety",
    "variants",
    "cms-boundary",
    "ticketing",
    "role-routing",
}
ROLE_ASSESSMENT_VALUES = {"required", "candidate", "not-needed", "blocked"}
INTAKE_ROLES = {"mapper", *SPECIALIST_ROLE_VALUES}
INTAKE_TARGET_KEYS = {
    "scope_ids",
    "workflow_ids",
    "expectation_ids",
    "safety_fields",
    "variant_ids",
    "cms_fields",
    "ticket_fields",
    "role_ids",
    "case_ids",
}

_CMS_PUBLISH_AUTHORIZATION_REQUESTS = (
    re.compile(r"\b(?:may|can|should)\s+(?:i|we|the\s+(?:lead|mapper|agent|worker|cms\s+worker)|(?:this|our)\s+(?:agent|worker))\b.{0,80}\b(?:publish|publication)\b"),
    re.compile(r"\bdo\s+(?:i|we)\s+have\s+(?:permission|approval|authorization)\b.{0,80}\b(?:publish|publication)\b"),
    re.compile(r"\b(?:do|would|could|will)\s+you\b.{0,80}\b(?:approve|authorize|allow|grant)\b.{0,80}\b(?:publish|publication)\b"),
    re.compile(r"\b(?:is|are)\b.{0,40}\b(?:publish|publication)\b.{0,40}\b(?:approved|authorized|allowed|permitted)\b"),
    re.compile(r"\bis\s+it\s+(?:ok|okay|allowed|permitted)\s+to\s+publish\b"),
    re.compile(r"\bcan\s+publication\s+(?:proceed|start|continue)\b"),
)


def _source(value: Any, path: str) -> dict[str, str]:
    source = expect_object(value, path)
    expect_keys(source, path, required={"kind", "reference"})
    return {
        "kind": expect_enum(source["kind"], f"{path}.kind", INTAKE_SOURCE_VALUES),
        "reference": expect_string(source["reference"], f"{path}.reference"),
    }


def _origin(url: str) -> str:
    parsed = urlsplit(url)
    return f"{parsed.scheme}://{parsed.netloc}".rstrip("/")


def _requests_cms_publish_authorization(prompt: str) -> bool:
    normalized = canonical_text(prompt).casefold()
    return any(pattern.search(normalized) for pattern in _CMS_PUBLISH_AUTHORIZATION_REQUESTS)


def build_intake_template(
    run_id: str,
    *,
    objective: str = "Replace with the observable QA objective.",
    base_url: str = "REPLACE_WITH_TARGET_URL",
    environment: str = "REPLACE_WITH_ENVIRONMENT_NAME",
    environment_class: str = "staging",
    allowed_origins: list[str] | None = None,
    browser_profile_id: str = "chrome-desktop",
    persona_id: str = "default-user",
    mutation_policy: str = "test-data-only",
    test_data_namespace: str = "qa-example",
    forbidden_actions: list[str] | None = None,
    cleanup: str = "required",
) -> dict[str, Any]:
    """Return a sealed, author-editable intake starting shape."""

    return seal_artifact(
        {
            "schema_version": SCHEMA_VERSION,
            "kind": "intake",
            "run_id": run_id,
            "revision": 1,
            "status": "not-required",
            "complexity": {
                "signals": ["multi-step"],
                "material_unknowns": False,
                "interview_required": False,
                "reasons": ["The example workflow is fully specified by the run request."],
            },
            "discovery_boundary": {
                "objective": objective,
                "target": {
                    "base_url": base_url,
                    "environment": environment,
                    "environment_class": environment_class,
                    "allowed_origins": allowed_origins or ["REPLACE_WITH_ALLOWED_ORIGIN"],
                },
                "browser_profile_id": browser_profile_id,
                "persona_id": persona_id,
                "authentication_boundary": "Use the resolved sanitized QA account and authenticated browser state.",
                "safety": {
                    "mutation_policy": mutation_policy,
                    "test_data_namespace": test_data_namespace,
                    "forbidden_actions": forbidden_actions
                    or ["real-purchase", "real-recipient-message"],
                    "cleanup": cleanup,
                },
                "requirement_sources": [
                    {
                        "kind": "user-instruction",
                        "reference": "replace-with-run-request-reference",
                    }
                ],
            },
            "batches": [],
            "questions": [],
            "role_assessments": [
                {
                    "role": "mapper",
                    "status": "not-needed",
                    "reasons": ["The workflow path is already specified."],
                    "question_ids": [],
                },
                {
                    "role": "functional",
                    "status": "required",
                    "reasons": ["The primary workflow requires functional coverage."],
                    "question_ids": [],
                },
                {
                    "role": "regression",
                    "status": "required",
                    "reasons": ["The completion tier requires regression coverage."],
                    "question_ids": [],
                },
                {
                    "role": "ux-accessibility",
                    "status": "required",
                    "reasons": ["The visible workflow requires UX and accessibility coverage."],
                    "question_ids": [],
                },
                {
                    "role": "cms-authoring",
                    "status": "not-needed",
                    "reasons": ["No human CMS authoring criterion is in scope."],
                    "question_ids": [],
                },
            ],
            "blocked_work": [],
        }
    )


def _validate_intake_snapshot(value: Any, path: str = "$") -> dict[str, Any]:
    intake = validate_top(
        value,
        "intake",
        path,
        required={
            "revision",
            "status",
            "complexity",
            "discovery_boundary",
            "batches",
            "questions",
            "role_assessments",
            "blocked_work",
            "content_digest",
        },
        optional={"previous_intake_digest"},
    )
    verify_artifact_seal(intake, path)

    revision = expect_int(intake["revision"], f"{path}.revision", minimum=1)
    if revision == 1 and "previous_intake_digest" in intake:
        fail("revision 1 must not reference a previous intake", f"{path}.previous_intake_digest")
    if revision > 1:
        if "previous_intake_digest" not in intake:
            fail("later intake revisions require previous_intake_digest", path)
        expect_digest(intake["previous_intake_digest"], f"{path}.previous_intake_digest")

    status = expect_enum(intake["status"], f"{path}.status", INTAKE_STATUS_VALUES)
    complexity = expect_object(intake["complexity"], f"{path}.complexity")
    expect_keys(
        complexity,
        f"{path}.complexity",
        required={"signals", "material_unknowns", "interview_required", "reasons"},
    )
    signals = expect_string_list(complexity["signals"], f"{path}.complexity.signals")
    for index, signal in enumerate(signals):
        expect_enum(signal, f"{path}.complexity.signals[{index}]", COMPLEXITY_SIGNALS)
    material_unknowns = expect_bool(
        complexity["material_unknowns"], f"{path}.complexity.material_unknowns"
    )
    interview_required = expect_bool(
        complexity["interview_required"], f"{path}.complexity.interview_required"
    )
    expect_string_list(complexity["reasons"], f"{path}.complexity.reasons", nonempty=True)
    expected_interview = bool(signals) and material_unknowns
    if interview_required != expected_interview:
        fail(
            "interview_required must equal complexity signals plus material unknowns",
            f"{path}.complexity.interview_required",
        )

    boundary = expect_object(intake["discovery_boundary"], f"{path}.discovery_boundary")
    expect_keys(
        boundary,
        f"{path}.discovery_boundary",
        required={
            "objective",
            "target",
            "browser_profile_id",
            "persona_id",
            "authentication_boundary",
            "safety",
            "requirement_sources",
        },
    )
    expect_string(boundary["objective"], f"{path}.discovery_boundary.objective")
    target = expect_object(boundary["target"], f"{path}.discovery_boundary.target")
    expect_keys(
        target,
        f"{path}.discovery_boundary.target",
        required={"base_url", "environment", "environment_class", "allowed_origins"},
    )
    base_url = expect_url(target["base_url"], f"{path}.discovery_boundary.target.base_url")
    expect_string(target["environment"], f"{path}.discovery_boundary.target.environment")
    expect_enum(
        target["environment_class"],
        f"{path}.discovery_boundary.target.environment_class",
        {"local", "development", "test", "staging", "production"},
    )
    origins = expect_string_list(
        target["allowed_origins"],
        f"{path}.discovery_boundary.target.allowed_origins",
        nonempty=True,
    )
    for index, origin in enumerate(origins):
        parsed = urlsplit(origin)
        if (
            parsed.scheme not in {"http", "https"}
            or not parsed.netloc
            or parsed.path not in {"", "/"}
            or parsed.query
            or parsed.fragment
            or parsed.username
            or parsed.password
        ):
            fail(
                "expected an http(s) origin without credentials, path, query, or fragment",
                f"{path}.discovery_boundary.target.allowed_origins[{index}]",
            )
    if _origin(base_url) not in {origin.rstrip("/") for origin in origins}:
        fail(
            "base_url origin must be present in allowed_origins",
            f"{path}.discovery_boundary.target.allowed_origins",
        )
    expect_stable_id(boundary["browser_profile_id"], f"{path}.discovery_boundary.browser_profile_id")
    expect_stable_id(boundary["persona_id"], f"{path}.discovery_boundary.persona_id")
    expect_string(
        boundary["authentication_boundary"],
        f"{path}.discovery_boundary.authentication_boundary",
    )
    safety = expect_object(boundary["safety"], f"{path}.discovery_boundary.safety")
    expect_keys(
        safety,
        f"{path}.discovery_boundary.safety",
        required={"mutation_policy", "test_data_namespace", "forbidden_actions", "cleanup"},
    )
    expect_enum(
        safety["mutation_policy"],
        f"{path}.discovery_boundary.safety.mutation_policy",
        {"read-only", "test-data-only", "authorized-consequential"},
    )
    expect_string(
        safety["test_data_namespace"],
        f"{path}.discovery_boundary.safety.test_data_namespace",
    )
    expect_string_list(
        safety["forbidden_actions"],
        f"{path}.discovery_boundary.safety.forbidden_actions",
    )
    expect_enum(
        safety["cleanup"],
        f"{path}.discovery_boundary.safety.cleanup",
        {"required", "best-effort", "not-required"},
    )
    for source_index, source in enumerate(
        expect_list(
            boundary["requirement_sources"],
            f"{path}.discovery_boundary.requirement_sources",
            nonempty=True,
        )
    ):
        _source(source, f"{path}.discovery_boundary.requirement_sources[{source_index}]")

    questions = expect_list(intake["questions"], f"{path}.questions")
    question_by_id: dict[str, dict[str, Any]] = {}
    open_question_ids: set[str] = set()
    normalized_prompts: set[str] = set()
    for index, raw_question in enumerate(questions):
        question_path = f"{path}.questions[{index}]"
        question = expect_object(raw_question, question_path)
        expect_keys(
            question,
            question_path,
            required={
                "question_id",
                "stage",
                "topic",
                "prompt",
                "source",
                "response_kind",
                "status",
                "impacts",
                "targets",
                "gates",
            },
            optional={"options", "recommended_option_id", "answer", "answer_source"},
        )
        question_id = expect_stable_id(question["question_id"], f"{question_path}.question_id")
        if question_id in question_by_id:
            fail("duplicate question_id", f"{question_path}.question_id")
        question_by_id[question_id] = question
        stage = expect_enum(question["stage"], f"{question_path}.stage", QUESTION_STAGE_VALUES)
        topic = expect_enum(question["topic"], f"{question_path}.topic", QUESTION_TOPIC_VALUES)
        prompt = expect_string(question["prompt"], f"{question_path}.prompt")
        normalized_prompt = canonical_text(prompt).casefold()
        if normalized_prompt in normalized_prompts:
            fail("intake questions must not repeat a prompt", f"{question_path}.prompt")
        normalized_prompts.add(normalized_prompt)
        if (
            "cms" in signals
            and target["environment_class"] != "production"
            and topic == "cms-boundary"
            and _requests_cms_publish_authorization(prompt)
        ):
            fail(
                "non-production CMS intake must not request publication permission already granted by policy",
                f"{question_path}.prompt",
            )
        question_source = _source(question["source"], f"{question_path}.source")
        if stage == "post-discovery" and question_source["kind"] != "browser-observation":
            fail(
                "post-discovery questions require browser-observation provenance",
                f"{question_path}.source.kind",
            )
        response_kind = expect_enum(
            question["response_kind"], f"{question_path}.response_kind", RESPONSE_KIND_VALUES
        )
        option_ids: set[str] = set()
        if response_kind == "choice":
            options = expect_list(question.get("options"), f"{question_path}.options", nonempty=True)
            if len(options) not in {2, 3}:
                fail("choice questions require two or three options", f"{question_path}.options")
            for option_index, raw_option in enumerate(options):
                option_path = f"{question_path}.options[{option_index}]"
                option = expect_object(raw_option, option_path)
                expect_keys(option, option_path, required={"option_id", "label", "description"})
                option_id = expect_stable_id(option["option_id"], f"{option_path}.option_id")
                if option_id in option_ids:
                    fail("duplicate option_id", f"{option_path}.option_id")
                option_ids.add(option_id)
                expect_string(option["label"], f"{option_path}.label")
                expect_string(option["description"], f"{option_path}.description")
            recommended = expect_stable_id(
                question.get("recommended_option_id"),
                f"{question_path}.recommended_option_id",
            )
            if recommended not in option_ids:
                fail(
                    "recommended_option_id must reference one listed option",
                    f"{question_path}.recommended_option_id",
                )
        elif "options" in question or "recommended_option_id" in question:
            fail(
                "identifier and free-text questions must not declare options",
                question_path,
            )
        question_status = expect_enum(
            question["status"], f"{question_path}.status", QUESTION_STATUS_VALUES
        )
        if question_status == "open":
            open_question_ids.add(question_id)
            if "answer" in question or "answer_source" in question:
                fail("open questions must not contain an answer", question_path)
        else:
            answer = expect_string(question.get("answer"), f"{question_path}.answer")
            _source(question.get("answer_source"), f"{question_path}.answer_source")
            if response_kind == "choice" and answer not in option_ids:
                fail(
                    "choice answers must reference one listed option_id",
                    f"{question_path}.answer",
                    details={"allowed": sorted(option_ids), "received": answer},
                )
        impacts = expect_string_list(question["impacts"], f"{question_path}.impacts", nonempty=True)
        for impact_index, impact in enumerate(impacts):
            expect_enum(impact, f"{question_path}.impacts[{impact_index}]", INTAKE_IMPACT_VALUES)
        targets = expect_object(question["targets"], f"{question_path}.targets")
        expect_keys(targets, f"{question_path}.targets", required=INTAKE_TARGET_KEYS)
        for target_key in sorted(INTAKE_TARGET_KEYS):
            target_ids = expect_id_list(
                targets[target_key], f"{question_path}.targets.{target_key}"
            )
            if target_key == "role_ids":
                for target_index, role in enumerate(target_ids):
                    expect_enum(
                        role,
                        f"{question_path}.targets.role_ids[{target_index}]",
                        INTAKE_ROLES,
                    )
        if not any(targets[target_key] for target_key in INTAKE_TARGET_KEYS):
            fail("a material question must identify at least one affected target", f"{question_path}.targets")
        gates = expect_object(question["gates"], f"{question_path}.gates")
        expect_keys(gates, f"{question_path}.gates", required={"mapper", "roles", "case_ids", "ticketing"})
        expect_bool(gates["mapper"], f"{question_path}.gates.mapper")
        roles = expect_string_list(gates["roles"], f"{question_path}.gates.roles")
        for role_index, role in enumerate(roles):
            expect_enum(role, f"{question_path}.gates.roles[{role_index}]", SPECIALIST_ROLE_VALUES)
        expect_id_list(gates["case_ids"], f"{question_path}.gates.case_ids")
        expect_bool(gates["ticketing"], f"{question_path}.gates.ticketing")
        if gates["mapper"] and "mapper" not in targets["role_ids"]:
            fail("a mapper gate must target the mapper role", f"{question_path}.targets.role_ids")
        if not set(gates["roles"]).issubset(set(targets["role_ids"])):
            fail("gated roles must be listed as affected role targets", f"{question_path}.targets.role_ids")
        if not set(gates["case_ids"]).issubset(set(targets["case_ids"])):
            fail("gated cases must be listed as affected case targets", f"{question_path}.targets.case_ids")
        if gates["ticketing"] and not targets["ticket_fields"]:
            fail("a ticketing gate must identify affected ticket fields", f"{question_path}.targets.ticket_fields")

    batches = expect_list(intake["batches"], f"{path}.batches")
    batched_question_ids: set[str] = set()
    batch_ids: set[str] = set()
    seen_post_discovery = False
    post_discovery_batch_count = 0
    for index, raw_batch in enumerate(batches):
        batch_path = f"{path}.batches[{index}]"
        batch = expect_object(raw_batch, batch_path)
        expect_keys(batch, batch_path, required={"batch_id", "stage", "question_ids"})
        batch_id = expect_stable_id(batch["batch_id"], f"{batch_path}.batch_id")
        if batch_id in batch_ids:
            fail("duplicate batch_id", f"{batch_path}.batch_id")
        batch_ids.add(batch_id)
        stage = expect_enum(batch["stage"], f"{batch_path}.stage", QUESTION_STAGE_VALUES)
        if stage == "post-discovery":
            seen_post_discovery = True
            post_discovery_batch_count += 1
        elif seen_post_discovery:
            fail("pre-discovery batches must precede post-discovery batches", f"{batch_path}.stage")
        question_ids = expect_id_list(batch["question_ids"], f"{batch_path}.question_ids", nonempty=True)
        if len(question_ids) > 3:
            fail("adaptive intake batches may contain at most three questions", f"{batch_path}.question_ids")
        for question_id in question_ids:
            if question_id not in question_by_id:
                fail("batch references an unknown question", f"{batch_path}.question_ids")
            if question_id in batched_question_ids:
                fail("a question may appear in only one batch", f"{batch_path}.question_ids")
            if question_by_id[question_id]["stage"] != stage:
                fail("batch and question stages must match", f"{batch_path}.question_ids")
            batched_question_ids.add(question_id)
    if post_discovery_batch_count > 1:
        fail("adaptive intake permits only one post-discovery follow-up batch", f"{path}.batches")
    if batched_question_ids != set(question_by_id):
        fail(
            "every intake question must appear in exactly one batch",
            f"{path}.batches",
            details=sorted(set(question_by_id) - batched_question_ids),
        )

    assessments = expect_list(
        intake["role_assessments"], f"{path}.role_assessments", nonempty=True
    )
    assessment_by_role: dict[str, dict[str, Any]] = {}
    for index, raw_assessment in enumerate(assessments):
        assessment_path = f"{path}.role_assessments[{index}]"
        assessment = expect_object(raw_assessment, assessment_path)
        expect_keys(
            assessment,
            assessment_path,
            required={"role", "status", "reasons", "question_ids"},
        )
        role = expect_enum(assessment["role"], f"{assessment_path}.role", INTAKE_ROLES)
        if role in assessment_by_role:
            fail("duplicate role assessment", f"{assessment_path}.role")
        assessment_by_role[role] = assessment
        expect_enum(
            assessment["status"], f"{assessment_path}.status", ROLE_ASSESSMENT_VALUES
        )
        expect_string_list(assessment["reasons"], f"{assessment_path}.reasons", nonempty=True)
        question_ids = expect_id_list(
            assessment["question_ids"], f"{assessment_path}.question_ids"
        )
        unknown_questions = sorted(set(question_ids) - set(question_by_id))
        if unknown_questions:
            fail(
                "role assessment references an unknown question",
                f"{assessment_path}.question_ids",
                details=unknown_questions,
            )
    if set(assessment_by_role) != INTAKE_ROLES:
        fail(
            "intake must assess mapper and every specialist role",
            f"{path}.role_assessments",
            details=sorted(INTAKE_ROLES - set(assessment_by_role)),
        )

    blocked_work = expect_list(intake["blocked_work"], f"{path}.blocked_work")
    blocked_question_ids: set[str] = set()
    block_ids: set[str] = set()
    for index, raw_block in enumerate(blocked_work):
        block_path = f"{path}.blocked_work[{index}]"
        block = expect_object(raw_block, block_path)
        expect_keys(
            block,
            block_path,
            required={"block_id", "description", "question_ids", "scope_ids", "role_ids", "case_ids"},
        )
        block_id = expect_stable_id(block["block_id"], f"{block_path}.block_id")
        if block_id in block_ids:
            fail("duplicate blocked-work ID", f"{block_path}.block_id")
        block_ids.add(block_id)
        expect_string(block["description"], f"{block_path}.description")
        question_ids = expect_id_list(block["question_ids"], f"{block_path}.question_ids", nonempty=True)
        unknown_questions = sorted(set(question_ids) - set(question_by_id))
        if unknown_questions:
            fail(
                "blocked work references an unknown question",
                f"{block_path}.question_ids",
                details=unknown_questions,
            )
        if set(question_ids) - open_question_ids:
            fail(
                "blocked work may reference only open questions",
                f"{block_path}.question_ids",
                details=sorted(set(question_ids) - open_question_ids),
            )
        blocked_question_ids.update(question_ids)
        scope_ids = expect_id_list(block["scope_ids"], f"{block_path}.scope_ids")
        role_ids = expect_string_list(block["role_ids"], f"{block_path}.role_ids")
        for role_index, role in enumerate(role_ids):
            expect_enum(role, f"{block_path}.role_ids[{role_index}]", SPECIALIST_ROLE_VALUES)
        case_ids = expect_id_list(block["case_ids"], f"{block_path}.case_ids")
        if not scope_ids and not role_ids and not case_ids:
            fail("blocked work must identify affected scope, roles, or cases", block_path)

    if status == "not-required":
        if interview_required or questions or batches or blocked_work:
            fail("not-required intake must not contain interview work", path)
    elif not interview_required:
        fail("open or resolved intake requires interview_required", f"{path}.status")
    if status == "open" and not open_question_ids:
        fail("open intake requires at least one open question", f"{path}.questions")
    if status == "resolved" and open_question_ids:
        fail("resolved intake must not contain open questions", f"{path}.questions")
    if status == "resolved" and blocked_work:
        fail("resolved intake must not contain blocked work", f"{path}.blocked_work")
    if status != "open" and any(
        assessment["status"] in {"candidate", "blocked"}
        for assessment in assessment_by_role.values()
    ):
        fail(
            "candidate or blocked role assessments require an open intake",
            f"{path}.role_assessments",
        )

    for question_id in sorted(open_question_ids):
        question = question_by_id[question_id]
        gates = question["gates"]
        has_gate = bool(
            gates["mapper"] or gates["roles"] or gates["case_ids"] or gates["ticketing"]
        )
        if not has_gate and question_id not in blocked_question_ids:
            fail(
                "every open material question must block affected work",
                f"{path}.questions",
                details={"question_id": question_id},
            )
        if gates["mapper"] and assessment_by_role["mapper"]["status"] not in {"candidate", "blocked"}:
            fail(
                "a mapper-blocking question requires a candidate or blocked mapper assessment",
                f"{path}.role_assessments",
            )
        for role in gates["roles"]:
            if assessment_by_role[role]["status"] not in {"candidate", "blocked"}:
                fail(
                    "a role-blocking question requires a candidate or blocked role assessment",
                    f"{path}.role_assessments",
                    details={"role": role, "question_id": question_id},
                )
    expected_role_questions: dict[str, set[str]] = {role: set() for role in INTAKE_ROLES}
    for question_id in open_question_ids:
        gates = question_by_id[question_id]["gates"]
        if gates["mapper"]:
            expected_role_questions["mapper"].add(question_id)
        for role in gates["roles"]:
            expected_role_questions[role].add(question_id)
    for block in blocked_work:
        for role in block["role_ids"]:
            expected_role_questions[role].update(block["question_ids"])
    for role, assessment in assessment_by_role.items():
        if set(assessment["question_ids"]) != expected_role_questions[role]:
            fail(
                "role assessment question lineage must match its open gates",
                f"{path}.role_assessments",
                details={"role": role, "expected": sorted(expected_role_questions[role])},
            )
        if expected_role_questions[role] and assessment["status"] not in {"candidate", "blocked"}:
            fail(
                "a role with open question lineage must be candidate or blocked",
                f"{path}.role_assessments",
                details={"role": role},
            )
    if has_secret(intake):
        fail(
            "intake contains a secret-like value; retain only sanitized references and provenance",
            path,
        )
    return intake


def validate_intake(
    value: Any,
    path: str = "$",
    *,
    previous_intake: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Validate one intake and, after revision 1, its exact predecessor edge."""

    intake = _validate_intake_snapshot(value, path)
    if intake["revision"] == 1:
        if previous_intake is not None:
            fail("revision 1 must not supply a previous intake artifact", f"{path}.revision")
        return intake
    if previous_intake is None:
        fail(
            "later intake revisions require the exact previous intake artifact",
            f"{path}.previous_intake_digest",
        )
    previous = _validate_intake_snapshot(previous_intake, "previous-intake:$")
    validate_intake_lineage(intake, previous, path)
    return intake


def blocking_intake_questions(intake: dict[str, Any]) -> dict[str, Any]:
    """Return deterministic open-question gates for routing and reporting."""

    open_questions = [question for question in intake["questions"] if question["status"] == "open"]
    role_questions: dict[str, set[str]] = {}
    case_questions: dict[str, set[str]] = {}
    scope_questions: dict[str, set[str]] = {}
    mapper_questions: set[str] = set()
    ticket_questions: set[str] = set()
    for question in open_questions:
        question_id = question["question_id"]
        gates = question["gates"]
        if gates["mapper"]:
            mapper_questions.add(question_id)
        if gates["ticketing"]:
            ticket_questions.add(question_id)
        for role in gates["roles"]:
            role_questions.setdefault(role, set()).add(question_id)
        for case_id in gates["case_ids"]:
            case_questions.setdefault(case_id, set()).add(question_id)
    for block in intake["blocked_work"]:
        question_ids = set(block["question_ids"]) & {
            question["question_id"] for question in open_questions
        }
        for role in block["role_ids"]:
            role_questions.setdefault(role, set()).update(question_ids)
        for case_id in block["case_ids"]:
            case_questions.setdefault(case_id, set()).update(question_ids)
        if not block["role_ids"] and not block["case_ids"]:
            for scope_id in block["scope_ids"]:
                scope_questions.setdefault(scope_id, set()).update(question_ids)
    return {
        "mapper": sorted(mapper_questions),
        "ticketing": sorted(ticket_questions),
        "roles": {role: sorted(values) for role, values in sorted(role_questions.items())},
        "cases": {case_id: sorted(values) for case_id, values in sorted(case_questions.items())},
        "scopes": {scope_id: sorted(values) for scope_id, values in sorted(scope_questions.items())},
    }


def build_mapper_packet(
    intake: dict[str, Any],
    *,
    previous_intake: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build a minimal mapper packet only after its intake gates are resolved."""

    validate_intake(intake, "intake:$", previous_intake=previous_intake)
    assessments = {item["role"]: item for item in intake["role_assessments"]}
    mapper_status = assessments["mapper"]["status"]
    mapper_questions = blocking_intake_questions(intake)["mapper"]
    if mapper_questions:
        fail(
            "mapper packet is blocked by unresolved intake questions",
            "intake:$.questions",
            details={"question_ids": mapper_questions},
        )
    if mapper_status != "required":
        fail(
            "mapper packet requires a resolved required mapper assessment",
            "intake:$.role_assessments",
            details={"status": mapper_status},
        )
    packet: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "kind": "mapper-packet",
        "run_id": intake["run_id"],
        "intake_digest": intake["content_digest"],
        "intake_revision": intake["revision"],
        "agent_id": "workflow-mapper",
        "model": ROUTINE_MODEL,
        "reasoning_effort": ROUTINE_REASONING_EFFORT,
        "roles": ["mapper"],
        "fork_turns": "none",
        "role_guidance": [
            "Map prerequisites, visible steps, branches, gates, terminal states, persistence, unknowns, and cleanup.",
            "Treat requirements and browser observations as separate sources; never invent expected behavior or file findings.",
            "Return source-tagged discovery evidence to the Lead and stop before specialist coverage.",
        ],
        "discovery_boundary": copy.deepcopy(intake["discovery_boundary"]),
        "resolved_inputs": [
            {
                "question_id": question["question_id"],
                "stage": question["stage"],
                "topic": question["topic"],
                "prompt": question["prompt"],
                "status": question["status"],
                "answer": question["answer"],
                "answer_source": question["answer_source"],
                "impacts": question["impacts"],
                "targets": question["targets"],
            }
            for question in intake["questions"]
            if question["status"] != "open"
        ],
        "known_open_questions": [
            {
                "question_id": question["question_id"],
                "stage": question["stage"],
                "topic": question["topic"],
                "prompt": question["prompt"],
                "source": question["source"],
                "impacts": question["impacts"],
                "targets": question["targets"],
                "gates": question["gates"],
            }
            for question in intake["questions"]
            if question["status"] == "open"
        ],
    }
    packet["context_bytes"] = len(canonical_json(packet).encode("utf-8"))
    packet["context_digest"] = digest("qamp", packet)
    return seal_artifact(packet)


def bind_intake(
    plan: dict[str, Any],
    intake: dict[str, Any],
    *,
    previous_intake: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Bind a validated sealed intake snapshot into an author-edited plan."""

    validate_intake(intake, "intake:$", previous_intake=previous_intake)
    plan_object = expect_object(plan, "plan:$")
    if plan_object.get("schema_version") != SCHEMA_VERSION:
        fail(
            f"schema_version must be {SCHEMA_VERSION}; restart unfinished browser QA from a fresh v8 template",
            "plan:$.schema_version",
        )
    if plan_object.get("kind") != "plan":
        fail(f"expected an unsealed {SCHEMA_VERSION} plan", "plan:$")
    if plan_object.get("run_id") != intake["run_id"]:
        fail(
            "plan and intake run_id values must match",
            "plan:$.run_id",
            details={"plan": plan_object.get("run_id"), "intake": intake["run_id"]},
        )
    contract = expect_object(plan_object.get("contract"), "plan:$.contract")
    bound = copy.deepcopy(plan_object)
    bound["contract"] = copy.deepcopy(contract)
    bound["contract"]["intake"] = copy.deepcopy(intake)
    return bound


def validate_plan_intake(
    intake_value: Any,
    *,
    run_id: str,
    objective: str,
    target: dict[str, Any],
    browser_profile_ids: set[str],
    persona_ids: set[str],
    safety: dict[str, Any],
    discovery: dict[str, Any],
    ticketing: dict[str, Any],
    scope_ids: set[str],
    workflow_ids: set[str],
    coverage: list[dict[str, Any]],
    path: str,
) -> dict[str, Any]:
    """Cross-check an embedded intake against its final plan."""

    intake = _validate_intake_snapshot(intake_value, path)
    if intake["run_id"] != run_id:
        fail("embedded intake run_id must match the plan", f"{path}.run_id")
    boundary = intake["discovery_boundary"]
    if boundary["objective"] != objective:
        fail("intake objective must match the plan contract", f"{path}.discovery_boundary.objective")
    expected_target = {
        key: target[key]
        for key in ("base_url", "environment", "environment_class", "allowed_origins")
    }
    if boundary["target"] != expected_target:
        fail("intake target must match the plan contract", f"{path}.discovery_boundary.target")
    if boundary["browser_profile_id"] not in browser_profile_ids:
        fail("intake references an unknown browser profile", f"{path}.discovery_boundary.browser_profile_id")
    if boundary["persona_id"] not in persona_ids:
        fail("intake references an unknown persona", f"{path}.discovery_boundary.persona_id")
    expected_safety = {
        key: safety[key]
        for key in ("mutation_policy", "test_data_namespace", "forbidden_actions", "cleanup")
    }
    if boundary["safety"] != expected_safety:
        fail("intake safety boundary must match the plan contract", f"{path}.discovery_boundary.safety")

    case_by_id = {case["case_id"]: case for case in coverage}
    case_ids = set(case_by_id)
    assessments = {item["role"]: item for item in intake["role_assessments"]}
    blocking = blocking_intake_questions(intake)
    discovery_status = discovery["status"]
    discovery_evidence_ids = {
        evidence["evidence_id"] for evidence in discovery.get("evidence", [])
    }
    for question in intake["questions"]:
        targets = question["targets"]
        unknown_scopes = sorted(set(targets["scope_ids"]) - scope_ids)
        unknown_workflows = sorted(set(targets["workflow_ids"]) - workflow_ids)
        unknown_cases = sorted(set(question["gates"]["case_ids"]) - case_ids)
        unknown_target_cases = sorted(set(targets["case_ids"]) - case_ids)
        if unknown_scopes or unknown_workflows or unknown_cases or unknown_target_cases:
            fail(
                "intake question targets or gates reference unknown plan entities",
                f"{path}.questions",
                details={
                    "question_id": question["question_id"],
                    "scope_ids": unknown_scopes,
                    "workflow_ids": unknown_workflows,
                    "case_ids": sorted(set(unknown_cases) | set(unknown_target_cases)),
                },
            )
        if (
            question["stage"] == "post-discovery"
            and question["source"]["reference"] not in discovery_evidence_ids
        ):
            fail(
                "post-discovery question must reference mapper discovery evidence",
                f"{path}.questions",
                details={"question_id": question["question_id"]},
            )
    for block in intake["blocked_work"]:
        unknown_scopes = sorted(set(block["scope_ids"]) - scope_ids)
        unknown_cases = sorted(set(block["case_ids"]) - case_ids)
        if unknown_scopes or unknown_cases:
            fail(
                "blocked work references unknown plan scope or cases",
                f"{path}.blocked_work",
                details={"block_id": block["block_id"], "scope_ids": unknown_scopes, "case_ids": unknown_cases},
            )

    owners = {case["owner"] for case in coverage}
    blocked_work_roles = {
        role for block in intake["blocked_work"] for role in block["role_ids"]
    }
    for role in SPECIALIST_ROLE_VALUES:
        assessment_status = assessments[role]["status"]
        if role in owners and assessment_status == "not-needed":
            fail("planned coverage cannot use a role assessed as not-needed", f"{path}.role_assessments", details={"role": role})
        if role not in owners and assessment_status == "required":
            fail("a required specialist role must own planned coverage", f"{path}.role_assessments", details={"role": role})
        if role not in owners and assessment_status in {"candidate", "blocked"} and role not in blocked_work_roles:
            fail("candidate or blocked roles without coverage require blocked-work provenance", f"{path}.role_assessments", details={"role": role})

    mapper_status = assessments["mapper"]["status"]
    expected_mapper_statuses = {
        "performed": {"required"},
        "blocked": {"required"},
        "not-required": {"not-needed"},
        "intake-blocked": {"candidate", "blocked"},
    }[discovery_status]
    if mapper_status not in expected_mapper_statuses:
        fail(
            "mapper assessment is inconsistent with discovery status",
            f"{path}.role_assessments",
            details={"assessment": mapper_status, "discovery": discovery_status},
        )
    if discovery_status == "intake-blocked" and not blocking["mapper"]:
        fail("intake-blocked discovery requires an open mapper question", f"{path}.questions")
    if blocking["ticketing"]:
        if ticketing["mode"] != "draft" or "target" in ticketing:
            fail(
                "open ticketing questions require provider-neutral draft mode",
                f"{path}.questions",
                details={"question_ids": blocking["ticketing"]},
            )
    return intake
