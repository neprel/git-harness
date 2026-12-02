import ast,json,subprocess,tempfile
from pathlib import Path
repo=Path('/Users/neprel/W/Dev/N/git-harness')
source=subprocess.check_output(['git','show','56264166:probes/TASK-018/hosted-2e/run_failed_diagnostics.py'],cwd=repo,text=True)
module=ast.parse(source)
loop=next(n for n in module.body if isinstance(n,ast.For))
block=next(n for n in loop.body if isinstance(n,ast.Try))
code=compile(ast.Module(body=block.finalbody,type_ignores=[]),'exact-diagnostic-finally','exec')
image='sha256:456eb1babf2577227e4779597935fa1102e8498b77fede347c287be09ec26e6a'
before=set(subprocess.check_output(['docker','ps','-aq','--no-trunc']).splitlines())
container=subprocess.check_output(['docker','create','--network','none','--cap-drop','ALL','--entrypoint','/usr/local/bin/python',image,'-I','-S','-c',"from pathlib import Path;Path('/tmp/failed-diagnostic.json').write_text('{')"],text=True).strip()
try:
 subprocess.run(['docker','start','--attach',container],check=True,capture_output=True)
 with tempfile.TemporaryDirectory(prefix='task018-review-diag-cleanup-') as td:
  scope={'container':container,'subprocess':subprocess,'tempfile':tempfile,'Path':Path,'json':json,'record':{},'results':[],'client':'python-control','probe':Path(td)}
  try:exec(code,scope)
  except json.JSONDecodeError:failure='JSONDecodeError'
  else:raise AssertionError('expected parse failure')
  retained=subprocess.run(['docker','inspect',container],capture_output=True).returncode==0
  assert retained
  print(json.dumps({'exact_source':'56264166','report_parse':failure,'container_retained_before_reviewer_cleanup':retained,'native_invocations':0}))
finally:
 subprocess.run(['docker','rm','--force',container],check=True,capture_output=True)
 after=set(subprocess.check_output(['docker','ps','-aq','--no-trunc']).splitlines())
 assert after==before
 print('reviewer exact owned container removed; original inventory restored')
