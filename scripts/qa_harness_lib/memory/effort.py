"""Observed effort, separate from QA authority and causal savings claims."""
from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
from time import monotonic_ns
from uuid import uuid4
from collections import Counter
from copy import deepcopy
from typing import Any

from ..core import document_digest, read_json
from ..performance import build_performance_span, record_performance_span, load_performance_spans
from .reuse import validated_reuse_receipt


def clock() -> tuple[str, int]:
    return datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z'), monotonic_ns()


def record_command(args: Any, start: tuple[str, int], succeeded: bool) -> None:
    """Telemetry must never change product completion, including write failures."""
    run = getattr(args, 'run_dir', None)
    if not isinstance(run, Path) or not run.is_dir() or str(args.command).startswith('telemetry-') or args.command == 'workflow-reuse-summary':
        return
    end = clock()
    try:
        record_performance_span(run, build_performance_span(
            run_id=run.name, runtime_instance_id='cli-' + uuid4().hex,
            span_id='command-' + uuid4().hex, phase='command-' + args.command,
            outcome='succeeded' if succeeded else 'failed', role='lead', execution_mode='not-applicable',
            started_at=start[0], ended_at=end[0], started_monotonic_ns=start[1], ended_monotonic_ns=end[1],
        ))
    except Exception:  # Telemetry cannot mask a product result.
        return


def reuse_summary(run_dir: Path) -> dict:
    from ..planning.plan import validate_plan
    plan = validate_plan(read_json(run_dir / 'plan.json'))
    receipt = validated_reuse_receipt(run_dir, plan)
    from .lifecycle import load_run_learning_session
    session = load_run_learning_session(run_dir)
    spans = load_performance_spans(run_dir)
    command_spans = [span for span in spans if span['phase'].startswith('command-')]
    phases: dict[str, float] = {}
    for span in command_spans:
        key = span['phase'].removeprefix('command-')
        phases[key] = phases.get(key, 0) + span['elapsed_ms']
    # Browser call sidecars are execution evidence; neither retries nor LLM text
    # count as another completed operation.
    state_path = run_dir / 'orchestration/state.json'
    browser_calls = None
    actual = {}
    if state_path.is_file():
        from ..orchestration.contract import validate_orchestration_state
        state = validate_orchestration_state(read_json(state_path), expected_plan=plan, expected_plan_digest=document_digest(plan))
        browser_calls = len({row['before']['call_id'] for row in state['browser_calls']})
        actual = {row['before']['execution_action']['action_id']:row['after'] for row in state['browser_calls'] if (row.get('after') or {}).get('status') == 'completed' and 'execution_action' in row['before']}
    decisions = [] if receipt is None else deepcopy(receipt['decisions'])
    from ..planning.execution import build_assignment_execution_queue
    actions = [action for assignment in plan['agent_assignments'] for action in build_assignment_execution_queue(plan, assignment['agent_id'])['actions']]
    for row in decisions:
        targets = {action['action_id'] for action in actions if row['status']=='compiled' and action['workflow_id']==row['target_workflow_id'] and action['workflow_step_id'] in row.get('step_ids',[])}
        exercised = targets & set(actual)
        row['requiredActions'] = len(targets)
        row['executedActions'] = len(exercised)
        row['executionStatus'] = 'exercised' if targets and exercised==targets else 'partial' if exercised else 'not-exercised'
        row['productConformance'] = 'fail' if any(actual[key].get('expectation_outcome')=='mismatched' for key in exercised) else 'pass' if targets and exercised==targets and all(actual[key].get('expectation_outcome')=='matched' for key in targets) else 'not-evaluated'
    counts = Counter(row['status'] for row in decisions)
    return {
        'schemaVersion': 'qa-learning-effort/v1', 'nativeRunId': plan['run_id'],
        'nonAuthoritative': True, 'receiptDigest': receipt['content_digest'] if receipt else None,
        'planDigest': document_digest(plan), 'coverageDigest': document_digest(plan['coverage']),
        'comparisonKey': document_digest({'target': plan['contract']['target'], 'coverage': plan['coverage'], 'browser_profiles': plan['contract']['browser_profiles'], 'personas': plan['contract']['personas'], 'requirements': plan['contract']['intake']['discovery_boundary']['requirement_sources']}),
        'reuseEnabled': session.get('workflow_reuse', False), 'compiled': counts['compiled'], 'fallbacks': counts['fallback'],
        'reusedSteps': sum(len(row.get('step_ids', [])) for row in decisions if row['status'] == 'compiled'),
        'decisions': decisions,
        'harnessCommands': len(command_spans) if command_spans else None,
        'harnessElapsedMs': sum(phases.values()) if command_spans else None,
        'phaseElapsedMs': phases, 'browserCalls': browser_calls,
        'elapsedMs': None, 'modelTurns': None, 'inputTokens': None, 'outputTokens': None,
        'cachedInputTokens': None, 'savingsStatus': 'not-measured',
    }
