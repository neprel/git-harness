import ast
from pathlib import Path
root=Path(__file__).parent
s=(root/'native-phases295.py').read_text();tree=ast.parse(s)
for node in ast.walk(tree):
 if isinstance(node,ast.Constant) and isinstance(node.value,str) and 'payload=json.load(sys.stdin)' in node.value:
  original=ast.get_source_segment(s,node);hook=node.value;break
else:raise RuntimeError('hook source absent')
child="""import json,os,time
from pathlib import Path
p=Path('/proc/self/stat').read_text().rsplit(')',1)[1].split()
Path('/evidence/timeout-grandchild.json').write_text(json.dumps({'pid':os.getpid(),'ppid':os.getppid(),'pgid':os.getpgrp(),'start_ticks':p[19],'monotonic_ns':time.monotonic_ns()}))
time.sleep(8)
Path('/evidence/late-grandchild-marker').write_text('late callback descendant ran')
"""
hook+='''if payload.get('hook_event_name')=='SessionEnd' and payload.get('reason')=='clear':
 import subprocess
 Path('/evidence/timeout-parent.json').write_text(json.dumps({'pid':os.getpid(),'pgid':os.getpgrp(),'monotonic_ns':time.monotonic_ns()}))
 subprocess.Popen([sys.executable,'-c',CHILD])
 time.sleep(8)
 Path('/evidence/late-parent-marker').write_text('late callback parent ran')
'''.replace('CHILD',repr(child))
s=s.replace(original,repr(hook),1)
s=s.replace('timeout=40)','timeout=60)',1)
# Native clear adds one actual three-second hook timeout; extend only observer budget.
tree=ast.parse(s)
for node in ast.walk(tree):
 if isinstance(node,ast.Constant) and isinstance(node.value,str) and 'pid,master=pty.fork()' in node.value:
  original=ast.get_source_segment(s,node);controller=node.value.replace('time.monotonic()-started<35','time.monotonic()-started<45',1)
  s=s.replace(original,repr(controller),1);break
needle=" report['result']='passed'"
assert needle in s
s=s.replace(needle,""" parent=json.loads((output/'timeout-parent.json').read_text())
 child=json.loads((output/'timeout-grandchild.json').read_text())
 report['end_timeout']={'configured_seconds':3,'delayed_seconds':8,'parent':parent,'grandchild':child,'late_parent':(output/'late-parent-marker').exists(),'late_grandchild':(output/'late-grandchild-marker').exists()}
 child_path=Path('/proc')/str(child['pid'])/'stat'
 try:
  child_state=child_path.read_text().rsplit(')',1)[1].split()
  report['end_timeout']['same_grandchild_live']=child_state[19]==child['start_ticks'] and child_state[0] not in {'Z','X','x'}
 except FileNotFoundError:report['end_timeout']['same_grandchild_live']=False
 assert not report['end_timeout']['late_parent'] and not report['end_timeout']['late_grandchild'] and not report['end_timeout']['same_grandchild_live']
"""+needle,1)
ast.parse(s);(root/'native-end-timeout295.py').write_text(s)
