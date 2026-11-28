import ast
from pathlib import Path
root=Path(__file__).parent;c=(root/'pty-proxy-complete-controller.py').read_text()
c=c.replace('import errno,fcntl,json,os,pty,re,select,shutil,signal,struct,sys,termios,time','import errno,fcntl,hashlib,json,os,pty,re,select,shutil,signal,struct,subprocess,sys,termios,time')
needle="  if reply_at is None and b'TASK012_FIXED_REPLY' in transcript and completed():reply_at=time.monotonic()";assert needle in c
c=c.replace(needle,"""  if reply_at is None and b'TASK012_FIXED_REPLY' in transcript and completed():
   home=Path(os.environ['CLAUDE_CONFIG_DIR'])
   state['private_client_path_inventory']=[{'path':str(p.relative_to(home)),'size':p.stat().st_size} for p in home.rglob('*') if p.is_file()]
   count=lambda:json.loads(Path('/evidence/provider-count.json').read_text())['requests']
   hook_count=lambda:len(Path('/evidence/native-hooks.jsonl').read_text().splitlines())
   before=count();before_hooks=hook_count();before_files=len(list(home.glob('projects/**/*.jsonl')))
   result=subprocess.run([client,'agents','--json'],capture_output=True,text=True,timeout=6)
   time.sleep(.2)
   admin={'exit':result.returncode,'stderr':result.stderr,'stdout_sha256':hashlib.sha256(result.stdout.encode()).hexdigest(),'provider_count_before':before,'provider_count_after':count(),'hook_count_before':before_hooks,'hook_count_after':hook_count(),'native_transcript_count_before':before_files,'native_transcript_count_after':len(list(home.glob('projects/**/*.jsonl')))}
   try:
    data=json.loads(result.stdout)
    assert isinstance(data,list)
    allowed={'id','name','type','status','pid','cwd','sessionId','session_id','createdAt','updatedAt','startedAt','state','instanceId','parentPid','foreground','isActive','version','kind','displayName','isInteractive','launchDirectory','mode'}
    admin['rows']=[{'keys':sorted(row),'values':{key:value for key,value in row.items() if key in allowed}} for row in data]
   except (ValueError,AssertionError,AttributeError) as error:admin['parse_error']=repr(error)
   state['native_admin']=admin
   Path('/evidence/native-admin-active.json').write_text(json.dumps(admin,indent=2)+'\\n')
   assert result.returncode==0 and 'parse_error' not in admin
   assert admin['provider_count_before']==admin['provider_count_after'] and admin['hook_count_before']==admin['hook_count_after'] and admin['native_transcript_count_before']==admin['native_transcript_count_after']
   reply_at=time.monotonic()
""",1)
ast.parse(c);(root/'pty-admin-controller.py').write_text(c)
s=(root/'native-tui-proxy295.py').read_text();tree=ast.parse(s)
for node in ast.walk(tree):
 if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and node.func.attr=='write_text' and node.args and isinstance(node.args[0],ast.Constant) and isinstance(node.args[0].value,str) and 'pid,master=pty.fork()' in node.args[0].value:
  s=s.replace(ast.get_source_segment(s,node.args[0]),repr(c),1);break
else:raise RuntimeError('controller absent')
needle=' Handler.do_HEAD=local_head';assert needle in s
s=s.replace(needle,needle+"\n original_messages=Handler._messages\n def count_messages(self,request,step,sequence):\n  (output/'provider-count.json').write_text(json.dumps({'requests':len(self.server.requests)}))\n  return original_messages(self,request,step,sequence)\n Handler._messages=count_messages\n (output/'provider-count.json').write_text(json.dumps({'requests':0}))",1)
s=s.replace("  assert report['onboarding']['exit']==0", "  assert report['onboarding']['native_admin']['exit']==0\n  assert report['onboarding']['exit']==0",1)
ast.parse(s);(root/'native-admin-active295.py').write_text(s)
