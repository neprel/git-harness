"""Inspect pinned public release tree and selected files, no clients/build."""
import hashlib,json,urllib.request
from pathlib import Path
root=Path.cwd().parent;out=root/'probes/TASK-013';commit='0fd7e2829449b052abf0078666669302923d77af'
url=f'https://api.github.com/repos/anomalyco/opencode/git/trees/{commit}?recursive=1'
with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'git-harness-interface-research'}),timeout=30) as response:raw=response.read(12*1024**2+1)
assert len(raw)<=12*1024**2
tree=json.loads(raw);assert not tree.get('truncated')
(out/'native-source-tree.json').write_bytes(raw)
paths=[x['path'] for x in tree['tree'] if x['type']=='blob']
interesting=[p for p in paths if (p.startswith(('packages/plugin/','packages/cli/','packages/tui/','packages/server/')) and any(x in p for x in ['plugin','route','session','config','export','import','server','flag']))]
(out/'native-source-paths.json').write_text(json.dumps(interesting,indent=2)+'\n')
report={'commit':commit,'release':'https://github.com/anomalyco/opencode/releases/tag/v2.0.23','tree_url':url,'tree_sha256':hashlib.sha256(raw).hexdigest(),'paths':len(paths),'native_client_invocations':0}
(out/'native-source-manifest.json').write_text(json.dumps(report,indent=2)+'\n')
print('\n'.join(p for p in interesting if p.startswith(('packages/plugin/src','packages/cli/src'))))
