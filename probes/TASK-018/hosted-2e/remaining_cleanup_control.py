"""Actual Python-only controls of the exact diagnostic failure-finally block."""
import ast
import json
import subprocess
import tempfile
from pathlib import Path

probe = Path.cwd().parent / 'probes/TASK-018/hosted-2e'
module = ast.parse((probe/'run_remaining_diagnostics.py').read_text())
loop = next(n for n in module.body if isinstance(n,ast.For))
block = next(n for n in loop.body if isinstance(n,ast.Try))
code = compile(ast.Module(body=block.finalbody,type_ignores=[]),'exact-corrected-finally','exec')
image = 'sha256:456eb1babf2577227e4779597935fa1102e8498b77fede347c287be09ec26e6a'
before = set(subprocess.check_output(['docker','ps','-aq','--no-trunc']).splitlines())
results = []
for label in ('malformed','missing','unwritable-export','valid'):
    program = ('from pathlib import Path;Path("/tmp/failed-diagnostic.json").write_text('
               + repr('{' if label=='malformed' else '{"scope":"Python-only","exit":0}') + ')')
    if label=='missing': program='pass'
    container = subprocess.check_output(['docker','create','--network','none','--cap-drop','ALL',
        '--entrypoint','/usr/local/bin/python',image,'-I','-S','-c',program],text=True).strip()
    try:
        subprocess.run(['docker','start','--attach',container],check=True,capture_output=True)
        with tempfile.TemporaryDirectory(prefix='task018-corrected-cleanup-') as temporary:
            root = Path(temporary)
            if label=='unwritable-export': (root/'remaining-diagnostic-python-control.json').mkdir()
            scope = {'container':container,'subprocess':subprocess,'tempfile':tempfile,'Path':Path,
                     'json':json,'record':{'inner_exit':0},'results':[],'client':'python-control','probe':root}
            exec(code,scope)
            record = scope['results'][0]
            assert record['container_absence_verified'] and record['container_remove_exit']==0, record
            assert record['diagnostic_failed'] is (label!='valid')
            if label=='malformed': assert record['report_export_error_type']=='JSONDecodeError'
            if label=='unwritable-export': assert record['report_export_error_type']=='IsADirectoryError'
            results.append({'control':label,**record,'native_invocations':0})
    finally:
        # Only fallback for a failed control; normal source already removed it.
        if subprocess.run(['docker','inspect',container],capture_output=True).returncode==0:
            subprocess.run(['docker','rm','--force',container],check=True,capture_output=True)
after = set(subprocess.check_output(['docker','ps','-aq','--no-trunc']).splitlines())
(probe/'remaining-cleanup-controls.json').write_text(json.dumps(results,indent=2)+'\n')
(probe/'remaining-cleanup-inventory.json').write_text(json.dumps({'before_count':len(before),'after_count':len(after),'restored':before==after})+'\n')
assert before==after
print(json.dumps(results,indent=2))
