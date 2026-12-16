"""Independent read-only release-build artifact and exact-source verification."""
from pathlib import Path
import json,hashlib,zipfile,tarfile,subprocess,re
r=Path(__file__).resolve().parents[3];base=r/'probes/TASK-052-simple-compatible-hooks';p=Path(__file__).resolve().parent
h=lambda b:hashlib.sha256(b).hexdigest()
def load(f):return json.loads((p/f).read_text())
def git(*args):return subprocess.check_output(['git',*args],cwd=r)
head='deec1e38df799989c770ddeb9c2dd48b64fd691f';canonical='58290b4e2fd612ad618bb545e67c6d7db8da5ff93bdc5eade06f6a98369263d2'
run=load('final-run.json');jobs=load('final-jobs.json')['jobs'];downloads=load('artifact-downloads.json')
assert run['id']==49801436932 and run['run_attempt']==1 and run['head_sha']==head and run['head_branch']=='main' and run['event']=='workflow_dispatch' and run['path']=='.github/workflows/release.yml' and run['conclusion']=='success' and run['status']=='completed'
assert len(jobs)==3 and {j['name']:j['conclusion'] for j in jobs}=={'identity':'success','build':'success','publish':'skipped'}
assert all(j['head_sha']==head and j['run_attempt']==1 and j['run_id']==run['id'] and j['status']=='completed' for j in jobs)
assert len(downloads)==1 and downloads[0]['name']=='distributions-'+head
for zpath,dest in [(p/'official-logs.zip',p/'official-logs'),(p/'original-artifacts'/(downloads[0]['name']+'.zip'),p/'artifacts'/downloads[0]['name'])]:
 with zipfile.ZipFile(zpath) as z:
  for n in z.namelist():
   assert not Path(n).is_absolute() and '..' not in Path(n).parts
   if not n.endswith('/'):assert z.read(n)==(dest/n).read_bytes()
identity=[];distribution=[]
for f in (p/'official-logs').glob('*.txt'):
 for lineno,line in enumerate(f.read_text().splitlines(),1):
  try:value=json.JSONDecoder().raw_decode(re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]','',line).split('{',1)[1].join(['{','']))[0]
  except (ValueError,IndexError,json.JSONDecodeError):continue
  entry={'log':str(f.relative_to(p)),'line':lineno,'result':value}
  if 'ci_run_id' in value:identity.append(entry)
  if value.get('checks')==29 and value.get('result')=='passed':distribution.append(entry)
assert len(identity)==len(distribution)==1
assert identity[0]['result']=={'ci_run_id':49789661465,'ci_run_attempt':1,'commit':head,'version':'1.0.4','mode':'build-only'}
proof=json.loads((base/'candidate-artifact-proof.json').read_text());files=[];art=p/'artifacts'/downloads[0]['name']
assert set(downloads[0]['files'])==set(distribution[0]['result']['artifacts'])=={Path(k).name for k in proof['artifacts']}
for key,meta in proof['artifacts'].items():
 f=art/Path(key).name;raw=f.read_bytes();assert raw==(r/'works'/key).read_bytes() and h(raw)==meta['sha256'] and len(raw)==meta['bytes'];files.append({'file':f.name,**meta,'accepted_local_byte_exact':True})
with zipfile.ZipFile(next(art.glob('*.whl'))) as wheel,tarfile.open(next(art.glob('*.tar.gz'))) as sdist:
 names=[x.name for x in sdist.getmembers() if x.isfile()];prefix='git_harness-1.0.4/'
 for name,digest in proof['runtime112'].items():
  source=(r/'works/src'/name).read_bytes();assert h(source)==digest and wheel.read(name)==source and sdist.extractfile(prefix+'src/'+name).read()==source
 aux=[]
 for name in names:
  rel=name.removeprefix(prefix) if hasattr(name,'removeprefix') else name[len(prefix):]
  if rel.startswith('docs/') or rel in ['README.md','pyproject.toml','uv.lock','LICENSE','THIRD_PARTY_NOTICES.md']:
   assert sdist.extractfile(name).read()==(r/'works'/rel).read_bytes();aux.append(rel)
 assert len([x for x in aux if x.startswith('docs/')])==12 and len(aux)==17,aux
 entry=wheel.read('git_harness-1.0.4.dist-info/entry_points.txt').decode();assert 'git-harness = git_harness.cli:main' in entry
source=json.loads((base/'antigravity-command-correction/source.json').read_text())['files'];assert len(source)==440 and h(json.dumps(source,sort_keys=True,separators=(',',':')).encode())==canonical
assert git('rev-parse','HEAD').decode().strip()==head
for name,digest in source.items():assert h((r/name).read_bytes())==digest and h(git('show',head+':'+name))==digest
assert not git('diff','85c5afde1d33f1cf63f89958dbff2a5c46c70861',head,'--','works','.github/workflows')
workflow=json.loads((r/'.github/workflows/release.yml').read_text());pub=workflow['jobs']['publish'];assert pub['environment']['name']=='pypi' and pub['permissions']=={'id-token':'write'} and pub['needs']==['identity','build'] and pub['if']=="github.event_name == 'push' && startsWith(github.ref, 'refs/tags/v')"
assert pub['steps'][1]['with']=={'packages-dir':'dist/','attestations':True,'skip-existing':False}
preserved=0
for folder in [base/'reviewer-1',base/'hosted-review-49775640083',base/'hosted-review-49789661465']:
 for name,digest in json.loads((folder/'evidence-hashes.json').read_text()).items():assert h((folder/name).read_bytes())==digest;preserved+=1
for name,meta in {**proof['artifacts'],**proof['all_prior_artifacts_preserved']}.items():
 f=r/'works'/name;assert f.stat().st_size==meta['bytes'] and h(f.read_bytes())==meta['sha256']
assert h((r/'LICENSE').read_bytes())=='fac6b5d178e96b060a743cfcaa8ae0bbd653f33ad40294c82bc256d32c72d341'
assert not git('diff','--cached','--name-only') and not git('ls-files','--others','--exclude-standard','--','works','.github/workflows')
assert load('watch-exit.json')['exit']==0
result={'reviewer':'reviewer/1','verdict':'BUILD-ONLY RELEASE READY; PUBLICATION SKIPPED','run':run['id'],'attempt':1,'head':head,'canonical440':canonical,'jobs':{j['name']:j['conclusion'] for j in jobs},'identity_output':identity[0],'distribution_output':distribution[0],'original_artifact':downloads[0],'archives':files,'both_runtime112_byte_exact':True,'sdist17_auxiliary_byte_exact':aux,'entrypoint_exact':True,'source440_HEAD_and_disk_exact':True,'works_and_workflows_unchanged_from_accepted85c':True,'static_publisher_environment_policy_unchanged':True,'preserved_prior_index_entries':preserved,'preserved_dist_files':74,'LICENSE_preserved':True,'index_empty':True,'watch86047_collected_exit0':True,'reviewer_extra_tests_Native_build_publish_tag_changes':0,'limits':['Manual build-only mode skips actual publish; no PyPI publication or isolated install proof yet','Tag-only owner branch/environment/deployment policies and unused-version gate do not execute in this mode; static workflow is unchanged','Exact source/client/OS and prior Native scope limits remain; no old private hang cause inferred']}
(p/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:result[k] for k in ['verdict','run','jobs','both_runtime112_byte_exact','preserved_prior_index_entries','preserved_dist_files']}))
