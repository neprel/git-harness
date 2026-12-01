"""Python-only comparison of the existing and explicit-kill selectors; Native0."""
import json
import subprocess
from pathlib import Path

product = Path.cwd()
assert product.name == 'works'
probe = product.parent / 'probes/TASK-018/hosted-2e'
image = json.loads((probe / 'fixture-corrections-image.json').read_text())['image']
program = r'''
import json, subprocess, tempfile
from pathlib import Path
child = """import os,signal,sys
r,w=os.pipe()
pid=os.fork()
if pid==0:
 os.close(r)
 signal.signal(signal.SIGTERM,lambda *_:sys.exit(0))
 os.write(w,b'R');os.close(w)
 signal.pause()
else:
 os.close(w);assert os.read(r,1)==b'R';os.close(r)
 os.kill(pid,signal.SIGTERM)
 assert os.waitpid(pid,0)[1]==0
"""
result=[]
with tempfile.TemporaryDirectory() as directory:
 for label,selection in [('old','connect,sendto,sendmsg,sendmmsg,read,close,process'),('with_kill','connect,sendto,sendmsg,sendmmsg,read,close,process,kill')]:
  trace=Path(directory)/label
  run=subprocess.run(['/usr/bin/strace','-f','-ttt','-e','trace='+selection,'-e','raw=read','-o',str(trace),'/usr/local/bin/python','-I','-S','-c',child],capture_output=True,timeout=15)
  assert run.returncode==0
  rows=trace.read_text().splitlines()
  facts={'selection':label,'python_exit':run.returncode,'kill_sigterm_syscalls':sum('kill(' in row and 'SIGTERM' in row for row in rows),'delivered_sigterm':sum('--- SIGTERM' in row for row in rows),'zero_exits':sum('exit_group(0)' in row for row in rows)}
  result.append(facts)
assert all(r['kill_sigterm_syscalls']==1 for r in result)
assert all(r['delivered_sigterm']==1 and r['zero_exits']==2 for r in result)
print(json.dumps({'native_invocations':0,'controls':result}))
'''
container = subprocess.check_output(['docker','create','--network','none','--cap-drop','ALL','--cap-add','SYS_PTRACE','--entrypoint','/usr/local/bin/python',image,'-I','-S','-c',program],text=True).strip()
try:
    completed = subprocess.run(['docker','start','--attach',container],capture_output=True,text=True,timeout=45)
    assert completed.returncode == 0, completed.stdout + completed.stderr
    facts = json.loads(completed.stdout)
    (probe / 'signal-trace-control.json').write_text(json.dumps(facts,indent=2)+'\n')
    print(json.dumps(facts))
finally:
    subprocess.run(['docker','rm','--force',container],capture_output=True,check=True)
    absent = subprocess.run(['docker','inspect',container],capture_output=True,text=True)
    assert absent.returncode == 1 and 'no such object' in absent.stderr.lower()
