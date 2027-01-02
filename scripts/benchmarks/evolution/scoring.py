"""Parent-side classification. Model-facing task construction never needs a key."""
from collections import Counter
from dataclasses import dataclass

from qa_harness_lib.core import HarnessError
from ..paired import encode
from .decision import Malformed, canonical, parse
from .fixtures import reconstruct, routing, snapshot


@dataclass(frozen=True)
class Outcome:
    status: str
    score: int | None
    reason: str = ""
    projection: dict | None = None
    missing: int | None = None
    excess: int | None = None


def questions(decision):
    return Counter(
        (batch["stage"], q["topic"], encode(q["targets"]))
        for batch in decision["batches"] for q in batch["questions"]
    )


def evaluate(case, raw: str, expected: dict) -> Outcome:
    """Expected is the already reviewed reference. All actual work derives from raw."""
    plan, previous, facts = snapshot(case)
    try:
        decision = parse(raw, facts)
    except Malformed as error:
        return Outcome("malformed", None, str(error))
    actual = canonical(decision)
    target = canonical(expected)
    given, required = questions(actual), questions(target)
    counts = dict(missing=(required - given).total(), excess=(given - required).total())
    try:
        bound = reconstruct(plan, previous, decision)
    except HarnessError as error:
        return Outcome("rejected", 0, f"{error.path}: {error.message}", **counts)
    projected = routing(bound)
    if any(actual[field] != value for field, value in projected.items()):
        return Outcome("incorrect", 0, "declared routing differs from v17", projected, **counts)
    if actual != target:
        return Outcome("incorrect", 0, "decision differs from reference", projected, **counts)
    return Outcome("correct", 1, projection=projected, **counts)
