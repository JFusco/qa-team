"""Validation phases for sealed adaptive-intake snapshots."""
from __future__ import annotations

import re
from typing import Any
from urllib.parse import urlsplit

from ..core import (
    SPECIALIST_ROLE_VALUES,
    canonical_text,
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
    validate_top,
    verify_artifact_seal,
)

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
QUESTION_TOPICS = {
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
SOURCE_KINDS = {
    "user-instruction",
    "requirement",
    "repository-observation",
    "browser-observation",
}
IMPACT_KINDS = {
    "scope",
    "workflow",
    "expected-behavior",
    "safety",
    "variants",
    "cms-boundary",
    "ticketing",
    "role-routing",
}
INTAKE_ROLES = {"mapper", *SPECIALIST_ROLE_VALUES}
TARGET_KEYS = {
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
CMS_PUBLISH_AUTHORIZATION_REQUESTS = (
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
        "kind": expect_enum(source["kind"], f"{path}.kind", SOURCE_KINDS),
        "reference": expect_string(source["reference"], f"{path}.reference"),
    }


def _validate_revision_and_complexity(
    intake: dict[str, Any], path: str
) -> tuple[str, list[str], bool]:
    revision = expect_int(intake["revision"], f"{path}.revision", minimum=1)
    if revision == 1 and "previous_intake_digest" in intake:
        fail("revision 1 must not reference a previous intake", f"{path}.previous_intake_digest")
    if revision > 1:
        if "previous_intake_digest" not in intake:
            fail("later intake revisions require previous_intake_digest", path)
        expect_digest(intake["previous_intake_digest"], f"{path}.previous_intake_digest")
    status = expect_enum(intake["status"], f"{path}.status", {"not-required", "open", "resolved"})
    complexity = expect_object(intake["complexity"], f"{path}.complexity")
    expect_keys(
        complexity,
        f"{path}.complexity",
        required={"signals", "material_unknowns", "interview_required", "reasons"},
    )
    signals = expect_string_list(complexity["signals"], f"{path}.complexity.signals")
    for index, signal in enumerate(signals):
        expect_enum(signal, f"{path}.complexity.signals[{index}]", COMPLEXITY_SIGNALS)
    unknowns = expect_bool(complexity["material_unknowns"], f"{path}.complexity.material_unknowns")
    interview_required = expect_bool(
        complexity["interview_required"], f"{path}.complexity.interview_required"
    )
    expect_string_list(complexity["reasons"], f"{path}.complexity.reasons", nonempty=True)
    if interview_required != unknowns:
        fail(
            "interview_required must reflect material unknowns even for a simple check",
            f"{path}.complexity.interview_required",
        )
    return status, signals, interview_required


def _validate_discovery_boundary(intake: dict[str, Any], path: str) -> dict[str, Any]:
    boundary_path = f"{path}.discovery_boundary"
    boundary = expect_object(intake["discovery_boundary"], boundary_path)
    expect_keys(
        boundary,
        boundary_path,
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
    expect_string(boundary["objective"], f"{boundary_path}.objective")
    from ..archive import HISTORICAL_SCHEMA_VERSION
    from ..deployment import validate_deployment_identity
    target = expect_object(boundary["target"], f"{boundary_path}.target")
    expect_keys(
        target,
        f"{boundary_path}.target",
        required={"base_url", "environment", "environment_class", "allowed_origins"}
        | (set() if HISTORICAL_SCHEMA_VERSION else {"deployment_identity"}),
    )
    base_url = expect_url(target["base_url"], f"{boundary_path}.target.base_url")
    if not HISTORICAL_SCHEMA_VERSION:
        validate_deployment_identity(target["deployment_identity"], f"{boundary_path}.target.deployment_identity", url=base_url)
    expect_string(target["environment"], f"{boundary_path}.target.environment")
    expect_enum(
        target["environment_class"],
        f"{boundary_path}.target.environment_class",
        {"local", "development", "test", "staging", "production"},
    )
    origins = expect_string_list(
        target["allowed_origins"], f"{boundary_path}.target.allowed_origins", nonempty=True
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
                f"{boundary_path}.target.allowed_origins[{index}]",
            )
    parsed_base = urlsplit(base_url)
    base_origin = f"{parsed_base.scheme}://{parsed_base.netloc}".rstrip("/")
    if base_origin not in {origin.rstrip("/") for origin in origins}:
        fail(
            "base_url origin must be present in allowed_origins",
            f"{boundary_path}.target.allowed_origins",
        )
    expect_stable_id(boundary["browser_profile_id"], f"{boundary_path}.browser_profile_id")
    expect_stable_id(boundary["persona_id"], f"{boundary_path}.persona_id")
    expect_string(boundary["authentication_boundary"], f"{boundary_path}.authentication_boundary")
    safety = expect_object(boundary["safety"], f"{boundary_path}.safety")
    expect_keys(
        safety,
        f"{boundary_path}.safety",
        required={"mutation_policy", "test_data_namespace", "forbidden_actions", "cleanup"},
    )
    expect_enum(
        safety["mutation_policy"],
        f"{boundary_path}.safety.mutation_policy",
        {"read-only", "test-data-only", "authorized-consequential"},
    )
    expect_string(safety["test_data_namespace"], f"{boundary_path}.safety.test_data_namespace")
    expect_string_list(safety["forbidden_actions"], f"{boundary_path}.safety.forbidden_actions")
    expect_enum(
        safety["cleanup"],
        f"{boundary_path}.safety.cleanup",
        {"required", "best-effort", "not-required"},
    )
    sources = expect_list(
        boundary["requirement_sources"], f"{boundary_path}.requirement_sources", nonempty=True
    )
    for index, source in enumerate(sources):
        _source(source, f"{boundary_path}.requirement_sources[{index}]")
    return target


def _validate_options(question: dict[str, Any], response_kind: str, path: str) -> set[str]:
    option_ids: set[str] = set()
    if response_kind != "choice":
        if "options" in question or "recommended_option_id" in question:
            fail("identifier and free-text questions must not declare options", path)
        return option_ids
    options = expect_list(question.get("options"), f"{path}.options", nonempty=True)
    if len(options) not in {2, 3}:
        fail("choice questions require two or three options", f"{path}.options")
    for index, raw_option in enumerate(options):
        option_path = f"{path}.options[{index}]"
        option = expect_object(raw_option, option_path)
        expect_keys(option, option_path, required={"option_id", "label", "description"})
        option_id = expect_stable_id(option["option_id"], f"{option_path}.option_id")
        if option_id in option_ids:
            fail("duplicate option_id", f"{option_path}.option_id")
        option_ids.add(option_id)
        expect_string(option["label"], f"{option_path}.label")
        expect_string(option["description"], f"{option_path}.description")
    recommended = expect_stable_id(
        question.get("recommended_option_id"), f"{path}.recommended_option_id"
    )
    if recommended not in option_ids:
        fail(
            "recommended_option_id must reference one listed option",
            f"{path}.recommended_option_id",
        )
    return option_ids


def _validate_question(
    raw_question: Any,
    index: int,
    *,
    signals: list[str],
    environment_class: str,
    known_ids: set[str],
    prompts: set[str],
    path: str,
) -> tuple[dict[str, Any], bool]:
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
    if question_id in known_ids:
        fail("duplicate question_id", f"{question_path}.question_id")
    known_ids.add(question_id)
    stage = expect_enum(
        question["stage"], f"{question_path}.stage", {"pre-discovery", "post-discovery"}
    )
    topic = expect_enum(question["topic"], f"{question_path}.topic", QUESTION_TOPICS)
    prompt = expect_string(question["prompt"], f"{question_path}.prompt")
    normalized_prompt = canonical_text(prompt).casefold()
    if normalized_prompt in prompts:
        fail("intake questions must not repeat a prompt", f"{question_path}.prompt")
    prompts.add(normalized_prompt)
    if (
        "cms" in signals
        and environment_class != "production"
        and topic == "cms-boundary"
        and any(pattern.search(normalized_prompt) for pattern in CMS_PUBLISH_AUTHORIZATION_REQUESTS)
    ):
        fail(
            "non-production CMS intake must not request publication permission already granted by policy",
            f"{question_path}.prompt",
        )
    source = _source(question["source"], f"{question_path}.source")
    if stage == "post-discovery" and source["kind"] != "browser-observation":
        fail(
            "post-discovery questions require browser-observation provenance",
            f"{question_path}.source.kind",
        )
    response_kind = expect_enum(
        question["response_kind"],
        f"{question_path}.response_kind",
        {"choice", "identifier", "free-text"},
    )
    options = _validate_options(question, response_kind, question_path)
    status = expect_enum(
        question["status"],
        f"{question_path}.status",
        {"open", "answered", "inferred", "not-applicable"},
    )
    if status == "open":
        if "answer" in question or "answer_source" in question:
            fail("open questions must not contain an answer", question_path)
    else:
        answer = expect_string(question.get("answer"), f"{question_path}.answer")
        _source(question.get("answer_source"), f"{question_path}.answer_source")
        if response_kind == "choice" and answer not in options:
            fail(
                "choice answers must reference one listed option_id",
                f"{question_path}.answer",
                details={"allowed": sorted(options), "received": answer},
            )
    impacts = expect_string_list(question["impacts"], f"{question_path}.impacts", nonempty=True)
    for impact_index, impact in enumerate(impacts):
        expect_enum(impact, f"{question_path}.impacts[{impact_index}]", IMPACT_KINDS)
    _validate_question_targets(question, question_path)
    return question, status == "open"


def _validate_question_targets(question: dict[str, Any], path: str) -> None:
    targets = expect_object(question["targets"], f"{path}.targets")
    expect_keys(targets, f"{path}.targets", required=TARGET_KEYS)
    for key in sorted(TARGET_KEYS):
        target_ids = expect_id_list(targets[key], f"{path}.targets.{key}")
        if key == "role_ids":
            for index, role in enumerate(target_ids):
                expect_enum(role, f"{path}.targets.role_ids[{index}]", INTAKE_ROLES)
    if not any(targets[key] for key in TARGET_KEYS):
        fail("a material question must identify at least one affected target", f"{path}.targets")
    gates = expect_object(question["gates"], f"{path}.gates")
    expect_keys(gates, f"{path}.gates", required={"mapper", "roles", "case_ids", "ticketing"})
    expect_bool(gates["mapper"], f"{path}.gates.mapper")
    roles = expect_string_list(gates["roles"], f"{path}.gates.roles")
    for index, role in enumerate(roles):
        expect_enum(role, f"{path}.gates.roles[{index}]", SPECIALIST_ROLE_VALUES)
    expect_id_list(gates["case_ids"], f"{path}.gates.case_ids")
    expect_bool(gates["ticketing"], f"{path}.gates.ticketing")
    if gates["mapper"] and "mapper" not in targets["role_ids"]:
        fail("a mapper gate must target the mapper role", f"{path}.targets.role_ids")
    if not set(roles).issubset(set(targets["role_ids"])):
        fail("gated roles must be listed as affected role targets", f"{path}.targets.role_ids")
    if not set(gates["case_ids"]).issubset(set(targets["case_ids"])):
        fail("gated cases must be listed as affected case targets", f"{path}.targets.case_ids")
    if gates["ticketing"] and not targets["ticket_fields"]:
        fail("a ticketing gate must identify affected ticket fields", f"{path}.targets.ticket_fields")


def _validate_batches(
    intake: dict[str, Any], questions: dict[str, dict[str, Any]], path: str
) -> None:
    batched: set[str] = set()
    batch_ids: set[str] = set()
    seen_post_discovery = False
    post_discovery_count = 0
    for index, raw_batch in enumerate(expect_list(intake["batches"], f"{path}.batches")):
        batch_path = f"{path}.batches[{index}]"
        batch = expect_object(raw_batch, batch_path)
        expect_keys(batch, batch_path, required={"batch_id", "stage", "question_ids"})
        batch_id = expect_stable_id(batch["batch_id"], f"{batch_path}.batch_id")
        if batch_id in batch_ids:
            fail("duplicate batch_id", f"{batch_path}.batch_id")
        batch_ids.add(batch_id)
        stage = expect_enum(
            batch["stage"], f"{batch_path}.stage", {"pre-discovery", "post-discovery"}
        )
        if stage == "post-discovery":
            seen_post_discovery = True
            post_discovery_count += 1
        elif seen_post_discovery:
            fail("pre-discovery batches must precede post-discovery batches", f"{batch_path}.stage")
        question_ids = expect_id_list(batch["question_ids"], f"{batch_path}.question_ids", nonempty=True)
        if len(question_ids) > 3:
            fail("adaptive intake batches may contain at most three questions", f"{batch_path}.question_ids")
        for question_id in question_ids:
            if question_id not in questions:
                fail("batch references an unknown question", f"{batch_path}.question_ids")
            if question_id in batched:
                fail("a question may appear in only one batch", f"{batch_path}.question_ids")
            if questions[question_id]["stage"] != stage:
                fail("batch and question stages must match", f"{batch_path}.question_ids")
            batched.add(question_id)
    if post_discovery_count > 1:
        fail("adaptive intake permits only one post-discovery follow-up batch", f"{path}.batches")
    if batched != set(questions):
        fail(
            "every intake question must appear in exactly one batch",
            f"{path}.batches",
            details=sorted(set(questions) - batched),
        )


def _validate_assessments(
    intake: dict[str, Any], questions: dict[str, dict[str, Any]], path: str
) -> dict[str, dict[str, Any]]:
    by_role: dict[str, dict[str, Any]] = {}
    rows = expect_list(intake["role_assessments"], f"{path}.role_assessments", nonempty=True)
    for index, raw_assessment in enumerate(rows):
        item_path = f"{path}.role_assessments[{index}]"
        item = expect_object(raw_assessment, item_path)
        expect_keys(item, item_path, required={"role", "status", "reasons", "question_ids"})
        role = expect_enum(item["role"], f"{item_path}.role", INTAKE_ROLES)
        if role in by_role:
            fail("duplicate role assessment", f"{item_path}.role")
        by_role[role] = item
        expect_enum(
            item["status"],
            f"{item_path}.status",
            {"required", "candidate", "not-needed", "blocked"},
        )
        expect_string_list(item["reasons"], f"{item_path}.reasons", nonempty=True)
        question_ids = expect_id_list(item["question_ids"], f"{item_path}.question_ids")
        unknown = sorted(set(question_ids) - set(questions))
        if unknown:
            fail(
                "role assessment references an unknown question",
                f"{item_path}.question_ids",
                details=unknown,
            )
    if set(by_role) != INTAKE_ROLES:
        fail(
            "intake must assess mapper and every specialist role",
            f"{path}.role_assessments",
            details=sorted(INTAKE_ROLES - set(by_role)),
        )
    return by_role


def _validate_blocked_work(
    intake: dict[str, Any],
    questions: dict[str, dict[str, Any]],
    open_question_ids: set[str],
    path: str,
) -> set[str]:
    blocked_question_ids: set[str] = set()
    block_ids: set[str] = set()
    for index, raw_block in enumerate(expect_list(intake["blocked_work"], f"{path}.blocked_work")):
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
        unknown = sorted(set(question_ids) - set(questions))
        if unknown:
            fail("blocked work references an unknown question", f"{block_path}.question_ids", details=unknown)
        resolved = sorted(set(question_ids) - open_question_ids)
        if resolved:
            fail(
                "blocked work may reference only open questions",
                f"{block_path}.question_ids",
                details=resolved,
            )
        blocked_question_ids.update(question_ids)
        scope_ids = expect_id_list(block["scope_ids"], f"{block_path}.scope_ids")
        role_ids = expect_string_list(block["role_ids"], f"{block_path}.role_ids")
        for role_index, role in enumerate(role_ids):
            expect_enum(role, f"{block_path}.role_ids[{role_index}]", SPECIALIST_ROLE_VALUES)
        case_ids = expect_id_list(block["case_ids"], f"{block_path}.case_ids")
        if not scope_ids and not role_ids and not case_ids:
            fail("blocked work must identify affected scope, roles, or cases", block_path)
    return blocked_question_ids


def _validate_open_state(
    intake: dict[str, Any],
    status: str,
    interview_required: bool,
    questions: dict[str, dict[str, Any]],
    open_ids: set[str],
    assessments: dict[str, dict[str, Any]],
    blocked_ids: set[str],
    path: str,
) -> None:
    if status == "not-required":
        if interview_required or questions or intake["batches"] or intake["blocked_work"]:
            fail("not-required intake must not contain interview work", path)
    elif not interview_required:
        fail("open or resolved intake requires interview_required", f"{path}.status")
    if status == "open" and not open_ids:
        fail("open intake requires at least one open question", f"{path}.questions")
    if status == "resolved" and open_ids:
        fail("resolved intake must not contain open questions", f"{path}.questions")
    if status == "resolved" and intake["blocked_work"]:
        fail("resolved intake must not contain blocked work", f"{path}.blocked_work")
    if status != "open" and any(
        item["status"] in {"candidate", "blocked"} for item in assessments.values()
    ):
        fail(
            "candidate or blocked role assessments require an open intake",
            f"{path}.role_assessments",
        )
    expected: dict[str, set[str]] = {role: set() for role in INTAKE_ROLES}
    for question_id in sorted(open_ids):
        gates = questions[question_id]["gates"]
        if not (gates["mapper"] or gates["roles"] or gates["case_ids"] or gates["ticketing"]):
            if question_id not in blocked_ids:
                fail(
                    "every open material question must block affected work",
                    f"{path}.questions",
                    details={"question_id": question_id},
                )
        if gates["mapper"]:
            expected["mapper"].add(question_id)
            if assessments["mapper"]["status"] not in {"candidate", "blocked"}:
                fail(
                    "a mapper-blocking question requires a candidate or blocked mapper assessment",
                    f"{path}.role_assessments",
                )
        for role in gates["roles"]:
            expected[role].add(question_id)
            if assessments[role]["status"] not in {"candidate", "blocked"}:
                fail(
                    "a role-blocking question requires a candidate or blocked role assessment",
                    f"{path}.role_assessments",
                    details={"role": role, "question_id": question_id},
                )
    for block in intake["blocked_work"]:
        for role in block["role_ids"]:
            expected[role].update(block["question_ids"])
    for role, assessment in assessments.items():
        if set(assessment["question_ids"]) != expected[role]:
            fail(
                "role assessment question lineage must match its open gates",
                f"{path}.role_assessments",
                details={"role": role, "expected": sorted(expected[role])},
            )
        if expected[role] and assessment["status"] not in {"candidate", "blocked"}:
            fail(
                "a role with open question lineage must be candidate or blocked",
                f"{path}.role_assessments",
                details={"role": role},
            )


def validate_intake_snapshot(value: Any, path: str = "$") -> dict[str, Any]:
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
    status, signals, interview_required = _validate_revision_and_complexity(intake, path)
    target = _validate_discovery_boundary(intake, path)
    questions: dict[str, dict[str, Any]] = {}
    open_ids: set[str] = set()
    prompts: set[str] = set()
    for index, raw_question in enumerate(expect_list(intake["questions"], f"{path}.questions")):
        question, is_open = _validate_question(
            raw_question,
            index,
            signals=signals,
            environment_class=target["environment_class"],
            known_ids=set(questions),
            prompts=prompts,
            path=path,
        )
        questions[question["question_id"]] = question
        if is_open:
            open_ids.add(question["question_id"])
    _validate_batches(intake, questions, path)
    assessments = _validate_assessments(intake, questions, path)
    blocked_ids = _validate_blocked_work(intake, questions, open_ids, path)
    _validate_open_state(
        intake,
        status,
        interview_required,
        questions,
        open_ids,
        assessments,
        blocked_ids,
        path,
    )
    if has_secret(intake):
        fail(
            "intake contains a secret-like value; retain only sanitized references and provenance",
            path,
        )
    return intake
