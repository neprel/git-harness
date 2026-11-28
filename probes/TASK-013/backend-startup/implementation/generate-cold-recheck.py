"""Freeze only the failed promoted cold test, retaining detailed owned evidence."""
import base64
import gzip
import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path

root = Path.cwd().parent
revision = sys.argv[1]
archive = subprocess.check_output(['git', '-C', str(root), 'archive', revision, 'works', '.github/workflows'])
wheel = (root / 'works/dist/git_harness-0.1.0-py3-none-any.whl').read_bytes()
with zipfile.ZipFile(root / 'works/dist/git_harness-0.1.0-py3-none-any.whl') as package:
    for name in package.namelist():
        if name.startswith('git_harness/') and name.endswith(('.py', '.ts')):
            assert package.read(name) == subprocess.check_output(['git', '-C', str(root), 'show', revision + ':works/src/' + name])
script = 'import base64,gzip,hashlib,io,json,os,shutil,subprocess,tarfile\nfrom pathlib import Path\n'
script += 'SOURCE_REVISION=' + repr(revision) + '\n'
script += 'ARCHIVE_SHA=' + repr(hashlib.sha256(archive).hexdigest()) + '\n'
script += 'WHEEL_SHA=' + repr(hashlib.sha256(wheel).hexdigest()) + '\n'
script += 'archive=gzip.decompress(base64.b64decode(' + repr(base64.b64encode(gzip.compress(archive, mtime=0)).decode()) + '))\nassert hashlib.sha256(archive).hexdigest()==ARCHIVE_SHA\n'
script += "with tarfile.open(fileobj=io.BytesIO(archive)) as source:source.extractall('/workspace',filter='data')\n"
script += 'wheel=base64.b64decode(' + repr(base64.b64encode(wheel).decode()) + ')\nassert hashlib.sha256(wheel).hexdigest()==WHEEL_SHA\n'
script += "Path('/tmp/git_harness-0.1.0-py3-none-any.whl').write_bytes(wheel)\n"
script += r'''
import sys
sys.path[:0]=['/workspace/works','/workspace/works/src']
from tests.support.native_isolation import enable_loopback,verify_isolation
from scripts.report_ci import summarize
out=Path('/evidence');out.mkdir()
report={'source_revision':SOURCE_REVISION,'archive_sha256':ARCHIVE_SHA,'wheel_sha256':WHEEL_SHA,'selection':'failed cold test only; three prior passes not rerun'}
try:
 enable_loopback();report['isolation']=verify_isolation()
 report['foundation_sha256']=hashlib.sha256(Path('/workspace/works/tests/support/native_isolation.py').read_bytes()).hexdigest()
 assert report['foundation_sha256']=='60a77e203763d8c0f146de6e15a6455f2d2f5c72d1ae30e20bd3691a28b22950'
 installed=Path('/tmp/task013-installed')
 subprocess.run(['uv','venv','--offline','--python','/workspace/works/.venv/bin/python',str(installed)],check=True,capture_output=True)
 subprocess.run(['uv','pip','install','--offline','--no-deps','--python',str(installed/'bin/python'),'/tmp/git_harness-0.1.0-py3-none-any.whl'],check=True,capture_output=True)
 sites=next((installed/'lib').glob('python*/site-packages'))
 cached=next(Path('/workspace/works/.venv/lib').glob('python*/site-packages'))
 (sites/'fixture-cached-dependencies.pth').write_text(str(cached)+'\n')
 report['runtime_files']={str(p.relative_to('/workspace/works/src')):hashlib.sha256(p.read_bytes()).hexdigest() for p in Path('/workspace/works/src/git_harness').rglob('*') if p.is_file() and p.suffix in {'.py','.ts'}}
 environment={'HOME':'/tmp','PATH':'/usr/local/bin:/usr/bin:/bin','PYTEST_DISABLE_PLUGIN_AUTOLOAD':'1'}
 result=subprocess.run([str(installed/'bin/python'),'-I','-m','pytest','-o','addopts=','-m','native','--strict-markers','-q','--junitxml',str(out/'cold-junit.xml'),'--native-manifest','/opt/native/manifest.json','--native-client','opencode','tests/native/test_opencode.py::test_cold_history_and_core_resume'],env=environment,cwd='/workspace/works',capture_output=True,text=True,timeout=100)
 (out/'cold.stdout').write_text(result.stdout);(out/'cold.stderr').write_text(result.stderr)
 report['exit']=result.returncode;report['counts']=summarize(out/'cold-junit.xml')
 cases=list(Path('/tmp').glob('pytest-of-*/pytest-*/test_cold_history_and_core_resu*/opencode-evidence'))
 assert cases,'retained owned cold evidence is missing'
 shutil.copytree(cases[0],out/'case')
 assert result.returncode==0
 assert report['counts']['tests']==1 and report['counts']['failures']==report['counts']['errors']==report['counts']['skipped']==0
 report['controller']=json.loads((out/'case/controller.json').read_text())
 report['provider']=json.loads((out/'case/provider-count.json').read_text())
 report['result']='passed'
except Exception as error:
 import traceback
 report['result']='failed';report['error']=repr(error);report['traceback']=traceback.format_exc()
finally:(out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2));raise SystemExit(0 if report['result']=='passed' else 1)
'''
compile(script, 'native-cold-test-recheck.py', 'exec')
(root / 'probes/TASK-013/native-cold-test-recheck.py').write_text(script)
print(json.dumps({'source_revision': revision, 'archive_sha256': hashlib.sha256(archive).hexdigest(), 'wheel_sha256': hashlib.sha256(wheel).hexdigest(), 'script_sha256': hashlib.sha256(script.encode()).hexdigest()}))
