"""Source-only feasibility retrieval at the exact OpenCode release commit."""
import hashlib,json,urllib.request
from pathlib import Path
root=Path.cwd().parent/'probes/TASK-013';commit='0fd7e2829449b052abf0078666669302923d77af'
entries={x['path']:x for x in json.loads((root/'native-source-tree.json').read_text())['tree'] if x['type']=='blob'}
wanted=['package.json','packages/cli/package.json','packages/tui/package.json','packages/cli/script/build.ts','packages/util/src/runtime-import.ts','packages/cli/src/index.ts']
records=[]
for path in wanted:
 url=f'https://raw.githubusercontent.com/anomalyco/opencode/{commit}/{path}'
 with urllib.request.urlopen(url,timeout=20) as response:raw=response.read(2*1024**2+1)
 assert len(raw)<=2*1024**2
 assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==entries[path]['sha']
 target=root/'native-source'/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
 records.append({'path':path,'url':url,'git_blob':entries[path]['sha'],'sha256':hashlib.sha256(raw).hexdigest()})
(root/'peer-feasibility-source-manifest.json').write_text(json.dumps({'commit':commit,'native_execution':False,'files':records},indent=2)+'\n')
print('Verified',len(records),'exact-source files; no native execution')
