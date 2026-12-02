"""Immutable pre-correction control for enrolled memory read/probe instance matching."""
import io,json,os,subprocess,sys,tarfile,tempfile
from pathlib import Path
root=Path.cwd().parent;out=root/'probes/TASK-013/history-context';revision='730b5a10c2ca7ad056d883f4d4c689d19c5f3c88'
with tempfile.TemporaryDirectory(prefix='task013-memory-r1-control-') as directory:
    raw=subprocess.check_output(['git','-C',str(root),'archive',revision,'works'])
    with tarfile.open(fileobj=io.BytesIO(raw)) as archive:archive.extractall(directory,filter='data')
    works=Path(directory)/'works';path='tests/unit/test_opencode_origin.py'
    (works/path).write_bytes((root/'works'/path).read_bytes())
    env={**os.environ,'PYTHONPATH':str(works/'src')+os.pathsep+str(works)}
    args=[path,'-k','enrolled_memory_read_and_activity_require_saved_exact_instance','--no-cov','-q','--tb=short']
    code='import pathlib,git_harness,pytest;assert pathlib.Path(git_harness.__file__).is_relative_to('+repr(str(works/'src'))+');raise SystemExit(pytest.main('+repr(args)+'))'
    result=subprocess.run([sys.executable,'-c',code],cwd=works,env=env,capture_output=True,text=True,timeout=60)
    (out/'r1-control.log').write_text(result.stdout+result.stderr)
    assert result.returncode==1 and '4 failed, 2 passed' in result.stdout,(result.returncode,result.stdout,result.stderr)
    value={'source_revision':revision,'origin_assertion':'old immutable archive source verified before pytest','result':'4 expected wrong PID/birth read/probe failures; 2 same-instance preservation passes','exit':result.returncode}
    (out/'r1-control.json').write_text(json.dumps(value,indent=2)+'\n')
print(json.dumps(value))
