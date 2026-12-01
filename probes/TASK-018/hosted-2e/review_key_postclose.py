import ast,json,subprocess
from pathlib import Path
repo=Path('/Users/neprel/W/Dev/N/git-harness')
src=subprocess.check_output(['git','show','da94a1e2:works/tests/native/antigravity/controller.py'],cwd=repo,text=True)
tree=ast.parse(src);main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
assign=next(n for n in ast.walk(main) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Subscript) and isinstance(t.value,ast.Name) and t.value.id=='report' and isinstance(t.slice,ast.Constant) and t.slice.value=='actor' for t in n.targets))
statement=ast.unparse(assign)
program='''import sys,json,tempfile
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,'/workspace/works')
from tests.native.antigravity.controller import Actor
from tests.native.claude.channel_controller import Renderer
with tempfile.TemporaryDirectory(prefix='review-postclose-') as td:
 renderer=Renderer({'PATH':'/usr/bin:/bin','TERM':'xterm-256color','HOME':td})
 actor=SimpleNamespace(view=SimpleNamespace(status=0,renderer=renderer,pid=123,birth=1.0,close=lambda:renderer.close() or False),exit_requested=True,exit_confirmed=True,reply_sources={},sid='controlled',actions=[],submission={},stops=lambda:[])
 Actor.close_normally(actor,0)
 report={'result':'failed','error_type':'OriginalPostExitCheck'}
 try:exec(STATEMENT,{'actor':actor,'report':report,'events':lambda a:[]})
 except RuntimeError:raise AssertionError('D2 not closed')
 else:observed='original postexit error retained with observer cursor available'
 assert report['error_type']=='OriginalPostExitCheck' and 'actor' in report
 assert actor.view.close() is False
 print(json.dumps({'exact_source':'da94a1e2','after_normal_close':True,'failure_finally_result':observed,'native_invocations':0}))
'''.replace('STATEMENT',repr(statement))
image='sha256:3feae9c507d640710a2f70e1ba246a50049e3cebfc69bde2387677a2a69acb33'
before=set(subprocess.check_output(['docker','ps','-aq','--no-trunc']).splitlines())
c=subprocess.check_output(['docker','create','--network','none','--cap-drop','ALL','--entrypoint','/workspace/works/.venv/bin/python',image,'-I','-c',program],text=True).strip()
try:
 run=subprocess.run(['docker','start','--attach',c],capture_output=True,text=True,timeout=15)
 assert run.returncode==0,run.stderr
 v=json.loads(run.stdout);Path('/tmp/task018-review-key-postclose.json').write_text(json.dumps(v,indent=2)+'\n');print(json.dumps(v))
finally:
 subprocess.run(['docker','rm','--force',c],check=True,capture_output=True)
 assert before==set(subprocess.check_output(['docker','ps','-aq','--no-trunc']).splitlines())
