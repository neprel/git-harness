"""Generate exact-source Pi version/help/fixed-print proof, not a lifecycle claim."""
import hashlib,json
from pathlib import Path
root=Path(__file__).parent
records=json.loads((root/'source-verification.json').read_text())['source_files']
expected={x['path'].removeprefix('npm-source/'):x['sha256'] for x in records if x['path'].startswith('npm-source/dist/') and x['path'].endswith('.js')}
s='''"""Pinned Pi initial fixture; native print/history only, no adapter acceptance."""
import hashlib,json,re,sys
from pathlib import Path
sys.path.insert(0,'/workspace/works')
assert hashlib.sha256(Path('/workspace/works/tests/support/native_isolation.py').read_bytes()).hexdigest()=='60a77e203763d8c0f146de6e15a6455f2d2f5c72d1ae30e20bd3691a28b22950'
from tests.support.native_isolation import enable_loopback,verify_isolation,run_audited_client
from tests.support.offline_provider import offline_provider,Step
from tests.support.workspace import Workspace
out=Path('/evidence');out.mkdir();report={'scope':'version/help and fresh completed fixed print turn only','native_root_commands':[]}
EXPECTED_MODULES=__EXPECTED_MODULES__
try:
 enable_loopback();report['isolation']=verify_isolation()
 manifest=json.loads(Path('/opt/native/manifest.json').read_text());record=manifest['clients']['pi'];client=record['executable'];node=Path(manifest['node']['directory'])/'bin/node'
 assert manifest['node']['version']=='22.19.0' and hashlib.sha256(node.read_bytes()).hexdigest()==manifest['node']['sha256']
 assert record['version']=='0.80.6' and record['architecture']=='aarch64' and record['node_elf_machine']==183
 assert hashlib.sha256(Path(client).read_bytes()).hexdigest()==record['sha256']=='af302f231437eaf6f37691bce4b34234fcb626bcb5eb3910d4fc3f6519bf78ca'
 addon=record['optional_arm_addon'];assert hashlib.sha256(Path(addon['path']).read_bytes()).hexdigest()==addon['sha256'] and addon['elf_machine']==183
 package=Path(client).parents[1]
 def verify_modules():
  assert all(hashlib.sha256((package/path).read_bytes()).hexdigest()==digest for path,digest in EXPECTED_MODULES.items())
 verify_modules();report['verified_root_js_modules']=len(EXPECTED_MODULES);report['module_manifest_sha256']=hashlib.sha256(json.dumps(EXPECTED_MODULES,sort_keys=True).encode()).hexdigest()
 report['client']=record
 workspace=Workspace(Path('/tmp/task014'));env=workspace.environment
 env['PATH']=str(node.parent)+':/usr/local/bin:/usr/bin:/bin'
 env['PI_OFFLINE']='1';env['PI_SKIP_VERSION_CHECK']='1'
 def invoke(name,args):
  verify_modules();report['native_root_commands'].append([client,*args])
  result=run_audited_client([client,*args],environment=env,cwd=workspace.work,trace=out/(name+'.trace'),strace='/usr/bin/strace',timeout=35)
  (out/(name+'.stdout')).write_bytes(result.stdout);(out/(name+'.stderr')).write_bytes(result.stderr)
  report[name]={'exit':result.returncode};verify_modules();return result
 version=invoke('version',['--version']);assert version.returncode==0 and version.stdout.strip()==b'0.80.6'
 help_result=invoke('help',['--help']);assert help_result.returncode==0 and b'--session' in help_result.stdout
 with offline_provider(steps=(Step(text='TASK014_FIXED_REPLY'),)*3) as provider:
  model={'providers':{'fixture':{'baseUrl':provider.url+'/v1','api':'openai-completions','apiKey':'local-dummy','models':[{'id':'test','name':'Synthetic fixed provider','reasoning':False,'input':['text','image'],'contextWindow':64000,'maxTokens':4096,'cost':{'input':0,'output':0,'cacheRead':0,'cacheWrite':0}}]}}}
  config=Path(env['PI_CODING_AGENT_DIR'])/'models.json';config.write_text(json.dumps(model));config.chmod(0o600)
  try:result=invoke('fixed-print',['--offline','--print','--provider','fixture','--model','test','TASK014_FIRST_SYNTHETIC_PROMPT'])
  finally:
   (out/'provider-requests.json').write_text(json.dumps(provider.requests,indent=2)+'\\n')
   report['provider_requests']=len(provider.requests);report['provider_rejections']=provider.rejections;provider.assert_clean()
  assert result.returncode==0 and b'TASK014_FIXED_REPLY' in result.stdout
  assert provider.requests and all(path.endswith('/chat/completions') for path,_ in provider.requests)
  trace=(out/'fixed-print.trace').read_text();assert '127.0.0.1' in trace and f'htons({provider.server_port})' in trace
  sessions=list(Path(env['PI_CODING_AGENT_DIR']).glob('sessions/**/*.jsonl'));assert len(sessions)==1
  raw=sessions[0].read_bytes();records=[json.loads(line) for line in raw.splitlines()]
  header=records[0];assert header['type']=='session' and header['version']==3 and header['cwd']==str(workspace.work)
  assert 'TASK014_FIRST_SYNTHETIC_PROMPT' in raw.decode() and 'TASK014_FIXED_REPLY' in raw.decode()
  (out/'native-session.jsonl').write_bytes(raw);report['native_session_id']=header['id'];report['native_record_count']=len(records)
 report['result']='passed'
except Exception as error:
 import traceback
 report['result']='failed';report['error']=repr(error);report['traceback']=traceback.format_exc()
finally:(out/'report.json').write_text(json.dumps(report,indent=2)+'\\n')
print(json.dumps(report,indent=2));raise SystemExit(0 if report['result']=='passed' else 1)
'''
s=s.replace('__EXPECTED_MODULES__',repr(expected));compile(s,'native-initial','exec');(root/'native-initial.py').write_text(s);print('Generated',len(expected),'exact root JS module checks; no native execution')
