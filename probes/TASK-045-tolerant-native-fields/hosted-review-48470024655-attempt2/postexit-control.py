"""Read-only ordinary controls from the two original exported pane queries."""
import json
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace

from tests.native.claude import controller

p=Path(__file__).resolve().parent
d=json.loads((p/'artifacts/macos-native-acceptance-all-2/macos-native-acceptance-claude.json').read_text())
results=[]
for failure in d['failure_facts']:
    query=failure['observation']['pane_query']
    fields=query['fields'];raw=query['query_stdout']
    assert fields==raw.rstrip('\n').split('\t')
    assert controller.normal_exit_ready(fields) is True
    tracked=[]
    with tempfile.TemporaryDirectory() as directory:
        case=SimpleNamespace(client=None,phase='recorded-exit',started=time.monotonic(),state={},output=Path(directory),pane=999,tmux=lambda *args:raw if args[0]=='display-message' else '',track=tracked.append,capture_metadata=lambda _:None)
        try:
            controller.Scenario.screen(case)
        except ValueError:
            pass
        else:
            raise AssertionError('recorded empty PID did not reach original parse failure')
        saved=json.loads((Path(directory)/'owned-screens.jsonl').read_text())
        assert saved['fields']==fields and saved['query_stdout']==raw
        assert case.pane==999 and tracked==[]
    missing=fields.copy();missing[2]=''
    assert controller.normal_exit_ready(missing) is False
    negative=[]
    for label,index,value in [('nonzero',2,'1'),('signal',8,'TERM'),('invalid_dead',1,'unknown'),('live_with_status',1,'0')]:
        changed=fields.copy();changed[index]=value
        try:
            controller.normal_exit_ready(changed)
        except AssertionError:
            negative.append(label)
        else:
            raise AssertionError(label+' unexpectedly passed')
    results.append({'case':failure['case'],'original_fields':fields,'original_query_preserved':True,'current_screen_raises_ValueError_before_identity_adoption':True,'prior_pane_and_tracking_unchanged':True,'unchanged_normal_exit_ready_accepts_recorded_dead1_status0_no_signal':True,'missing_status_pending':True,'negative_outcomes_rejected':negative,'native_invocations':0})
(p/'postexit-control-result.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(results,indent=2))
