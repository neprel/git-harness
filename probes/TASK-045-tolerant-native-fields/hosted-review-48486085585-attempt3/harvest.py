"""Retain and inspect attempt-specific hosted evidence; never trigger a workflow."""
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
prior=p.with_name('hosted-review-48486085585-attempt2')
prefix='repos/neprel/git-harness/actions/runs/48486085585'
def api(endpoint):
    return subprocess.check_output(['gh','api',endpoint],cwd=root)
def save_json(name,data):
    (p/name).write_text(json.dumps(data,indent=2)+'\n')
def sha(data):
    return hashlib.sha256(data).hexdigest()
def extract(raw,directory):
    z=zipfile.ZipFile(io.BytesIO(raw))
    for name in z.namelist():
        assert not Path(name).is_absolute() and '..' not in Path(name).parts
    z.extractall(directory)
    return z.namelist()

run=json.loads(api(prefix+'/attempts/3'))
assert run['run_attempt']==3 and run['head_sha']=='11c54ddcad7d333a8e7fdf5306a779f81c0c1388'
assert run['status']=='completed','Do not harvest a partial run as final'
save_json('final-run.json',run)
jobs=json.loads(api(prefix+'/attempts/3/jobs?per_page=100'))
save_json('final-jobs.json',jobs)
all_artifacts=json.loads(api(prefix+'/artifacts?per_page=100'))
save_json('final-artifacts-all-attempts.json',all_artifacts)
artifacts=[a for a in all_artifacts['artifacts'] if a['name'].endswith('-3')]
save_json('final-artifacts.json',{'selection':'exact attempt suffix -3; priorattempts1+2 excluded','artifacts':artifacts})
cached={x['id']:x for x in json.loads((p/'partial-artifact-downloads.json').read_text())}
def download(a):
    if a['id'] in cached:
        record=cached[a['id']]
        assert sha((p/'original-artifacts'/(a['name']+'.zip')).read_bytes())==record['sha256']
        return record
    raw=api(f"repos/neprel/git-harness/actions/artifacts/{a['id']}/zip")
    (p/'original-artifacts'/(a['name']+'.zip')).write_bytes(raw)
    files=extract(raw,p/'artifacts'/a['name'])
    return {'id':a['id'],'name':a['name'],'sha256':sha(raw),'files':files}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    downloads=list(pool.map(download,artifacts))
save_json('artifact-downloads.json',downloads)
raw=api(prefix+'/attempts/3/logs')
(p/'official-logs.zip').write_bytes(raw)
extract(raw,p/'official-logs')
def annotations(job):
    return {'job_id':job['id'],'name':job['name'],'annotations':json.loads(api(f"repos/neprel/git-harness/check-runs/{job['id']}/annotations"))}
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    save_json('final-annotations.json',list(pool.map(annotations,jobs['jobs'])))

reports=[];cycles=[];pins=[]
for f in sorted((p/'artifacts').rglob('*.json')):
    d=json.loads(f.read_bytes())
    reports.append({'path':str(f.relative_to(p)),'sha256':sha(f.read_bytes()),**{k:d[k] for k in ('tests','failures','errors','skipped','exit','client','suite','platform','branch_coverage') if k in d}})
    if d.get('suite')=='cycle' and d.get('diagnostics',{}).get('text') is not None:
        diag=d['diagnostics'];text=diag['text'].encode()
        assert len(text)==diag['text_bytes'] and sha(text)==diag['text_sha256']
        if diag['redacted'] is False:
            assert len(text)==diag['bytes'] and sha(text)==diag['sha256']
        name=d['platform']+'-cycle-diagnostics.log'
        (p/name).write_bytes(text)
        lines=text.decode().splitlines();unique=sorted(set(lines))
        save_json(d['platform']+'-cycle-distinct-lines.json',unique)
        cycles.append({'platform':d['platform'],'status':diag['status'],'bytes':diag['bytes'],'sha256':diag['sha256'],'text_bytes':len(text),'text_sha256':sha(text),'redacted':diag['redacted'],'lines':len(lines),'distinct_lines':len(unique),'unexpected_error_or_escape_lines':[s for s in lines if re.search(r'\b(error|exception|traceback)\b|\x1b',s,re.I)],'log':name})
    if 'pin' in d or 'node' in d:
        old=prior/'artifacts'/(f.parent.name.removesuffix('-3')+'-2')/f.name
        before=json.loads(old.read_bytes())
        diff={k:{'prior':before.get(k),'current':d.get(k)} for k in ('pin','pins','node') if before.get(k)!=d.get(k)}
        pins.append({'path':str(f.relative_to(p)),'pin':d.get('pin'),'node':d.get('node'),'same_attempt2':not diff,'differences':diff})
source=root/'probes/TASK-045-tolerant-native-fields/post-exit-pane-implementation/source.json'
s=json.loads(source.read_text());files=s['product_files']|s['workflow_files']
assert len(files)==440 and sha(source.read_bytes())=='13e23829782c63f486f85615be20aeabb19ceb5688866f2119cb60af1c1d6fe3'
for f,h in files.items():
    assert sha((root/f).read_bytes())==h,f
    assert sha(subprocess.check_output(['git','show',run['head_sha']+':'+f],cwd=root))==h,f
assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=root).strip()
assert sha((root/'LICENSE').read_bytes())=='fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341'
for f,h in json.loads((prior/'evidence-hashes.json').read_text()).items():
    assert sha((prior/f).read_bytes())==h,f
assert sha((root/'.github/workflows/release.yml').read_bytes())==s['release_unchanged_sha256']
for name in ('hosted-review-48486085585','hosted-review-48470024655','hosted-review-48470024655-attempt2'):
    previous=p.with_name(name)
    for f,h in json.loads((previous/'evidence-hashes.json').read_text()).items():
        assert sha((previous/f).read_bytes())==h,f
save_json('final-source-verification.json',{'head':run['head_sha'],'all440_git_and_disk_match':True,'index_empty':True,'license_preserved':True,'attempt2_all_recorded_hashes_unchanged':True})
summary={'run_id':48486085585,'attempt':3,'head':run['head_sha'],'status':run['status'],'conclusion':run['conclusion'],'jobs':[{'id':j['id'],'name':j['name'],'conclusion':j['conclusion']} for j in jobs['jobs']],'bundles':len(artifacts),'reports':reports,'aggregate':{k:sum(r.get(k,0) for r in reports) for k in ('failures','errors','skipped')},'cycles':cycles,'provenance':pins,'active_watchers':0}
save_json('final-evidence.json',summary)
print(json.dumps({k:v for k,v in summary.items() if k not in ('reports','provenance')},indent=2))
print('REPORTS',json.dumps(reports,indent=2))
print('PROVENANCE_DIFFERENCES',json.dumps([r for r in pins if not r['same_attempt2']],indent=2))
