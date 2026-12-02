"""Actual concurrent view witnesses, abrupt TUI death and separate backend busy state."""
import ast
from pathlib import Path
root=Path(__file__).parent
base=(root/'server-views-controller.py').read_text()
c=base[:base.index(' second=subprocess.run(')]
c=c.replace('import base64,','import errno,fcntl,pty,signal,struct,termios,base64,',1)
c=c.replace("server=None", "server=None;views=[];proof_checks=[]",1)
c=c.replace("def request(url,token='local-dummy'):", "def request(url,token='local-dummy',body=None):")
c=c.replace("urllib.request.Request(url,headers={'Authorization':'Basic '+header})", "urllib.request.Request(url,data=None if body is None else json.dumps(body).encode(),headers={'Authorization':'Basic '+header,'Content-Type':'application/json'})")
helpers='''def pump():
 for view in views:
  if view['status'] is not None:continue
  master=view['master']
  if select.select([master],[],[],.02)[0]:
   try:chunk=os.read(master,65536)
   except OSError as error:
    if error.errno!=errno.EIO:raise
    chunk=b''
   view['output'].extend(chunk)
   if b'\\x1b[6n' in chunk:os.write(master,b'\\x1b[1;1R')
  waited,status=os.waitpid(view['pid'],os.WNOHANG)
  if waited:view['status']=os.waitstatus_to_exitcode(status)
def waitfor(predicate,timeout=15):
 deadline=time.monotonic()+timeout
 while not predicate() and time.monotonic()<deadline:pump()
 assert predicate(),'private view condition timed out'
def start_view():
 pid,master=pty.fork()
 if pid==0:os.execve(client,[client,'--server',url,'--session',native_id],env)
 fcntl.ioctl(master,termios.TIOCSWINSZ,struct.pack('HHHH',40,120,0,0))
 view={'pid':pid,'master':master,'status':None,'output':bytearray()};views.append(view)
 waitfor(lambda:any(r['kind']=='activation-start' and r['pid']==pid for r in events()))
 rows=[r for r in events() if r['pid']==pid];activation=next(r for r in rows if r['kind']=='activation-start')
 endpoint=next(r['url'] for r in rows if r['kind']=='proof-endpoint')
 view.update(birth=birth(pid),url=endpoint,witness={'view':activation['nonce'],**activation['activation']})
 assert view['witness']['sessionID']==native_id
 return view
def proof(view,expected=None):
 try:
  with urllib.request.urlopen(urllib.request.Request(view['url'].rstrip('/')+'/proof',data=json.dumps(expected or view['witness']).encode(),headers={'Content-Type':'application/json'}),timeout=2) as response:result=json.load(response)
  assert set(result)=={'state'} and result['state'] in {'current','revoked','unknown'}
  return result['state']
 except urllib.error.URLError:return 'unknown'
def check(view,expected,name,witness=None):
 actual=proof(view,witness);proof_checks.append({'name':name,'actual':actual,'expected':expected});assert actual==expected,(name,actual,expected)
def quit_view(view):
 os.write(view['master'],b'/exit')
 until=time.monotonic()+.5
 while time.monotonic()<until:pump()
 os.write(view['master'],b'\\r')
 waitfor(lambda:view['status'] is not None)
 assert view['status']==0 and any(r['kind']=='cleanup-end' and r['pid']==view['pid'] for r in events())

'''
c=c.replace('try:\n with socket.socket()',helpers+'try:\n with socket.socket()',1)
c+=''' baseline=counts()
 one=start_view();two=start_view()
 check(one,'current','concurrent-first-current');check(two,'current','concurrent-second-current')
 assert one['witness']['token']!=two['witness']['token'] and one['witness']['view']!=two['witness']['view']
 check(two,'unknown','foreign-view-witness',one['witness'])
 check(two,'unknown','mixed-view-token',{**one['witness'],'view':two['witness']['view']})
 assert counts()==baseline
 admitted=request(url+'/api/session/'+native_id+'/prompt',body={'text':'TASK013_BACKEND_HELD','delivery':'queue'})
 assert admitted['data']['sessionID']==native_id
 waitfor(lambda:(out/'backend-held').exists())
 assert request(url+'/api/session/active')['data'][native_id]['type']=='running'
 check(one,'current','busy-first-current');check(two,'current','busy-second-current')
 assert birth(one['pid'])==one['birth']
 os.kill(one['pid'],signal.SIGKILL);waitfor(lambda:one['status'] is not None)
 assert one['status']==-signal.SIGKILL
 check(one,'unknown','abrupt-death-not-revocation-proof')
 check(two,'current','other-view-survives-peer-death')
 assert server.poll() is None and birth(server.pid)==report['server']['birth']
 assert request(url+'/api/session/active')['data'][native_id]['type']=='running'
 assert request(url+'/api/session/'+native_id)['data']['id']==native_id
 report['backend_busy_after_view_death']=True
 Path('/tmp/task013-release').write_text('release held fixed backend response')
 waitfor(lambda:native_id not in request(url+'/api/session/active')['data'])
 stable=counts();assert stable==baseline+1
 three=start_view();check(three,'current','fresh-view-after-peer-death')
 check(three,'unknown','old-view-cannot-query-fresh-endpoint',one['witness'])
 check(two,'current','existing-view-still-current')
 quit_view(two);check(two,'unknown','normal-view-endpoint-unknown');check(three,'current','third-view-survives-normal-peer-exit')
 quit_view(three);check(three,'unknown','final-view-endpoint-unknown')
 assert counts()==stable and server.poll() is None
 assert request(url+'/api/session/'+native_id)['data']['id']==native_id
 assert birth(server.pid)==report['server']['birth']
 report['backend_alive_after_all_views']=True
 report['same_sid_concurrent_current_is_not_exclusive_writer']=True
 report['proof_checks']=proof_checks;report['provider_counts']=[baseline,stable,counts()]
 report['result']='passed'
'''
c+=base[base.index('except Exception as error:'):]
c=c.replace("except Exception as error:report['result']='failed';report['error']=repr(error)", "except Exception as error:\n import traceback\n report['result']='failed';report['error']=repr(error);report['traceback']=traceback.format_exc()")
c=c.replace('finally:\n if server:', '''finally:
 for index,view in enumerate(views):
  if view['status'] is None:
   os.kill(view['pid'],signal.SIGKILL);_,status=os.waitpid(view['pid'],0);view['status']=os.waitstatus_to_exitcode(status);report['unexpected_view_cleanup']=True
  os.close(view['master'])
  (out/('view-'+str(index)+'.bin')).write_bytes(view.pop('output'))
  view.pop('master')
 report['views']=views
 if server:''')
ast.parse(c);(root/'concurrent-view-proof-controller.py').write_text(c)
s=(root/'native-server-views.py').read_text()
for n in ast.walk(ast.parse(s)):
 if isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value.startswith('"""One explicitly'):
  s=s.replace(ast.get_source_segment(s,n),repr(c),1);break
else:raise RuntimeError('controller missing')
for n in ast.walk(ast.parse(s)):
 if isinstance(n,ast.Constant) and isinstance(n.value,str) and 'Plugin.define' in n.value:
  s=s.replace(ast.get_source_segment(s,n),repr((root/'recorder-readonly-proof-tui.ts').read_text()),1);break
else:raise RuntimeError('plugin missing')
needle="   return original_chat(self,request,step,sequence)"
addition="""   if request.get('tools') and 'TASK013_BACKEND_HELD' in json.dumps(request.get('messages',[])):
    import time
    (out/'backend-held').write_text('actual main provider request held')
    deadline=time.monotonic()+25
    while not Path('/tmp/task013-release').exists() and time.monotonic()<deadline:time.sleep(.05)
    assert Path('/tmp/task013-release').exists(),'held backend never released'
"""
assert needle in s;s=s.replace(needle,addition+needle,1)
needle="  assert provider.requests and all(path.endswith('/chat/completions') for path,_ in provider.requests)"
s=s.replace(needle,"  assert not report['server_views'].get('unexpected_view_cleanup',False)\n"+needle,1)
ast.parse(s);(root/'native-concurrent-view-proof.py').write_text(s)
