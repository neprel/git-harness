"""Read-only exact release-head CI evidence retention; never trigger a workflow."""
import concurrent.futures
import hashlib
import io
import json
import re
import subprocess
import zipfile
from pathlib import Path

p=Path(__file__).resolve().parent
root=p.parents[2]
prior=root/'probes/TASK-046-prepare-patch-release/hosted-review-48503772943'
prefix='repos/neprel/git-harness/actions/runs/49072216355'
def api(endpoint):return subprocess.check_output(['gh','api',endpoint],cwd=root)
def save(name,data):(p/name).write_text(json.dumps(data,indent=2)+'\n')
def sha(data):return hashlib.sha256(data).hexdigest()
def extract(raw,dest):
    z=zipfile.ZipFile(io.BytesIO(raw))
    for name in z.namelist():assert not Path(name).is_absolute() and '..' not in Path(name).parts
    z.extractall(dest)
    return z.namelist()
run=json.loads(api(prefix+'/attempts/1'))
assert run['head_sha']=='17ad76368c5a0460e7fd9a6dab6a4101214813c1' and run['run_attempt']==1
assert run['status']=='completed','Do not call a partial CI final'
save('final-run.json',run)
jobs=json.loads(api(prefix+'/attempts/1/jobs?per_page=100'));save('final-jobs.json',jobs)
all_artifacts=json.loads(api(prefix+'/artifacts?per_page=100'));save('final-artifacts-all.json',all_artifacts)
artifacts=[a for a in all_artifacts['artifacts'] if a['name'].endswith('-1')];save('final-artifacts.json',{'artifacts':artifacts})
cached={x['id']:x for x in json.loads((p/'partial-artifact-downloads.json').read_text())}
def download(a):
    if a['id'] in cached:
        record=cached[a['id']];assert sha((p/'original-artifacts'/(a['name']+'.zip')).read_bytes())==record['sha256'];return record
    raw=api(f"repos/neprel/git-harness/actions/artifacts/{a['id']}/zip");(p/'original-artifacts'/(a['name']+'.zip')).write_bytes(raw)
    return {'id':a['id'],'name':a['name'],'sha256':sha(raw),'files':extract(raw,p/'artifacts'/a['name'])}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:save('artifact-downloads.json',list(pool.map(download,artifacts)))
raw=api(prefix+'/attempts/1/logs');(p/'official-logs.zip').write_bytes(raw);extract(raw,p/'official-logs')
def annotations(j):return {'job_id':j['id'],'name':j['name'],'annotations':json.loads(api(f"repos/neprel/git-harness/check-runs/{j['id']}/annotations"))}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:save('final-annotations.json',list(pool.map(annotations,jobs['jobs'])))
reports=[];cycles=[];provenance=[]
for f in sorted((p/'artifacts').rglob('*.json')):
    d=json.loads(f.read_bytes());reports.append({'path':str(f.relative_to(p)),'sha256':sha(f.read_bytes()),**{k:d[k] for k in ('tests','failures','errors','skipped','exit','client','suite','platform','branch_coverage') if k in d}})
    if d.get('suite')=='cycle' and d.get('diagnostics',{}).get('text') is not None:
        q=d['diagnostics'];raw=q['text'].encode();assert len(raw)==q['text_bytes'] and sha(raw)==q['text_sha256']
        if q['redacted'] is False:assert len(raw)==q['bytes'] and sha(raw)==q['sha256']
        name=d['platform']+'-cycle-diagnostics.log';(p/name).write_bytes(raw);lines=raw.decode().splitlines();unique=sorted(set(lines));save(d['platform']+'-cycle-distinct-lines.json',unique)
        cycles.append({'platform':d['platform'],'status':q['status'],'bytes':q['bytes'],'sha256':q['sha256'],'text_bytes':len(raw),'text_sha256':sha(raw),'redacted':q['redacted'],'lines':len(lines),'distinct_lines':len(unique),'unexpected_error_or_escape_lines':[x for x in lines if re.search(r'\b(error|exception|traceback)\b|\x1b',x,re.I)],'log':name})
    if 'pin' in d or 'node' in d:
        old=prior/'artifacts'/(f.parent.name.removesuffix('-1')+'-1')/f.name;b=json.loads(old.read_bytes());diff={k:{'prior':b.get(k),'current':d.get(k)} for k in ('pin','pins','node') if b.get(k)!=d.get(k)}
        provenance.append({'path':str(f.relative_to(p)),'pin':d.get('pin'),'node':d.get('node'),'same_previous_released_ci48503772943':not diff,'differences':diff})
s=json.loads((root/'probes/TASK-049-latest-client-mock-requests/cycle-consumer-correction/source.json').read_text());files=s['files'];assert len(files)==440 and sha(json.dumps(files,sort_keys=True,separators=(',',':')).encode())=='272dba2918c70543ee43413c967caa18a31704edb74501bad94689377885737d'
authorized_disk_delta={}
for name,digest in files.items():
    original=subprocess.check_output(['git','show',run['head_sha']+':'+name],cwd=root)
    assert sha(original)==digest,name
    disk=(root/name).read_bytes()
    assert sha(disk)==digest,name
index_paths=subprocess.check_output(['git','diff','--cached','--name-only'],cwd=root).decode().splitlines()
assert sha((root/'LICENSE').read_bytes())==s['root_license_sha256']
assert (root/'.github/workflows/release.yml').read_bytes()==subprocess.check_output(['git','show','11c54ddcad7d333a8e7fdf5306a779f81c0c1388:.github/workflows/release.yml'],cwd=root)
preserved=[]
for name in ('hosted-review-48486085585','hosted-review-48486085585-attempt2','hosted-review-48486085585-attempt3','hosted-review-48470024655','hosted-review-48470024655-attempt2'):
    old=root/'probes/TASK-045-tolerant-native-fields'/name;inventory=json.loads((old/'evidence-hashes.json').read_text())
    for path,digest in inventory.items():assert sha((old/path).read_bytes())==digest,path
    preserved.append({'dir':str(old.relative_to(root)),'recorded_files':len(inventory),'unchanged':True})
save('prior-evidence-preservation.json',preserved)
save('final-source-verification.json',{'head':run['head_sha'],'source':'a1fa1a7433e75fe666ac0f5c6d3168d0d0517a02','manifest':s['all_source_manifest_sha256'],'all440_git_job_match':True,'all440_disk_match':True,'index_empty':not index_paths,'index_paths_observed_read_only':index_paths,'license_release_preserved':True,'old045_evidence_unchanged':True})
result={'run_id':49072216355,'attempt':1,'head':run['head_sha'],'status':run['status'],'conclusion':run['conclusion'],'jobs':[{'id':j['id'],'name':j['name'],'conclusion':j['conclusion']} for j in jobs['jobs']],'bundles':len(artifacts),'reports':reports,'aggregate':{k:sum(r.get(k,0) for r in reports) for k in ('failures','errors','skipped')},'cycles':cycles,'provenance':provenance,'active_watchers':0,'scope':'one exact release-head CI; no new three-run repeat requested'}
save('final-evidence.json',result)
print(json.dumps(result,indent=2))
