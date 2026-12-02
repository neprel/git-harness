import ast,json,subprocess,tempfile,os,stat
from pathlib import Path
repo=Path('/Users/neprel/W/Dev/N/git-harness')
source=subprocess.check_output(['git','show','aeb4efc5:probes/TASK-018/hosted-2e/run_remaining_two.py'],cwd=repo,text=True)
tree=ast.parse(source)
program=next(n.value.value for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='program' for t in n.targets))
loop=next(n for n in tree.body if isinstance(n,ast.For));block=next(n for n in loop.body if isinstance(n,ast.Try))
copy=next(n for n in block.body if isinstance(n,ast.If))
copy_code=compile(ast.Module(body=[copy],type_ignores=[]),'exact-private-copy','exec')
image='sha256:07a5358cc7db38b98ca880c7e2d4451b47d40068e94528af94ecc1e49026f58a'
before=set(subprocess.check_output(['docker','ps','-aq','--no-trunc']).splitlines());results=[]
for client in ['claude','antigravity']:
 wrapper='''import sys,subprocess,json
from pathlib import Path
sys.path.insert(0,'/workspace/works')
client=CLIENT
text='CONTROLLED_PRIVATE_UI_ONLY'
def fake_pytest(argv):
 Path('/tmp/native-junit.xml').write_text('<testsuites><testsuite><testcase><failure/></testcase></testsuite></testsuites>')
 root=Path('/tmp/native-tests/case');root.mkdir(parents=True)
 if client=='claude':
  p=root/'claude-evidence/owned-screens.jsonl';p.parent.mkdir();p.write_text(json.dumps({'text':text})+'\\n')
 else:
  p=root/'antigravity-delivery/observations/last-screen.txt';p.parent.mkdir(parents=True);p.write_text(text)
 return 1
subprocess.call=fake_pytest
sys.argv=['fixture',client,'[]']
exec(PROGRAM)
'''.replace('CLIENT',repr(client)).replace('PROGRAM',repr(program))
 container=subprocess.check_output(['docker','create','--network','none','--cap-drop','ALL','--workdir','/workspace/works','--entrypoint','/usr/local/bin/python',image,'-I','-S','-c',wrapper],text=True).strip()
 try:
  run=subprocess.run(['docker','start','--attach',container],capture_output=True,text=True,timeout=15)
  assert run.returncode==1,run.stderr
  with tempfile.TemporaryDirectory(prefix='task018-review-private-control-') as td:
   root=Path(td);record={'inner_exit':1}
   exec(copy_code,{'record':record,'private_root':root,'client':client,'container':container,'subprocess':subprocess})
   output=root/(client+'-screen.txt')
   assert output.read_text()=='CONTROLLED_PRIVATE_UI_ONLY'
   assert stat.S_IMODE(root.stat().st_mode)==0o700 and stat.S_IMODE(output.stat().st_mode)==0o600
   safe=root/'report.json';subprocess.run(['docker','cp',container+':/tmp/failed-diagnostic.json',str(safe)],check=True,capture_output=True)
   assert 'CONTROLLED_PRIVATE_UI_ONLY' not in safe.read_text()
   results.append({'client':client,'screen_bytes':record['private_screen_bytes'],'directory_mode':'0700','file_mode':'0600','safe_report_excludes_screen':True,'native_invocations':0})
 finally:subprocess.run(['docker','rm','--force',container],check=True,capture_output=True)
assert before==set(subprocess.check_output(['docker','ps','-aq','--no-trunc']).splitlines())
Path('/tmp/task018-review-two-private.json').write_text(json.dumps({'controls':results,'original_inventory_restored':True},indent=2)+'\n')
print('two exact inner-extraction/host-copy Python-only controls PASS; privacy bounds/permissions/safe-summary/inventory verified')
