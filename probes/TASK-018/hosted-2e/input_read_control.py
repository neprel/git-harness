"""Python-only actual stdin read observed with the accepted raw-read wrapper."""
import ast,json,subprocess
from pathlib import Path
probe=Path.cwd().parent/'probes/TASK-018/hosted-2e'
image=json.loads((probe/'key-cleanup-image.json').read_text())['image']
tree=ast.parse(subprocess.check_output(['git','show','79061ee6:works/tests/native/claude/channel_trace.py'],cwd=Path.cwd().parent,text=True))
functions=[node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name in {'trace_rows','stdin_read_counts'}]
program='import re\nfrom decimal import Decimal\n'+ast.unparse(ast.Module(body=functions,type_ignores=[]))+r'''
import json,subprocess,tempfile,time,sys
from pathlib import Path
child="import os,json;assert os.read(0,3)==b'\\x1b[A';print(json.dumps({'pid':os.getpid()}))"
with tempfile.TemporaryDirectory() as directory:
 trace=Path(directory)/'input.trace'
 start=time.time_ns()
 result=subprocess.run([sys.executable,'-I','-B','/workspace/works/tests/native/claude/channel_strace.py','-f','-qq','-v','-e','trace=connect,sendto,sendmsg,sendmmsg','-s','0','-o',str(trace),'--',sys.executable,'-I','-S','-c',child],input=b'\x1b[A',capture_output=True,timeout=5)
 end=time.time_ns();assert result.returncode==0,result.stderr
 pid=json.loads(result.stdout)['pid']
 facts=stdin_read_counts(trace.read_text(),[pid],start,end)
 assert facts['mcp_stdin_reads_after_arrow']==1 and facts['mcp_stdin_bytes_after_arrow']==3 and facts['mcp_stdin_three_byte_reads']==1
 print(json.dumps({'native_invocations':0,'raw_read_buffers':False,**facts}))
'''
container=subprocess.check_output(['docker','create','--network','none','--cap-drop','ALL','--cap-add','SYS_PTRACE','--entrypoint','/usr/local/bin/python',image,'-I','-S','-c',program],text=True).strip()
try:
 result=subprocess.run(['docker','start','--attach',container],capture_output=True,text=True,timeout=15)
 assert result.returncode==0,result.stderr
 facts=json.loads(result.stdout);(probe/'input-read-control.json').write_text(json.dumps(facts,indent=2)+'\n');print(json.dumps(facts))
finally:
 subprocess.run(['docker','rm','--force',container],capture_output=True,check=True)
 missing=subprocess.run(['docker','inspect',container],capture_output=True,text=True)
 assert missing.returncode==1 and 'no such object' in missing.stderr.lower()
