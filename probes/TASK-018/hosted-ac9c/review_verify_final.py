import subprocess,json,hashlib,zipfile,io,tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
r=Path('/Users/neprel/W/Dev/N/git-harness'); p=r/'probes/TASK-018/hosted-ac9c'; head='ac9ce28e4f47d213fde672e05d537b47077e2880'; run=46825344541; temp=Path(tempfile.mkdtemp(prefix='task018-review-ac9-final-'))
def api(path): return json.loads(subprocess.check_output(['gh','api','repos/neprel/git-harness/'+path]))
with ThreadPoolExecutor(max_workers=3) as pool: data=list(pool.map(api,[f'actions/runs/{run}',f'actions/runs/{run}/jobs?per_page=100',f'actions/runs/{run}/artifacts']))
assert data[0]['head_sha']==head and data[0]['event']=='workflow_dispatch' and data[0]['status']=='completed' and data[0]['conclusion']=='success'
js=data[1]['jobs']; assert all(j['conclusion']=='success' or (j['name']=='publish' and j['conclusion']=='skipped') for j in js); assert next(j for j in js if j['name']=='build')['conclusion']=='success'
items=[a for a in data[2]['artifacts'] if a['name'].startswith('portable-') or a['id'] in (15578146995,15577708656)]; assert len(items)==8
files={}
def check(a):
 raw=subprocess.check_output(['gh','api','repos/neprel/git-harness/actions/artifacts/'+str(a['id'])+'/zip']); sha=hashlib.sha256(raw).hexdigest(); assert sha==a['digest'].removeprefix('sha256:'); assert a['workflow_run']['id']==run and a['workflow_run']['head_sha']==head; path=temp/(str(a['id'])+'.zip'); path.write_bytes(raw); matches=[]
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  if a['name'].startswith('portable-'):
   n=next(n for n in z.namelist() if n.endswith('portable.json')); b=z.read(n); f='manual-'+a['name']+'.json'; assert b==(p/f).read_bytes(); v=json.loads(b); assert (v['tests'],v['failures'],v['errors'],v['skipped'])==(3472,0,0,0); assert v['branch_coverage']>=85 and v['commit']==head; matches.append({'file':f,'tests':v['tests'],'branch_coverage':v['branch_coverage']})
  elif a['id']==15578146995:
   meta=json.loads((p/'manual-native-artifact.json').read_text()); assert sha==meta['artifact_zip_sha256']
   for item in meta['cases']:
    f=item['file']; plain=f.removeprefix('manual-'); n=next(n for n in z.namelist() if n==plain or n.endswith('/'+plain)); b=z.read(n); assert b==(p/f).read_bytes(); v=json.loads(b); assert (v['tests'],v['failures'],v['errors'],v['skipped'])==(item['tests'],0,0,0); matches.append({'file':f,'tests':v['tests']})
  else:
   meta=json.loads((p/'distribution-artifact.json').read_text()); assert sha==meta['artifact_zip_sha256']; assert len(z.namelist())==2
   for item in meta['files']:
    f=item['filename']; b=z.read(f); assert len(b)==item['bytes'] and hashlib.sha256(b).hexdigest()==item['sha256']; (temp/f).write_bytes(b); files[f]=item['sha256']; matches.append(item)
 return {'artifact_id':a['id'],'name':a['name'],'zip_sha256':sha,'live_digest_head_run_and_saved_bytes_match':True,'reports_or_files':matches}
with ThreadPoolExecutor(max_workers=4) as pool: rows=list(pool.map(check,items))
v={'head':head,'manual_run':run,'event':data[0]['event'],'conclusion':data[0]['conclusion'],'jobs':[{'name':j['name'],'conclusion':j['conclusion'],'id':j['id']} for j in js],'artifacts':rows,'native_tests':11,'native_failures_errors_skips':0,'manual_portable_reports':6,'manual_foundation_passes':sum('foundation' in j['name'].lower() for j in js),'reviewer_native_invocations':0,'distributions_rebuilt':False}
(p/'review-final-artifacts.json').write_text(json.dumps(v,indent=2)+'\n'); Path('/tmp/task018-review-ac9-final-location').write_text(str(temp)); print(json.dumps({'head':head,'artifacts_verified':len(rows),'private_exact_artifact_directory':str(temp),'build':'success','publish':'skipped'}))
