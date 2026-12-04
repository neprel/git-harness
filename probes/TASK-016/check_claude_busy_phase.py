"""Actual managed probe classification + fixture wait, with controlled ownership/metadata only."""
import ast
import hashlib
import json
import subprocess
import sys
import tempfile
from contextlib import ExitStack
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.path.insert(0,str(Path.cwd()))
from git_harness.harnesses.base import Activity,ProbeRequest,ProbeResult
from git_harness.harnesses.claude import channel,managed,metadata
from tests.native.claude import controller

baseline='8e34453599f3ef3afd3090d1d0cbea028da386c3'
source=Path(sys.argv[1]).read_bytes() if len(sys.argv)>1 else subprocess.check_output(['git','show',baseline+':works/tests/native/claude/controller.py'])
assert hashlib.sha256(source).hexdigest()=='358d067b120e92a8e33da6debe9cbeabbbb8be7c70ded092615a866820ba0488'
tree=ast.parse(source);guard=next(n for n in ast.walk(tree) if isinstance(n,ast.Assert) and ast.unparse(n.test)=="busy.available is True and busy.status == 'busy' and (not busy.safe_terminal)")
code=compile(ast.Expression(body=guard.test),'original-busy-assertion','eval')
rows=[]
for mode in ('unknown-then-busy','permanent-unknown','unsafe-busy'):
    with tempfile.TemporaryDirectory(prefix='task016-busy-counter-',dir='/tmp') as tmp,ExitStack() as stack:
        now=[0.0];case=controller.Scenario.__new__(controller.Scenario);case.output=Path(tmp);case.deadline=100
        native=SimpleNamespace(owner=SimpleNamespace(runtime_id='controlled-owned'),session_id='controlled',launch_directory=Path(tmp))
        stack.enter_context(patch.object(controller,'time',SimpleNamespace(monotonic=lambda:now[0],sleep=lambda t:now.__setitem__(0,now[0]+t))))
        stack.enter_context(patch.object(managed.supervisor,'supported_platform',lambda:True));stack.enter_context(patch.object(channel,'probe',lambda request:None))
        stack.enter_context(patch.object(managed,'scope',lambda value:{'boot':'controlled','child':SimpleNamespace(pid=123),'home':Path(tmp)}));stack.enter_context(patch.object(managed,'process_alive',lambda value:True));stack.enter_context(patch.object(managed,'local_boot',lambda:'controlled'));stack.enter_context(patch.object(managed,'_owned',lambda *args:None))
        observe=Mock(side_effect=[metadata.MetadataUnknown('controlled unknown'),SimpleNamespace(status='busy')]) if mode=='unknown-then-busy' else Mock(side_effect=metadata.MetadataUnknown('controlled persistent unknown'))
        stack.enter_context(patch.object(metadata,'observe',observe));results=[];timeouts=[]
        def view(*,timeout):
            timeouts.append(timeout)
            result=managed.probe(ProbeRequest(native,timeout)) if mode!='unsafe-busy' else ProbeResult(True,Activity.BUSY,'controlled unsafe',safe_terminal=True)
            now[0]+=.1;results.append(result);return native,result
        case.view=view;until=20;passed=False
        try:case.wait_busy(until,native);passed=True
        except TimeoutError:pass
        assert passed is (mode=='unknown-then-busy')
        assert eval(code,{'busy':results[0]}) is False
        assert (eval(code,{'busy':results[-1]}) is True) is passed
        assert all(0<t<=15 for t in timeouts) and case.deadline==100 and until==20
        rows.append({'mode':mode,'original_first_probe_predicate':False,'final_original_predicate':passed,'probe_calls':len(results),'accepted':passed,'unknown_accepted':False,'phase_end':until,'controller_end':case.deadline,'observed_time':now[0],'largest_requested_probe_seconds':max(timeouts),'one_MESSAGE_oracle_unchanged':True,'new_inputs':0})
assert controller.TIMING['provider_hold']==63
print(json.dumps({'baseline':baseline,'observations':rows,'same_existing_phase_seconds':20,'same_provider_hold_seconds':63,'Native_invocations':0,'qualification':'Ownership and metadata boundaries are controlled fakes; actual managed.probe classifies unknown/BUSY and actual fixture wait requires original predicate within same end. No historical transient cause or Native behavior is inferred.'},indent=2))
