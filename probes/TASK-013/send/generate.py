"""Freeze the committed SEND candidate, wheel, controller and route fixture."""
import base64,gzip,hashlib,json,subprocess,sys,zipfile
from pathlib import Path

root=Path.cwd().parent;folder=root/'probes/TASK-013/send';revision=sys.argv[1]
archive=subprocess.check_output(['git','-C',str(root),'archive',revision,'works','.github/workflows'])
wheel=root/'works/dist/git_harness-0.1.0-py3-none-any.whl';wheel_bytes=wheel.read_bytes()
with zipfile.ZipFile(wheel) as package:
    for name in package.namelist():
        if name.startswith('git_harness/') and name.endswith(('.py','.ts')):
            assert package.read(name)==subprocess.check_output(['git','-C',str(root),'show',revision+':works/src/'+name]),name
controller=(folder/'controller.py').read_text()
script='import base64,gzip,hashlib,io,tarfile\nfrom pathlib import Path\n'
script+='SOURCE_REVISION='+repr(revision)+'\nARCHIVE_SHA='+repr(hashlib.sha256(archive).hexdigest())+'\n'
script+='archive=gzip.decompress(base64.b64decode('+repr(base64.b64encode(gzip.compress(archive,mtime=0)).decode())+'))\nassert hashlib.sha256(archive).hexdigest()==ARCHIVE_SHA\n'
script+="with tarfile.open(fileobj=io.BytesIO(archive)) as source:source.extractall('/workspace',filter='data')\n"
script+='WHEEL_SHA='+repr(hashlib.sha256(wheel_bytes).hexdigest())+'\n'
script+='wheel=base64.b64decode('+repr(base64.b64encode(wheel_bytes).decode())+')\nassert hashlib.sha256(wheel).hexdigest()==WHEEL_SHA\n'
script+="Path('/tmp/git_harness-0.1.0-py3-none-any.whl').write_bytes(wheel)\n"
script+="Path('/tmp/send-controller.py').write_text("+repr(controller)+')\n'
script+="Path('/tmp/transition-fixture.ts').write_text("+repr((folder/'transition.ts').read_text())+')\n'
prefix=(root/'probes/TASK-013/core-witness/probe-body.py').read_text().split("  env['PYTHONPATH']")[0]
prefix=prefix.replace('from tests.support.offline_provider import offline_provider','from tests.support.offline_provider import offline_provider,Step,Handler')
hook=r''' original_chat=Handler._chat
 def controlled_chat(self,request,step,sequence):
  import time
  (out/'provider-count.json').write_text(json.dumps({'requests':len(self.server.requests)}))
  if request.get('tools') and 'SEND_IDLE' in json.dumps(request.get('messages',[])) and not (out/'provider-held').exists():
   (out/'provider-held').write_text('fixed local response held')
   deadline=time.monotonic()+20
   while not Path('/tmp/task013-release').exists() and time.monotonic()<deadline:time.sleep(.02)
   assert Path('/tmp/task013-release').exists(),'fixed response was not released'
  return original_chat(self,request,step,sequence)
 Handler._chat=controlled_chat
 with offline_provider(steps=(Step(text='SEND_FIXED_REPLY'),)*8) as provider:''' 
prefix=prefix.replace(' with offline_provider(steps=()) as provider:',hook)
script+=prefix.replace("'native_external_witness_check':True", "'installed_native_send':True")
script+=r'''
  import subprocess
  installed=Path('/tmp/task013-installed')
  subprocess.run(['uv','venv','--offline','--python','/workspace/works/.venv/bin/python',str(installed)],check=True,capture_output=True)
  subprocess.run(['uv','pip','install','--offline','--no-deps','--python',str(installed/'bin/python'),'/tmp/git_harness-0.1.0-py3-none-any.whl'],check=True,capture_output=True)
  sites=next((installed/'lib').glob('python*/site-packages'))
  cached=next(Path('/workspace/works/.venv/lib').glob('python*/site-packages'))
  (sites/'fixture-cached-dependencies.pth').write_text(str(cached)+'\n')
  report['wheel_sha256']=WHEEL_SHA
  result=invoke('native-send',[str(installed/'bin/python'),'-I','/tmp/send-controller.py',client],timeout=100)
  report['provider_requests']=len(provider.requests);report['provider_rejections']=provider.rejections;provider.assert_clean()
  assert 1 <= len(provider.requests) <= 8
  report['controller']=json.loads((out/'controller.json').read_text())
  assert result.returncode==0 and report['controller']['result']=='passed'
  assert not report['controller']['forced_tui'] and not report['controller']['forced_server']
  assert report['controller']['server_exit']==0
  from urllib.parse import urlsplit
  port=urlsplit(report['controller']['backend_url']).port
  trace=(out/'native-send.trace').read_text();assert '127.0.0.1' in trace and f'htons({port})' in trace
 report['result']='passed'
except Exception as exc:
 import traceback
 report['result']='failed';report['error']=repr(exc);report['traceback']=traceback.format_exc()
finally:(out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2));raise SystemExit(0 if report['result']=='passed' else 1)
'''
destination=root/'probes/TASK-013/native-send.py';destination.write_text(script)
print(json.dumps({'source_revision':revision,'archive_sha256':hashlib.sha256(archive).hexdigest(),'wheel_sha256':hashlib.sha256(wheel_bytes).hexdigest(),'controller_sha256':hashlib.sha256(controller.encode()).hexdigest(),'script_sha256':hashlib.sha256(script.encode()).hexdigest()}))
