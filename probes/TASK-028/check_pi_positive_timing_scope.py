"""Exact approved timing-only AST reversal and actual fixed-path ledger."""
import ast
import json
import subprocess
import sys
from pathlib import Path

root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'works'))
from tests.support.acceptance import pi_timing

base='c8ef83de'
def old(path):
    return ast.parse(subprocess.check_output(['git','show',base+':'+path],cwd=root).decode())
def same(first,second):
    return ast.dump(first,include_attributes=False)==ast.dump(second,include_attributes=False)

path='works/tests/native/pi/controller.py'
module=ast.parse((root/path).read_text());body=[]; bootstrap=0
for node in module.body:
    if isinstance(node,ast.ImportFrom) and node.module=='git_harness.defaults':
        assert [a.name for a in node.names]==['DEFAULTS','Environment'];node.names=node.names[1:]
    if isinstance(node,ast.ImportFrom) and node.module=='tests.support.acceptance':
        assert [a.name for a in node.names]==['pi_timing'];bootstrap+=1;continue
    if isinstance(node,ast.Expr) and isinstance(node.value,ast.Call) and ast.unparse(node.value.func)=='sys.path.insert':
        assert ast.unparse(node.value)=="sys.path.insert(0, str(Path(__file__).resolve().parents[3]))";bootstrap+=1;continue
    if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='TIMING' for t in node.targets):
        assert ast.unparse(node.value)=='pi_timing()';bootstrap+=1;continue
    body.append(node)
assert bootstrap==3
module.body=body
main=next(n for n in module.body if isinstance(n,ast.Try))
calls=list(n for n in ast.walk(main) if isinstance(n,ast.Call))
core=sum(isinstance(n.func,ast.Name) and n.func.id=='core' for n in calls)
direct=sum(isinstance(n.func,ast.Name) and n.func.id=='run_process' for n in calls)
waits=[n for n in calls if isinstance(n.func,ast.Attribute) and n.func.attr=='wait']
probe_waits=sum(isinstance(n.args[0],ast.Name) and n.args[0].id=='idle' or any(isinstance(c,ast.Call) and isinstance(c.func,ast.Name) and c.func.id=='idle' for c in ast.walk(n.args[0])) for n in waits)
assert (core,direct,len(waits),probe_waits)==(11,1,8,5)
class Restore(ast.NodeTransformer):
    def __init__(self):self.defaults=0;self.command=0;self.probe=0;self.deadline=0
    def visit_Attribute(self,node):
        if ast.unparse(node)=='DEFAULTS.timeout':self.defaults+=1;return ast.Constant(value='5s')
        return self.generic_visit(node)
    def visit_Call(self,node):
        node=self.generic_visit(node)
        if isinstance(node.func,ast.Name) and node.func.id=='budget' and len(node.args)==1:
            value=ast.unparse(node.args[0])
            if value=="TIMING['command']":self.command+=1;node.args[0]=ast.Constant(value=5)
            elif value=="TIMING['default']":self.probe+=1;node.args[0]=ast.Constant(value=2)
        return node
    def visit_Assign(self,node):
        if any(isinstance(t,ast.Name) and t.id=='deadline' for t in node.targets):
            assert ast.unparse(node.value.right)=="TIMING['controller']"
            self.deadline+=1;node.value.right=ast.Constant(value=125)
        return self.generic_visit(node)
restore=Restore();module=restore.visit(module)
assert (restore.defaults,restore.command,restore.probe,restore.deadline)==(3,2,1,1)
assert same(module,old(path))
path='works/tests/native/pi/capsule.py';module=ast.parse((root/path).read_text())
function=next(n for n in ast.walk(module) if isinstance(n,ast.FunctionDef) and n.name=='fixed_chat')
assignment=next(n for n in ast.walk(function) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='until' for t in n.targets))
assert ast.unparse(assignment.value.right)=="pi_timing()['provider_hold']"
assignment.value.right=ast.Constant(value=15)
assert same(module,old(path))
path='works/tests/support/acceptance.py';module=ast.parse((root/path).read_text());original=old(path)
index=next(i for i,n in enumerate(module.body) if isinstance(n,ast.FunctionDef) and n.name=='pi_timing')
module.body[index]=next(n for n in original.body if isinstance(n,ast.FunctionDef) and n.name=='pi_timing')
assert same(module,original)
changed=subprocess.check_output(['git','diff','--name-only',base,'--','works/src','works/scripts','.github/workflows','works/tests/support','works/tests/native'],cwd=root).decode().splitlines()
assert changed==['works/tests/native/pi/capsule.py','works/tests/native/pi/controller.py','works/tests/support/acceptance.py'],changed
actual=pi_timing();assert actual=={'default':15,'command':20,'controller':603,'capsule':628,'runner':643,'provider_hold':75}
assert actual['controller']==2*45+(core+direct)*20+7*20+(probe_waits+1)*15+3*5+2*10+5+3
assert actual['provider_hold']==20+20+15+20 and actual['capsule']-actual['controller']==25
print(json.dumps({'result':'passed','base':base,'actual':actual,
                  'whole_controller_capsule_and_acceptance_AST_restored':True,
                  'all_product_runner_workflow_and_other_fixture_bytes_unchanged':True,
                  'all_guards_payloads_oracles_calls_and_nonselected_timeouts_unchanged':True,
                  'actual_fixedpath_counts_and_selected_ledger_match':True,
                  'held_path_overlaps_controller_not_extra_addition':True,
                  'single_initial_work_deadline_and_existing_cleanup_margin_preserved':True,
                  'native_client_invocations':0},indent=2))
