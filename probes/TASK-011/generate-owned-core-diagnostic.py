"""Freeze finite Core/native composition; generation executes no native client."""

import base64
import gzip
import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path

root = Path.cwd().parent
folder = root / "probes/TASK-011"
revision = subprocess.check_output(
    ["git", "-C", str(root), "rev-parse", sys.argv[1]], text=True
).strip()
archive = subprocess.check_output(
    ["git", "-C", str(root), "archive", revision, "works", ".github/workflows"]
)
wheel_path = root / "works/dist/git_harness-0.1.0-py3-none-any.whl"
wheel = wheel_path.read_bytes()
assert (
    hashlib.sha256(wheel).hexdigest()
    == "6317aa8dd9919d2e5711a28b9af8b91050dfa20e811078ec404e021fba9b2272"
)
with zipfile.ZipFile(wheel_path) as z:
    files = [n for n in z.namelist() if n.startswith("git_harness/") and n.endswith((".py", ".ts"))]
    assert len(files) == 72
    for name in files:
        assert z.read(name) == subprocess.check_output(
            ["git", "-C", str(root), "show", revision + ":works/src/" + name]
        )
controller = (folder / "owned-core-diagnostic-controller.py").read_text()
compile(controller, "owned-core-diagnostic-controller.py", "exec")
script = "import base64,gzip,hashlib,io,json,tarfile\nfrom pathlib import Path\n"
script += (
    "SOURCE_REVISION="
    + repr(revision)
    + "\nARCHIVE_SHA="
    + repr(hashlib.sha256(archive).hexdigest())
    + "\nWHEEL_SHA="
    + repr(hashlib.sha256(wheel).hexdigest())
    + "\n"
)
script += (
    "archive=gzip.decompress(base64.b64decode("
    + repr(base64.b64encode(gzip.compress(archive, mtime=0)).decode())
    + "))\nassert hashlib.sha256(archive).hexdigest()==ARCHIVE_SHA\n"
)
script += "with tarfile.open(fileobj=io.BytesIO(archive)) as source:source.extractall('/workspace',filter='data')\n"
script += (
    "wheel=base64.b64decode("
    + repr(base64.b64encode(wheel).decode())
    + ")\nassert hashlib.sha256(wheel).hexdigest()==WHEEL_SHA\n"
)
script += "Path('/tmp/git_harness-0.1.0-py3-none-any.whl').write_bytes(wheel)\n"
script += "Path('/tmp/owned-core-diagnostic-controller.py').write_text(" + repr(controller) + ")\n"
exporter = (folder / "owned-core-export.py").read_text()
compile(exporter, "owned-core-export.py", "exec")
script += "Path('/tmp/owned-core-export.py').write_text(" + repr(exporter) + ")\n"
script += r"""
import os,subprocess,sys,threading,time,runpy
from dataclasses import replace
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
sys.path[:0]=['/workspace/works','/workspace/works/src']
from tests.support.native_isolation import enable_loopback,verify_isolation,verify_audit,run_audited_client
from tests.support.offline_provider import offline_provider,Step,Handler
from tests.support.workspace import Workspace
out=Path('/evidence');out.mkdir()
report={'source_revision':SOURCE_REVISION,'archive_sha256':ARCHIVE_SHA,'wheel_sha256':WHEEL_SHA,'audited_root_invocations':0,'native_views_limit':1,'provider_requests_limit':3,'controller_budget_seconds':45,'audit_budget_seconds':55,'outer_driver_budget_seconds':80}
proxy=None;proxy_thread=None;proxy_requests=[];workspace=None;provider=None
exporter=runpy.run_path('/tmp/owned-core-export.py')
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
 root=Path('/tmp/task011-owned');root.mkdir();workspace=Workspace(root);env=workspace.environment
 (workspace.bin/'codex').symlink_to(client)
 installed=Path('/tmp/task011-installed')
 env.update(PATH=str(workspace.bin)+':'+str(installed/'bin')+':'+node['directory']+'/bin:/usr/local/bin:/usr/bin:/bin',FIXTURE_API_KEY='local-dummy',TERM='xterm-256color',GIT_HARNESS_DIR='unused-configured',GIT_HARNESS_FILE='unused-agent.json')
 report['audit_control']=verify_audit(environment=env,cwd=workspace.work,strace='/usr/bin/strace')
 for command in [
  ['uv','venv','--offline','--python','/workspace/works/.venv/bin/python',str(installed)],
  ['uv','pip','install','--offline','--no-deps','--python',str(installed/'bin/python'),'/tmp/git_harness-0.1.0-py3-none-any.whl'],
 ]:
  setup=subprocess.run(command,capture_output=True,text=True,timeout=12)
  report.setdefault('offline_setup',[]).append({'argv':command,'exit':setup.returncode,'stdout':setup.stdout,'stderr':setup.stderr})
  assert setup.returncode==0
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
 def response(self,request,step,sequence):
  destination=out/'provider-live';destination.mkdir(exist_ok=True)
  raw=json.dumps(request,ensure_ascii=False,indent=2)+'\n'
  (destination/f'{sequence:02d}.json').write_text(raw)
  inputs=request.get('input');roles=[item.get('role') for item in inputs if isinstance(item,dict)] if isinstance(inputs,list) else None
  users=[item for item in inputs if isinstance(item,dict) and item.get('role')=='user'] if isinstance(inputs,list) else []
  observation={'sequence':sequence,'http_path':self.path,'sha256':hashlib.sha256(raw.encode()).hexdigest(),'input_roles':roles,'last_user':users[-1] if users else None,'purpose':'unclassified; complete parsed JSON saved','stream':request.get('stream')}
  with (out/'provider-observations.jsonl').open('a') as stream:stream.write(json.dumps(observation)+'\n')
  return original_responses(self,request,replace(step,text='TASK011_DIAGNOSTIC_REPLY'),sequence)
 Handler._responses=response
 with offline_provider(steps=(Step(),)*3,max_requests=3) as provider:
  config=Path(env['CODEX_HOME'])/'config.toml'
  config.write_text('model = "fixture-model"\nmodel_provider = "fixture"\n'
   'check_for_update_on_startup = false\n[analytics]\nenabled = false\n[feedback]\nenabled = false\n'
   '[otel]\nexporter = "none"\ntrace_exporter = "none"\nmetrics_exporter = "none"\n'
   '[features]\nhooks = true\nremote_models = false\nplugins = false\nremote_plugin = false\nrecommended_plugins = false\n'
   '[model_providers.fixture]\nname = "TASK011 loopback"\n'+f'base_url = "{provider.url}/v1"\nenv_key = "FIXTURE_API_KEY"\n'
   'wire_api = "responses"\nrequires_openai_auth = false\n')
  hooks={'fixture_user_setting':42,'hooks':{event:[{'hooks':[{'type':'command','command':'/bin/true','timeout':3}]}] for event in ['SessionStart','SessionEnd']}}
  hook_path=Path(env['CODEX_HOME'])/'hooks.json';hook_path.write_text(json.dumps(hooks))
  before=config.read_bytes()
  config_args=[str(installed/'bin/python'),'-I','-m','git_harness','config','--harness','codex','--config-dir',env['HOME']]
  setup=subprocess.run(config_args,env=env,cwd=workspace.work,capture_output=True,text=True,timeout=8)
  report['public_configuration']={'argv':config_args,'exit':setup.returncode,'stdout':setup.stdout,'stderr':setup.stderr}
  assert setup.returncode==0 and config.read_bytes()==before
  merged=json.loads(hook_path.read_text());assert merged['fixture_user_setting']==42
  for event in ['SessionStart','SessionEnd']:
   assert merged['hooks'][event][0]==hooks['hooks'][event][0]
   assert len(merged['hooks'][event])==2
  report['whole_configuration_preserved_by_Core_config']=True
  (out/'executed-hooks.json').write_text(json.dumps(merged,indent=2)+'\n')
  try:
   report['audited_root_invocations']+=1
   result=run_audited_client([str(installed/'bin/python'),'-I','/tmp/owned-core-diagnostic-controller.py',client],environment=env,cwd=workspace.work,trace=out/'owned-core.trace',strace='/usr/bin/strace',timeout=55)
   (out/'owned-core.stdout').write_bytes(result.stdout);(out/'owned-core.stderr').write_bytes(result.stderr)
  finally:
   # No response hold in this diagnostic.
   report['provider_requests']=len(provider.requests);report['provider_rejections']=provider.rejections
   provider.assert_clean()
  report['controller']=json.loads((out/'owned-core-diagnostic-controller.json').read_text())
  assert result.returncode==0 and report['controller']['result']=='passed'
  assert len(report['controller']['views'])==1 and not report['controller']['forced_cleanup'] and not report['controller']['remaining_known_native']
  assert report['controller']['views'][0]['exit']==0 and report['controller']['selected_main_root_completed']['exact_user_count']==1
  assert 1<=report['provider_requests']<=3
  assert '127.0.0.1' in (out/'owned-core.trace').read_text()
 assert all(item['destination']=='raw.githubusercontent.com:443' for item in proxy_requests)
 report['result']='passed'
except Exception as error:
 import traceback
 report.update(result='failed',error=repr(error),traceback=traceback.format_exc())
finally:
 try:
  if provider is not None:
   report['provider_final_export']=exporter['export_provider_requests'](provider.requests,out/'provider-final')
  if workspace is not None:
   report['final_state_export']=exporter['export_roots']({'core':workspace.work,'native':Path(workspace.environment['CODEX_HOME'])},out/'capsule-final')
   assert report['final_state_export']['complete_regular_files']
 except Exception as error:
  report['final_export_error']=repr(error);report['result']='failed'
 if proxy:
  proxy.shutdown();proxy.server_close();proxy_thread.join(2)
 report['proxy_requests']=proxy_requests
 (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2));raise SystemExit(0 if report['result']=='passed' else 1)
"""
compile(script, "native-owned-core-diagnostic.py", "exec")
(folder / "native-owned-core-diagnostic.py").write_text(script)
print(
    json.dumps(
        {
            "source_revision": revision,
            "archive_sha256": hashlib.sha256(archive).hexdigest(),
            "wheel_sha256": hashlib.sha256(wheel).hexdigest(),
            "runtime_files": len(files),
            "controller_sha256": hashlib.sha256(controller.encode()).hexdigest(),
            "exporter_sha256": hashlib.sha256(exporter.encode()).hexdigest(),
            "generator_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "driver_sha256": hashlib.sha256(
                (folder / "run-owned-core-diagnostic.py").read_bytes()
            ).hexdigest(),
            "script_sha256": hashlib.sha256(script.encode()).hexdigest(),
        },
        indent=2,
    )
)
