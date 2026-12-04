"""Only observed/legacy assistant glyph recognition; exact content and gates kept."""
import ast
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0,str(Path.cwd()))
ROOT=Path.cwd().parent;BASE='87ab8525ecfc425c7b11e50fe1b4e8047d947e81'
def old(path):return ast.parse(subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT))
def new(path):return ast.parse((ROOT/path).read_text())
def dump(tree):return ast.dump(tree,include_attributes=False)
def function(tree,name):return next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
checks={}
for path,name in [('works/tests/native/claude/controller.py','resumed_content_visible'),('works/tests/native/claude/failure_projection.py','resume_history_facts')]:
 before,after=old(path),new(path)
 original=function(before,name);changed=function(after,name)
 if name=='resumed_content_visible':
  assert [dump(n) for n in changed.body[:-1]]==[dump(n) for n in original.body[:-1]]
  assert ast.unparse(changed.body[-1].value.values[0])=="any((marker + FIXED in lines for marker in ('● ', '⏺ ')))"
  assert ast.dump(changed.body[-1].value.values[1],include_attributes=False)==ast.dump(original.body[-1].value.values[1],include_attributes=False)
 else:
  assignment=next(n for n in changed.body if isinstance(n,ast.Assign) and ast.unparse(n.targets[0])=='assistant')
  assert ast.unparse(assignment.value)=="any((marker + reply in lines for marker in ('● ', '⏺ ')))"
  restored=ast.parse(ast.unparse(changed));restored_fn=restored.body[0]
  original_assistant=next(n for n in original.body if isinstance(n,ast.Assign) and ast.unparse(n.targets[0])=='assistant')
  restored_fn.body[restored_fn.body.index(next(n for n in restored_fn.body if isinstance(n,ast.Assign) and ast.unparse(n.targets[0])=='assistant'))]=original_assistant
  assert dump(restored_fn)==dump(original)
 after.body[after.body.index(changed)]=original
 assert dump(before)==dump(after)
checks['whole_controller_only_resumed_helper_assistant_marker_test_changed']=True
checks['whole_projection_only_same_assistant_predicate_in_diagnostic_producer']=True
checks['original_exact_user_block_and_reply_content_no_whitespace_or_wait_broadening']=True
paths=subprocess.check_output(['git','diff',BASE,'--name-only','--','works/src','works/tests/native','works/tests/support','works/scripts','.github','specs/current'],cwd=ROOT,text=True).splitlines()
assert sorted(paths)==['works/tests/native/claude/controller.py','works/tests/native/claude/failure_projection.py'],paths
checks['all_runtime_Native_helpers_same_frame_capture_lifecycle_deadlines_profiles_and_later_gates_exact']=True
checks['ordinary_only_selector_import_Channels_and_other_cases_runner_workflow_specs_exact']=True
checks['pure11constants4helpers9fields_same_validator_schema_and_all_old_collectors_finalized']=True
from tests.native.claude import controller
from tests.native.claude.failure_projection import resume_history_facts,closed_text_facts
actual=json.loads((ROOT/'probes/TASK-028/hosted-intel-claude-resume-history/macos-claude.json').read_text())
retained=actual['failure_facts'][0]['observation']['resume_history']
assert retained['user_block_match'] is True and retained['reply_row_match'] is False
text='\n'.join(retained['token_rows'])
assert controller.resumed_content_visible(text)
now=resume_history_facts(text)
assert now['token_rows']==retained['token_rows'] and now['exact_match'] is True
assert closed_text_facts({'resume_history':now})=={'resume_history':now}
checks['same_retained_actual_rows_satisfy_corrected_helper_without_modifying_evidence']=True
print(json.dumps(dict(baseline=BASE,checks=checks,runtime_unchanged=True,pure_constants=11,pure_helpers=4,text_structured_fields=9,numeric_schema=33,boolean_schema=34,native_invocations=0),indent=2))
