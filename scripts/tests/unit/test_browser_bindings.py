#!/usr/bin/env python3
"""Contract tests for resumable, revocable, non-secret browser bindings."""
from __future__ import annotations

import copy
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from qa_harness_lib.constants import QA_AGENT_ROSTER
from qa_harness_lib.core import HarnessError, document_digest, seal_artifact
from qa_harness_lib.orchestration.browser_bindings import (
    NEGATIVE_CAPABILITY_TTL_NS,
    POSITIVE_CAPABILITY_TTL_NS,
    BrowserBindingStore,
    BrowserCapabilityCache,
    browser_capability_cache_key,
    seal_browser_binding_attestation,
    seal_browser_binding_revocation,
    validate_browser_binding_attestation,
    validate_browser_binding_records,
)
from qa_harness_lib.orchestration.contract_cross_validation import (
    _validate_binding_lane_authority,
)


DIGEST = document_digest({"provider": "observation"})
IDENTITY = {
    "browser_family": "chrome",
    "profile_name": "QA",
    "extension_instance_id": "extension-a",
}


def attestation(
    *,
    sequence: int = 1,
    method: str = "open",
    executor_role: str = "specialist",
) -> dict:
    return seal_browser_binding_attestation(
        {
            "run_id": "binding-run",
            "assignment_id": "functional-a",
            "assignment_role": "functional",
            "assignment_title": QA_AGENT_ROSTER["functional"]["title"],
            "roster_slot": 1,
            "executor_role": executor_role,
            "executor_title": (
                QA_AGENT_ROSTER["lead"]["title"]
                if executor_role == "lead"
                else QA_AGENT_ROSTER["functional"]["title"]
            ),
            "worker_ref_digest": DIGEST,
            "binding_id": "binding-functional-a",
            "binding_generation": 1,
            "attestation_sequence": sequence,
            "attestation_method": method,
            "status": "attached",
            "browser_resource_id": "browser-functional-a",
            "browser_identity": IDENTITY,
            "provider_tab_id": "provider-tab-functional-a",
            "tab_id_source": "provider-tab-id",
            "readable_probe": {
                "method": "accessibility-tree",
                "status": "readable",
                "mutation": "none",
            },
            "provider_attestation_digest": DIGEST,
            "evidence_ids": [f"binding-evidence-{sequence}"],
            "observed_at": f"2026-09-11T14:0{sequence}:00Z",
            "lease_expires_at": f"2026-09-11T14:0{sequence + 5}:00Z",
        }
    )


def revocation() -> dict:
    return seal_browser_binding_revocation(
        {
            "run_id": "binding-run",
            "assignment_id": "functional-a",
            "binding_id": "binding-functional-a",
            "binding_generation": 1,
            "status": "revoked",
            "reason": "fallback",
            "provider_attestation_digest": DIGEST,
            "evidence_ids": ["binding-revoked"],
            "observed_at": "2026-09-11T14:07:00Z",
        }
    )


class BrowserCapabilityCacheTests(unittest.TestCase):
    def test_positive_and_negative_ttls_are_monotonic_and_runtime_scoped(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            cache = BrowserCapabilityCache(Path(temporary))
            supported = cache.record(
                runtime_instance_id="runtime-a",
                adapter_id="cua",
                adapter_version="1.0",
                collaboration_version="1.0",
                browser_identity=IDENTITY,
                outcome="supported",
                coordinate_handoff=True,
                durable_resume=True,
                confirmed_revocation=True,
                collaboration_channel=True,
                max_concurrent_bindings=3,
                reason_code="all-required-capabilities-present",
                observed_monotonic_ns=100,
            )
            self.assertEqual(
                POSITIVE_CAPABILITY_TTL_NS,
                supported["expires_monotonic_ns"] - supported["observed_monotonic_ns"],
            )
            self.assertEqual(
                supported,
                cache.lookup(
                    supported["cache_key"],
                    runtime_instance_id="runtime-a",
                    now_monotonic_ns=101,
                ),
            )
            self.assertIsNone(
                cache.lookup(
                    supported["cache_key"],
                    runtime_instance_id="runtime-b",
                    now_monotonic_ns=101,
                )
            )
            self.assertIsNone(
                cache.lookup(
                    supported["cache_key"],
                    runtime_instance_id="runtime-a",
                    now_monotonic_ns=supported["expires_monotonic_ns"],
                )
            )

            unsupported = cache.record(
                runtime_instance_id="runtime-a",
                adapter_id="cua",
                adapter_version="1.0",
                collaboration_version="1.0",
                browser_identity={**IDENTITY, "extension_instance_id": "extension-b"},
                outcome="unsupported",
                coordinate_handoff=False,
                durable_resume=False,
                confirmed_revocation=False,
                collaboration_channel=True,
                max_concurrent_bindings=0,
                reason_code="durable-resume-unavailable",
                observed_monotonic_ns=200,
            )
            self.assertEqual(
                NEGATIVE_CAPABILITY_TTL_NS,
                unsupported["expires_monotonic_ns"]
                - unsupported["observed_monotonic_ns"],
            )
            self.assertTrue(cache.invalidate(unsupported["cache_key"]))
            self.assertFalse(cache.invalidate(unsupported["cache_key"]))

    def test_cache_key_changes_with_runtime_and_extension_instance(self) -> None:
        common = {
            "adapter_id": "cua",
            "adapter_version": "1.0",
            "collaboration_version": "1.0",
            "browser_identity": IDENTITY,
        }
        first = browser_capability_cache_key(runtime_instance_id="runtime-a", **common)
        second = browser_capability_cache_key(runtime_instance_id="runtime-b", **common)
        third = browser_capability_cache_key(
            runtime_instance_id="runtime-a",
            **{
                **common,
                "browser_identity": {
                    **IDENTITY,
                    "extension_instance_id": "extension-b",
                },
            },
        )
        self.assertEqual(3, len({first, second, third}))


class BrowserBindingContractTests(unittest.TestCase):
    def test_active_binding_executor_role_matches_lane_execution_mode(self) -> None:
        assignment = {
            "assignment_id": "functional-a",
            "role": "functional",
            "title": QA_AGENT_ROSTER["functional"]["title"],
            "roster_slot": 1,
            "browser_resource_id": "browser-functional-a",
        }
        resource = {
            "resource_id": "browser-functional-a",
            "browser_identity": IDENTITY,
        }
        lane = {
            "assignment_id": "functional-a",
            "status": "active",
            "execution_mode": "specialist-owned",
            "binding_id": "binding-functional-a",
            "binding_generation": 1,
        }
        for mode, role in (
            ("specialist-owned", "specialist"),
            ("lead-owned-degraded", "lead"),
        ):
            with self.subTest(mode=mode, role=role, matches=True):
                lane["execution_mode"] = mode
                _validate_binding_lane_authority(
                    {
                        "run_id": "binding-run",
                        "browser_bindings": [
                            {"attestations": [attestation(executor_role=role)]}
                        ],
                    },
                    [assignment],
                    {resource["resource_id"]: resource},
                    [lane],
                    "orchestration_state",
                )

            wrong_role = "lead" if role == "specialist" else "specialist"
            with self.subTest(mode=mode, role=wrong_role, matches=False):
                with self.assertRaisesRegex(HarnessError, "executor role"):
                    _validate_binding_lane_authority(
                        {
                            "run_id": "binding-run",
                            "browser_bindings": [
                                {
                                    "attestations": [
                                        attestation(executor_role=wrong_role)
                                    ]
                                }
                            ],
                        },
                        [assignment],
                        {resource["resource_id"]: resource},
                        [lane],
                        "orchestration_state",
                    )

    def test_open_and_resume_form_one_durable_binding_generation(self) -> None:
        opened = attestation()
        resumed = attestation(sequence=2, method="resume")
        records = validate_browser_binding_records(
            [{"attestations": [opened, resumed]}]
        )
        self.assertEqual(2, len(records[0]["attestations"]))

        changed = copy.deepcopy(resumed)
        changed.pop("content_digest")
        changed["provider_tab_id"] = "different-tab"
        changed = seal_artifact(changed)
        with self.assertRaisesRegex(HarnessError, "changed its durable binding coordinates"):
            validate_browser_binding_records(
                [{"attestations": [opened, changed]}]
            )

        wrong_worker = copy.deepcopy(resumed)
        wrong_worker.pop("content_digest")
        wrong_worker["worker_ref_digest"] = "sha256:" + "f" * 64
        with self.assertRaisesRegex(HarnessError, "changed its durable binding coordinates"):
            validate_browser_binding_records(
                [{"attestations": [opened, seal_artifact(wrong_worker)]}]
            )

        stale = copy.deepcopy(resumed)
        stale.pop("content_digest")
        stale["observed_at"] = "2026-09-11T13:59:00Z"
        stale["lease_expires_at"] = "2026-09-11T14:04:00Z"
        with self.assertRaisesRegex(HarnessError, "backward in time"):
            validate_browser_binding_records(
                [{"attestations": [opened, seal_artifact(stale)]}]
            )

    def test_revocation_closes_binding_and_receipts_are_immutable(self) -> None:
        opened = attestation()
        revoked = revocation()
        records = validate_browser_binding_records(
            [{"attestations": [opened], "revocation": revoked}]
        )
        self.assertEqual("revoked", records[0]["revocation"]["status"])

        with tempfile.TemporaryDirectory() as temporary:
            store = BrowserBindingStore(Path(temporary) / "run")
            attestation_path = store.persist_attestation(opened)
            revocation_path = store.persist_revocation(revoked)
            self.assertTrue(attestation_path.is_file())
            self.assertTrue(revocation_path.is_file())
            self.assertEqual(attestation_path, store.persist_attestation(opened))

            changed = copy.deepcopy(opened)
            changed.pop("content_digest")
            changed["evidence_ids"] = ["different-evidence"]
            with self.assertRaisesRegex(HarnessError, "immutable browser binding receipt differs"):
                store.persist_attestation(seal_artifact(changed))

    def test_attestation_rejects_resume_tokens_and_wrong_role_title(self) -> None:
        opened = attestation()
        token = copy.deepcopy(opened)
        token["resume_token"] = "Bearer abcdefghijklmnopqrstuvwxyz"
        token = seal_artifact(token)
        with self.assertRaises(HarnessError):
            validate_browser_binding_attestation(token)

        wrong_title = copy.deepcopy(opened)
        wrong_title.pop("content_digest")
        wrong_title["assignment_title"] = "Named Person"
        wrong_title = seal_artifact(wrong_title)
        with self.assertRaisesRegex(HarnessError, "role title"):
            validate_browser_binding_attestation(wrong_title)


if __name__ == "__main__":
    unittest.main()
