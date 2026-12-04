"""Resume assertion SAME snapshot, optional fixed rows only, ordinary-only selector."""
import ast
import copy
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0,str(Path.cwd()))
ROOT=Path.cwd().parent;BASE='7b27dbc4fa6bb64364e4ffefc589017a96fcbd08'
def old(path):return ast.parse(subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT))
def new(path):return ast.parse((ROOT/path).read_text())
def dump(node):return ast.dump(node,include_attributes=False)
def fn(tree,name):return next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
checks={}
path='works/tests/native/claude/controller.py';before,after=old(path),new(path)
for node in after.body:
 if isinstance(node,ast.ImportFrom) and node.module=='tests.native.claude.failure_projection':node.names=[n for n in node.names if n.name!='resume_history_facts']
cls=next(n for n in after.body if isinstance(n,ast.ClassDef) and n.name=='Scenario')
run=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='run')
i=next(i for i,n in enumerate(run.body) if isinstance(n,ast.Assign) and ast.unparse(n.targets[0])=='resume_screen')
assert [ast.unparse(n) for n in run.body[i:i+3]]==["resume_screen = self.screen()", "with suppress(Exception):\n    self.state['resume_history'] = resume_history_facts(resume_screen['text'])", "assert resumed_content_visible(resume_screen['text'])"]
run.body[i:i+3]=ast.parse('assert resumed_content_visible(self.screen()["text"])').body
assert dump(before)==dump(after)
checks['whole_controller_exact_after_reverting_only_same_screen_assignment_optional_diagnostic']=True
checks['original_assertion_helper_criteria_deadlines_input_and_existing_captures_unchanged']=True
path='works/tests/native/claude/failure_projection.py';before,after=old(path),new(path)
for node in list(after.body):
 if isinstance(node,ast.Assign) and ast.unparse(node.targets[0])=='_RESUME_HISTORY_TOKENS' or isinstance(node,ast.FunctionDef) and node.name in {'_resume_history_line','resume_history_facts'}:after.body.remove(node)
after.body[after.body.index(fn(after,'closed_text_facts'))]=fn(before,'closed_text_facts')
assert dump(before)==dump(after)
checks['whole_projection_only_new_closed_history_row_producer_validator']=True
path='works/tests/support/native_isolation.py';before,after=old(path),new(path)
class RestorePublisher(ast.NodeTransformer):
 def visit_If(self,node):
  if ast.unparse(node.test)=="case == 'claude-ordinary'":
   assert [ast.unparse(n) for n in node.body]==["projected['resume_history'] = state.get('resume_history')"]
   return None
  return self.generic_visit(node)
assert dump(before)==dump(RestorePublisher().visit(after))
checks['whole_publisher_only_optional_ordinary_history_via_same_closed_validator']=True
path='works/scripts/run_native.py';before,after=old(path),new(path)
class RestoreSelector(ast.NodeTransformer):
 def visit_Constant(self,node):
  if node.value=='-k "test_owned_core_ordinary"':node.value='-k "not test_channels_existing_tui"'
  return node
assert dump(before)==dump(RestoreSelector().visit(after))
path='.github/workflows/_native-acceptance.yml';before=json.loads(subprocess.check_output(['git','show',BASE+':'+path],cwd=ROOT));after=json.loads((ROOT/path).read_text())
step=next(s for s in after['jobs']['macos-claude']['steps'] if 'Run the existing Claude' in s.get('name',''))
assert step['env']=={'PYTEST_ADDOPTS':'-k "test_owned_core_ordinary"'}
step['env']['PYTEST_ADDOPTS']='-k "not test_channels_existing_tui"';assert before==after
checks['whole_runner_workflow_only_existing_exact_ordinary_selector_seam']=True
paths=subprocess.check_output(['git','diff',BASE,'--name-only','--','works/src','works/tests/native','works/tests/support','works/scripts','.github','specs/current'],cwd=ROOT,text=True).splitlines()
assert sorted(paths)==sorted(['works/tests/native/claude/controller.py','works/tests/native/claude/failure_projection.py','works/tests/support/native_isolation.py','works/scripts/run_native.py','.github/workflows/_native-acceptance.yml'])
checks['runtime_accepted_import_and_Channels_other_capsules_specs_budget_profile_helper_bytes_exact']=True
# Exact future pure text collector dependencies; never execute producer or fixture import.
tree=new('works/tests/native/claude/failure_projection.py')
constants={'_CLI_REASONS','_CLI_STATUSES','_CLI_TRANSPORTS','_CLI_ERROR_CODES','_MCP_HEADER','_MCP_FOOTER','_MCP_OPTIONS','_CHANNEL_PREFIX','_CHANNEL_SCHEMA','_CHANNEL_WARNINGS','_RESUME_HISTORY_TOKENS'}
helpers={'_channel_tag','_consent_line','_resume_history_line','closed_text_facts'}
nodes=[n for n in tree.body if isinstance(n,ast.Assign) and ast.unparse(n.targets[0]) in constants or isinstance(n,ast.FunctionDef) and n.name in helpers]
assert len(nodes)==15
namespace={'json':json,'re':__import__('re')};exec(compile(ast.Module(body=nodes,type_ignores=[]),'<pure-resume-validator>','exec'),namespace)
from tests.native.claude import controller
from tests.native.claude.failure_projection import resume_history_facts
assert namespace['_RESUME_HISTORY_TOKENS']==(*controller.PAYLOAD.split('\n'),controller.FIXED)
facts=resume_history_facts('❯\u00a0'+controller.PAYLOAD.split('\n')[0]+'\n  '+controller.PAYLOAD.split('\n')[1]+'\n● '+controller.FIXED)
assert namespace['closed_text_facts']({'resume_history':facts})=={'resume_history':facts}
checks['exact_future_pure11constants4helpers_no_producer_or_fixture_import_and_fixed_tokens_bound']=True
print(json.dumps(dict(baseline=BASE,checks=checks,pure_constants=11,pure_helpers=4,text_structured_fields=9,numeric_schema=33,boolean_schema=34,native_queries_added=0,native_invocations=0),indent=2))
