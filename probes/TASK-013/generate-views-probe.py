import ast
from pathlib import Path
root=Path(__file__).parent
controller=(root/'pty-tui-controller.py').read_text()
controller=controller.replace("return [json.loads(line) for line in path.read_bytes().splitlines(keepends=True) if line.endswith(b'\\n')]", "return [row for line in path.read_bytes().splitlines(keepends=True) if line.endswith(b'\\n') and (row:=json.loads(line))['pid']==pid]",1)
needle="completed=bool(routes and any(r['kind']=='succeeded' and r['sessionID']==routes[-1] for r in events))"
assert needle in controller;controller=controller.replace(needle,"completed=bool(routes) if '--session' in args and '--prompt' not in args else bool(routes and any(r['kind']=='succeeded' and r['sessionID']==routes[-1] for r in events))",1)
(root/'pty-views-controller.py').write_text(controller)
s=(root/'native-tui-recorder-offline.py').read_text();tree=ast.parse(s)
for node in ast.walk(tree):
 if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and node.func.attr=='write_text' and node.args and isinstance(node.args[0],ast.Constant) and isinstance(node.args[0].value,str) and 'pid,master=pty.fork()' in node.args[0].value:
  s=s.replace(ast.get_source_segment(s,node.args[0]),repr(controller),1);break
else:raise RuntimeError('controller absent')
needle=" root=Path('/tmp/task013');"
s=s.replace(needle," Path('/tmp/server-views-controller.py').write_text("+repr((root/'server-views-controller.py').read_text())+")\n"+needle,1)
s=s.replace("[sys.executable,'/tmp/pty-tui-controller.py',client,*args] if name=='fixed-run'", "[sys.executable,'/tmp/server-views-controller.py',client] if name=='fixed-run'",1)
s=s.replace("report['native_tui']=json.loads((out/'tui-controller.json').read_text())\n  assert report['native_tui']['exit']==0 and not report['native_tui']['forced_kill']\n  assert any(event['kind']=='cleanup-end' for event in report['native_tui']['events'])", "report['server_views']=json.loads((out/'server-views.json').read_text())\n  assert report['server_views']['result']=='passed' and not report['server_views']['force_server_termination']",1)
needle="  config=workspace.work/'opencode.json'"
s=s.replace(needle,"""  from tests.support.offline_provider import Handler
  original_chat=Handler._chat
  def counted_chat(self,request,step,sequence):
   (out/'provider-count.json').write_text(json.dumps({'requests':len(self.server.requests)}))
   return original_chat(self,request,step,sequence)
  Handler._chat=counted_chat
  (out/'provider-count.json').write_text(json.dumps({'requests':0}))
"""+needle,1)
s=s.replace('timeout=40)','timeout=95)',1)
ast.parse(s);(root/'native-server-views.py').write_text(s)
