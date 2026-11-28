"""One explicitly started private backend, two real TUI views; no product authority."""
import tempfile,errno,fcntl,pty,signal,struct,termios,base64,json,os,select,socket,subprocess,sys,time,urllib.error,urllib.request
from pathlib import Path
from peer_client import exchange,identity,IDENTITY_KEYS

out=Path('/evidence');client=sys.argv[1];env=dict(os.environ);env['OPENCODE_PASSWORD']='local-dummy'
report={'native_child_commands':[],'force_server_termination':False};server=None;views=[];proof_checks=[];peer_exchanges=[]

def birth(pid):return Path('/proc',str(pid),'stat').read_text().rsplit(')',1)[1].split()[19]
def events():
 p=out/'plugin.jsonl';return [json.loads(x) for x in p.read_bytes().splitlines(keepends=True) if x.endswith(b'\n')] if p.exists() else []
def request(url,token='local-dummy',body=None):
 header=base64.b64encode(('opencode:'+token).encode()).decode()
 with urllib.request.urlopen(urllib.request.Request(url,data=None if body is None else json.dumps(body).encode(),headers={'Authorization':'Basic '+header,'Content-Type':'application/json'}),timeout=5) as response:return json.load(response)
def counts():return json.loads((out/'provider-count.json').read_text())['requests']

def pump():
 for view in views:
  if view['status'] is not None:continue
  master=view['master']
  if select.select([master],[],[],.02)[0]:
   try:chunk=os.read(master,65536)
   except OSError as error:
    if error.errno!=errno.EIO:raise
    chunk=b''
   view['output'].extend(chunk)
   if b'\x1b[6n' in chunk:os.write(master,b'\x1b[1;1R')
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
 endpoint=next(r['endpoint'] for r in rows if r['kind']=='proof-endpoint')
 view.update(birth=birth(pid),url=endpoint,witness=dict(activation['witness']))
 assert view['witness']['pid']==pid and identity(pid)=={k:view['witness'][k] for k in IDENTITY_KEYS}
 assert view['witness']['sessionID']==native_id
 return view
def proof(view,expected=None):
 value={**(expected or view['witness']),'endpoint':view['url']}
 result=exchange(value,timeout=5)
 peer_exchanges.append(result)
 return result['state']
def check(view,expected,name,witness=None):
 actual=proof(view,witness);proof_checks.append({'name':name,'actual':actual,'expected':expected});assert actual==expected,(name,actual,expected)
def quit_view(view):
 os.write(view['master'],b'/exit')
 until=time.monotonic()+.5
 while time.monotonic()<until:pump()
 os.write(view['master'],b'\r')
 waitfor(lambda:view['status'] is not None)
 assert view['status']==0 and any(r['kind']=='cleanup-end' and r['pid']==view['pid'] for r in events())

try:
 with socket.socket() as reserve:reserve.bind(('127.0.0.1',0));port=reserve.getsockname()[1]
 url=f'http://127.0.0.1:{port}'
 try:request(url+'/api/info')
 except urllib.error.URLError:report['absent_endpoint']='connection refused, no native command used'
 else:raise AssertionError('reserved endpoint unexpectedly exists')
 server=subprocess.Popen([client,'serve','--stdio','--hostname','127.0.0.1','--port',str(port)],env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
 report['native_child_commands'].append('explicit serve --stdio')
 assert select.select([server.stdout],[],[],20)[0],'server readiness missing'
 ready=json.loads(server.stdout.readline());assert ready['url']==url
 report['server']={'pid':server.pid,'birth':birth(server.pid),'url':url}
 info=request(url+'/api/info');assert info['pid']==server.pid and info['version']=='2.0.23'
 try:request(url+'/api/info','deliberately-wrong-local-token')
 except urllib.error.HTTPError as error:assert error.code==401;report['invalid_auth_refused']=True
 else:raise AssertionError('native auth was bypassed')
 before=counts();request(url+'/api/info');assert counts()==before
 report['pre_view_probe_provider_counts']=[before,counts()]
 first=subprocess.run([sys.executable,'/tmp/pty-tui-controller.py',client,'--server',url,'--prompt','TASK013_FIRST_SYNTHETIC_PROMPT'],env=env,timeout=90)
 report['native_child_commands'].append('TUI --server --prompt')
 first_state=json.loads((out/'tui-controller.json').read_text());report['first_view']=first_state
 assert first.returncode==0 and first_state['exit']==0 and not first_state['forced_kill']
 (out/'tui-controller-first.json').write_text(json.dumps(first_state,indent=2)+'\n');(out/'tui-output-first.bin').write_bytes((out/'tui-output.bin').read_bytes())
 own=[r for r in events() if r['pid']==first_state['pid']]
 routes=[r['route']['sessionID'] for r in own if r['kind']=='route' and r['route'].get('type')=='session'];assert routes
 native_id=routes[-1];assert any(r['kind']=='cleanup-end' for r in own)
 assert server.poll() is None and birth(server.pid)==report['server']['birth']
 before=counts();info=request(url+'/api/info');session=request(url+'/api/session/'+native_id)
 assert info['pid']==server.pid and session['data']['id']==native_id and counts()==before
 report['after_first_exit']={'backend_still_alive':True,'server_pid':info['pid'],'session_id':session['data']['id'],'provider_counts':[before,counts()]}
 baseline=counts()
 one=start_view();two=start_view()
 check(one,'current','concurrent-first-current');check(two,'current','concurrent-second-current')
 assert one['witness']['token']!=two['witness']['token'] and one['witness']['view']!=two['witness']['view']
 check(two,'unknown','foreign-view-witness',one['witness'])
 check(two,'unknown','mixed-view-token',{**one['witness'],'view':two['witness']['view']})
 assert counts()==baseline
 wrong_directory=Path(tempfile.mkdtemp(prefix='task013-wrong-peer-'));wrong_directory.chmod(0o700)
 wrong_path=wrong_directory/'view.sock'
 wrong_script="""import json,os,socket,sys
from pathlib import Path
p=Path(sys.argv[1]);s=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM);s.bind(str(p));p.chmod(0o600);s.listen(1);s.settimeout(8);print('ready',flush=True)
c,_=s.accept();c.settimeout(2);raw=c.recv(4096)
if raw:
 try:
  r=json.loads(raw);c.sendall((json.dumps({'challenge':r['challenge'],'expected':r['expected'],'state':'current'})+'\\n').encode())
 except (ValueError,OSError):pass
c.close();s.close();print(json.dumps({'received_bytes':len(raw),'forged_current_configured':True}),flush=True)
"""
 wrong=subprocess.Popen([sys.executable,'-c',wrong_script,str(wrong_path)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
 try:
  assert select.select([wrong.stdout],[],[],8)[0] and wrong.stdout.readline().strip()=='ready'
  forged=exchange({**one['witness'],'endpoint':str(wrong_path)},timeout=5)
  assert forged['state']=='unknown' and forged['reason']=='wrong_kernel_peer'
  assert forged['kernel_peer']['pid']==wrong.pid and wrong.pid!=one['pid']
  stdout,stderr=wrong.communicate(timeout=5);assert wrong.returncode==0 and not stderr
  wrong_result=json.loads(stdout);assert wrong_result['received_bytes']==0 and wrong_result['forged_current_configured']
  report['wrong_process_forged_current_refused']={'exchange':forged,'fixture':wrong_result}
 finally:
  if wrong.poll() is None:wrong.kill();wrong.communicate()
  wrong_path.unlink(missing_ok=True);wrong_directory.rmdir()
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
 report['peer_exchanges']=peer_exchanges
 report['proof_checks']=proof_checks;report['provider_counts']=[baseline,stable,counts()]
 report['result']='passed'
except Exception as error:
 import traceback
 report['result']='failed';report['error']=repr(error);report['traceback']=traceback.format_exc()
finally:
 for index,view in enumerate(views):
  if view['status'] is None:
   os.kill(view['pid'],signal.SIGKILL);_,status=os.waitpid(view['pid'],0);view['status']=os.waitstatus_to_exitcode(status);report['unexpected_view_cleanup']=True
  os.close(view['master'])
  (out/('view-'+str(index)+'.bin')).write_bytes(view.pop('output'))
  view.pop('master')
 report['views']=views
 if server:
  server.stdin.close()
  try:report['server_exit']=server.wait(timeout=8)
  except subprocess.TimeoutExpired:
   report['force_server_termination']=True;server.terminate()
   try:report['server_exit']=server.wait(timeout=3)
   except subprocess.TimeoutExpired:server.kill();report['server_exit']=server.wait()
  server.stdout.close()
 (out/'server-views.json').write_text(json.dumps(report,indent=2)+'\n')
raise SystemExit(0 if report['result']=='passed' and not report['force_server_termination'] else 1)
