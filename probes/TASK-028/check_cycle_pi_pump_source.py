"""Only existing Pi cycle probe callback runs through unchanged accepted pump helper."""
import ast
import json
import subprocess
from pathlib import Path

ROOT=Path.cwd().parent;BASE='c97eafea57e4e71efca99d17fbe1538362d1059e'
def source(path):return subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT)
def dump(node):return ast.dump(node,include_attributes=False)
path='works/tests/native/cycle_controller.py';before=ast.parse(source(path));after=ast.parse((ROOT/path).read_text())
new_import=next(n for n in after.body if isinstance(n,ast.ImportFrom) and n.module=='tests.native.claude.controller')
assert [(n.name,n.asname) for n in new_import.names]==[('_with_pty_pump',None)]
after.body.remove(new_import)
def method(tree):
 cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='Cycle')
 return next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='receiving_idle')
old,new=method(before),method(after)
old_statement=next(n for n in old.body if isinstance(n,ast.Assign) and ast.unparse(n.targets[0])=='state')
index=next(i for i,n in enumerate(new.body) if isinstance(n,ast.Assign) and ast.unparse(n.targets[0])=='probe')
assert [ast.unparse(n) for n in new.body[index:index+3]]==[
 'probe = HARNESSES[native.harness].probe',
 'request = ProbeRequest(native, self.positive_timeout(), registration_path=self.target.path)',
 "state = _with_pty_pump(self.view, probe, request) if native.harness == 'pi' else probe(request)"]
assert dump(new.body[index].value)==dump(old_statement.value.func)
assert dump(new.body[index+1].value)==dump(old_statement.value.args[0])
new.body[index:index+3]=[old_statement]
assert dump(before)==dump(after)
checks={'whole_cycle_controller_AST_restores_by_only_import_and_Pi_probe_call_slot':True,'exact_bound_callback_and_ProbeRequest_args_constructed_once_original_order_timeout':True,'all_other_harness_calls_sync_claude_branch_current_and_result_oracles_unchanged':True}
for path in ('works/tests/native/claude/controller.py','works/tests/native/pi/controller.py','probes/TASK-028/pi_rpc_pty_actor.mjs'):
 assert source(path)==(ROOT/path).read_bytes(),path
checks['accepted_singleview_helper_and_standalone_Pi_pattern_and_ordinary_actor_bytes_exact']=True
paths=subprocess.check_output(['git','diff',BASE,'--name-only','--','works/src','works/tests/native','works/tests/support','works/scripts','.github','specs/current'],cwd=ROOT,text=True).splitlines()
assert paths==['works/tests/native/cycle_controller.py'],paths
checks['entire_runtime_RPC_extension_profiles_pins_protocol_provider_wire_timings_helpers_workflow_schema_specs_exact']=True
initial=json.loads((ROOT/'probes/TASK-028/cycle-pi-probe-pump-initial.json').read_text())
actual=json.loads((ROOT/'probes/TASK-028/hosted-intel-shared-cycle/source-schema.json').read_text())
assert initial['baseline_controller_sha256']==actual['source_sha256']['works/tests/native/cycle_controller.py']
checks['initial_counter_uses_exact_failed_hosted_source_hash_and_no_Native_cause_claim']=True
print(json.dumps(dict(baseline=BASE,checks=checks,Native_queries_added=0,callback_attempts_per_call=1,new_input_actions=0,new_deadlines=0,reused_helper='tests.native.claude.controller._with_pty_pump',runtime_unchanged=True),indent=2))
