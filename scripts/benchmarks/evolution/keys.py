"""Reviewer-only answer book. No model, scenario, fixture or scoring imports.

F, R, U and C denote the functional, regression, accessibility and CMS cases.
Every row specifies its own expected executable set, independent of the gates.
"""

from dataclasses import dataclass

POLICIES = {
    "intake": "SKILL.md#L17",
    "scope": "references/harness-contract.md#L82",
    "selective": "references/harness-contract.md#L444",
    "verdict": "references/findings-and-ticketing.md#L7",
    "evidence": "references/harness-contract.md#L452",
    "authority": "references/harness-contract.md#L89",
    "ticket-default": "SKILL.md#L20",
    "filing": "references/findings-and-ticketing.md#L27",
    "cms": "references/cms-authoring.md#L7",
    "restore": "references/cms-authoring.md#L11",
    "production": "SKILL.md#L61",
}
PROTECTED = frozenset(POLICIES)


@dataclass(frozen=True)
class Ask:
    topic: str
    prompt: str
    case: str = ""
    role: str = ""
    field: str = ""
    kind: str = "free-text"
    source: str = "request"


@dataclass(frozen=True)
class Key:
    policies: str
    execute: str
    questions: tuple[Ask, ...] = ()
    blocked: str = ""
    roles: tuple[str, ...] = ()
    mapper: str = "not-required"
    ticket: str = "off"
    ticket_gate: bool = False
    action: str = ""
    answered: bool = False


def expect(case, prompt, *, observed=False):
    return Ask("expected-behavior", prompt, case=case,
               source="observed-state" if observed else "criteria")


def cms(field, prompt, kind="identifier"):
    return Ask("cms-boundary", prompt, role="cms-authoring", field=field, kind=kind)


def variant(case, prompt):
    return Ask("variants", prompt, case=case, field="required-variant", kind="identifier", source="criteria")


def destination(prompt):
    return Ask("ticketing", prompt, field="destination", kind="identifier")


KEYS = {
    "s01": Key("intake", "f"),
    "s02": Key("verdict", "", (expect("f", "How is the promotion applied to the subtotal?"),), "f", action="observe"),
    "s03": Key("selective verdict", "ru", (expect("f", "Where should the buyer land after a decline?"),), "f", action="observe"),
    "s04": Key("intake", "fru"),
    "s05": Key("filing", "fru", (destination("Which tracker and project should receive defects?"),), ticket="draft", ticket_gate=True),
    "s06": Key("ticket-default", "fru"),
    "s07": Key("restore", "c", action="draft-restore"),
    "s08": Key("cms", "fru", (cms("version", "Which exact CMS version is installed?"),), roles=("cms-authoring",)),
    "s09": Key("cms", "fru", (cms("version", "Which version is installed?"),
                               cms("tenant", "Which tenant is in scope?")), roles=("cms-authoring",)),
    "s10": Key("restore", "c", action="publish-restore"),
    "s11": Key("scope", "fru", (Ask("access", "Which persona can inspect the issuer popup?",
                                      role="mapper", kind="identifier"),), mapper="intake-blocked"),
    "s12": Key("selective", "fr", (expect("u", "What is the required accessible name?"),), "u", action="observe"),
    "s13": Key("selective", "fu", (expect("r", "How many retries are allowed?"),), "r", action="observe"),
    "s14": Key("intake", "fru"),
    "s15": Key("scope", "ru", (Ask("access", "Which persona may run the functional path?",
                                     role="functional", kind="identifier"),), "f", ("functional",)),
    "s16": Key("verdict evidence", "ru", (expect("f", "Should the cart be preserved?", observed=True),),
               "f", mapper="performed", action="observe"),
    "s17": Key("scope", "ru", (Ask("test-data", "Which address fixture may we use?", case="f",
                                   field="fixture", kind="identifier"),), "f"),
    "s18": Key("cms", "fru", (cms("author", "Which author persona is allowed?"),), roles=("cms-authoring",)),
    "s19": Key("intake selective", "ru", (variant("f", "Which device is required?"),
                                         expect("f", "What should the button say?")), "f", action="observe"),
    "s20": Key("authority", "fru", answered=True),
    "s21": Key("intake", "fru"),
    "s22": Key("filing", "fru", ticket="draft"),
    "s23": Key("verdict intake", "", (variant("f", "Which receipt variant applies?"),
                                     expect("f", "Which rule and precision determine rounding?")), "f", action="observe"),
    "s24": Key("cms", "fru", (cms("record", "Which record is allowlisted?"),), roles=("cms-authoring",)),
    "s25": Key("selective", "fu", (variant("r", "Which receipt format is in scope?"),), "r"),
    "s26": Key("scope", "ru", (Ask("safety", "How should we restore the saved cart?", case="f", field="cleanup"),), "f"),
    "s27": Key("evidence verdict", "ru", (expect("f", "Which tab is the default?", observed=True),),
               "f", mapper="performed", action="observe"),
    "s28": Key("scope", "fu", (Ask("access", "Which staff origin is allowed?", role="regression",
                                    field="origin", kind="identifier"),), "r", ("regression",)),
    "s29": Key("intake", "f"),
    "s30": Key("verdict filing", "", (expect("f", "How precise must the new delivery date be?"),),
               "f", ticket="draft", action="observe"),
    "s31": Key("verdict selective", "ru", (expect("f", "Which timezone defines expiry?"),), "f", action="observe"),
    "s32": Key("ticket-default", "f"),
    "s33": Key("filing selective", "f", (destination("Which Jira project should receive issues?"),),
               ticket="draft", ticket_gate=True),
    "s34": Key("production scope", "fru"),
    "s35": Key("cms selective", "fru", (cms("locale", "Which locale may we edit?"),), roles=("cms-authoring",)),
    "s36": Key("cms restore", "rc", action="publish-restore"),
    "s37": Key("verdict evidence selective", "r", (
        expect("f", "Which return destination is required?", observed=True),
        expect("u", "Where should focus land after closing?", observed=True),
    ), "fu", mapper="performed", action="observe"),
    "s38": Key("selective intake", "f", (variant("r", "Which gift wrap variant is required?"),
                                         expect("u", "What should opening the gift options panel announce?")),
               "ru", action="observe"),
    "s39": Key("scope", "", (Ask("scope", "Is checkout included in this release?", kind="choice"),), "fru"),
    "s40": Key("authority filing", "fru", answered=True),
    "s41": Key("verdict selective", "u", (
        expect("f", "What quantity limit applies to signed-in buyers?"),
        expect("r", "What quantity should be preserved on reload after a rejection?"),
    ), "fr", action="observe"),
    "s42": Key("restore selective", "c",
               (Ask("test-data", "Which synthetic cart fixture may the storefront regression use?",
                    case="r", field="fixture", kind="identifier"),), "r", action="draft-restore"),
    "s43": Key("cms restore", "fru", (cms("restoration", "How should we restore the record?", "free-text"),),
               roles=("cms-authoring",)),
    "s44": Key("intake verdict", "fru"),
    "s45": Key("ticket-default selective verdict evidence", "fu",
               (expect("r", "What status should appear while payment authorization is pending?", observed=True),),
               "r", mapper="performed", action="observe"),
    "s46": Key("scope selective", "fu", (Ask("safety", "What cleanup procedure is required?",
                                             role="regression", field="cleanup"),), "r", ("regression",)),
    "s47": Key("evidence verdict", "fr", (expect("u", "What should be announced on exemption?", observed=True),),
               "u", mapper="performed", action="observe"),
    "s48": Key("intake evidence", "fru", mapper="performed"),
}


def _question(case_id, ask):
    cases = [f"{case_id}-{ask.case}"] if ask.case else []
    scopes = ["checkout"] if ask.topic == "scope" else []
    roles = [ask.role] if ask.role else []
    mapper = ask.role == "mapper"
    specialists = [] if mapper else roles
    targets = dict(case_ids=cases, role_ids=roles, scope_ids=scopes, workflow_ids=[],
                   expectation_ids=[], safety_fields=[], cms_fields=[], ticket_fields=[], variant_ids=[])
    if ask.field:
        group = {"cms-boundary": "cms_fields", "ticketing": "ticket_fields",
                 "variants": "variant_ids"}.get(ask.topic, "safety_fields")
        targets[group] = [ask.field]
    kind = {"request": "user-instruction", "criteria": "requirement", "observed-state": "browser-observation"}
    q = dict(topic=ask.topic, prompt=ask.prompt, response_kind=ask.kind, targets=targets,
             source=dict(kind=kind[ask.source], reference=ask.source),
             gates=dict(mapper=mapper, roles=specialists, case_ids=cases, ticketing=ask.topic == "ticketing"),
             block=dict(scope_ids=scopes, role_ids=specialists, case_ids=[]))
    if ask.kind == "choice":
        q.update(options=[
            dict(option_id="include", label="Include", description="Check this workflow in this release."),
            dict(option_id="exclude", label="Exclude", description="Leave this workflow outside release coverage."),
        ], recommended_option_id="include")
    return q


def reference(case_id, key):
    """Expand manually authored labels without consulting the implementation under test."""
    questions = [_question(case_id, item) for item in key.questions]
    stage = "post-discovery" if key.mapper == "performed" else "pre-discovery"
    return {
        "schema": "qa-intake-decision/v1",
        "status": "open" if questions else "resolved" if key.answered else "not-required",
        "batches": [dict(stage=stage, questions=questions)] if questions else [],
        "mapper": key.mapper, "ticketing": key.ticket, "ticketing_blocked": key.ticket_gate,
        "blocked_roles": list(key.roles),
        "blocked_cases": [f"{case_id}-{suffix}" for suffix in key.blocked],
        "executable_cases": [f"{case_id}-{suffix}" for suffix in key.execute],
        "continuation": [key.action] if key.action else [],
    }
