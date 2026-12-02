"""Pinned Claude version/help and bare-print local-provider smoke, no delivery."""
import hashlib,json,shutil,sys,uuid
from pathlib import Path
sys.path.insert(0,'/workspace/works')
from tests.support.native_isolation import enable_loopback,run_audited_client,verify_audit,verify_isolation
from tests.support.offline_provider import offline_provider,Step
from tests.support.workspace import Workspace
output=Path('/evidence');output.mkdir();report={'audited_root_invocations':0,'scope':'version/help and bare-print smoke only; no hooks/delivery claim'}
try:
 enable_loopback();report['isolation']=verify_isolation()
 manifest=json.loads(Path('/opt/native/manifest.json').read_text());record=manifest['clients']['claude'];client=record['executable']
 assert record['version']=='2.1.295' and hashlib.sha256(Path(client).read_bytes()).hexdigest()==record['sha256']
 report['client']={k:record[k] for k in ['version','sha256','lock_sha256','architecture','elf_machine']}
 root=Path('/tmp/first-claude');root.mkdir();workspace=Workspace(root);environment=workspace.environment
 environment.update(PATH=manifest['node']['directory']+'/bin:/usr/local/bin:/usr/bin:/bin',ANTHROPIC_API_KEY='local-dummy',DISABLE_TELEMETRY='1',DISABLE_ERROR_REPORTING='1',DISABLE_AUTOUPDATER='1',CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC='1')
 report['audit_control']=verify_audit(environment=environment,cwd=workspace.work,strace='/usr/bin/strace')
 def invoke(name,argv):
  report['audited_root_invocations']+=1
  result=run_audited_client([client,*argv],environment=environment,cwd=workspace.work,trace=output/(name+'.trace'),strace='/usr/bin/strace',timeout=40)
  (output/(name+'.stdout')).write_bytes(result.stdout);(output/(name+'.stderr')).write_bytes(result.stderr);report[name]={'exit':result.returncode}
  return result
 version=invoke('version',['--version']);assert version.returncode==0 and version.stdout.strip().startswith(b'2.1.295 '),version.stdout
 help_result=invoke('help',['--help']);assert help_result.returncode==0
 native_id=str(uuid.uuid4());report['session_id']=native_id
 with offline_provider(steps=(Step(text='TASK012_FIXED_REPLY'),)) as provider:
  environment['ANTHROPIC_BASE_URL']=provider.url
  try:
   result=invoke('print',['--bare','--strict-mcp-config','--print','--output-format','stream-json','--verbose','--session-id',native_id,'--model','claude-haiku-4-5-20251001','--disable-slash-commands','--no-chrome','TASK012_FIRST_SYNTHETIC_PROMPT'])
  finally:
   (output/'provider-requests.json').write_text(json.dumps(provider.requests,indent=2)+'\n');report['provider_rejections']=provider.rejections;report['provider_requests']=len(provider.requests);provider.assert_clean()
  assert result.returncode==0 and b'TASK012_FIXED_REPLY' in result.stdout
  assert len(provider.requests)>=1
 home=Path(environment['CLAUDE_CONFIG_DIR']);transcripts=list(home.glob('projects/**/*.jsonl'));report['transcripts']=[str(p.relative_to(home)) for p in transcripts]
 assert len(transcripts)==1 and transcripts[0].stem==native_id
 for index,path in enumerate(transcripts):shutil.copyfile(path,output/f'transcript-{index}.jsonl')
 records=[json.loads(line) for line in transcripts[0].read_text().splitlines()]
 assert any(r.get('sessionId')==native_id and 'TASK012_FIRST_SYNTHETIC_PROMPT' in json.dumps(r) for r in records)
 assert any('TASK012_FIXED_REPLY' in json.dumps(r) for r in records)
 report['result']='passed'
except Exception as error:report['result']='failed';report['error']=repr(error)
finally:(output/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2));raise SystemExit(0 if report['result']=='passed' else 1)
