"""One explicitly started private backend, two real TUI views; no product authority."""
import base64,json,os,select,socket,subprocess,sys,time,urllib.error,urllib.request
from pathlib import Path
out=Path('/evidence');client=sys.argv[1];env=dict(os.environ);env['OPENCODE_PASSWORD']='local-dummy'
report={'native_child_commands':[],'force_server_termination':False};server=None

def birth(pid):return Path('/proc',str(pid),'stat').read_text().rsplit(')',1)[1].split()[19]
def events():
 p=out/'plugin.jsonl';return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []
def request(url,token='local-dummy'):
 header=base64.b64encode(('opencode:'+token).encode()).decode()
 with urllib.request.urlopen(urllib.request.Request(url,headers={'Authorization':'Basic '+header}),timeout=5) as response:return json.load(response)
def counts():return json.loads((out/'provider-count.json').read_text())['requests']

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
 first=subprocess.run([sys.executable,'/tmp/pty-tui-controller.py',client,'--server',url,'--prompt','TASK013_FIRST_SYNTHETIC_PROMPT'],env=env,timeout=45)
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
 second=subprocess.run([sys.executable,'/tmp/pty-tui-controller.py',client,'--server',url,'--session',native_id],env=env,timeout=45)
 report['native_child_commands'].append('TUI --server --session (replay only)')
 second_state=json.loads((out/'tui-controller.json').read_text());report['second_view']=second_state
 assert second.returncode==0 and second_state['exit']==0 and not second_state['forced_kill']
 current=[r for r in events() if r['pid']==second_state['pid']]
 starts=[r for r in current if r['kind']=='setup'];assert len(starts)==1
 assert first_state['pid']!=second_state['pid'] and starts[0]['nonce']!=own[0]['nonce']
 assert any(r['kind']=='route' and r['route'].get('sessionID')==native_id for r in current)
 assert any(r['kind']=='cleanup-end' and r['nonce']==starts[0]['nonce'] for r in current)
 assert counts()==before,'replay-only resume made a model call'
 assert server.poll() is None and birth(server.pid)==report['server']['birth']
 report['after_second_exit']={'same_backend_alive':True,'same_session_id':native_id,'provider_count_unchanged':True}
 report['result']='passed'
except Exception as error:report['result']='failed';report['error']=repr(error)
finally:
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
