"""Verify actual ancestor plugin discovery at two nested launch directories."""
import ast
from pathlib import Path
root=Path(__file__).parent
s=(root/'native-tui-recorder-offline.py').read_text()
s=s.replace('import hashlib,json,re,sys','import hashlib,json,re,sys,subprocess',1)
s=s.replace("if name=='fixed-run' else", "if name.startswith('fixed-run') else",1)
needle="  try:r=invoke('fixed-run',['--standalone','--prompt','TASK013_FIRST_SYNTHETIC_PROMPT'])"
addition="""  repository=workspace.work
  subprocess.run(['/usr/bin/git','init','--quiet',str(repository)],env=env,check=True)
  report['nested_cases']=[]
  try:
   for instance in ['1','2']:
    launch=repository/'agents/role'/instance;launch.mkdir(parents=True)
    assert not (launch/'.opencode').exists()
    workspace.work=launch
    r=invoke('fixed-run-'+instance,['--standalone','--prompt','TASK013_FIRST_SYNTHETIC_PROMPT'])
    state=json.loads((out/'tui-controller.json').read_text())
    assert r.returncode==0 and state['exit']==0 and not state['forced_kill']
    setup=[row for row in state['events'] if row['kind']=='setup'];assert len(setup)==1
    assert all(row['cwd']==str(launch) for row in state['events'])
    assert setup[0]['location']['directory']==str(launch)
    assert any(row['kind']=='cleanup-end' for row in state['events'])
    assert not (launch/'.opencode/plugins/git-harness/tui.ts').exists()
    report['nested_cases'].append({'launch':str(launch),'plugin_source':str(directory/'tui.ts'),'view':state})
    (out/('nested-'+instance+'-tui.json')).write_text(json.dumps(state,indent=2)+'\\n')
    (out/('nested-'+instance+'-tui.bin')).write_bytes((out/'tui-output.bin').read_bytes())
"""
assert needle in s;s=s.replace(needle,addition.rstrip(),1)
s=s.replace("trace=(out/'fixed-run.trace').read_text()", "trace=''.join((out/('fixed-run-'+i+'.trace')).read_text() for i in ['1','2'])")
for n in ast.walk(ast.parse(s)):
 if isinstance(n,ast.Constant) and isinstance(n.value,str) and 'pid,master=pty.fork()' in n.value:
  c=n.value.replace("return [json.loads(line) for line in path.read_bytes().splitlines(keepends=True) if line.endswith(b'\\n')]", "return [row for line in path.read_bytes().splitlines(keepends=True) if line.endswith(b'\\n') and (row:=json.loads(line))['pid']==pid]")
  assert c!=n.value
  s=s.replace(ast.get_source_segment(s,n),repr(c),1);break
else:raise RuntimeError('PTY missing')
ast.parse(s);(root/'native-nested-discovery.py').write_text(s)
