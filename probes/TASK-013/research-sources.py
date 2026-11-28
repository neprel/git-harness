"""Fetch public locked artifact metadata and immutable MIT source; no clients."""
import hashlib,json,urllib.request
from pathlib import Path
root=Path.cwd().parent;destination=root/'probes/TASK-013';lockpath=root/'works/tests/native/locks/opencode.json'
lock=json.loads(lockpath.read_text());report={'lock_sha256':hashlib.sha256(lockpath.read_bytes()).hexdigest(),'native_client_invocations':0,'metadata':{}}
for package in ['@opencode/cli','@opencode/cli-linux-arm64','@opencode/cli-linux-x64']:
 url='https://registry.npmjs.org/'+package.replace('/','%2f')+'/2.0.23'
 with urllib.request.urlopen(url,timeout=20) as response:raw=response.read(1024**2+1)
 assert len(raw)<=1024**2
 value=json.loads(raw);expected=lock['packages']['node_modules/'+package]
 assert value['version']==expected['version']=='2.0.23'
 assert value['dist']['tarball']==expected['resolved'] and value['dist']['integrity']==expected['integrity']
 filename='npm-'+package.split('/')[-1]+'.json';(destination/filename).write_bytes(raw)
 report['metadata'][package]={'url':url,'sha256':hashlib.sha256(raw).hexdigest(),'version':value['version'],'resolved':value['dist']['tarball'],'integrity':value['dist']['integrity'],'repository':value.get('repository'),'gitHead':value.get('gitHead'),'engines':value.get('engines')}
manifest=json.loads((root/'probes/TASK-001/reference-manifest.json').read_text());source=destination/'upstream';source.mkdir(exist_ok=True)
for entry in manifest['files']:
 if any(entry['path'].endswith(tail) for tail in ['LICENSE','formats/opencode.py','formats/opencode_v2.py','jsonl.py','model.py','credential-free-native-testing.md','install-native-test-clis.sh']):
  with urllib.request.urlopen(entry['url'],timeout=20) as response:raw=response.read(1024**2+1)
  assert hashlib.sha256(raw).hexdigest()==entry['sha256'],entry['path']
  (source/entry['path'].replace('/','__')).write_bytes(raw)
report['source_revision']=manifest['revision'];report['result']='metadata_and_source_verified'
(destination/'source-verification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
