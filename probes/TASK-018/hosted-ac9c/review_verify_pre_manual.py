import subprocess,json,hashlib,zipfile,io
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
r=Path('/Users/neprel/W/Dev/N/git-harness'); p=r/'probes/TASK-018/hosted-ac9c'; head='ac9ce28e4f47d213fde672e05d537b47077e2880'; merge='250e660aaa22b1906248c5295ba702b266382217'
def api(path): return json.loads(subprocess.check_output(['gh','api','repos/neprel/git-harness/'+path]))
paths=['actions/runs/46823880731','actions/runs/46823880734','actions/runs/46823880731/jobs?per_page=100','actions/runs/46823880734/jobs?per_page=100','actions/runs/46823880731/artifacts','actions/runs/46823880734/artifacts','git/commits/'+merge,'actions/runs/46825344541']
with ThreadPoolExecutor(max_workers=4) as pool: data=list(pool.map(api,paths))
for run in data[:2]: assert run['head_sha']==head and run['status']=='completed' and run['conclusion']=='success'
tree=subprocess.check_output(['git','rev-parse',head+'^{tree}'],cwd=r,text=True).strip(); assert data[6]['tree']['sha']==tree
assert not subprocess.check_output(['git','diff','--name-only','b961611b',head,'--','works','.github'],cwd=r)
items=[]
for kind,meta in zip(('ci','pr'),data[4:6]):
 for a in meta['artifacts']:
  if a['name'].startswith('portable-') or a['id']==15577401384: items.append((kind,a))
def check(item):
 kind,a=item; raw=subprocess.check_output(['gh','api','repos/neprel/git-harness/actions/artifacts/'+str(a['id'])+'/zip']); sha=hashlib.sha256(raw).hexdigest(); assert sha==a['digest'].removeprefix('sha256:'); matches=[]
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  if a['name'].startswith('portable-'):
   n=next(n for n in z.namelist() if n.endswith('portable.json')); b=z.read(n); f=kind+'-'+a['name']+'.json'; assert b==(p/f).read_bytes(); v=json.loads(b); assert (v['tests'],v['failures'],v['errors'],v['skipped'])==(3472,0,0,0); assert v['branch_coverage']>=85 and v['commit'] in (head,merge); matches.append({'file':f,'tests':v['tests'],'branch_coverage':v['branch_coverage'],'commit':v['commit']})
  else:
   saved=json.loads((p/'native-artifact.json').read_text()); assert sha==saved['artifact_zip_sha256']; assert a['workflow_run']['id']==46823880731 and a['workflow_run']['head_sha']==head
   for c in saved['cases']:
    f=c['file']; n=next(n for n in z.namelist() if n==f or n.endswith('/'+f)); b=z.read(n); assert b==(p/f).read_bytes(); v=json.loads(b); assert (v['tests'],v['failures'],v['errors'],v['skipped'])==(c['tests'],0,0,0); matches.append({'file':f,'tests':v['tests']})
 return {'artifact_id':a['id'],'name':kind+'-'+a['name'],'zip_sha256':sha,'live_digest_and_saved_bytes_match':True,'reports':matches}
with ThreadPoolExecutor(max_workers=4) as pool: artifacts=list(pool.map(check,items))
assert len(artifacts)==13
jobs=[]
for run,group in zip(data[:2],data[2:4]):
 js=group['jobs']; assert sum(j['conclusion']=='success' for j in js)==12
 assert all(j['conclusion']=='success' or (run['id']==46823880734 and j['name'] in {'native-acceptance','build','publish'} and j['conclusion']=='skipped') for j in js)
 jobs.append({'run':run['id'],'event':run['event'],'head_sha':run['head_sha'],'conclusion':run['conclusion'],'jobs':[{'name':j['name'],'conclusion':j['conclusion']} for j in js]})
manual=data[7]; assert manual['event']=='workflow_dispatch' and manual['head_sha']==head
v={'head':head,'reviewed_source':'b961611bf37d405fa879fcfb1f8cdb1cf2da63c7','works_and_workflows_identical':True,'pr_merge':merge,'identical_full_tree':tree,'runs':jobs,'artifacts':artifacts,'native_tests':11,'native_failures_errors_skips':0,'portable_reports':12,'foundation_success_jobs':sum('foundation' in j['name'].lower() and j['conclusion']=='success' for x in jobs for j in x['jobs']),'manual_at_observation':{'id':manual['id'],'head':manual['head_sha'],'status':manual['status'],'conclusion':manual['conclusion']},'native_invocations':0}
(p/'review-pre-manual-evidence.json').write_text(json.dumps(v,indent=2)+'\n'); print(json.dumps({k:v[k] for k in ('head','identical_full_tree','native_tests','portable_reports','foundation_success_jobs','manual_at_observation')}))
