import ast
from pathlib import Path
r=Path(__file__).parent;s=(r/'native-admission-exact.py').read_text();tree=ast.parse(s)
node=next(n for n in tree.body if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call) and isinstance(n.value.func,ast.Attribute) and n.value.func.attr=='write_text')
controller=ast.literal_eval(node.value.args[0])
controller=controller.replace("report={'pid':pid,", "case=os.environ['TASK014_CASE'];expected=os.environ['TASK014_EXPECT_EXTENSION']=='1';ready_since=None\nreport={'case':case,'expected_extension':expected,'cwd':os.getcwd(),'pid':pid,")
controller=controller.replace("trust_at=now", "trust_at=now").replace("assert b'/tmp/task014/work' in transcript", "assert os.getcwd().encode() in transcript")
a=controller.index('  if typed is None:\n');b=controller.index('  if select.select',a)
controller=controller[:a]+'''  plain=re.sub(r'\\x1b\\[[0-?]*[ -/]*[@-~]','',transcript.decode(errors='replace'))
  if 'pi v0.80.6' in plain and os.getcwd() in plain and (trust_at is None or trust_done):
   ready_since=ready_since or now
  if typed is None and stage=='first' and ready_since is not None and now-ready_since>=5:
   assert bool(starts)==expected
   own_birth=Path(f'/proc/{pid}/stat').read_text().rsplit(') ',1)[1].split()[19]
   if expected:
    assert len(starts)==1 and starts[0]['birth']==own_birth
   report['native_birth']=own_birth
   report['startup_ready_observation_seconds']=now-ready_since
   issue('/quit');stage='quit'
'''+controller[b:]
controller=controller.replace("(out/'tui-output.bin')", "(out/(case+'-tui-output.bin'))").replace("(out/'tui-controller.json')", "(out/(case+'-tui-controller.json'))")
(r/'pty-discovery-controller.py').write_text(controller)
lines=s.splitlines(keepends=True);s=''.join(lines[:node.lineno-1])+"Path('/tmp/pty-controller.py').write_text("+repr(controller)+")\n"+''.join(lines[node.end_lineno:])
a=s.index('from tests.support.offline_provider import Handler');b=s.index('from tests.support.native_isolation import',a);s=s[:a]+s[b:]
s=s.replace('current-instance void-return admission counterexample only; no receipt/authority acceptance','two nested directories default-vs-explicit extension discovery only; no authority/admission')
s=s.replace('def invoke(name,args):','def invoke(name,args,cwd):')
s=s.replace("if name=='fixed-print'", "if name.startswith('discovery-')")
s=s.replace('cwd=workspace.work,trace=', 'cwd=cwd,trace=')
a=s.index(" version=invoke('version'");b=s.index(' with offline_provider(',a);s=s[:a]+s[b:]
a=s.index("  (directory/'git-harness.ts').write_text(");b=s.index(" report['result']='passed'",a)
s=s[:a]+'''  extension=directory/'git-harness.ts'
  extension.write_text(EXTENSION_SOURCE)
  extension_hash=hashlib.sha256(extension.read_bytes()).hexdigest()
  report['extension_path']=str(extension);report['extension_sha256']=extension_hash
  env.update(TERM='xterm-256color',COLORTERM='truecolor')
  report['discovery_cases']=[]
  try:
   for role,instance in [('developer','1'),('reviewer','2')]:
    launch=workspace.work/'agents'/role/instance;launch.mkdir(parents=True)
    assert not (launch/'.pi').exists()
    for explicit in ([True] if role=='developer' else [False,True]):
     name='discovery-'+role+'-'+instance+('-explicit' if explicit else '-default')
     env['TASK014_CASE']=name;env['TASK014_EXPECT_EXTENSION']='1' if explicit else '0'
     args=['--offline','--provider','fixture','--model','test']+(['-e',str(extension)] if explicit else [])
     result=invoke(name,args,launch);assert result.returncode==0
     state=json.loads((out/(name+'-tui-controller.json')).read_text())
     assert state['exit']==0 and not state['forced_kill'] and state['startup_ready_observation_seconds']>=5
     rows=state['events']
     if explicit:
      assert [row['kind'] for row in rows]==['factory','start','shutdown']
      assert all(row['cwd']==str(launch) and row['loadedPath']==str(extension) and row['sourceSha256']==extension_hash and row['birth']==state['native_birth'] for row in rows)
      assert rows[1]['contextCwd']==str(launch) and rows[1]['reason']=='startup' and rows[2]['reason']=='quit'
     else:assert not rows
     assert not (launch/'.pi').exists()
     report['discovery_cases'].append(state)
  finally:
   (out/'provider-requests.json').write_text(json.dumps(provider.requests,indent=2)+'\\n')
   report['provider_requests']=len(provider.requests);report['provider_rejections']=provider.rejections;provider.assert_clean()
  assert len(report['discovery_cases'])==3 and len(provider.requests)==0
'''+s[b:]
s=s.replace('  extension=directory/', '  EXTENSION_SOURCE='+repr((r/'recorder-discovery.ts').read_text())+'\n  extension=directory/',1)
(r/'native-discovery-remaining-exact.py').write_text(s)
