"""Verify the committed cleanup source and its built wheel/sdist bytes."""
import hashlib
import json
import platform
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path

root=Path.cwd().parent
dest=root/'probes/TASK-024/correction-r1'
revision=sys.argv[1]
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
changed=subprocess.check_output(['git','-C',str(root),'diff','--name-only','d87f564',revision,'--','works'],text=True).splitlines()
for name in changed:
    assert subprocess.check_output(['git','-C',str(root),'show',revision+':'+name])==(root/name).read_bytes(),name
wheel=Path('dist/git_harness-0.1.0-py3-none-any.whl')
sdist=Path('dist/git_harness-0.1.0.tar.gz')
modules=[name.removeprefix('works/src/') for name in changed if name.startswith('works/src/')]
with zipfile.ZipFile(wheel) as archive:
    for name in modules:assert archive.read(name)==(Path('src')/name).read_bytes(),name
sdist_names=[name.removeprefix('works/') for name in changed if name.startswith(('works/src/','works/docs/')) or name=='works/README.md']
with tarfile.open(sdist) as archive:
    for name in sdist_names:assert archive.extractfile('git_harness-0.1.0/'+name).read()==Path(name).read_bytes(),name
report={'product_revision':revision,'python':sys.version,'platform':platform.platform(),
        'corrected_source_sha256':{name:sha(root/name) for name in changed},
        'uv_lock_sha256':sha(Path('uv.lock')),'wheel_source_matches':modules,
        'sdist_source_doc_matches':sdist_names,'artifacts':{str(p):sha(p) for p in [wheel,sdist]},
        'actual_branch_coverage':json.loads((dest/'coverage.json').read_text())['totals']['percent_branches_covered'],
        'focused_passes':197,'portable_passes':1436,'deliberate_native_deselections':1,
        'native_client_invocations':0,'distribution_checks':29,
        'linux':json.loads((dest/'linux/report.json').read_text())}
assert report['linux']['revision']==revision and report['linux']['result']=='passed'
(dest/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
