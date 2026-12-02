"""Synthetic existing output-only tmux renderer; no coding client/model."""
import hashlib,json,subprocess
from pathlib import Path
image='sha256:ddb40b77d46e11b4bdfd255b71c33dfd57f43797c444108ddf9ac812fcd15fe0'
repo=Path('/Users/neprel/W/Dev/N/git-harness')
expected=hashlib.sha256(subprocess.check_output(['git','show','6ed48401:works/tests/native/claude/channel_controller.py'],cwd=repo)).hexdigest()
program='''import hashlib,json,os,sys,tempfile,time
from pathlib import Path
sys.path.insert(0,'/workspace/works')
from tests.native.claude.channel_controller import Renderer,plain
from tests.native.claude.channel_fixture import FIXED
from tests.support.workspace import Workspace
assert hashlib.sha256(Path('/workspace/works/tests/native/claude/channel_controller.py').read_bytes()).hexdigest()==EXPECTED
with tempfile.TemporaryDirectory(prefix='reply-render-control-') as temporary:
 workspace=Workspace(Path(temporary)/'workspace');environment={**workspace.environment,'PATH':'/usr/local/bin:/usr/bin:/bin','TERM':'xterm-256color'}
 renderer=Renderer(environment);directory=Path(renderer.temporary.name)
 try:
  raw=b'\\x1b[2J\\x1b[H'+FIXED[:-1].encode()+b'\\r\\x1b[26C'+FIXED[-1:].encode()
  assert FIXED not in plain(raw)
  renderer.feed(raw);end=time.monotonic()+2
  while FIXED not in renderer.capture():
   assert time.monotonic()<end
   time.sleep(0.01)
  renderer.feed(b'\\x1b[2J\\x1b[Hno fixed reply')
  end=time.monotonic()+2
  while FIXED in renderer.capture():
   assert time.monotonic()<end
   time.sleep(0.01)
  assert FIXED in plain(FIXED.encode()+b'\\x1b[2J\\x1b[Hno fixed reply')
 finally:renderer.close()
 assert not directory.exists()
print(json.dumps({'native_invocations':0,'renderer_source_exact_6ed':True,'split_raw_contiguous_match':False,'split_raw_current_rendered_match':True,'stale_raw_match_current_rendered_absent':True,'owned_renderer_directory_removed':True,'raw_frame_exported':False}))
'''.replace('EXPECTED',repr(expected))
container=subprocess.check_output(['docker','create','--init','--network','none','--cap-drop','ALL','--entrypoint','/workspace/works/.venv/bin/python',image,'-I','-B','-c',program],text=True).strip()
try:
 result=subprocess.run(['docker','start','--attach',container],capture_output=True,text=True,timeout=15)
 assert result.returncode==0,result.stderr
 value=json.loads(result.stdout)
finally:
 subprocess.run(['docker','rm','--force',container],capture_output=True,check=True)
 absent=subprocess.run(['docker','inspect',container],capture_output=True,text=True)
 assert absent.returncode==1 and 'no such object' in absent.stderr.lower()
value.update(image=image,container_absence_verified=True)
Path('/tmp/review-6ed-renderer-control.json').write_text(json.dumps(value,indent=2)+'\n')
print(json.dumps(value))
