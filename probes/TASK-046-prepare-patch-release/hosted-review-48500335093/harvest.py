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
prior=root/'probes/TASK-045-tolerant-native-fields/hosted-review-48486085585-attempt3'
prefix='repos/neprel/git-harness/actions/runs/48500335093'
def api(endpoint):return subprocess.check_output(['gh','api',endpoint],cwd=root)
def save(name,data):(p/name).write_text(json.dumps(data,indent=2)+'\n')
def sha(data):return hashlib.sha256(data).hexdigest()
def extract(raw,dest):
    z=zipfile.ZipFile(io.BytesIO(raw))
    for name in z.namelist():assert not Path(name).is_absolute() and '..' not in Path(name).parts
    z.extractall(dest)
    return z.namelist()
run=json.loads(api(prefix+'/attempts/1'))
assert run['head_sha']=='18b3eab35a925294e7d4589b9fba89df189a723c' and run['run_attempt']==1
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
        old=prior/'artifacts'/(f.parent.name.removesuffix('-1')+'-3')/f.name;b=json.loads(old.read_bytes());diff={k:{'prior':b.get(k),'current':d.get(k)} for k in ('pin','pins','node') if b.get(k)!=d.get(k)}
        provenance.append({'path':str(f.relative_to(p)),'pin':d.get('pin'),'node':d.get('node'),'same_previous045_attempt3':not diff,'differences':diff})
s=json.loads((root/'probes/TASK-046-prepare-patch-release/source.json').read_text());files=s['files'];assert len(files)==440 and sha(json.dumps(files,sort_keys=True,separators=(',',':')).encode())=='0fce9cc00f1bf9a83007a2d39b3f850637edb177587b05b24f1ef3842bb0c67f'
authorized_disk_delta={}
for name,digest in files.items():
    original=subprocess.check_output(['git','show',run['head_sha']+':'+name],cwd=root)
    assert sha(original)==digest,name
    disk=(root/name).read_bytes()
    if sha(disk)!=digest:
        assert name=='.github/workflows/ci.yml',name
        before=json.loads(original);after=json.loads(disk)
        oldstep=[x for x in before['jobs']['native-versions']['steps'] if 'setup-uv@' in x.get('uses','')];newstep=[x for x in after['jobs']['native-versions']['steps'] if 'setup-uv@' in x.get('uses','')]
        assert len(oldstep)==len(newstep)==1 and oldstep[0]['with']['enable-cache'] is True and newstep[0]['with']['enable-cache'] is False
        newstep[0]['with']['enable-cache']=True
        assert before==after,'TASK047 WIP exceeded authorized one-value scope'
        authorized_disk_delta[name]={'old_run_sha256':digest,'current_disk_sha256':sha(disk),'authority':'manager Task047 native-versions enable-cache true-to-false only; accepted046 unchanged'}
index_paths=subprocess.check_output(['git','diff','--cached','--name-only'],cwd=root).decode().splitlines()
assert sha((root/'LICENSE').read_bytes())==s['root_license_sha256']
assert (root/'.github/workflows/release.yml').read_bytes()==subprocess.check_output(['git','show','11c54ddcad7d333a8e7fdf5306a779f81c0c1388:.github/workflows/release.yml'],cwd=root)
preserved=[]
for name in ('hosted-review-48486085585','hosted-review-48486085585-attempt2','hosted-review-48486085585-attempt3','hosted-review-48470024655','hosted-review-48470024655-attempt2'):
    old=root/'probes/TASK-045-tolerant-native-fields'/name;inventory=json.loads((old/'evidence-hashes.json').read_text())
    for path,digest in inventory.items():assert sha((old/path).read_bytes())==digest,path
    preserved.append({'dir':str(old.relative_to(root)),'recorded_files':len(inventory),'unchanged':True})
save('prior-evidence-preservation.json',preserved)
save('final-source-verification.json',{'head':run['head_sha'],'source':'13642be475ce859df1eddf9b1b2a23869a3a97e3','manifest':s['manifest_sha256'],'all440_git_job_match':True,'all440_disk_match_old_run':not authorized_disk_delta,'authorized_TASK047_disk_delta':authorized_disk_delta,'index_empty':not index_paths,'index_paths_observed_read_only':index_paths,'license_release_preserved':True,'old045_evidence_unchanged':True})
result={'run_id':48500335093,'attempt':1,'head':run['head_sha'],'status':run['status'],'conclusion':run['conclusion'],'jobs':[{'id':j['id'],'name':j['name'],'conclusion':j['conclusion']} for j in jobs['jobs']],'bundles':len(artifacts),'reports':reports,'aggregate':{k:sum(r.get(k,0) for r in reports) for k in ('failures','errors','skipped')},'cycles':cycles,'provenance':provenance,'active_watchers':0,'scope':'one exact release-head CI; no new three-run repeat requested'}
save('final-evidence.json',result)
print(json.dumps(result,indent=2))
