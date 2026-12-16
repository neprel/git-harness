"""Retain read-only evidence for the one assigned run; no workflow mutations."""
import concurrent.futures
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import zipfile

p=Path(__file__).resolve().parent
root=p.parents[2]
mode=sys.argv[1]
assert mode in {'partial','immediate','final'}
prefix='repos/neprel/git-harness/actions/runs/49726614858'
def api(path): return subprocess.check_output(['gh','api',path],cwd=root)
def save(name,value): (p/name).write_text(json.dumps(value,indent=2)+'\n')
def sha(b): return hashlib.sha256(b).hexdigest()
def extract(raw,dest):
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        assert all(not Path(n).is_absolute() and '..' not in Path(n).parts for n in z.namelist())
        z.extractall(dest)
        return z.namelist()
run=json.loads(api(prefix+'/attempts/1'))
assert run['head_sha']=='b7b31f80ffaca52b5c183db4b2f0c859700f6f65' and run['run_attempt']==1
if mode=='final': assert run['status']=='completed'
for kind,value in [('run',run),('jobs',json.loads(api(prefix+'/attempts/1/jobs?per_page=100'))),('artifacts',json.loads(api(prefix+'/artifacts?per_page=100')))]: save(mode+'-'+kind+'.json',value)
jobs=json.loads((p/(mode+'-jobs.json')).read_text())
artifacts=[a for a in json.loads((p/(mode+'-artifacts.json')).read_text())['artifacts'] if a['name'].endswith('-1')]
cachefile=p/'artifact-downloads.json'
cached={x['id']:x for x in json.loads(cachefile.read_text())} if cachefile.exists() else {}
(p/'original-artifacts').mkdir(exist_ok=True)
def download(a):
    f=p/'original-artifacts'/(a['name']+'.zip')
    if a['id'] in cached:
        record=cached[a['id']];assert sha(f.read_bytes())==record['sha256'];return record
    raw=api(f"repos/neprel/git-harness/actions/artifacts/{a['id']}/zip")
    f.write_bytes(raw)
    return {'id':a['id'],'name':a['name'],'sha256':sha(raw),'files':extract(raw,p/'artifacts'/a['name'])}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool: downloads=list(pool.map(download,artifacts))
save('artifact-downloads.json',downloads);save(mode+'-artifact-downloads.json',downloads)
reports=[]
for f in sorted((p/'artifacts').rglob('*.json')):
    d=json.loads(f.read_bytes())
    reports.append({'path':str(f.relative_to(p)),'sha256':sha(f.read_bytes()),**{k:d[k] for k in ('tests','failures','errors','skipped','exit','client','suite','platform') if k in d}})
save(mode+'-reports.json',reports)
if mode=='final':
    raw=api(prefix+'/attempts/1/logs');(p/'official-logs.zip').write_bytes(raw);extract(raw,p/'official-logs')
    def annotation(j):return {'job_id':j['id'],'name':j['name'],'annotations':json.loads(api(f"repos/neprel/git-harness/check-runs/{j['id']}/annotations"))}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:save('final-annotations.json',list(pool.map(annotation,jobs['jobs'])))
print(json.dumps({'status':run['status'],'conclusion':run['conclusion'],'jobs':[{'id':j['id'],'name':j['name'],'status':j['status'],'conclusion':j['conclusion']} for j in jobs['jobs']],'bundles':len(downloads),'reports':reports},indent=2))
