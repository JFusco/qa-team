"""Audit and reproduce the proposed splits. This command cannot approve or freeze them."""
import argparse
import json
import re

from qa_harness_lib.constants import SCHEMA_VERSION
from . import SCRIPTS
from .cases import SPLITS
from .decision import VERSION
from .fixtures import task
from .keys import KEYS, POLICIES, PROTECTED, reference
from .scoring import evaluate
from ..paired import fingerprint

ROOT = SCRIPTS.parent
SIZES = {"training": 20, "validation": 8, "holdout": 12, "confirmation": 8}
UNSEEN = {"holdout", "confirmation"}
# Catalog review is independent of the benchmark. See README for mapping and rationale.
ADAPTED = {5, 7, 14, 15, 16, 17, 18, 31}


def audit_catalog():
    behavioral = json.loads((ROOT / "evals/evals.json").read_text())["evals"]
    triggers = json.loads((ROOT / "evals/trigger-evals.json").read_text())
    if (len(behavioral) != 35 or {row["id"] for row in behavioral} != set(range(1, 36))
            or not all(row["prompt"] and row["expected_output"] and row["expectations"] for row in behavioral)
            or len(triggers) != 27 or not all(row["query"] and type(row["should_trigger"]) is bool for row in triggers)
            or sum(row["should_trigger"] for row in triggers) != 14):
        raise ValueError("re-audit the historical evaluation catalogs")
    return {"behavioral": len(behavioral), "trigger": len(triggers), "adapted": sorted(ADAPTED),
            "digest": fingerprint([behavioral, triggers])}


def check_splits(splits, keys):
    if {name: len(rows) for name, rows in splits.items()} != SIZES:
        raise ValueError("unexpected split inventory")
    seen, families, prompts, protected = set(), {}, set(), set()
    for name, rows in splits.items():
        for case in rows:
            if case.id in seen or not re.fullmatch(r"s[0-9]{2}", case.id):
                raise ValueError(f"invalid or duplicate ID {case.id}")
            seen.add(case.id)
            if not case.family or (case.family in families and
                                   (families[case.family] != name or name in UNSEEN)):
                raise ValueError(f"family overlap at {case.id}")
            families[case.family] = name
            normalized = " ".join(re.findall(r"\w+", case.request.casefold()))
            if not normalized or normalized in prompts:
                raise ValueError(f"empty or duplicate prompt at {case.id}")
            prompts.add(normalized)
            if re.search(r"\bs\d{2}\b", case.request + " " + case.observation):
                raise ValueError(f"case reference at {case.id}")
            if case.id not in keys or not keys[case.id].policies.split():
                raise ValueError(f"missing answer or citation for {case.id}")
            policies = set(keys[case.id].policies.split())
            if policies - POLICIES.keys():
                raise ValueError(f"unknown policy at {case.id}")
            if name in UNSEEN:
                protected.update(policies)
    if seen != keys.keys():
        raise ValueError("orphaned answer keys")
    if PROTECTED - protected:
        raise ValueError(f"missing unseen coverage: {sorted(PROTECTED - protected)}")


def prepare(splits=SPLITS, keys=KEYS, *, review=False):
    if SCHEMA_VERSION != "browser-qa/v17":
        raise ValueError("review benchmark rules against the new harness")
    check_splits(splits, keys)
    catalog = audit_catalog()
    rules = {}
    for label, citation in POLICIES.items():
        path, line = citation.split("#L")
        rules[label] = (ROOT / path).read_text().splitlines()[int(line) - 1]
    rows, inventories = [], {}
    for name, cases in splits.items():
        inventory = []
        for case in cases:
            key = keys[case.id]
            answer = reference(case.id, key)
            result = evaluate(case, json.dumps(answer), answer)
            if result.score != 1:
                raise ValueError(f"{case.id} invalid reference: {result.reason}")
            row = {"id": case.id, "family": case.family, "split": name, "input": task(case),
                   "answer": answer, "policies": key.policies.split(), "routing": result.projection}
            rows.append(row)
            inventory.append({"id": case.id, "family": case.family, "digest": fingerprint(row)})
        inventories[name] = inventory
    proposal = {"schema": VERSION, "harness": SCHEMA_VERSION, "splits": inventories,
                "policy": POLICIES, "rules": rules, "protected": sorted(PROTECTED)}
    return {"dataset_digest": fingerprint(proposal), "status": "proposed", "frozen": False,
            "provider_calls": 0, "catalog": catalog, "validated": len(rows), "counts": SIZES,
            "splits": inventories, **({"review": rows, "citations": POLICIES} if review else {})}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review", action="store_true", help="include private keys and scenario facts")
    print(json.dumps(prepare(review=parser.parse_args().review), sort_keys=True, indent=2))
