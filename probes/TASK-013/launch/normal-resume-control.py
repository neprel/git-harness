"""Immutable old source control for the narrow dead-view/live-backend activity correction."""
import io,json,os,subprocess,sys,tarfile,tempfile
from pathlib import Path
root=Path.cwd().parent;out=root/'probes/TASK-013/launch'
revision='a184b55e9a9fcc6b1093a1920af2fe7b929364b3'
with tempfile.TemporaryDirectory(prefix='task013-normal-resume-control-') as directory:
    raw=subprocess.check_output(['git','-C',str(root),'archive',revision,'works'])
    with tarfile.open(fileobj=io.BytesIO(raw)) as archive:archive.extractall(directory,filter='data')
    works=Path(directory)/'works'
    path='tests/unit/test_opencode_witness.py';(works/path).write_bytes((root/'works'/path).read_bytes())
    env={**os.environ,'PYTHONPATH':str(works/'src')+os.pathsep+str(works)}
    args=['tests/unit/test_opencode_witness.py','-k','activity_checks_exact_view_death or dead_view_still_requires','--no-cov','-q','--tb=short']
    code='import pathlib,git_harness,pytest;assert pathlib.Path(git_harness.__file__).is_relative_to('+repr(str(works/'src'))+');raise SystemExit(pytest.main('+repr(args)+'))'
    result=subprocess.run([sys.executable,'-c',code],cwd=works,env=env,capture_output=True,text=True,timeout=60)
    (out/'normal-resume-control.log').write_text(result.stdout+result.stderr)
    assert result.returncode==1 and '2 failed, 8 passed' in result.stdout,(result.returncode,result.stdout,result.stderr)
    value={'source_revision':revision,'origin_assertion':'old immutable archive src verified before pytest','expected':'2 idle dead/reused-view failures, 8 preservation passes','exit':result.returncode}
    (out/'normal-resume-control.json').write_text(json.dumps(value,indent=2)+'\n')
print(json.dumps(value))
