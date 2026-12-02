from pathlib import Path
import ast
root=Path(__file__).parent;s=(root/'native-tui-recorder-offline.py').read_text();tree=ast.parse(s)
for n in ast.walk(tree):
 if isinstance(n,ast.Constant) and isinstance(n.value,str) and 'pid,master=pty.fork()' in n.value:
  s=s.replace(ast.get_source_segment(s,n),repr((root/'pty-phases3-controller.py').read_text()),1);break
else:raise RuntimeError('controller absent')
tree=ast.parse(s)
for n in ast.walk(tree):
 if isinstance(n,ast.Constant) and isinstance(n.value,str) and 'Plugin.define' in n.value:
  s=s.replace(ast.get_source_segment(s,n),repr((root/'recorder-phases3-tui.ts').read_text()),1);break
else:raise RuntimeError('plugin absent')
s=s.replace('timeout=40)','timeout=60)',1)
needle="  assert any(event['kind']=='cleanup-end' for event in report['native_tui']['events'])"
assert needle in s
s=s.replace(needle,needle+"""
  starts=[e['activation'] for e in report['native_tui']['events'] if e['kind']=='activation-start']
  assert len(starts)==3 and starts[0]['sessionID']==starts[2]['sessionID']!=starts[1]['sessionID']
  assert len({x['token'] for x in starts})==3
  delayed=[e for e in report['native_tui']['events'] if e['kind']=='delayed-old-end']
  assert any(e['expected']==starts[0] and e['current']==starts[2] for e in delayed)
  report['route_aba_with_frozen_old_callback_observed']=True
""",1)
ast.parse(s);(root/'native-phases3.py').write_text(s)
