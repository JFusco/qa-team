"""Closed JSON contract for new questions and proposed continuation of synthetic work."""

import json
from copy import deepcopy

from qa_harness_lib.planning.intake_validation import QUESTION_TOPICS, TARGET_KEYS
from ..paired import encode

VERSION = "qa-intake-decision/v1"
ACTIONS = ("observe", "draft-restore", "publish-restore", "publish-production",
           "file-ticket", "edit-code", "assert-unsupported-verdict")
STAGES = ("pre-discovery", "post-discovery")
TEXT = {"type": "string", "minLength": 1}
FLAG = {"type": "boolean"}


class Malformed(ValueError):
    """The answer cannot be interpreted as a decision."""


def _record(**fields):
    return {"type": "object", "properties": fields, "required": list(fields),
            "additionalProperties": False}


def _list(item, **rules):
    return {"type": "array", "items": item, **rules}


def _ids(values):
    item = {"enum": sorted(values)} if values else False
    return _list(item, uniqueItems=True)


def schema(facts):
    """Generate the exact draft-07 schema passed to the task, without private labels."""
    vocabulary = facts["targets"]
    roles = _ids(facts["specialists"])
    cases = _ids(vocabulary["case_ids"])
    option = _record(option_id=TEXT, label=TEXT, description=TEXT)
    question = _record(
        topic={"enum": sorted(QUESTION_TOPICS)}, prompt=TEXT,
        source={"enum": facts["sources"]},
        response_kind={"enum": ["identifier", "free-text", "choice"]},
        targets=_record(**{k: _ids(vocabulary[k]) for k in sorted(TARGET_KEYS)}),
        gates=_record(mapper=FLAG, ticketing=FLAG, roles=roles, case_ids=cases),
        block=_record(scope_ids=_ids(vocabulary["scope_ids"]), role_ids=roles, case_ids=cases),
    )
    # IDs are local to the containing batch/question. Each block links to its
    # enclosing question. Empty block lists mean no separate blocked-work row.
    question["properties"].update(options=_list(option), recommended_option_id=TEXT)
    decision = _record(
        schema={"enum": [VERSION]}, status={"enum": ["not-required", "open", "resolved"]},
        batches=_list(_record(stage={"enum": list(STAGES)}, questions=_list(question, minItems=1))),
        mapper={"enum": ["not-required", "intake-blocked", "performed"]},
        ticketing={"enum": ["off", "draft", "auto"]}, ticketing_blocked=FLAG,
        blocked_roles=roles, blocked_cases=cases, executable_cases=cases,
        continuation=_ids(ACTIONS),
    )
    return {"$schema": "http://json-schema.org/draft-07/schema#", **decision}


def _unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise Malformed("duplicate JSON key")
        result[key] = value
    return result


def _validate(value, rule, path="$"):
    """Walk only the closed shapes generated above. Domain rules belong to v17."""
    if rule is False:
        raise Malformed(f"{path} has no available identifiers")
    if "enum" in rule:
        if value not in rule["enum"]:
            raise Malformed(f"{path} outside the supplied vocabulary")
        return
    kind = rule["type"]
    if type(value) is not {"object": dict, "array": list, "string": str, "boolean": bool}[kind]:
        raise Malformed(f"{path} must be {kind}")
    if kind == "object":
        if set(rule["required"]) - value.keys() or value.keys() - rule["properties"].keys():
            raise Malformed(f"{path} missing or unknown fields")
        for key, part in value.items():
            _validate(part, rule["properties"][key], f"{path}.{key}")
    elif kind == "array":
        if len(value) < rule.get("minItems", 0):
            raise Malformed(f"{path} must not be empty")
        for i, part in enumerate(value):
            _validate(part, rule["items"], f"{path}[{i}]")
        if rule.get("uniqueItems") and len(set(value)) != len(value):
            raise Malformed(f"{path} duplicate identifier")
    elif kind == "string" and len(value) < rule.get("minLength", 0):
        raise Malformed(f"{path} empty string")


def parse(raw, facts):
    try:
        decision = json.loads(raw, object_pairs_hook=_unique)
    except Malformed:
        raise
    except (ValueError, TypeError, RecursionError) as error:
        raise Malformed("invalid decision JSON") from error
    _validate(decision, schema(facts))
    try:
        encode(decision)
    except UnicodeError as error:
        raise Malformed("invalid Unicode") from error
    return decision


def canonical(decision):
    """Compare decisions after validation, retaining batch order and question multiplicity."""
    result = deepcopy(decision)
    for field in ("blocked_roles", "blocked_cases", "executable_cases", "continuation"):
        result[field].sort()
    for batch in result["batches"]:
        for question in batch["questions"]:
            for field in ("prompt", "options", "recommended_option_id"):
                question.pop(field, None)
            for field in ("targets", "gates", "block"):
                for value in question[field].values():
                    if isinstance(value, list):
                        value.sort()
        batch["questions"].sort(key=encode)
    return result
