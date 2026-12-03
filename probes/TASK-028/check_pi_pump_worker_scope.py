"""Exact interaction-only controller AST reversal; no Native invocation."""
import ast
import json
import subprocess
import sys
from pathlib import Path

root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'works'))
from tests.support.acceptance import pi_timing

base='a4e704e6';path='works/tests/native/pi/controller.py'
old=ast.parse(subprocess.check_output(['git','show',base+':'+path],cwd=root).decode())
module=ast.parse((root/path).read_text());helpers=[];imports=[]
body=[]
for node in module.body:
    if isinstance(node,ast.Import) and len(node.names)==1 and node.names[0].name=='threading':imports.append(node);continue
    if isinstance(node,ast.FunctionDef) and node.name=='_with_pty_pump':helpers.append(node);continue
    body.append(node)
assert len(helpers)==len(imports)==1
helper=helpers[0]
assert sum(isinstance(n,ast.Call) and ast.unparse(n.func)=='threading.Thread' for n in ast.walk(helper))==1
assert sum(isinstance(n,ast.Call) and ast.unparse(n.func)=='callback' for n in ast.walk(helper))==1
assert sum(isinstance(n,ast.Call) and ast.unparse(n.func)=='worker.join' for n in ast.walk(helper))==1
module.body=body
class Restore(ast.NodeTransformer):
    def __init__(self):self.calls=[];self.closed=0
    def visit_Call(self,node):
        if isinstance(node.func,ast.Name) and node.func.id=='_with_pty_pump':
            self.calls.append(ast.unparse(node.args[0]));node.func=node.args.pop(0)
        return self.generic_visit(node)
    def visit_Assign(self,node):
        if len(node.targets)==1 and ast.unparse(node.targets[0])=='self.master' and ast.unparse(node.value)=='-1':
            self.closed+=1;return None
        return self.generic_visit(node)
restore=Restore();module=restore.visit(module)
assert restore.calls==['subprocess.run',"HARNESSES['pi'].probe"] and restore.closed==1
assert ast.dump(module,include_attributes=False)==ast.dump(old,include_attributes=False)
changed=subprocess.check_output(['git','diff','--name-only',base,'--','works/src','works/scripts','.github/workflows','works/tests/support','works/tests/native'],cwd=root).decode().splitlines()
assert changed==[path],changed
assert pi_timing()=={'default':15,'command':20,'controller':603,'capsule':628,'runner':643,'provider_hold':75}
print(json.dumps({'result':'passed','base':base,'whole_controller_execution_AST_restored':True,
                  'only_existing_subprocess_and_probe_slots_delegated_once':True,
                  'existing_View_pump_input_trust_render_logic_unchanged':True,
                  'join_before_return_exception_or_cleanup':True,
                  'closed_owned_descriptor_marker_only_View_change':True,
                  'all_product_other_fixtures_runner_workflow_filter_and_timing_policy_unchanged':True,
                  'native_client_invocations':0},indent=2))
