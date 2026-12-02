"""Actual Linux Python parent/child wait, source oracle only; Native clients0."""
import ast
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0,str(Path.cwd()))
from tests.native.claude.channel_trace import trace_rows, wait_child_zero

probe=Path.cwd().parent/'probes/TASK-018/hosted-2e'
child='''import json,os,time
pid=os.fork()
if pid==0:
 time.sleep(0.05)
 os._exit(0)
who,status=os.waitpid(pid,0)
print(json.dumps({'parent':os.getpid(),'child':who,'status':os.waitstatus_to_exitcode(status)}))
'''
outer='''import json,subprocess,sys
from pathlib import Path
r=subprocess.run(['/usr/bin/strace','-f','-ttt','-s','0','-e','trace=wait4,exit_group','-o','/tmp/python-wait.trace','/usr/local/bin/python','-I','-S','-c',sys.argv[1]],capture_output=True,text=True,timeout=10)
assert r.returncode==0
print(json.dumps({'process':json.loads(r.stdout),'trace':Path('/tmp/python-wait.trace').read_text()}))
'''
raw=subprocess.check_output(['docker','run','--rm','--network','none','--init','--cap-drop','ALL','--cap-add','SYS_PTRACE','--entrypoint','/usr/local/bin/python','sha256:456eb1babf2577227e4779597935fa1102e8498b77fede347c287be09ec26e6a','-I','-S','-c',outer,child],text=True)
record=json.loads(raw);assert record['process']['status']==0
rows=trace_rows(record['trace']);parent=record['process']['parent'];hook={'pid':record['process']['child']}
source=Path('tests/native/claude/channel_trace.py')
module=ast.parse(subprocess.check_output(['git','show','ed0ba263:works/tests/native/claude/channel_trace.py'],text=True))
function=next(n for n in module.body if isinstance(n,ast.FunctionDef) and n.name=='lifecycle_ordering')
assignment=next(n for n in function.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='wait_zero' for t in n.targets))
try:eval(compile(ast.Expression(body=assignment.value),str(source),'eval'),{'rows':rows,'parent':parent,'hook':hook})
except StopIteration:record['original_wait_oracle']='expected StopIteration on actual zero wait'
else:record['original_wait_oracle']='recognized complete zero wait'
record['corrected_zero_wait_timestamp']=str(wait_child_zero(rows,parent,hook['pid']))
record['native_invocations']=0
(probe/'python-wait-trace.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record,indent=2))
