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
    == "5ecc9dd6418c71438fdcd4951a1609d6f6ae43dc9e72ad2ca05be9e786e4c69e"
)
with zipfile.ZipFile(wheel_path) as z:
    files = [n for n in z.namelist() if n.startswith("git_harness/") and n.endswith((".py", ".ts"))]
    assert len(files) == 73
    for name in files:
        assert z.read(name) == subprocess.check_output(
            ["git", "-C", str(root), "show", revision + ":works/src/" + name]
        )
controller = (folder / "owned-core-imported-controller.py").read_text()
compile(controller, "owned-core-imported-controller.py", "exec")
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
script += "Path('/tmp/owned-core-imported-controller.py').write_text(" + repr(controller) + ")\n"
exporter = (folder / "owned-core-export.py").read_text()
compile(exporter, "owned-core-export.py", "exec")
script += "Path('/tmp/owned-core-export.py').write_text(" + repr(exporter) + ")\n"
protocol = (folder / "owned-core-imported-protocol.py").read_text()
compile(protocol, "owned-core-imported-protocol.py", "exec")
script += "Path('/tmp/owned-core-imported-protocol.py').write_text(" + repr(protocol) + ")\n"
observer = (folder / "startup-exception-observer.py").read_text()
compile(observer, "startup-exception-observer.py", "exec")
script += "Path('/tmp/startup-exception-observer.py').write_text(" + repr(observer) + ")\n"
script += r"""
import os,subprocess,sys,threading,time,runpy
from dataclasses import replace
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
sys.path[:0]=['/workspace/works','/workspace/works/src']
from tests.support.native_isolation import enable_loopback,verify_isolation,verify_audit,run_audited_client
from tests.support.offline_provider import offline_provider,Step,Handler
from tests.support.workspace import Workspace
out=Path('/evidence');out.mkdir()
report={'source_revision':SOURCE_REVISION,'archive_sha256':ARCHIVE_SHA,'wheel_sha256':WHEEL_SHA,'audited_root_invocations':0,'native_views_limit':4,'main_requests_limit':6,'auxiliary_title_limit':6,'HTTP_requests_limit':12,'controller_budget_seconds':95,'audit_budget_seconds':103,'outer_driver_budget_seconds':120,'objective':'source-only prepared full composition; external exact preflight and coordination required before execution'}
proxy=None;proxy_thread=None;proxy_requests=[];workspace=None;provider=None
exporter=runpy.run_path('/tmp/owned-core-export.py')
protocol=runpy.run_path('/tmp/owned-core-imported-protocol.py')
state={'main':[],'title':[],'unknown':[]};state_lock=threading.Lock();http_attempts=[]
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
 (sites/'task011_startup_observer.py').write_bytes(Path('/tmp/startup-exception-observer.py').read_bytes())
 pth="import task011_startup_observer,sysconfig; task011_startup_observer.install('/evidence/startup-exceptions',sysconfig.get_path('purelib')+'/git_harness/harnesses/codex/launch.py')\n"
 (sites/'task011-startup-observer.pth').write_text(pth)
 report['observer_install']={'module':str(sites/'task011_startup_observer.py'),'sha256':hashlib.sha256((sites/'task011_startup_observer.py').read_bytes()).hexdigest(),'pth':pth}


 class RejectProxy(BaseHTTPRequestHandler):
  def log_message(self,*args):pass
  def do_CONNECT(self):
   proxy_requests.append({'destination':self.path,'action':'rejected_without_tunnel'})
   self.send_error(503,'offline fixture: no upstream route')
 proxy=ThreadingHTTPServer(('127.0.0.1',0),RejectProxy);proxy_thread=threading.Thread(target=proxy.serve_forever);proxy_thread.start()
 env.update(HTTPS_PROXY=f'http://127.0.0.1:{proxy.server_port}',HTTP_PROXY=f'http://127.0.0.1:{proxy.server_port}',NO_PROXY='127.0.0.1,localhost,::1')
 original_parse=Handler.parse_request
 def parse_request(self):
  ok=original_parse(self)
  if ok:
   with state_lock:
    http_attempts.append({'method':self.command,'path':self.path})
    pending=out/'provider-http.pending';pending.write_text(json.dumps(http_attempts,indent=2)+'\n');pending.replace(out/'provider-http.json')
  return ok
 Handler.parse_request=parse_request
 (out/'provider-http.json').write_text('[]\n')
 original_responses=Handler._responses
 def response(self,request,step,sequence):
  destination=out/'provider-live';destination.mkdir(exist_ok=True)
  raw=json.dumps(request,ensure_ascii=False,indent=2)+'\n'
  (destination/f'{sequence:02d}.json').write_text(raw)
  try:
   active_root=json.loads((out/'selected-root.json').read_text())
   recognized=protocol['recognize'](request,active_root)
   with state_lock:
    kind=recognized['kind']
    if kind=='main':
     assert len(state['main'])<6 and not any(item['marker']==recognized['marker'] for item in state['main']),'duplicate or excess main request'
    else:
     assert len(state['title'])<6,'excess auxiliary title request'
    recognized.update(sequence=sequence,http_path=self.path,raw_sha256=hashlib.sha256(raw.encode()).hexdigest())
    state[kind].append(recognized)
    temporary=out/'provider-state.pending';temporary.write_text(json.dumps(state));temporary.replace(out/'provider-state.json')
   if kind=='main' and recognized['marker']=='TASK011_CORE_BUSY':
    busy_pending=out/'busy-provider-entered.pending';busy_pending.write_text(json.dumps(recognized));busy_pending.replace(out/'busy-provider-entered.json')
    deadline=time.monotonic()+12
    while not (out/'release-busy-provider').exists() and time.monotonic()<deadline:time.sleep(.02)
    assert (out/'release-busy-provider').exists(),'fixture semantic busy hold exceeded12s'
   return original_responses(self,request,replace(step,text=recognized['reply']),sequence)
  except Exception as error:
   with state_lock:
    state['unknown'].append({'sequence':sequence,'http_path':self.path,'error':repr(error),'raw_file':f'{sequence:02d}.json'})
    temporary=out/'provider-state.pending';temporary.write_text(json.dumps(state));temporary.replace(out/'provider-state.json')
   self.reject(422,'unrecognized_or_excess_fixture_request')
 Handler._responses=response
 with offline_provider(steps=(Step(),)*12,max_requests=12) as provider:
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
  health_code='import hashlib,json,sys,zipfile\nfrom pathlib import Path\nimport git_harness\nfrom git_harness.harnesses.codex import launch\nimport task011_startup_observer\nassert Path(git_harness.__file__).is_relative_to(\'/tmp/task011-installed\')\nassert Path(task011_startup_observer.__file__).is_relative_to(\'/tmp/task011-installed\')\nassert sys.gettrace() is not None\norigin=launch.__file__;namespace={}\nexec(compile(\'def main():\\n    try:\\n        raise ValueError("TASK011_OBSERVER_BOOTSTRAP_ONLY")\\n    except ValueError:\\n        return 5\\n\',origin,\'exec\'),namespace)\nassert namespace[\'main\']()==5\nsites=Path(git_harness.__file__).parent.parent\nwith zipfile.ZipFile(\'/tmp/git_harness-0.1.0-py3-none-any.whl\') as archive:\n names=[n for n in archive.namelist() if n.startswith(\'git_harness/\') and n.endswith((\'.py\',\'.ts\'))]\n assert len(names)==73\n for name in names:assert (sites/name).read_bytes()==archive.read(name),name\nprint(json.dumps({\'installed_origin\':git_harness.__file__,\'observer_origin\':task011_startup_observer.__file__,\'product_files_exact\':73,\'automatic_pth_trace\':True,\'synthetic_caught_exit\':5,\'native_invocations\':0}))\n'
  checked=subprocess.run([str(installed/'bin/python'),'-I','-c',health_code],env=env,cwd=workspace.work,capture_output=True,text=True,timeout=8)
  report['observer_bootstrap']={'exit':checked.returncode,'stdout':checked.stdout,'stderr':checked.stderr}
  assert checked.returncode==0
  exception_path=out/'startup-exceptions/exceptions.jsonl'
  health_raw=exception_path.read_bytes();health_entries=[json.loads(line) for line in health_raw.splitlines()]
  assert len(health_entries)==1 and health_entries[0]['message']=='TASK011_OBSERVER_BOOTSTRAP_ONLY'
  (out/'observer-bootstrap-exception.jsonl').write_bytes(health_raw)
  exception_path.unlink()
  report['bootstrap_health_record_archived_and_removed_from_actual_capture']=True
  try:
   report['audited_root_invocations']+=1
   result=run_audited_client([str(installed/'bin/python'),'-I','/tmp/owned-core-imported-controller.py',client],environment=env,cwd=workspace.work,trace=out/'owned-core.trace',strace='/usr/bin/strace',timeout=103)
   (out/'owned-core.stdout').write_bytes(result.stdout);(out/'owned-core.stderr').write_bytes(result.stderr)
  finally:
   (out/'release-busy-provider').touch()
   report['provider_requests']=len(provider.requests);report['provider_rejections']=provider.rejections
   provider.assert_clean()
  report['controller']=json.loads((out/'owned-core-observed-controller.json').read_text())
  assert result.returncode==0 and report['controller']['result']=='passed'
  assert len(report['controller']['views'])==4 and not report['controller']['forced_cleanup'] and not report['controller']['remaining_known_native']
  assert [row['exit'] for row in report['controller']['views']]==[0,5,0,0]
  assert report['controller']['private_exceptions']==[], 'no unplanned private launch exception allowed for a passing full composition'
  assert len(state['main'])==6 and len(state['title'])<=6 and not state['unknown']
  assert report['provider_requests']==len(state['main'])+len(state['title'])<=12
  assert len(http_attempts)<=12
  report['recognized_requests']=state
  def has_text(body,role,text):
   return any(item.get('role')==role and any(block.get('text')==text for block in item.get('content',[]) if isinstance(block,dict)) for item in body['input'] if isinstance(item,dict))
  for marker in ['TASK011_CORE_RESUME','TASK011_CORE_IMPORTED']:
   entry=next(item for item in state['main'] if item['marker']==marker)
   body=json.loads((out/'provider-live'/f"{entry['sequence']:02d}.json").read_text())
   for previous in ['TASK011_CORE_IDLE','TASK011_CORE_BUSY','TASK011_CORE_QUEUED','TASK011_CORE_UNCERTAIN']:
    assert has_text(body,'user',previous) and has_text(body,'assistant',protocol['REPLIES'][previous]),('missing prior main context',marker,previous)
   if marker=='TASK011_CORE_IMPORTED':
    assert has_text(body,'user','TASK011_CORE_RESUME') and has_text(body,'assistant',protocol['REPLIES']['TASK011_CORE_RESUME'])
  assert '127.0.0.1' in (out/'owned-core.trace').read_text()
 assert all(item['destination']=='raw.githubusercontent.com:443' for item in proxy_requests)
 report['result']='passed'
except Exception as error:
 import traceback
 report.update(result='failed',error=repr(error),traceback=traceback.format_exc())
finally:
 (out/'release-busy-provider').touch()
 report['recognized_requests']=state
 report['native_provider_HTTP_attempts']=http_attempts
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
compile(script, "native-owned-core-imported.py", "exec")
(folder / "native-owned-core-imported.py").write_text(script)
start = script.index("  try:\n   report['audited_root_invocations']+=1")
end = script.index("\n assert all(item['destination']", start)
bootstrap_script = script[:start] + "  report['bootstrap_only_no_native']=True\n" + script[end:]
import ast

bootstrap_ast = ast.parse(bootstrap_script)
assert not any(
    isinstance(node, ast.Call)
    and isinstance(node.func, ast.Name)
    and node.func.id == "run_audited_client"
    for node in ast.walk(bootstrap_ast)
)
compile(bootstrap_script, "owned-core-imported-bootstrap.py", "exec")
(folder / "owned-core-imported-bootstrap.py").write_text(bootstrap_script)
print(
    json.dumps(
        {
            "source_revision": revision,
            "archive_sha256": hashlib.sha256(archive).hexdigest(),
            "wheel_sha256": hashlib.sha256(wheel).hexdigest(),
            "runtime_files": len(files),
            "controller_sha256": hashlib.sha256(controller.encode()).hexdigest(),
            "exporter_sha256": hashlib.sha256(exporter.encode()).hexdigest(),
            "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
            "observer_sha256": hashlib.sha256(observer.encode()).hexdigest(),
            "generator_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "driver_sha256": hashlib.sha256(
                (folder / "run-owned-core-full.py").read_bytes()
            ).hexdigest(),
            "script_sha256": hashlib.sha256(script.encode()).hexdigest(),
            "bootstrap_script_sha256": hashlib.sha256(bootstrap_script.encode()).hexdigest(),
        },
        indent=2,
    )
)
