"""Generate candidate npm lock with pinned Node; verify all registry SRIs. No client."""
import hashlib,json,subprocess,tempfile,urllib.request
from pathlib import Path
root=Path.cwd().parent;out=root/'probes/TASK-012';commands=[];container=None
image=json.loads((out/'arm64-provision.json').read_text())['local_image'];manifest=json.loads((out/'arm64-provision-manifest.json').read_text());node=manifest['node']['directory']
report={'image':image,'native_client_invocations':0,'version':'2.1.295','node_version':manifest['node']['version']}
def run(argv,timeout=60):
 r=subprocess.run(argv,capture_output=True,text=True,timeout=timeout);commands.append({'argv':argv,'exit':r.returncode,'stderr':r.stderr})
 if r.returncode:raise RuntimeError(r.stderr+r.stdout)
 return r.stdout.strip()
try:
 assert report['node_version']=='22.19.0'
 with tempfile.TemporaryDirectory(prefix='task012-lock-') as temp:
  package=Path(temp)/'package.json';package.write_text(json.dumps({'name':'git-harness-native-claude','version':'0.0.0','private':True,'dependencies':{'@anthropic-ai/claude-code':'2.1.295'}})+'\n')
  container=run(['docker','create','--platform','linux/arm64','--init','--cpus','2','--memory','2g','--pids-limit','256','--cap-drop','ALL','--security-opt','no-new-privileges','--entrypoint','/bin/sh',image,'-c','exec sleep infinity'])
  run(['docker','start',container]);run(['docker','exec',container,'mkdir','-p','/tmp/lock','/tmp/home']);run(['docker','cp',str(package),container+':/tmp/lock/package.json'])
  result=run(['docker','exec','--workdir','/tmp/lock',container,'env','-i','HOME=/tmp/home','PATH='+node+'/bin:/usr/bin:/bin',node+'/bin/node',node+'/lib/node_modules/npm/bin/npm-cli.js','install','--package-lock-only','--ignore-scripts','--no-audit','--no-fund','--cache','/tmp/npm-cache'],timeout=180)
  (out/'candidate-lock-generation.log').write_text(result+'\n')
  run(['docker','cp',container+':/tmp/lock/package-lock.json',str(out/'claude-2.1.295-generated-lock.json')])
 lock=(out/'claude-2.1.295-generated-lock.json').read_bytes();value=json.loads(lock)
 assert value['lockfileVersion']==3 and value['packages']['']['dependencies']=={'@anthropic-ai/claude-code':'2.1.295'}
 records=[]
 for path,record in value['packages'].items():
  if not path:continue
  name=path.removeprefix('node_modules/');url='https://registry.npmjs.org/'+name.replace('/','%2f')+'/2.1.295'
  with urllib.request.urlopen(url,timeout=30) as response:raw=response.read();info=json.loads(raw)
  assert info['version']==record['version']=='2.1.295' and info['dist']['integrity']==record['integrity'] and info['dist']['tarball']==record['resolved']
  records.append({'path':path,'url':url,'version':info['version'],'metadata_sha256':hashlib.sha256(raw).hexdigest(),'dist':{'integrity':record['integrity'],'tarball':record['resolved']},'os':info.get('os'),'cpu':info.get('cpu'),'libc':info.get('libc')})
 root_record=value['packages']['node_modules/@anthropic-ai/claude-code'];expected={'node_modules/'+name for name in root_record['optionalDependencies']}|{'node_modules/@anthropic-ai/claude-code',''}
 assert set(value['packages'])==expected and len(records)==9
 report.update(lock_sha256=hashlib.sha256(lock).hexdigest(),records=records,result='verified_complete_candidate_lock')
except Exception as error:report.update(error=repr(error),result='failed')
finally:
 if container:run(['docker','rm','--force',container]);report['container_removed']=True
 (out/'candidate-lock-verification.json').write_text(json.dumps(report,indent=2)+'\n');(out/'candidate-lock-commands.json').write_text(json.dumps(commands,indent=2)+'\n')
print(json.dumps({k:v for k,v in report.items() if k!='records'},indent=2));raise SystemExit(0 if report.get('result')=='verified_complete_candidate_lock' else 1)
