import ast
from pathlib import Path
root=Path(__file__).parent
c=(root/'pty-phases-controller.py').read_text().replace('import errno,','import stat,errno,',1)
needle=" record['native_process_start_ticks']=Path('/proc',str(pid),'stat').read_text().rsplit(')',1)[1].split()[19]"
addition="""
 path=home/'sessions'/f'{pid}.json'
 descriptor=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
 try:
  info=os.fstat(descriptor)
  assert stat.S_ISREG(info.st_mode) and info.st_size<65536
  raw=os.read(descriptor,65537);assert len(raw)==info.st_size
  published=json.loads(raw)
  current=os.fstat(descriptor)
  assert (info.st_ino,info.st_size,info.st_mtime_ns)==(current.st_ino,current.st_size,current.st_mtime_ns)
 finally:os.close(descriptor)
 allowed={'pid','cwd','kind','startedAt','sessionId','name','status','version','procStart','pidDomain','entrypoint'}
 record['published']={'fields':{key:type(value).__name__ for key,value in published.items()},'values':{key:value for key,value in published.items() if key in allowed},'sha256':hashlib.sha256(raw).hexdigest()}
 assert all(published[key]==value for key,value in matching[0].items())
 record['os_executable_sha256']=hashlib.sha256(Path('/proc',str(pid),'exe').read_bytes()).hexdigest()
 record['os_cwd']=os.readlink(Path('/proc',str(pid),'cwd'))
"""
assert needle in c;c=c.replace(needle,needle+addition,1)
needle="  completed_turns=turns()"
assert needle in c;c=c.replace(needle,"""  if Path('/evidence/provider-held').exists() and 'busy-metadata' not in done:
   current=snapshot('busy-held-second-turn')
   done.add('busy-metadata')
   Path('/tmp/task012-release').write_text('release fixed response')
"""+needle,1)
c=c.replace('time.monotonic()-started<35','time.monotonic()-started<50',1)
ast.parse(c);(root/'pty-metadata-phases-controller.py').write_text(c)
s=(root/'native-phases295.py').read_text();tree=ast.parse(s)
for node in ast.walk(tree):
 if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and node.func.attr=='write_text' and node.args and isinstance(node.args[0],ast.Constant) and isinstance(node.args[0].value,str) and 'pid,master=pty.fork()' in node.args[0].value:
  s=s.replace(ast.get_source_segment(s,node.args[0]),repr(c),1);break
else:raise RuntimeError('controller absent')
needle=" def count_messages(self,request,step,sequence):\n"
assert needle in s
s=s.replace(needle,needle+"""  if 'TASK012_AFTER_CLEAR' in json.dumps(request.get('messages',[])) and not Path('/evidence/provider-held').exists():
   import time
   Path('/evidence/provider-held').write_text('native model request held before fixed response')
   deadline=time.monotonic()+12
   while not Path('/tmp/task012-release').exists() and time.monotonic()<deadline:time.sleep(.05)
   assert Path('/tmp/task012-release').exists(),'controller did not release held request'
""",1)
s=s.replace('timeout=40)','timeout=60)',1)
ast.parse(s);(root/'native-metadata-phases295.py').write_text(s)
