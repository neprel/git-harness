"""Select already accepted cycle on the existing Mac job; no fixture redesign."""
import ast
import copy
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0,str(Path.cwd()))
ROOT=Path.cwd().parent;BASE='53d976085d048f99b0bd572a516ec057d07289be'
def source(revision,path):return subprocess.check_output(['git','show',revision+':'+path],cwd=ROOT)
def dump(tree):return ast.dump(tree,include_attributes=False)
checks={}
path='.github/workflows/_native-acceptance.yml'
before=json.loads(source(BASE,path));after=json.loads((ROOT/path).read_text())
assert set(before['jobs'])==set(after['jobs'])=={'native-acceptance','macos-claude'}
assert before['jobs']['native-acceptance']==after['jobs']['native-acceptance']
mac=after['jobs']['macos-claude'];old=before['jobs']['macos-claude']
assert mac['name']=='macOS shared native history cycle' and mac['timeout-minutes']==50
assert mac['runs-on']==old['runs-on']=='macos-15-intel'
prep,run,artifact=mac['steps'][2:5]
assert prep['name']=='Prepare existing renderer and all five pinned clients'
assert prep['run']=='\n'.join(line for line in old['steps'][2]['run'].replace('--client claude','--client all').splitlines() if '/etc/hosts' not in line)
assert run['name']=='Run the existing shared cycle under private macOS confinement'
assert run['run']==old['steps'][3]['run'].replace('--client claude --suite acceptance','--client codex --suite cycle').replace('reports/macos-claude.json','reports/macos-cycle.json')
assert 'env' not in run and '--inside' not in run['run']
assert artifact['with']['name']=='macos-cycle-${{ github.run_attempt }}' and artifact['with']['path']=='works/reports/macos-cycle.json'
restored=copy.deepcopy(after);job=restored['jobs']['macos-claude']
for key in ('name','timeout-minutes'):job[key]=old[key]
for index in (2,3):
 for key in ('name','run'):job['steps'][index][key]=old['steps'][index][key]
job['steps'][3]['env']=old['steps'][3]['env']
for key in ('name','path'):job['steps'][4]['with'][key]=old['steps'][4]['with'][key]
assert restored==before
checks['whole_workflow_only_existing_Mac_job_cycle_selection_allpins_artifact50_and_remove_Claude_env_hosts']=True
checks['whole_Linux_allfive_and_cycle110_job_actions_conditions_permissions_matrix_defaults_exact']=True
path='works/scripts/run_native.py';before=ast.parse(source(BASE,path));after=ast.parse((ROOT/path).read_text())
class RetireSelector(ast.NodeTransformer):
 def visit_If(self,node):
  if "os.environ.get('PYTEST_ADDOPTS')" in ast.unparse(node.test):
   assert len(node.body)==1 and ast.unparse(node.body[0])=='workspace.environment[\'PYTEST_ADDOPTS\'] = \'-k "test_owned_core_ordinary"\''
   return None
  return self.generic_visit(node)
assert dump(RetireSelector().visit(before))==dump(after)
checks['whole_runner_only_retired_temporary_Claude_addopts_forwarding_no_other_behavior_change']=True
cycle_files=['cycle_provider.py','cycle_wire.json','test_cross_harness_cycle.py','cycle_protocol.py','cycle_profiles.py','cycle_controller.py']
for name in cycle_files:
 path='works/tests/native/'+name
 assert source('ea273172',path)==(ROOT/path).read_bytes(),path
assert source('ea273172','works/tests/support/acceptance.py')==(ROOT/'works/tests/support/acceptance.py').read_bytes()
checks['accepted_ea273_b6cdf_entire_cycle_fixtures_wire_protocol_provider_and_approved_timing_byte_exact']=True
paths=subprocess.check_output(['git','diff',BASE,'--name-only','--','works/src','works/tests/native','works/tests/support','works/scripts','.github','specs/current'],cwd=ROOT,text=True).splitlines()
assert sorted(paths)==['.github/workflows/_native-acceptance.yml','works/scripts/run_native.py'],paths
checks['entire_runtime_all_provisioners_pins_component_cases_helpers_profiles_and_specs_byte_exact']=True
from tests.support.acceptance import cycle_timing,integration_nodes
from tests.support.workspace import Workspace
from tests.support.provisioning import CLIENTS
node=integration_nodes()[1]
assert node=='tests/native/test_cross_harness_cycle.py::test_one_core_cycle_loads_context_and_appends_at_each_switch'
assert cycle_timing()['controller']==1362 and cycle_timing()['capsule']==1427 and cycle_timing()['runner']==1542
checks['existing_one_cycle_node_finite_1362_1427_1542_and_five_pin_provisioning_interface_preserved']=True
print(json.dumps(dict(baseline=BASE,checks=checks,cycle_node=node,Mac_job_minutes=50,Linux_job_minutes=110,provision_clients=[*CLIENTS,'antigravity'],native_invocations=0,new_workflow_jobs=0,new_input_queries=0,runtime_unchanged=True),indent=2))
