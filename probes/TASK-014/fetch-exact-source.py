"""Verify exact npm gitHead source and existing ARM optional artifact metadata."""
import base64,hashlib,io,json,tarfile,urllib.request
from pathlib import Path
root=Path.cwd().parent;out=root/'probes/TASK-014';metadata=json.loads((out/'npm-pi.json').read_text());commit=metadata['gitHead'];repository='earendil-works/pi'
url=f'https://api.github.com/repos/{repository}/git/trees/{commit}?recursive=1'
with urllib.request.urlopen(url,timeout=30) as response:tree=json.load(response)
assert tree['sha']==commit and not tree.get('truncated');(out/'native-source-tree.json').write_text(json.dumps(tree,indent=2)+'\n')
entries={x['path']:x for x in tree['tree'] if x['type']=='blob'}
wanted=['LICENSE','package.json','packages/coding-agent/package.json','packages/coding-agent/src/core/extensions/loader.ts','packages/coding-agent/src/core/extensions/runner.ts','packages/coding-agent/src/core/extensions/types.ts','packages/coding-agent/src/core/agent-session.ts','packages/coding-agent/src/core/session-manager.ts','packages/coding-agent/docs/extensions.md','packages/coding-agent/src/modes/interactive/interactive-mode.ts','packages/coding-agent/src/core/session-runtime.ts']
records=[];missing=[]
for path in wanted:
 if path not in entries:missing.append(path);continue
 link=f'https://raw.githubusercontent.com/{repository}/{commit}/{path}'
 with urllib.request.urlopen(link,timeout=20) as response:raw=response.read(4*1024**2+1)
 assert len(raw)<=4*1024**2 and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==entries[path]['sha']
 destination=out/'native-source'/path;destination.parent.mkdir(parents=True,exist_ok=True);destination.write_bytes(raw)
 records.append({'path':path,'url':link,'git_blob':entries[path]['sha'],'sha256':hashlib.sha256(raw).hexdigest()})
lock=json.loads((root/'works/tests/native/locks/pi.json').read_text());checks=[]
for name in ['@earendil-works/pi-agent-core','@earendil-works/pi-ai','@earendil-works/pi-tui','@mariozechner/clipboard','@mariozechner/clipboard-linux-arm64-gnu','@mariozechner/clipboard-linux-x64-gnu']:
 matches=[(k,v) for k,v in lock['packages'].items() if k.endswith('node_modules/'+name)];assert len(matches)==1
 path,record=matches[0];version=record['version'];link='https://registry.npmjs.org/'+name.replace('/','%2f')+'/'+version
 with urllib.request.urlopen(link,timeout=20) as response:meta=json.load(response)
 assert meta['name']==name and meta['version']==version and meta['dist']['integrity']==record['integrity'] and meta['dist']['tarball']==record['resolved']
 filename='npm-'+name.rsplit('/',1)[-1]+'.json';(out/filename).write_text(json.dumps(meta,indent=2)+'\n')
 checks.append({'name':name,'version':version,'lock_path':path,'metadata':filename,'metadata_url':link,'os':meta.get('os'),'cpu':meta.get('cpu'),'engines':meta.get('engines'),'integrity_matches':True,'url_matches':True})
(out/'exact-source-verification.json').write_text(json.dumps({'repository':repository,'commit':commit,'tree_url':url,'files':records,'missing_paths':missing,'locked_metadata_matches':checks,'native_execution':False,'install':False},indent=2)+'\n');print('Verified',len(records),'exact source files;',len(checks),'existing lock metadata; missing',missing)
