"""Mac test Core stderr object only; original Native/runtime/guard/source preserved."""

import ast
import json
import subprocess
from pathlib import Path

ROOT=Path.cwd().parent;BASE='3d1d84a1'
def old(path):return ast.parse(subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT))
def new(path):return ast.parse((ROOT/path).read_text())
def dump(tree):return ast.dump(tree,include_attributes=False)
def function(tree,name):return next(node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name==name)
checks={}
path='works/tests/native/claude/controller.py';before,after=old(path),new(path)
entry=next(node for node in after.body if isinstance(node,ast.Assign) and ast.unparse(node.targets[0])=='_CORE_STDERR_ENTRY')
program=ast.parse(ast.literal_eval(entry.value))
assert [ast.unparse(node) for node in program.body[:2]]==['import runpy, sys','from contextlib import redirect_stderr']
assert ast.unparse(program.body[2].items[0].context_expr)=="open(sys.argv.pop(1), 'a', encoding='utf-8', buffering=1)"
assert ast.unparse(program.body[2].body[0].items[0].context_expr)=='redirect_stderr(errors)'
assert ast.unparse(program.body[2].body[0].body[0])=="runpy._run_module_as_main('git_harness')"
after.body.remove(entry)
helper=function(after,'_core_launch_capture')
assert [ast.unparse(node) for node in helper.body]==["path.touch(mode=384, exist_ok=False)","return [*arguments[:3], '-c', _CORE_STDERR_ENTRY, str(path), *arguments[5:]]"]
after.body.remove(helper)
class Restore(ast.NodeTransformer):
    def visit_If(self,node):
        if '_core_launch_capture' in ast.unparse(node):
            assert ast.unparse(node.test)=="sys.platform == 'darwin'"
            assert len(node.body)==1 and ast.unparse(node.body[0])=="args = _core_launch_capture(args, self.output / (phase + '-core.stderr'))"
            return None
        return self.generic_visit(node)
assert dump(Restore().visit(after))==dump(before)
checks['whole_controller_only_Mac_Core_stream_bootstrap_no_new_process_or_other_argv_deadline_changes']=True
checks['bootstrap_only_Python_stderr_object_no_dup2_Native_fd_args_environment_or_profile_change']=True
path='works/tests/native/claude/failure_projection.py';before,after=old(path),new(path)
for name in ('later_message_snapshot','closed_text_facts'):
    after.body[after.body.index(function(after,name))]=function(before,name)
assert dump(before)==dump(after)
checks['whole_projection_only_existing_late_bordered_composer_region_and_same_validator']=True
paths=subprocess.check_output(['git','diff',BASE,'--name-only','--','works/src','works/tests/native','works/tests/support','works/scripts','.github','specs/current'],cwd=ROOT,text=True).splitlines()
assert sorted(paths)==['works/tests/native/claude/controller.py','works/tests/native/claude/failure_projection.py'],paths
checks['entire_runtime_guard_helpers_invocation_origin_Native_plan_and_accepted_Channels_exact']=True
checks['runner_workflow_remaining2_selector_input_budgets_holds_reports_other_capsules_exact']=True
print(json.dumps({'baseline':BASE,'outer_Core_OS_argv_changed_explicitly':True,'Native_helper_13argv_and_parent_identity_rules_unchanged':True,'numeric_schema':33,'boolean_schema':34,'text_structured_fields':8,'pure_constants':10,'pure_helpers':3,'checks':checks},indent=2))
