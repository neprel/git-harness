"""Freeze the installed two explicit registration observations; reuse existing mock setup."""
import base64,gzip,hashlib,json,subprocess,sys,zipfile
from pathlib import Path
root=Path.cwd().parent;folder=root/'probes/TASK-011';revision=sys.argv[1]
archive=subprocess.check_output(['git','-C',str(root),'archive',revision,'works','.github/workflows'])
wheel=(root/'works/dist/git_harness-0.1.0-py3-none-any.whl').read_bytes()
with zipfile.ZipFile(root/'works/dist/git_harness-0.1.0-py3-none-any.whl') as z:
 files=[n for n in z.namelist() if n.startswith('git_harness/') and n.endswith(('.py','.ts'))]
 assert len(files)==67
 for n in files:assert z.read(n)==subprocess.check_output(['git','-C',str(root),'show',revision+':works/src/'+n])
controller=(folder/'registration-native-controller.py').read_text();compile(controller,'registration-native-controller.py','exec')
hook=(folder/'registration-native-recorder.py').read_text();compile(hook,'registration-native-recorder.py','exec')
script='import base64,gzip,hashlib,io,json,tarfile\nfrom pathlib import Path\n'
script+='SOURCE_REVISION='+repr(revision)+'\nARCHIVE_SHA='+repr(hashlib.sha256(archive).hexdigest())+'\nWHEEL_SHA='+repr(hashlib.sha256(wheel).hexdigest())+'\n'
script+='archive=gzip.decompress(base64.b64decode('+repr(base64.b64encode(gzip.compress(archive,mtime=0)).decode())+'))\nassert hashlib.sha256(archive).hexdigest()==ARCHIVE_SHA\n'
script+="with tarfile.open(fileobj=io.BytesIO(archive)) as source:source.extractall('/workspace',filter='data')\n"
script+='wheel=base64.b64decode('+repr(base64.b64encode(wheel).decode())+')\nassert hashlib.sha256(wheel).hexdigest()==WHEEL_SHA\n'
script+="Path('/tmp/git_harness-0.1.0-py3-none-any.whl').write_bytes(wheel)\n"
script+="Path('/tmp/registration-native-controller.py').write_text("+repr(controller)+')\n'
script+="Path('/tmp/registration-native-recorder.py').write_text("+repr(hook)+')\n'
script+=r'''
import os,subprocess,sys,tempfile,threading
from dataclasses import replace
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
sys.path[:0]=['/workspace/works','/workspace/works/src']
from tests.support.native_isolation import enable_loopback,verify_isolation,verify_audit,run_audited_client
from tests.support.offline_provider import offline_provider,Step,Handler
from tests.support.workspace import Workspace
out=Path('/evidence');out.mkdir()
report={'source_revision':SOURCE_REVISION,'archive_sha256':ARCHIVE_SHA,'wheel_sha256':WHEEL_SHA,'audited_root_invocations':0}
proxy=None;proxy_thread=None;proxy_requests=[]
try:
 enable_loopback();report['isolation']=verify_isolation()
 foundation=Path('/workspace/works/tests/support/native_isolation.py')
 report['foundation_sha256']=hashlib.sha256(foundation.read_bytes()).hexdigest()
 assert report['foundation_sha256']=='60a77e203763d8c0f146de6e15a6455f2d2f5c72d1ae30e20bd3691a28b22950'
 manifest=json.loads(Path('/opt/native/manifest.json').read_text());pin=manifest['clients']['codex'];client=pin['executable']
 assert pin['version']=='0.165.0' and pin['sha256']=='b32ece31af06440da980b733fb8fefdd1f193439595fda84096f1caaceec543f'
 assert hashlib.sha256(Path(client).read_bytes()).hexdigest()==pin['sha256']
 assert pin['lock_sha256']==hashlib.sha256(Path('/workspace/works/tests/native/locks/codex.json').read_bytes()).hexdigest()=='ee7293355674d1fb886f0603fe4da05fb7b3ddb33dc7b265d083ed8f06f067f2'
 report['client']={k:pin[k] for k in ['version','sha256','lock_sha256']}
 node=manifest['node'];assert node['version']=='22.19.0'
 assert hashlib.sha256((Path(node['directory'])/'bin/node').read_bytes()).hexdigest()==node['sha256']=='79e8b4bcffeb26e6062a162c80125ea725ad1500f72c97f134a453ec557be32f'
 root=Path('/tmp/task011-api');root.mkdir();workspace=Workspace(root);env=workspace.environment
 env.update(PATH=node['directory']+'/bin:/usr/local/bin:/usr/bin:/bin',FIXTURE_API_KEY='local-dummy',TERM='xterm-256color',GIT_HARNESS_DIR='unused-configured',GIT_HARNESS_FILE='unused-agent.json')
 report['audit_control']=verify_audit(environment=env,cwd=workspace.work,strace='/usr/bin/strace')
 installed=Path('/tmp/task011-installed')
 for command in [
  ['uv','venv','--offline','--python','/workspace/works/.venv/bin/python',str(installed)],
  ['uv','pip','install','--offline','--no-deps','--python',str(installed/'bin/python'),'/tmp/git_harness-0.1.0-py3-none-any.whl'],
 ]:
  setup=subprocess.run(command,capture_output=True,text=True,timeout=30)
  report.setdefault('offline_setup',[]).append({'argv':command,'exit':setup.returncode,'stdout':setup.stdout,'stderr':setup.stderr})
  assert setup.returncode==0, 'offline setup failed; see offline_setup diagnostics'
 sites=next((installed/'lib').glob('python*/site-packages'));cached=next(Path('/workspace/works/.venv/lib').glob('python*/site-packages'))
 (sites/'fixture-cached-dependencies.pth').write_text(str(cached)+'\n')
 class RejectProxy(BaseHTTPRequestHandler):
  def log_message(self,*args):pass
  def do_CONNECT(self):
   proxy_requests.append({'destination':self.path,'action':'rejected_without_tunnel'})
   self.send_error(503,'offline fixture: no upstream route')
 proxy=ThreadingHTTPServer(('127.0.0.1',0),RejectProxy);proxy_thread=threading.Thread(target=proxy.serve_forever);proxy_thread.start()
 env.update(HTTPS_PROXY=f'http://127.0.0.1:{proxy.server_port}',HTTP_PROXY=f'http://127.0.0.1:{proxy.server_port}',NO_PROXY='127.0.0.1,localhost,::1')
 original_responses=Handler._responses
 def registration_response(self,request,step,sequence):
  reply='TASK011_REGISTER_RESUME_REPLY' if 'TASK011_REGISTER_RESUME' in json.dumps(request) else 'TASK011_REGISTER_NEW_REPLY'
  return original_responses(self,request,replace(step,text=reply),sequence)
 Handler._responses=registration_response
 with offline_provider(steps=(Step(text='TASK011_REGISTER_NEW_REPLY'),)*8) as provider:
  config=Path(env['CODEX_HOME'])/'config.toml'
  config.write_text('model = "fixture-model"\nmodel_provider = "fixture"\n'
   'check_for_update_on_startup = false\n[analytics]\nenabled = false\n[feedback]\nenabled = false\n'
   '[otel]\nexporter = "none"\ntrace_exporter = "none"\nmetrics_exporter = "none"\n'
   '[features]\nhooks = true\nremote_models = false\nplugins = false\nremote_plugin = false\nrecommended_plugins = false\n'
   '[model_providers.fixture]\nname = "TASK011 loopback"\n'+f'base_url = "{provider.url}/v1"\nenv_key = "FIXTURE_API_KEY"\n'
   'wire_api = "responses"\nrequires_openai_auth = false\n')
  hooks={'hooks':{event:[{'hooks':[{'type':'command','command':'exec /usr/local/bin/python -I /tmp/registration-native-recorder.py','timeout':3}]}] for event in ['SessionStart','SessionEnd']}}
  hook_path=Path(env['CODEX_HOME'])/'hooks.json'
  hook_path.write_text(json.dumps(hooks))
  (out/'user-hooks-before.json').write_text(json.dumps(hooks,indent=2)+'\n')
  configure_code="\nimport json,os\nfrom pathlib import Path\nimport git_harness\nfrom git_harness.harnesses.base import ConfigureRequest\nfrom git_harness.harnesses.codex.configuration import hook_edit\nfrom git_harness.invocation import installed_invocation\nassert Path(git_harness.__file__).is_relative_to('/tmp/task011-installed')\nwork=Path.cwd();home=Path(os.environ['HOME']);path=home/'.codex/hooks.json'\nbefore=json.loads(path.read_text())\nrequest=ConfigureRequest(work,home,dict(os.environ),installed_invocation())\nedit=hook_edit(request);assert edit.action=='update';edit.apply()\nassert hook_edit(request).action=='unchanged'\ndata=json.loads(path.read_text())\nfor event in ('SessionStart','SessionEnd'):\n assert data['hooks'][event][0]==before['hooks'][event][0]\n assert len(data['hooks'][event])==2\n assert type(data['hooks'][event][1]['hooks'][0]['timeout']) is int\n # Redirect only managed helper stderr into a fresh fixture evidence file.\n data['hooks'][event][1]['hooks'][0]['command']+=' 2>>/evidence/registration-helper.stderr'\npath.write_text(json.dumps(data))\nPath('/evidence/executed-hooks.json').write_text(json.dumps(data,indent=2))\nprint(json.dumps({'installed_origin':git_harness.__file__,'selective_merge_preserved':True,'idempotent_before_fixture_redirection':True}))\n"
  configured=subprocess.run([str(installed/'bin/python'),'-I','-c',configure_code],env=env,cwd=workspace.work,capture_output=True,text=True,timeout=15)
  report['installed_configuration']={'exit':configured.returncode,'stdout':configured.stdout,'stderr':configured.stderr}
  assert configured.returncode==0, 'installed configuration failed before native launch'

  report['audited_root_invocations']+=1
  result=run_audited_client([str(installed/'bin/python'),'-I','/tmp/registration-native-controller.py',client],environment=env,cwd=workspace.work,trace=out/'registration.trace',strace='/usr/bin/strace',timeout=65)
  (out/'registration.stdout').write_bytes(result.stdout);(out/'registration.stderr').write_bytes(result.stderr)
  report['provider_requests']=len(provider.requests);report['provider_rejections']=provider.rejections;provider.assert_clean()
  report['controller']=json.loads((out/'registration-controller.json').read_text())
  assert result.returncode==0 and report['controller']['result']=='passed'
  assert len(report['controller']['views'])==2 and report['controller']['same_id_native_prefix_preserved']
  assert not report['controller']['forced_cleanup'] and not report['controller']['remaining_native']
  assert all(view['exit']==0 and not view['forced'] for view in report['controller']['views'])
  observations=[]
  for path,value in provider.requests:
   text=json.dumps(value,sort_keys=True)
   observations.append({'path':path,'request_sha256':hashlib.sha256(text.encode()).hexdigest(),'old_prompt':'TASK011_REGISTER_NEW' in text,'old_reply':'TASK011_REGISTER_NEW_REPLY' in text,'resume_prompt':'TASK011_REGISTER_RESUME' in text})
  report['provider_context_observations']=observations
  assert any(item['old_prompt'] and item['old_reply'] and item['resume_prompt'] for item in observations)
  assert 2<=report['provider_requests']<=8
  assert '127.0.0.1' in (out/'registration.trace').read_text()
 assert all(item['destination']=='raw.githubusercontent.com:443' for item in proxy_requests)
 report['result']='passed'
except Exception as error:
 import traceback
 report['result']='failed';report['error']=repr(error);report['traceback']=traceback.format_exc()
finally:
 if proxy:
  proxy.shutdown();proxy.server_close();proxy_thread.join(3)
 report['proxy_requests']=proxy_requests
 (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2));raise SystemExit(0 if report['result']=='passed' else 1)
'''
compile(script,'native-registration.py','exec');(folder/'native-registration-helper.py').write_text(script)
print(json.dumps({'source_revision':revision,'archive_sha256':hashlib.sha256(archive).hexdigest(),'wheel_sha256':hashlib.sha256(wheel).hexdigest(),'controller_sha256':hashlib.sha256(controller.encode()).hexdigest(),'hook_sha256':hashlib.sha256(hook.encode()).hexdigest(),'script_sha256':hashlib.sha256(script.encode()).hexdigest()}))
