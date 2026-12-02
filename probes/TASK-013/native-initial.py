"""Actual pinned version/help and standalone fixed-provider run; no adapter claim."""
import hashlib,json,re,sys
from pathlib import Path
sys.path.insert(0,'/workspace/works')
from tests.support.native_isolation import enable_loopback,verify_audit,verify_isolation,run_audited_client
from tests.support.offline_provider import offline_provider,Step
from tests.support.workspace import Workspace
out=Path('/evidence');out.mkdir();report={'audited_root_invocations':0,'scope':'native version/help and completed fixed run only; no TUI/ownership/delivery acceptance'}
try:
 enable_loopback();report['isolation']=verify_isolation()
 manifest=json.loads(Path('/opt/native/manifest.json').read_text());record=manifest['clients']['opencode'];client=record['executable']
 assert record['version']=='2.0.23' and record['elf_machine']==183 and hashlib.sha256(Path(client).read_bytes()).hexdigest()==record['sha256']=='371820cf2721c90459f9a7c36a3d64ede2250d94af4d1bed3cad37849e200671'
 report['client']={k:record[k] for k in ['version','sha256','lock_sha256','architecture','elf_machine']}
 root=Path('/tmp/task013');root.mkdir();workspace=Workspace(root);env=workspace.environment
 env['PATH']=manifest['node']['directory']+'/bin:/usr/local/bin:/usr/bin:/bin'
 report['audit_control']=verify_audit(environment=env,cwd=workspace.work,strace='/usr/bin/strace')
 def invoke(name,args):
  report['audited_root_invocations']+=1
  r=run_audited_client([client,*args],environment=env,cwd=workspace.work,trace=out/(name+'.trace'),strace='/usr/bin/strace',timeout=40)
  (out/(name+'.stdout')).write_bytes(r.stdout);(out/(name+'.stderr')).write_bytes(r.stderr);report[name]={'exit':r.returncode};return r
 version=invoke('version',['--version']);assert version.returncode==0 and re.fullmatch(rb'(?:opencode v)?2\.0\.23',version.stdout.strip())
 for name,args in [('help',['--help']),('run-help',['run','--help']),('serve-help',['serve','--help']),('session-help',['session','--help']),('api-help',['api','--help'])]:
  r=invoke(name,args);assert r.returncode==0
 with offline_provider(steps=(Step(text='TASK013_FIXED_REPLY'),)*8) as provider:
  config=workspace.work/'opencode.json'
  config.write_text(json.dumps({'warming':False,'disabled_providers':['opencode'],'providers':{'fixture':{'package':'@opencode/ai/providers/openai-compatible','settings':{'apiKey':'local-dummy','baseURL':provider.url+'/v1'},'models':{'test':{'limit':{'context':64000,'output':4096}}}}}}))
  env['OPENCODE_CONFIG']=str(config)
  try:r=invoke('fixed-run',['run','--standalone','--model','fixture/test','--format','json','TASK013_FIRST_SYNTHETIC_PROMPT'])
  finally:
   (out/'provider-requests.json').write_text(json.dumps(provider.requests,indent=2)+'\n');report['provider_requests']=len(provider.requests);report['provider_rejections']=provider.rejections;provider.assert_clean()
  assert r.returncode==0 and b'TASK013_FIXED_REPLY' in r.stdout
  assert provider.requests and all(path.endswith('/chat/completions') for path,_ in provider.requests)
 report['result']='passed'
except Exception as error:report['result']='failed';report['error']=repr(error)
finally:(out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2));raise SystemExit(0 if report['result']=='passed' else 1)
