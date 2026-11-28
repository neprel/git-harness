from pathlib import Path
Path('/evidence').mkdir()
HOOK_SOURCE='"""Readonly fixture recorder; only two explicitly approved environment keys."""\nimport hashlib,json,os,sys,time\nfrom pathlib import Path\n\nvalue=json.load(sys.stdin)\nallowed=(\'session_id\',\'cwd\',\'transcript_path\',\'hook_event_name\',\'source\',\'reason\')\npayload={key:value[key] for key in allowed if key in value}\nassert payload[\'hook_event_name\'] in {\'SessionStart\',\'SessionEnd\'}\nancestors=[]\npid=os.getppid()\nfor _ in range(4):\n try:\n  root=Path(\'/proc\')/str(pid)\n  fields=(root/\'stat\').read_text().rsplit(\')\',1)[1].split()\n  executable=Path(os.readlink(root/\'exe\'))\n  ancestors.append({\'pid\':pid,\'ppid\':int(fields[1]),\'start_ticks\':fields[19],\'executable\':str(executable),\'sha256\':hashlib.sha256(executable.read_bytes()).hexdigest()})\n  pid=int(fields[1])\n except (OSError,ValueError):break\n if pid<1:break\nrecord={\'payload\':payload,\'ancestors\':ancestors,\'environment\':{key:os.environ.get(key) for key in (\'TASK011_DUMMY_SENTINEL\',\'TASK011_SELECTED_TARGET\')},\'boot_id\':Path(\'/proc/sys/kernel/random/boot_id\').read_text().strip(),\'monotonic_ns\':time.monotonic_ns()}\nwith Path(\'/evidence/embedded-hooks.jsonl\').open(\'a\') as stream:\n stream.write(json.dumps(record)+\'\\n\');stream.flush();os.fsync(stream.fileno())\n'
"""Actual recorder execution; only output file path relocated to local temp."""
import ast,hashlib,json,os,subprocess,sys,tempfile
from pathlib import Path

source=HOOK_SOURCE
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
report=json.dumps({'result':'passed','hook_sha256':hashlib.sha256(source.encode()).hexdigest(),'scope':'local synthetic recorder only; output path relocated, no native client','records':2,'stdout_stderr_empty':True,'environment_keys':['TASK011_DUMMY_SENTINEL','TASK011_SELECTED_TARGET'],'unrelated_payload_and_environment_excluded':True,'actual_parent_pid_verified':True},indent=2)
Path('/evidence/recorder-smoke.json').write_text(report+'\n')
print(report)
