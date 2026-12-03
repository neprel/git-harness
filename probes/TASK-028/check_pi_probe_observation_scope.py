"""Restore exact pre-observation controller execution AST; no Native calls."""
import ast
import json
import subprocess
import sys
import tempfile
from pathlib import Path

root=Path(__file__).resolve().parents[2]
sys.path.insert(0, str(root/"works"))
from tests.support.native_isolation import FAILURE_REPORT_LIMIT, record_failure
base='29acd0b8'
path='works/tests/native/pi/controller.py'
old=subprocess.check_output(['git','show',base+':'+path],cwd=root).decode()
module=ast.parse((root/path).read_text())
body=[]; wrappers=[]; helpers=[]
for node in module.body:
    if isinstance(node,ast.ImportFrom) and node.module=='git_harness.harnesses.pi':
        assert [a.name for a in node.names]==['activity','managed','native','protocol','read_context','registration']
        node.names=[a for a in node.names if a.name in {'native','read_context'}]
    if isinstance(node,ast.FunctionDef) and node.name in {'_probe_error_metadata','_observe_probe_call'}:
        helpers.append(node.name);continue
    if isinstance(node,ast.Assign) and isinstance(node.value,ast.Call) and isinstance(node.value.func,ast.Name) and node.value.func.id=='_observe_probe_call':
        target=ast.unparse(node.targets[0]);assert ast.unparse(node.value.args[1])==target
        wrappers.append((target,node.value.args[0].value));continue
    body.append(node)
assert set(helpers)=={'_probe_error_metadata','_observe_probe_call'}
assert wrappers==[('activity.select',1),('managed.current',2),('activity.known_activity',3)]
module.body=body
state=next(n for n in module.body if isinstance(n,ast.FunctionDef) and n.name=='state')
update=next(n.value for n in state.body if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and ast.unparse(n.value.func)=='facts.update')
removed=[k.arg for k in update.keywords if k.arg.startswith('probe_error_')]
assert len(removed)==6
assert all(isinstance(k.value,ast.Constant) and k.value.value is None for k in update.keywords if k.arg in removed)
update.keywords=[k for k in update.keywords if k.arg not in removed]
assert ast.dump(module,include_attributes=False)==ast.dump(ast.parse(old),include_attributes=False)
changed=subprocess.check_output(['git','diff','--name-only',base,'--','works/src','works/scripts','.github/workflows','works/tests/support','works/tests/native'],cwd=root).decode().splitlines()
assert changed==[path],changed
sample={'probe_error_phase':2,'probe_error_kind':14,'probe_error_site':12,'probe_error_line':999999,'probe_error_caller':12,'probe_error_caller_line':999999,'probe_available':None,'probe_idle':False}
with tempfile.TemporaryDirectory(prefix='task028-probe-observation-public-') as temporary:
    folder=Path(temporary)
    public=record_failure(folder/'out','pi',{'result':'failed','controller':{'failure_observation':sample}})
    assert public['observation']==sample
    size=(folder/'native-failure.json').stat().st_size
    assert size<FAILURE_REPORT_LIMIT
print(json.dumps({'result':'passed','base':base,'entire_controller_execution_AST_restored':True,
                  'only_three_existing_call_slots_wrapped':True,
                  'all_product_fixtures_runner_workflow_filter_budgets_unchanged':True,
                  'public_sample_bytes':size,'unchanged_failure_report_limit':FAILURE_REPORT_LIMIT,
                  'sample_only_scalars_with_false_unknown_preserved':True,'native_client_invocations':0},indent=2))
