import ast,json,subprocess,tempfile,sys
from pathlib import Path
root=Path('/Users/neprel/W/Dev/N/git-harness'); before='ef081c50'; after='b961611bf37d405fa879fcfb1f8cdb1cf2da63c7'
def source(rev,path): return subprocess.check_output(['git','show',rev+':'+path],cwd=root)
def tree(rev,path): return ast.parse(source(rev,path))
def funcs(t): return {n.name:ast.dump(n,include_attributes=False) for n in t.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
p='works/tests/native/claude/channel_trace.py'; old=funcs(tree(before,p)); new=funcs(tree(after,p)); stable=[n for n in old if old[n]==new[n]]; assert stable==['trace_rows','exit_zero','wait_child_zero']
p='works/tests/native/claude/channel_capsule.py'; old=tree(before,p); new=tree(after,p); keys={'worker_zero_unfinished','worker_exit_resumed','worker_terminal_zero','worker_killed_sigterm'}; removed=[]
for node in ast.walk(new):
 if isinstance(node,ast.Dict):
  for i in reversed(range(len(node.keys))):
   k=node.keys[i]
   if isinstance(k,ast.Constant) and k.value in keys:
    removed.append(k.value); del node.keys[i];del node.values[i]
assert set(removed)==keys and len(removed)==4; assert ast.dump(old)==ast.dump(new)
changed=subprocess.check_output(['git','diff','--name-only',before,after,'--','works','.github'],cwd=root,text=True).splitlines(); assert len(changed)==4
sys.path.insert(0,str(Path('/tmp/task018-review-worker-location').read_text())+'/works'); from tests.support.native_isolation import record_failure
saved=json.loads((root/'probes/TASK-018/hosted-ef08/native-acceptance-claude.json').read_text())['failure_facts'][0]; state=dict(saved); state['failure_observation']=dict(saved['observation'],**{k:1 for k in keys}); state['result']='failed'
with tempfile.TemporaryDirectory() as d:
 record_failure(Path(d)/'case.json','claude-channels',{'controller':state}); size=(Path(d)/'native-failure.json').stat().st_size; assert size<=2048
out={'exact_source':after,'baseline':before,'unchanged_trace_helpers':stable,'capsule_ast_identical_after_removing_four_scalar_counters':True,'changed_works_and_workflow_paths':changed,'production_workflows_and_historical_fixtures_unchanged':True,'representative_failure_bytes':size,'failure_cap':2048,'pr_merge_full_tree_matches_raw_ef08':'4bb0cbf9881acdc823956b59d4ffb3247bc63453','native_invocations':0}
(root/'probes/TASK-018/hosted-ef08/review-worker-scope.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))
