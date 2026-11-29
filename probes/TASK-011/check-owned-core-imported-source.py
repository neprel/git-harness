"""Saved C DTO and exact fail-stop method; native/Docker0."""
import ast
import copy
import json
import runpy
from pathlib import Path
from types import SimpleNamespace as NS

folder = Path(__file__).parent
protocol = runpy.run_path(str(folder / 'owned-core-imported-protocol.py'))
recognize = protocol['recognize']
body = json.loads((folder / 'owned-core-provider-native/provider-live/07.json').read_text())
sid = body['client_metadata']['thread_id']
root = {'sid': sid, 'sealed_import_sid': sid}
assert recognize(body, root)['marker'] == 'TASK011_CORE_IMPORTED'
title = json.loads((folder / 'owned-core-provider-native/provider-live/08.json').read_text())
assert recognize(title, root)['kind'] == 'title'
refusals = []
def refuses(value, active):
    try: recognize(value, active)
    except ValueError: refusals.append(True)
    else: raise AssertionError('unexpected DTO accepted')
refuses(body, {'sid': sid})
refuses(body, {'sid': sid, 'sealed_import_sid': 'different'})
refuses(body, {'sid': 'different', 'sealed_import_sid': sid})
for source in [None, 'subagent', 'thread_title', 'unknown']:
    value = copy.deepcopy(body)
    turn = json.loads(value['client_metadata']['x-codex-turn-metadata'])
    turn['thread_source'] = source
    value['client_metadata']['x-codex-turn-metadata'] = json.dumps(turn)
    refuses(value, root)
for text in ['TASK011_CORE_IDLE', 'TASK011_CORE_BUSY', 'TASK011_CORE_RESUME', 'unknown']:
    value = copy.deepcopy(body)
    [x for x in value['input'] if x.get('role') == 'user'][-1]['content'][0]['text'] = text
    refuses(value, root)
value = copy.deepcopy(body);value['text'] = protocol['TITLE_FORMAT'];refuses(value, root)
value = copy.deepcopy(body);value['client_metadata']['session_id'] = 'different';refuses(value, root)
value = copy.deepcopy(body);value['client_metadata']['turn_id'] = 'different';refuses(value, root)
value = copy.deepcopy(body);value['stream'] = False;refuses(value, root)
value = copy.deepcopy(body);[x for x in value['input'] if x.get('role') == 'user'][-1]['content'].append({'type':'input_text','text':'extra'});refuses(value, root)
parsed = ast.parse((folder / 'owned-core-imported-controller.py').read_text())
view = next(n for n in parsed.body if isinstance(n, ast.ClassDef) and n.name == 'View')
wait = next(n for n in view.body if isinstance(n, ast.FunctionDef) and n.name == 'wait')
results = []
for mode in ['immediate_failure', 'delayed_failure', 'clean_completion']:
    clock = [0.0];pumps = [0];predicates = [0];report = {}
    def pump():pumps[0] += 1;clock[0] += .02
    def state():return {'unknown': [{'sequence':7,'error':'actual saved rejection'}] if mode == 'immediate_failure' or (mode == 'delayed_failure' and pumps[0] >= 2) else []}
    def predicate():predicates[0] += 1;return mode == 'clean_completion'
    scope = {'time':NS(monotonic=lambda:clock[0]), 'remaining':lambda seconds:seconds, 'provider_state':state, 'report':report}
    exec(compile(ast.Module(body=[wait], type_ignores=[]), '<exact early provider-rejection wait>', 'exec'), scope)
    try:scope['wait'](NS(pump=pump,status=None),predicate)
    except AssertionError as error:
        assert mode != 'clean_completion' and 'saved request 7' in str(error)
        assert report['first_provider_failure']['sequence'] == 7
        assert predicates[0] == (0 if mode == 'immediate_failure' else 1)
        assert clock[0] <= .04
    else:assert mode == 'clean_completion' and predicates[0] == 1
    results.append({'case':mode,'fake_seconds':clock[0],'predicate_calls':predicates[0]})
print(json.dumps({'result':'passed','native_invocations':0,'Docker_invocations':0,'actual_C_missing_source_accepted_only_with_sealed_C_root':True,'actual_C_title_unchanged':True,'additional_negative_cases':len(refusals),'exact_first_saved_unknown_cases':results},indent=2))
