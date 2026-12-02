"""One pinned real-TUI/Core registration lifecycle test; zero inference."""
import hashlib,json,re,sys
from pathlib import Path
sys.path[:0]=['/workspace/works','/workspace/works/src']
from tests.support.native_isolation import enable_loopback,verify_audit,verify_isolation,run_audited_client
from tests.support.offline_provider import offline_provider
from tests.support.workspace import Workspace
out=Path('/evidence');out.mkdir()
report={'source_revision':SOURCE_REVISION,'archive_sha256':ARCHIVE_SHA,'native_external_witness_check':True,'audited_root_invocations':0}
try:
 foundation=Path('/workspace/works/tests/support/native_isolation.py')
 report['foundation_sha256']=hashlib.sha256(foundation.read_bytes()).hexdigest()
 assert report['foundation_sha256']=='60a77e203763d8c0f146de6e15a6455f2d2f5c72d1ae30e20bd3691a28b22950'
 report['source_hashes']={str(p.relative_to('/workspace/works')):hashlib.sha256(p.read_bytes()).hexdigest() for p in Path('/workspace/works/src/git_harness').rglob('*') if p.is_file() and p.suffix in {'.py','.ts'}}
 enable_loopback();report['isolation']=verify_isolation()
 manifest=json.loads(Path('/opt/native/manifest.json').read_text());record=manifest['clients']['opencode'];client=record['executable']
 assert record['version']=='2.0.23' and record['elf_machine']==183 and hashlib.sha256(Path(client).read_bytes()).hexdigest()==record['sha256']=='371820cf2721c90459f9a7c36a3d64ede2250d94af4d1bed3cad37849e200671'
 report['client']={k:record[k] for k in ['version','sha256','lock_sha256','architecture','elf_machine']}
 root=Path('/tmp/task013');root.mkdir();workspace=Workspace(root);env=workspace.environment
 env.update(OPENCODE_DISABLE_MODELS_FETCH='1',OPENCODE_DISABLE_AUTOUPDATE='1',PATH=manifest['node']['directory']+'/bin:/usr/local/bin:/usr/bin:/bin',TERM='xterm-256color',COLORTERM='truecolor')
 report['audit_control']=verify_audit(environment=env,cwd=workspace.work,strace='/usr/bin/strace')
 def invoke(name,argv,timeout=100):
  report['audited_root_invocations']+=1
  result=run_audited_client(argv,environment=env,cwd=workspace.work,trace=out/(name+'.trace'),strace='/usr/bin/strace',timeout=timeout)
  (out/(name+'.stdout')).write_bytes(result.stdout);(out/(name+'.stderr')).write_bytes(result.stderr)
  report[name]={'exit':result.returncode};return result
 version=invoke('version',[client,'--version']);assert version.returncode==0 and version.stdout.strip() in {b'2.0.23',b'opencode v2.0.23'}
 with offline_provider(steps=()) as provider:
  config=workspace.work/'opencode.json'
  config.write_text(json.dumps({'model':'fixture/test','warming':False,'disabled_providers':['opencode'],'providers':{'fixture':{'package':'@opencode/ai/providers/openai-compatible','settings':{'apiKey':'local-dummy','baseURL':provider.url+'/v1'},'models':{'test':{'limit':{'context':64000,'output':4096}}}}}}))
  env['OPENCODE_CONFIG']=str(config)
  env['PYTHONPATH']='/workspace/works/src'
  directory=workspace.work/'.opencode/plugins/git-harness';directory.mkdir(parents=True)
  (directory/'tui.ts').write_text(PLUGIN)
  (directory/'registration.ts').write_bytes(Path('/workspace/works/src/git_harness/harnesses/opencode/registration.ts').read_bytes())
  result=invoke('registration',['/workspace/works/.venv/bin/python','/tmp/core-controller.py',client])
  report['provider_requests']=len(provider.requests);report['provider_rejections']=provider.rejections;provider.assert_clean()
  assert not provider.requests
  report['controller']=json.loads((out/'controller.json').read_text())
  assert result.returncode==0 and report['controller']['result']=='passed'
  assert not report['controller']['forced_tui'] and not report['controller']['forced_server']
  assert report['controller']['server_exit']==0
  from urllib.parse import urlsplit
  port=urlsplit(report['controller']['backend_url']).port
  trace=(out/'registration.trace').read_text();assert '127.0.0.1' in trace and f'htons({port})' in trace
 report['result']='passed'
except Exception as exc:
 import traceback
 report['result']='failed';report['error']=repr(exc);report['traceback']=traceback.format_exc()
finally:(out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2));raise SystemExit(0 if report['result']=='passed' else 1)
