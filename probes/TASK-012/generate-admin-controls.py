import ast
from pathlib import Path
root=Path(__file__).parent;helper=(root/'admin-readonly-controls.py').read_text()
c=(root/'pty-admin-controller.py').read_text();c=helper+'\n'+c
needle="   before=count();before_hooks=hook_count();before_files=len(list(home.glob('projects/**/*.jsonl')))";assert needle in c
c=c.replace(needle,needle+"\n   readonly_before=control_state(home.parent)\n   actor={'pid':pid,'start_ticks':Path('/proc',str(pid),'stat').read_text().rsplit(')',1)[1].split()[19],'exe':os.readlink(Path('/proc',str(pid),'exe')),'exe_sha256':hashlib.sha256(Path('/proc',str(pid),'exe').read_bytes()).hexdigest(),'cwd':os.readlink(Path('/proc',str(pid),'cwd')),'requested_session_id':native_id}",1)
needle="   result=subprocess.run([client,'agents','--json'],capture_output=True,text=True,timeout=6)";assert needle in c
c=c.replace(needle,"   query=subprocess.Popen([client,'agents','--json'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)\n   query_pid=query.pid\n   stdout,stderr=query.communicate(timeout=6)\n   result=subprocess.CompletedProcess([client,'agents','--json'],query.returncode,stdout,stderr)",1)
needle="   state['native_admin']=admin";assert needle in c
c=c.replace(needle,"""   readonly_after=control_state(home.parent)
   admin['query_pid']=query_pid
   admin['actor_identity']=actor
   admin['control_difference']=control_difference(readonly_before,readonly_after)
   admin['control_before']=readonly_before
   admin['control_after']=readonly_after
   matching=[row['values'] for row in admin.get('rows',[]) if row['values'].get('pid')==pid]
   assert len(matching)==1 and matching[0]['sessionId']==native_id and matching[0]['cwd']==actor['cwd']==str(Path.cwd())
"""+needle,1)
ast.parse(c);(root/'pty-admin-controls-controller.py').write_text(c)
s=(root/'native-admin-active295.py').read_text();tree=ast.parse(s)
for node in ast.walk(tree):
 if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and node.func.attr=='write_text' and node.args and isinstance(node.args[0],ast.Constant) and isinstance(node.args[0].value,str) and 'pid,master=pty.fork()' in node.args[0].value:
  s=s.replace(ast.get_source_segment(s,node.args[0]),repr(c),1);break
else:raise RuntimeError('controller absent')
needle="try:\n enable_loopback()";assert needle in s
s=s.replace(needle,helper+"\n"+needle,1)
# Extend actual audit with process/file metadata. Raw write arguments never log buffers.
wrapper="""#!/usr/local/bin/python
import os,sys
args=sys.argv[1:]
index=args.index('trace=connect,sendto,sendmsg,sendmmsg')
args[index] += ',clone,clone3,fork,vfork,execve,exit_group,openat,rename,renameat,renameat2,unlink,unlinkat,mkdir,mkdirat,chmod,fchmod,fchmodat,truncate,ftruncate,write,writev,pwrite64'
args[0:0]=['-e','raw=write,writev,pwrite64']
os.execv('/usr/bin/strace',['/usr/bin/strace',*args])
"""
needle=" report['audit_control']=verify_audit(";index=s.index(needle)
s=s[:index]+" Path('/tmp/strace-admin-controls').write_text("+repr(wrapper)+")\n Path('/tmp/strace-admin-controls').chmod(0o700)\n"+s[index:]
s=s.replace("strace='/usr/bin/strace'","strace='/tmp/strace-admin-controls'")
needle="  report['initial_ui_captured_bytes']=(output/'tui-output.bin').stat().st_size";assert needle in s
s=s.replace(needle,needle+"\n  readonly_before=control_state(root)\n  count_before=len(provider.requests)\n  result=invoke('agents-after-exit',['agents','--json'])\n  readonly_after=control_state(root)\n  report['admin_after_exit']={'exit':result.returncode,'rows':json.loads(result.stdout),'provider_counts':[count_before,len(provider.requests)],'control_before':readonly_before,'control_after':readonly_after,'difference':control_difference(readonly_before,readonly_after)}\n  assert result.returncode==0 and json.loads(result.stdout)==[] and count_before==len(provider.requests)",1)
ast.parse(s);(root/'native-admin-controls295.py').write_text(s)
