"""Read pinned source SDK declarations only; never install/execute a runtime."""
import base64,hashlib,io,json,tarfile,urllib.request
from pathlib import Path
out=Path.cwd().parent/'probes/TASK-013';version='1.4.2'
with urllib.request.urlopen('https://registry.npmjs.org/bun-types/'+version,timeout=20) as response:metadata=json.load(response)
assert metadata['name']=='bun-types' and metadata['version']==version
dist=metadata['dist'];assert dist['tarball'].startswith('https://registry.npmjs.org/bun-types/')
with urllib.request.urlopen(dist['tarball'],timeout=20) as response:raw=response.read(8*1024**2+1)
assert len(raw)<=8*1024**2
algorithm,digest=dist['integrity'].split('-',1);assert algorithm=='sha512' and base64.b64encode(hashlib.sha512(raw).digest()).decode()==digest
records=[]
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as archive:
 for member in archive.getmembers():
  if not member.isfile() or not (member.name.endswith('/bun.d.ts') or member.name.rsplit('/',1)[-1].lower() in ['license','license.md','license.txt','package.json']):continue
  assert member.size<=6*1024**2
  data=archive.extractfile(member).read();target=out/'bun-types-1.4.2'/member.name.rsplit('/',1)[-1];target.parent.mkdir(exist_ok=True);target.write_bytes(data)
  records.append({'path':str(target.relative_to(out)),'archive_path':member.name,'sha256':hashlib.sha256(data).hexdigest()})
(out/'bun-types-feasibility-manifest.json').write_text(json.dumps({'version':version,'purpose':'exact native source package SDK feasibility, not proof of binary embedded Bun revision','metadata_url':'https://registry.npmjs.org/bun-types/'+version,'dist':dist,'archive_sha256':hashlib.sha256(raw).hexdigest(),'native_execution':False,'files':records},indent=2)+'\n')
print('SRI verified; extracted',len(records),'source/license files; no install/execution')
