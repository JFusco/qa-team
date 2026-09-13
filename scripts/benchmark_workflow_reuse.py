#!/usr/bin/env python3
"""Opt-in live model + Chromium fixture benchmark. Never reports production QA.

Runs five paired trials each for whole-workflow and shared-step compilation.
The cold author emits the typed workflow; the warm caller names the unique
recalled procedure. Both execute every current requested check in Chromium.
"""
from __future__ import annotations
import argparse
import copy
import json
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'scripts')]
import qa_harness as qh  # noqa: E402
from scripts.tests.browser.test_playwright_host import BrowserFixture  # noqa: E402
from scripts.tests.browser.test_execution_simplification_e2e import RealExecutionSimplificationTests, fixture_plan  # noqa: E402
from qa_harness_lib.memory.effort import reuse_summary  # noqa: E402
from qa_harness_lib.planning.execution import BROWSER_ACTIONS  # noqa: E402


def author(workflow: dict, path: Path) -> tuple[dict, dict]:
    # The current request provides IDs, topology and expected requirements, not
    # remembered executable bodies. No browser or shell tools are offered.
    request = copy.deepcopy(workflow)
    for step in request['steps']:
        step.pop('execution')
    prompt = ('Return only a JSON workflow matching this current QA request. Preserve all IDs, sources, prerequisites, topology, and prose. '
              'Supply execution for every step: inspect the visible Name label with assert-visible, operation_id inspect-name, '
              'target {kind:label,value:Name,exact:true}, parameters {}, expected {predicate:visible,value:true}, mutation none, timeout_ms 2000. '
              'If the request includes navigation, navigate first with operation_id open-product, target kind url and the specified URL, parameters {}, expected predicate url-equals with that URL, mutation none, timeout_ms 2000. '
              'Use no tools. Do not edit files.\n' + json.dumps(request))
    disabled = ['shell_tool','unified_exec','apps','enable_mcp_apps','browser_use','browser_use_external','computer_use','code_mode','multi_agent','multi_agent_v2','hooks','plugins','remote_plugin','skill_search','workspace_dependencies','image_generation','in_app_browser','tool_suggest','request_permissions_tool']
    args = ['codex','exec','--ignore-user-config','--ephemeral','--json','--skip-git-repo-check','--cd',str(path),'-m',qh.ROUTINE_MODEL]
    for feature in disabled:
        args += ['-c',f'features.{feature}=false']
    args += ['-c','features.skip_host_skill_discovery=true','-c','mcp_servers={}','-c','web_search="disabled"','-c','sandbox_mode="read-only"','-c',f'model_reasoning_effort="{qh.ROUTINE_REASONING_EFFORT}"','-']
    def schema(value, field=None):
        if isinstance(value,dict):
            return {'type':'object','properties':{key:schema(item, key) for key,item in value.items()},'required':list(value),'additionalProperties':False}
        if isinstance(value,list):
            items=list({json.dumps(schema(item),sort_keys=True):schema(item) for item in value}.values())
            return {'type':'array','items':items[0] if len(items)==1 else {'anyOf':items} if items else {'type':'string'}, **({'maxItems':0} if not value else {})}
        if field == 'action' and value in BROWSER_ACTIONS:
            return {'type':'string','enum':sorted(BROWSER_ACTIONS)}
        return {'type':'boolean' if isinstance(value,bool) else 'integer' if isinstance(value,int) else 'string'}
    schema_path=path/'workflow-schema.json'
    schema_path.write_text(json.dumps(schema(workflow)))
    args[-1:-1]=['--output-schema',str(schema_path)]
    output = subprocess.run(args,input=prompt,text=True,capture_output=True,timeout=120)
    (path / 'model-events.jsonl').write_text(output.stdout)
    if output.returncode:
        (path / 'model-error.txt').write_text(output.stderr)
        raise RuntimeError('Model author failed; inspect the retained model-error.txt')
    events = [json.loads(line) for line in output.stdout.splitlines() if line.startswith('{')]
    if any(e.get('item',{}).get('type') in {'command_execution','mcp_tool_call','file_change'} for e in events):
        raise RuntimeError('Author unexpectedly used a tool')
    messages = [e['item']['text'] for e in events if e.get('type') == 'item.completed' and e.get('item',{}).get('type') == 'agent_message']
    usage = [e['usage'] for e in events if e.get('type') == 'turn.completed' and 'usage' in e]
    if len(usage) != 1 or not messages:
        raise RuntimeError('Model author lacks exact usage or output')
    value = messages[-1].strip()
    if value.startswith('```'):
        value = '\n'.join(value.splitlines()[1:-1])
    authored = json.loads(value)
    if authored != workflow:
        raise RuntimeError('Model-authored workflow differs from current fixture requirements')
    return authored, usage[0]


def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--pairs',type=int,default=5)
    args=parser.parse_args()
    if args.pairs < 1 or args.pairs > 5:
        parser.error('pairs must be 1 through 5')
    args.out.mkdir(parents=True,exist_ok=True)
    runner=RealExecutionSimplificationTests()
    rows=[]
    with BrowserFixture() as connection:
        for kind in ('exact','segment'):
            for trial in range(args.pairs):
                pair={}
                # Alternate ordering to reduce persistent browser warmup bias.
                for enabled in ([False,True] if trial % 2 == 0 else [True,False]):
                    name=f'{kind}-{trial}-' + ('reuse' if enabled else 'cold')
                    path=args.out/name
                    path.mkdir(exist_ok=True)
                    workflow=fixture_plan(connection)['workflows'][0]
                    recalled_workflow = None
                    if kind == 'segment':
                        destination = connection['origin'] + '/products/b'
                        workflow['steps'][0]['action'] = 'Navigate to ' + destination + ' and inspect the Name input.'
                        workflow['steps'][0]['execution'].insert(0, {'operation_id':'open-product','action':'navigate','target':{'kind':'url','value':destination},'parameters':{},'expected':{'predicate':'url-equals','value':destination},'mutation':'none','timeout_ms':2000})
                        recalled_workflow = copy.deepcopy(workflow)
                        previous = connection['origin'] + '/products/a'
                        recalled_workflow['steps'][0]['action'] = recalled_workflow['steps'][0]['action'].replace(destination, previous)
                        operation = recalled_workflow['steps'][0]['execution'][0]
                        operation['target']['value'] = previous
                        operation['expected']['value'] = previous
                    start=time.monotonic_ns()
                    if enabled:
                        usage={'input_tokens':0,'output_tokens':0,'cached_input_tokens':0}
                    else:
                        workflow,usage=author(workflow,path)
                    plan,run,aid=runner.prepare_run(path,connection,reuse_kind=kind if enabled else None,workflow_override=workflow,recalled_workflow=recalled_workflow,route_bindings=[{'from':'/products/a','to':'/products/b'}] if kind=='segment' else None)
                    result=runner.cli('execute-browser-queue','--run-dir',run,'--assignment-id',aid,'--cdp-endpoint',connection['endpoint'],'--max-actions','32')[-1]
                    if result.get('status') != 'released' or result.get('completed_actions') != (3 if kind=='segment' else 2):
                        raise RuntimeError(f'Fresh browser coverage failed: {result}')
                    elapsed=(time.monotonic_ns()-start)/1_000_000
                    summary=reuse_summary(run)
                    row={'scenario':kind,'trial':trial,'reuse':enabled,'runDir':str(run),'elapsedMs':elapsed,'inputTokens':usage['input_tokens'],'outputTokens':usage['output_tokens'],'modelTurns':0 if enabled else 1,'completedBrowserActions':result['completed_actions'],'coverageDigest':qh.document_digest(plan['coverage']),'receiptDigest':summary['receiptDigest'],'harnessCommands':summary['harnessCommands'],'phaseElapsedMs':summary['phaseElapsedMs']}
                    pair[enabled]=row
                    rows.append(row)
                    (args.out/'observations.json').write_text(json.dumps(rows,indent=2)+'\n')
                    print(json.dumps({key:row[key] for key in ('scenario','trial','reuse','elapsedMs','inputTokens','outputTokens','modelTurns')}),flush=True)
                if pair[False]['coverageDigest'] != pair[True]['coverageDigest']:
                    raise RuntimeError('Coverage changed between paired trials')
    scenarios=[]
    for kind in ('exact','segment'):
        cold=[row for row in rows if row['scenario']==kind and not row['reuse']]
        warm=[row for row in rows if row['scenario']==kind and row['reuse']]
        deltas={key:statistics.median(row[key] for row in cold)-statistics.median(row[key] for row in warm) for key in ('elapsedMs','inputTokens','outputTokens','modelTurns')}
        scenarios.append({'scenario':kind,'pairs':len(cold),'medianReduction':deltas,'gatePassed':args.pairs==5 and all(value>0 for value in deltas.values())})
    report={'kind':'local-fixture-benchmark','model':qh.ROUTINE_MODEL,'reasoningEffort':qh.ROUTINE_REASONING_EFFORT,'scope':'Repeated procedure authoring plus fresh guarded Chromium execution; excludes initial memory acquisition and live production QA. Warm execution makes no model request.','scenarios':scenarios,'observations':rows}
    (args.out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
    return 0 if all(row['gatePassed'] for row in scenarios) else 1


if __name__=='__main__':
    raise SystemExit(main())
