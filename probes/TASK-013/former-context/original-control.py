"""Run the new context regressions against the preceding immutable implementation."""
import io,json,os,subprocess,sys,tarfile,tempfile
from pathlib import Path

root=Path.cwd().parent;out=root/'probes/TASK-013/former-context'
revision='1fdb5d846c65578b7bee529f4b6545350eafc8cf'
with tempfile.TemporaryDirectory(prefix='task013-former-context-control-') as directory:
    with tarfile.open(fileobj=io.BytesIO(subprocess.check_output(['git','-C',str(root),'archive',revision,'works']))) as archive:
        archive.extractall(directory,filter='data')
    works=Path(directory)/'works'
    (works/'tests/unit/test_activation.py').write_bytes((root/'works/tests/unit/test_activation.py').read_bytes())
    environment={**os.environ,'PYTHONPATH':str(works/'src')+os.pathsep+str(works)}
    selection='former_history_read or equivalent_reentered or former_read_does_not or selected_missing_proof or launch_probes_distinct_reentered or all_retained_writer'
    code='import pathlib,git_harness,pytest; assert pathlib.Path(git_harness.__file__).is_relative_to('+repr(str(works/'src'))+'); raise SystemExit(pytest.main('+repr(['tests/unit/test_activation.py','-k',selection,'--no-cov','-q','--tb=short'])+'))'
    result=subprocess.run([sys.executable,'-c',code],cwd=works,env=environment,capture_output=True,text=True,timeout=60)
    (out/'original-control.log').write_text(result.stdout+result.stderr)
    assert result.returncode==1,(result.returncode,result.stdout,result.stderr)
    assert 'failed' in result.stdout and 'ERROR collecting' not in result.stdout
    summary={'source_revision':revision,'origin_assertion':'old archive src verified before pytest','exit':result.returncode,'expected':'new retained-context regressions fail; old selected-proof guard remains intact'}
    (out/'original-control.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary))
