"""Ordinary Core boundary controls; all native data is synthetic."""
import json
from pathlib import Path
import pytest
from git_harness import launch
from git_harness.errors import GitHarnessError
from git_harness.harnesses.base import LaunchPlan
from git_harness.history import HistoryStore,PortableEvent,Provenance,EventKind,MessageContent,Role
from git_harness.session import Target,NativeSession,register
from tests.support.history_harness import HistoryHarness

FACTS=[]
def setup(workspace):
 target=Target(workspace.work/'agent.json',workspace.work)
 a,b=[HistoryHarness(n,workspace.root/'native') for n in ['alpha','beta']]
 event=PortableEvent('source',Provenance('fixture','source',0),EventKind.MESSAGE,MessageContent('controlled prior context'),Role.USER)
 a.create('A',(event,));register(target,NativeSession('alpha','A',target.launch_directory),a,1)
 for adapter in [a,b]:adapter.launch=lambda req:LaunchPlan(('controlled-native-plan',),req.launch_directory,req.environment)
 return target,a,b

def test_preview_describes_automatic_transfer_without_enabling(workspace):
 target,a,b=setup(workspace);store=HistoryStore(target);adapters={'alpha':a,'beta':b}
 _,preview=launch.prepare(target,store,adapters,{},'beta',2,preview=True,warning=lambda _:None)
 no_files=not store.index_path.exists() and not a.writes and not b.writes
 _,actual=launch.prepare(target,store,adapters,{},'beta',2,preview=False,warning=lambda _:None)
 FACTS.append({'case':'no-index cross-harness preview','preview_migration':preview.migration,'actual_migration':actual.migration,'preview_readonly':no_files,'actual_revision':actual.revision,'materialized_sessions':len(b.writes)})
 assert no_files and (not b.writes or preview.migration),'preview omits the default automatic transfer'

def test_final_fresh_plan_cannot_discard_newly_checkpointed_source(workspace):
 target,a,b=setup(workspace);store=HistoryStore(target);calls=[]
 def changing(req):
  calls.append(True)
  return LaunchPlan(('controlled-native-plan',),req.launch_directory,req.environment,fresh_session=len(calls)>1)
 a.launch=changing
 try:
  _,prepared=launch.prepare(target,store,{'alpha':a}, {},None,2,preview=False,warning=lambda _:None)
 except GitHarnessError as error:
  FACTS.append({'case':'second fresh decision','refused':True,'code':error.code});return
 snapshot=store.snapshot()
 FACTS.append({'case':'second fresh decision','refused':False,'launch_calls':len(calls),'fresh_plan':prepared.plan.fresh_session,'returned_session':prepared.session_id,'canonical_events':len(snapshot.events),'known_source':snapshot.source is not None})
 pytest.fail('Core accepted fresh launch after synchronization established known conversation')

def teardown_module():Path(__file__).with_name('counterexample-facts.json').write_text(json.dumps(FACTS,indent=2)+'\n')
