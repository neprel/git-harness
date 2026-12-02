import ast
from pathlib import Path
r=Path(__file__).parent
s=(r/'native-reload-diagnostic-exact.py').read_text()
tree=ast.parse(s)
controller=next(ast.literal_eval(n.value.args[0]) for n in tree.body if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Attribute) and n.value.func.attr=='write_text')
a=controller.index("  if typed is None:\n");b=controller.index("  if select.select",a)
controller=controller[:a]+'''  if typed is None:
   returned=[r for r in rows if r['kind']=='send-return']
   if stage=='first' and returned and any(r['kind']=='input-held' for r in rows):
    assert returned[0]['returnUndefined'] and not returned[0]['pending'] and not returned[0]['idle']
    assert not any(r['kind']=='agent-end' for r in rows)
    assert json.loads((out/'provider-count.json').read_text())==1
    Path('/tmp/task014-input-release').write_text('release own normal input hook')
    stage='pending'
   elif stage=='pending' and any(r['kind']=='pending-observed' for r in rows):
    assert json.loads((out/'provider-count.json').read_text())==1
    Path('/tmp/task014-main-release').write_text('release own fixed provider')
    stage='completed'
   elif stage=='completed' and ready(any(r['kind']=='agent-end' for r in rows) and json.loads((out/'provider-count.json').read_text())==2):
    issue('/quit');stage='quit'
'''+controller[b:]
controller=controller.replace('start<70','start<55')
(r/'pty-admission-controller.py').write_text(controller)
# Replace exact embedded controller and extension through AST positions.
lines=s.splitlines(keepends=True)
node=next(n for n in tree.body if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Attribute) and n.value.func.attr=='write_text')
s=''.join(lines[:node.lineno-1])+"Path('/tmp/pty-controller.py').write_text("+repr(controller)+")\n"+''.join(lines[node.end_lineno:])
a=s.index("  (directory/'git-harness.ts').write_text(");b=s.index("  env.update(",a)
s=s[:a]+"  (directory/'git-harness.ts').write_text("+repr((r/'recorder-admission.ts').read_text())+")\n"+s[b:]
a=s.index("  starts=[r for r in state['events']");b=s.index(" report['result']='passed'",a)
s=s[:a]+'''  rows=state['events'];returned=[r for r in rows if r['kind']=='send-return']
  assert len(returned)==1 and returned[0]['returnUndefined'] and not returned[0]['pending']
  assert returned[0]['status']=='uncertain' and not returned[0]['idle']
  assert len([r for r in rows if r['kind']=='input-held'])==1
  assert next(r for r in rows if r['kind']=='input-held')['source']=='extension'
  assert any(r['kind']=='pending-observed' for r in rows)
  assert not any(r['kind']=='unexpected-command' for r in rows)
  assert any(r['kind']=='shutdown' and r['reason']=='quit' for r in rows)
  assert len(provider.requests)==2
  assert '/gh-should-not-execute TASK014_QUEUED_FOLLOWUP' in json.dumps(provider.requests[1])
  assert 'TASK014_FIRST_SYNTHETIC_PROMPT' in json.dumps(provider.requests[0])
  trace=(out/'fixed-print.trace').read_text();assert f'htons({provider.server_port})' in trace
  report['void_return_before_actual_queue_confirmed']=True
  report['fixture_followup_and_literal_command_verified']=True
'''+s[b:]
needle='from tests.support.native_isolation import'
inject='''from tests.support.offline_provider import Handler
import time
original_chat=Handler._chat
def held_chat(self,request,step,sequence):
 Path('/evidence/provider-count.json').write_text(json.dumps(len(self.server.requests)))
 if sequence==1:
  Path('/evidence/provider-held').write_text('own fixed provider holding first turn')
  deadline=time.monotonic()+30
  while not Path('/tmp/task014-main-release').exists() and time.monotonic()<deadline:time.sleep(.02)
  assert Path('/tmp/task014-main-release').exists(),'provider hold timeout'
 return original_chat(self,request,step,sequence)
Handler._chat=held_chat
'''
s=s.replace(needle,inject+needle,1)
s=s.replace("'negative reload diagnostic only; no lifecycle acceptance/authority/admission support'","'current-instance void-return admission counterexample only; no receipt/authority acceptance'")
(r/'native-admission.py').write_text(s)
