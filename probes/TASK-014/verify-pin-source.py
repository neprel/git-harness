"""Source/metadata only: exact Pi npm SRI, lock and pinned MIT reference files."""
import base64,hashlib,io,json,tarfile,urllib.request
from pathlib import Path
root=Path.cwd().parent;out=root/'probes/TASK-014';lock_path=root/'works/tests/native/locks/pi.json';lock=json.loads(lock_path.read_bytes());name='@earendil-works/pi-coding-agent';version='0.80.6'
url='https://registry.npmjs.org/'+name.replace('/','%2f')+'/'+version
with urllib.request.urlopen(url,timeout=20) as response:metadata=json.load(response)
assert metadata['name']==name and metadata['version']==version
entry=lock['packages']['node_modules/'+name];assert entry['version']==version and entry['resolved']==metadata['dist']['tarball'] and entry['integrity']==metadata['dist']['integrity']
(out/'npm-pi.json').write_text(json.dumps(metadata,indent=2)+'\n')
with urllib.request.urlopen(metadata['dist']['tarball'],timeout=20) as response:raw=response.read(32*1024**2+1)
assert len(raw)<=32*1024**2
algorithm,digest=entry['integrity'].split('-',1);assert algorithm=='sha512' and base64.b64encode(hashlib.sha512(raw).digest()).decode()==digest
records=[]
with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as archive:
 for member in archive.getmembers():
  if not member.isfile():continue
  path=Path(member.name)
  if path.parts[0]!='package' or path.is_absolute() or '..' in path.parts:raise ValueError('unsafe source archive')
  # Source declarations/JS/docs/license only; never install or execute a package.
  if not (str(path) in ['package/package.json','package/LICENSE'] or str(path).startswith('package/dist/') and str(path).endswith(('.js','.d.ts')) or str(path).startswith('package/docs/')):continue
  if member.size>8*1024**2:raise ValueError('source file too large')
  data=archive.extractfile(member).read();target=out/'npm-source'/Path(*path.parts[1:]);target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
  records.append({'path':str(target.relative_to(out)),'sha256':hashlib.sha256(data).hexdigest()})
reference=json.loads((root/'probes/TASK-001/reference-manifest.json').read_text());refs=[]
for item in reference['files']:
 path=item['path']
 if path not in ['LICENSE','src/session_migrate/formats/pi.py','src/session_migrate/model.py','src/session_migrate/jsonl.py','tests/test_pi_omp_corpus_native.py']:continue
 with urllib.request.urlopen(item['url'],timeout=20) as response:data=response.read(2*1024**2+1)
 assert len(data)<=2*1024**2 and hashlib.sha256(data).hexdigest()==item['sha256']
 target=out/'upstream'/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data);refs.append(item)
report={'package':name,'version':version,'lock_sha256':hashlib.sha256(lock_path.read_bytes()).hexdigest(),'metadata_url':url,'dist':metadata['dist'],'archive_bytes':len(raw),'archive_sha256':hashlib.sha256(raw).hexdigest(),'repository':metadata.get('repository'),'gitHead':metadata.get('gitHead'),'bin':metadata.get('bin'),'engines':metadata.get('engines'),'source_files':records,'reference_revision':reference['revision'],'reference_files':refs,'install_or_native_execution':False,'product_changes':False}
(out/'source-verification.json').write_text(json.dumps(report,indent=2)+'\n')
print({k:v for k,v in report.items() if k not in ['source_files','reference_files','dist']})
