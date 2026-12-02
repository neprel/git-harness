from pathlib import Path
import subprocess,zipfile,tarfile,json,hashlib
from email.parser import BytesParser
r=Path('/Users/neprel/W/Dev/N/git-harness'); p=r/'probes/TASK-018/hosted-ac9c'; d=Path(Path('/tmp/task018-review-ac9-final-location').read_text()); rev='ac9ce28e4f47d213fde672e05d537b47077e2880'
def source(path): return subprocess.check_output(['git','show',rev+':'+path],cwd=r)
source_names=subprocess.check_output(['git','ls-tree','-r','--name-only',rev,'works/src/git_harness'],cwd=r,text=True).splitlines()
with zipfile.ZipFile(next(d.glob('*.whl'))) as z:
 runtime=[n for n in z.namelist() if n.startswith('git_harness/')]; assert set(runtime)=={n.removeprefix('works/src/') for n in source_names}
 for n in runtime: assert z.read(n)==source('works/src/'+n)
 metadata=BytesParser().parsebytes(z.read('git_harness-1.0.0.dist-info/METADATA')); assert metadata['Name']=='git-harness' and metadata['Version']=='1.0.0'
 assert z.read('git_harness-1.0.0.dist-info/entry_points.txt').decode().strip()=='[console_scripts]\ngit-harness = git_harness.cli:main'
 for name in ('LICENSE','THIRD_PARTY_NOTICES.md'): assert z.read('git_harness-1.0.0.dist-info/licenses/'+name)==source('works/'+name)
 assert {'git_harness/harnesses/opencode/plugin.ts','git_harness/harnesses/pi/extension.ts'}<=set(runtime)
with tarfile.open(next(d.glob('*.tar.gz'))) as t:
 members=[m for m in t.getmembers() if m.isfile()]; checked=[]
 for m in members:
  path=m.name.split('/',1)[1]
  if path=='PKG-INFO':
   metadata2=BytesParser().parsebytes(t.extractfile(m).read()); assert metadata2['Name']==metadata['Name'] and metadata2['Version']==metadata['Version']; continue
  assert not path.startswith(('tests/','scripts/','agents/','tasks/','probes/')); assert t.extractfile(m).read()==source('works/'+path); checked.append(path)
 assert len(checked)==128
v={'head':rev,'wheel_runtime_files_byte_identical':len(runtime),'sdist_files_byte_identical':len(checked),'metadata_name_version':'git-harness 1.0.0','entrypoint':'git-harness = git_harness.cli:main','typescript_resources_verified':True,'license_and_notice_bytes_match_tested_source':True,'forbidden_development_directories_absent':True,'exact_distributions_not_rebuilt':True,'reviewer_native_invocations':0}
(p/'review-distribution-source.json').write_text(json.dumps(v,indent=2)+'\n'); print(json.dumps(v))
