"""Python-only same-TTY duplicate descriptor read: fd0-only is not all input."""
import ast,json,subprocess
from pathlib import Path
probe=Path.cwd().parent/'probes/TASK-018/hosted-2e'
image=json.loads((probe/'input-history-image.json').read_text())['image']
tree=ast.parse(subprocess.check_output(['git','show','d1d80ccd:works/tests/native/claude/channel_trace.py'],cwd=Path.cwd().parent,text=True))
functions=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in {'trace_rows','stdin_read_counts'}]
controller=ast.parse(subprocess.check_output(['git','show','d1d80ccd:works/tests/native/claude/controller.py'],cwd=Path.cwd().parent,text=True))
alias=next(n for n in controller.body if isinstance(n,ast.FunctionDef) and n.name=='tty_aliases')
child='import os,pty,tty,json\nfrom pathlib import Path\n'+ast.unparse(alias)+r'''
master,slave=pty.openpty()
duplicate=os.dup(slave)
try:
 tty.setraw(slave)
 aliases=tty_aliases(os.getpid(),os.fstat(slave))
 os.write(master,b'\x1b[A')
 assert os.read(duplicate,3)==b'\x1b[A'
 print(json.dumps({'pid':os.getpid(),'aliases':aliases,'reader_fd':duplicate}))
finally:
 for fd in (master,slave,duplicate):os.close(fd)
'''
program='import re\nfrom decimal import Decimal\n'+ast.unparse(ast.Module(body=functions,type_ignores=[]))+'\nchild='+repr(child)+r'''
import json,subprocess,tempfile,time,sys
from pathlib import Path
with tempfile.TemporaryDirectory() as directory:
 trace=Path(directory)/'input.trace';start=time.time_ns()
 result=subprocess.run([sys.executable,'-I','-B','/workspace/works/tests/native/claude/channel_strace.py','-f','-qq','-v','-e','trace=connect,sendto,sendmsg,sendmmsg','-s','0','-o',str(trace),'--',sys.executable,'-I','-S','-c',child],capture_output=True,timeout=5)
 end=time.time_ns();assert result.returncode==0,result.stderr
 value=json.loads(result.stdout)
 raw=trace.read_text();pid=value['pid']
 narrow=stdin_read_counts(raw,[pid],start,end)
 bound=stdin_read_counts(raw,[pid],start,end,fds=value['aliases'])
 assert narrow['mcp_stdin_reads_after_arrow']==0
 assert bound['mcp_stdin_reads_after_arrow']==1 and bound['mcp_stdin_bytes_after_arrow']==3
 print(json.dumps({'native_invocations':0,'raw_read_buffers':False,'fd0_reads':0,'same_tty_alias_count':len(value['aliases']),'reader_fd_nonzero':value['reader_fd']!=0,**bound}))
'''
container=subprocess.check_output(['docker','create','--network','none','--cap-drop','ALL','--cap-add','SYS_PTRACE','--entrypoint','/usr/local/bin/python',image,'-I','-S','-c',program],text=True).strip()
try:
 result=subprocess.run(['docker','start','--attach',container],capture_output=True,text=True,timeout=15)
 assert result.returncode==0,result.stderr
 facts=json.loads(result.stdout);(probe/'tty-alias-read-control.json').write_text(json.dumps(facts,indent=2)+'\n');print(json.dumps(facts))
finally:
 subprocess.run(['docker','rm','--force',container],capture_output=True,check=True)
 missing=subprocess.run(['docker','inspect',container],capture_output=True,text=True)
 assert missing.returncode==1 and 'no such object' in missing.stderr.lower()
