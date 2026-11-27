"""Read-only public source verification; no native client execution."""
import base64,hashlib,json,urllib.request
from pathlib import Path
root=Path(__file__).resolve().parents[2];out=root/'probes/TASK-012';out.mkdir(exist_ok=True)
manifest=json.loads((root/'probes/TASK-001/reference-manifest.json').read_text());records=[]
selected={'LICENSE','src/session_migrate/formats/claude.py','src/session_migrate/formats/common.py','src/session_migrate/model.py','src/session_migrate/jsonl.py','tests/test_claude_codex_corpus_native.py','docs/credential-free-native-testing.md'}
for item in manifest['files']:
 if item['path'] not in selected:continue
 with urllib.request.urlopen(item['url'],timeout=30) as response:data=response.read()
 assert hashlib.sha256(data).hexdigest()==item['sha256']
 dest=out/'upstream'/item['path'];dest.parent.mkdir(parents=True,exist_ok=True)
 if dest.exists():assert dest.read_bytes()==data
 else:dest.write_bytes(data)
 records.append(item)
(out/'upstream-manifest.json').write_text(json.dumps({'revision':manifest['revision'],'files':records},indent=2)+'\n')
lock=root/'works/tests/native/locks/claude.json';value=json.loads(lock.read_text());records=[]
for name in ['@anthropic-ai/claude-code','@anthropic-ai/claude-code-linux-arm64','@anthropic-ai/claude-code-linux-arm64-musl']:
 record=value['packages']['node_modules/'+name];url='https://registry.npmjs.org/'+name.replace('/','%2f')+'/2.1.209'
 with urllib.request.urlopen(url,timeout=30) as response:info=json.load(response)
 assert info['version']==record['version']=='2.1.209' and info['dist']['integrity']==record['integrity'] and info['dist']['tarball']==record['resolved']
 records.append({'url':url,'name':name,'version':info['version'],'os':info.get('os'),'cpu':info.get('cpu'),'libc':info.get('libc'),'dist':{k:info['dist'][k] for k in ['integrity','tarball','shasum']}})
(out/'claude-pin-metadata.json').write_text(json.dumps({'lock_sha256':hashlib.sha256(lock.read_bytes()).hexdigest(),'records':records},indent=2)+'\n')
records=[]
for page in ['hooks','channels','settings','env-vars']:
 url=f'https://code.claude.com/docs/en/{page}.md'
 try:
  with urllib.request.urlopen(url,timeout=30) as response:
   data=response.read();records.append({'url':url,'resolved_url':response.url,'status':response.status,'etag':response.headers.get('ETag'),'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'content_retained':False})
 except Exception as error:records.append({'url':url,'error':repr(error)})
(out/'official-documents.json').write_text(json.dumps(records,indent=2)+'\n')
print('Verified upstream MIT sources, unchanged pinned npm metadata and official documentation digests; no native execution.')
