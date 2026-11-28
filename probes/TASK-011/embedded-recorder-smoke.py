"""Actual recorder execution; only output file path relocated to local temp."""
import ast,hashlib,json,os,subprocess,sys,tempfile
from pathlib import Path

source=Path('../probes/TASK-011/embedded-hook-recorder.py').read_text()
with tempfile.TemporaryDirectory() as directory:
 output=str(Path(directory)/'hooks.jsonl')
 tree=ast.parse(source)
 class Relocate(ast.NodeTransformer):
  def visit_Constant(self,node):
   return ast.copy_location(ast.Constant(output),node) if node.value=='/evidence/embedded-hooks.jsonl' else node
 code=ast.unparse(ast.fix_missing_locations(Relocate().visit(tree)))
 environment=dict(os.environ,TASK011_DUMMY_SENTINEL='TASK011_TEST_SENTINEL',TASK011_SELECTED_TARGET=str(Path(directory)/'selected.json'),TASK011_UNRELATED='MUST_NOT_RECORD')
 for event in ['SessionStart','SessionEnd']:
  payload={'session_id':'synthetic','cwd':directory,'transcript_path':None,'hook_event_name':event,'unrelated_payload':'MUST_NOT_RECORD'}
  result=subprocess.run([sys.executable,'-I','-c',code],input=json.dumps(payload),text=True,capture_output=True,env=environment,timeout=5)
  assert result.returncode==0 and not result.stdout and not result.stderr, (result.returncode,result.stdout,result.stderr)
 raw=Path(output).read_text();assert 'MUST_NOT_RECORD' not in raw
 records=[json.loads(line) for line in raw.splitlines()];assert len(records)==2
 for record in records:
  assert set(record['environment'])=={'TASK011_DUMMY_SENTINEL','TASK011_SELECTED_TARGET'}
  assert set(record['payload'])=={'session_id','cwd','transcript_path','hook_event_name'}
  assert record['ancestors'][0]['pid']==os.getpid()
  assert all(set(row)=={'pid','ppid','start_ticks','executable','sha256'} for row in record['ancestors'])
print(json.dumps({'result':'passed','hook_sha256':hashlib.sha256(source.encode()).hexdigest(),'scope':'local synthetic recorder only; output path relocated, no native client','records':2,'stdout_stderr_empty':True,'environment_keys':['TASK011_DUMMY_SENTINEL','TASK011_SELECTED_TARGET'],'unrelated_payload_and_environment_excluded':True,'actual_parent_pid_verified':True},indent=2))
