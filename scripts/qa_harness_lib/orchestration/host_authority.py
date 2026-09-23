"""Lead-only CDP authority is derived from real host observations and process teardown."""
from __future__ import annotations
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any
from ..core import atomic_write_json, document_digest, fail
from .attachment_lease import ATTACHMENT_ATTESTATION_SCOPE, ATTACHMENT_LEASE_SECONDS, next_attachment_lease_sequence
from .browser_bindings import BINDING_LEASE_SECONDS, seal_browser_binding_attestation, seal_browser_binding_revocation


def host_worker_digest(adapter: Any, state: dict) -> str:
    return document_digest({'pid': adapter.process.pid, 'host': getattr(adapter, 'runtime_identity', 'playwright-1.62.1'), 'executor': state['lead']})


def lead_host_input(run_dir: Path, state: dict, lock: dict, resource: dict, action: dict, adapter: Any) -> dict:
    assignment_id = lock['assignment_id']
    lane = next(row for row in state['assignment_lanes'] if row['assignment_id'] == assignment_id)
    if lane['execution_mode'] != 'lead-owned-degraded':
        fail('CDP host cannot attest durable specialist coordination', 'host')
    if lane['binding_id'] is not None and lane['worker_ref_digest'] != host_worker_digest(adapter, state):
        fail('the current host cannot attest another worker binding', 'host')
    now = action['evaluated_at']
    def expires(seconds: int) -> str:
        return (datetime.fromisoformat(now.replace('Z', '+00:00')) + timedelta(seconds=seconds)).isoformat().replace('+00:00', 'Z')
    reason = action['reason_code']
    if reason == 'browser-binding-revocation-required':
        record = next(row for row in state['browser_bindings'] if 'revocation' not in row and row['attestations'][0]['assignment_id'] == assignment_id)
        current = record['attestations'][-1]
        adapter.close()
        if getattr(adapter, "teardown_confirmed", True) is not True:
            fail("browser host teardown was not confirmed; reconcile before release", "host")
        observation = {'pid': adapter.process.pid, 'exit_code': adapter.process.returncode, 'connection': 'closed'}
        value = seal_browser_binding_revocation({
            'run_id': state['run_id'], 'assignment_id': assignment_id, 'binding_id': current['binding_id'],
            'binding_generation': current['binding_generation'], 'status': 'revoked', 'reason': 'assignment-complete',
            'provider_attestation_digest': document_digest(observation), 'evidence_ids': [f"host-close-{current['binding_id']}"], 'observed_at': now,
        })
    else:
        observation = adapter.call('execute', action={
            'action': 'accessibility-readiness', 'target': {'kind': 'document'}, 'parameters': {},
            'expected': {'predicate': 'accessible', 'value': True}, 'mutation': 'none', 'timeout_ms': 2000,
        })
        if observation['target_id'] != resource['tab_id'] or observation['observed']['value'] is not True:
            fail('CDP target did not expose readable evidence', 'host')
        probe = {'method': 'accessibility-tree', 'status': 'readable', 'mutation': 'none'}
        evidence_id = f"host-attachment-{document_digest(observation).split(':')[1][:24]}"
        if reason == 'browser-binding-open-required':
            generation = 1 + max((row['attestations'][0]['binding_generation'] for row in state['browser_bindings'] if row['attestations'][0]['assignment_id'] == assignment_id), default=0)
            value = seal_browser_binding_attestation({
                'run_id': state['run_id'], 'assignment_id': assignment_id, 'assignment_role': lock['role'],
                'assignment_title': lock['title'], 'roster_slot': lock['roster_slot'], 'executor_role': 'lead',
                'executor_title': state['lead']['title'],
                'worker_ref_digest': host_worker_digest(adapter, state),
                'binding_id': f'host-binding-{assignment_id}-{generation}', 'binding_generation': generation,
                'attestation_sequence': 1, 'attestation_method': 'open', 'status': 'attached',
                'browser_resource_id': resource['resource_id'], 'browser_identity': resource['browser_identity'],
                'provider_tab_id': observation['target_id'], 'tab_id_source': resource['tab_id_source'],
                'readable_probe': probe, 'provider_attestation_digest': document_digest(observation),
                'evidence_ids': [evidence_id], 'observed_at': now, 'lease_expires_at': expires(BINDING_LEASE_SECONDS),
            })
        else:
            _, sequence = next_attachment_lease_sequence(state, assignment_id)
            value = {
                'assignment_id': assignment_id, 'task_label': lock['task_label'], 'packet_digest': lock['packet_digest'],
                'attestation_scope': ATTACHMENT_ATTESTATION_SCOPE, 'issued_at': now,
                'expires_at': expires(ATTACHMENT_LEASE_SECONDS), 'lease_sequence': sequence,
                'attachment_verification': {
                    'verification_method': 'existing-tab-handle', 'status': 'attached', 'specialist': dict(state['lead']),
                    'browser_resource_id': resource['resource_id'], 'browser_id': resource['browser_id'],
                    'browser_identity': resource['browser_identity'],
                    'session_browser_id': next(row['session_browser_id'] for row in resource['session_aliases'] if row['agent_id'] == state['lead']['agent_id']),
                    'provider_tab_id': observation['target_id'], 'tab_id_source': resource['tab_id_source'],
                    'observed_at': now, 'readable_probe': probe,
                    'evidence': [{'evidence_id': evidence_id, 'kind': 'ui', 'summary': f"{getattr(adapter, 'runtime_identity', 'playwright-1.62.1')} read the exact CDP target accessibility snapshot.", 'redaction_status': 'reviewed-safe'}],
                },
            }
    evidence_path = run_dir / 'observations' / 'host' / f"authority-{document_digest(observation).split(':')[1]}.json"
    atomic_write_json(evidence_path, observation)
    return value
