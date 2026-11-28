"""One explicitly started private backend, two real TUI views; no product authority."""
import copy,uuid,base64,json,os,select,socket,subprocess,sys,time,urllib.error,urllib.request
from pathlib import Path
out=Path('/evidence');client=sys.argv[1];env=dict(os.environ);env['OPENCODE_PASSWORD']='local-dummy'
report={'native_child_commands':[],'force_server_termination':False};server=None

def birth(pid):return Path('/proc',str(pid),'stat').read_text().rsplit(')',1)[1].split()[19]
def events():
 p=out/'plugin.jsonl';return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []
def request(url,token='local-dummy',body=None):
 header=base64.b64encode(('opencode:'+token).encode()).decode()
 with urllib.request.urlopen(urllib.request.Request(url,data=None if body is None else json.dumps(body).encode(),headers={'Authorization':'Basic '+header,'Content-Type':'application/json'}),timeout=5) as response:return json.load(response)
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
 first=subprocess.Popen([sys.executable,'/tmp/pty-tui-controller.py',client,'--server',url,'--prompt','TASK013_FIRST_SYNTHETIC_PROMPT'],env=env)
 deadline=time.monotonic()+15
 while not (out/'provider-held').exists() and time.monotonic()<deadline:time.sleep(.05)
 assert (out/'provider-held').exists(),'main request was not held'
 routes=[r['route']['sessionID'] for r in events() if r['kind']=='route' and r['route'].get('type')=='session']
 assert routes;busy_id=routes[-1]
 active=request(url+'/api/session/active');assert active['data'][busy_id]['type']=='running'
 before_queue=counts();started=time.monotonic()
 admitted=request(url+'/api/session/'+busy_id+'/prompt',body={'text':'TASK013_QUEUED_FOLLOWUP','delivery':'queue'})
 duration=time.monotonic()-started
 assert admitted['data']['sessionID']==busy_id and admitted['data']['delivery']=='queue' and admitted['data']['id']
 time.sleep(.15);assert counts()==before_queue,'queue admission started another model request before release'
 report['busy_queue']={'session_id':busy_id,'admitted_id':admitted['data']['id'],'delivery':admitted['data']['delivery'],'admission_seconds':duration,'provider_counts_before_release':[before_queue,counts()],'active_before':active}
 (out/'queue-admission.json').write_text(json.dumps(admitted,indent=2)+'\n')
 Path('/tmp/task013-release').write_text('release fixed first main response')
 first.wait(timeout=45)

 report['native_child_commands'].append('TUI --server --prompt')
 first_state=json.loads((out/'tui-controller.json').read_text());report['first_view']=first_state
 assert first.returncode==0 and first_state['exit']==0 and not first_state['forced_kill']
 (out/'tui-controller-first.json').write_text(json.dumps(first_state,indent=2)+'\n');(out/'tui-output-first.bin').write_bytes((out/'tui-output.bin').read_bytes())
 own=[r for r in events() if r['pid']==first_state['pid']]
 routes=[r['route']['sessionID'] for r in own if r['kind']=='route' and r['route'].get('type')=='session'];assert routes
 native_id=routes[-1];assert any(r['kind']=='cleanup-end' for r in own)
 assert server.poll() is None and birth(server.pid)==report['server']['birth']
 deadline=time.monotonic()+15
 exported=None
 while time.monotonic()<deadline:
  active=request(url+'/api/session/active')
  exported=request(url+'/api/experimental/session/'+native_id+'/export')['data']
  assistants=[m for m in exported['messages'] if m.get('type')=='assistant']
  if native_id not in active['data'] and 'TASK013_QUEUED_FOLLOWUP' in json.dumps(exported) and len(assistants)>=2:break
  time.sleep(.1)
 assert exported and native_id not in active['data'] and len(assistants)>=2
 assert 'TASK013_QUEUED_FOLLOWUP' in json.dumps(exported)
 (out/'native-queued-export.json').write_text(json.dumps(exported,indent=2)+'\n')
 report['busy_queue']['followup_completed_after_release']=True
 report['busy_queue']['final_exported_messages']=len(exported['messages'])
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
 original_export=request(url+'/api/experimental/session/'+native_id+'/export')['data']
 transferred=copy.deepcopy(original_export)
 clone_id='ses_'+uuid.uuid4().hex
 transferred['info']['id']=clone_id
 for message in transferred['messages']:message['id']='msg_'+uuid.uuid4().hex
 # Source contains only settled synthetic text and one idle marker; no auth/runtime fields.
 assert all(m['type'] in {'user','assistant','idle'} for m in transferred['messages'])
 assert all(b['type']=='text' for m in transferred['messages'] if m['type']=='assistant' for b in m['content'])
 payload={**transferred,'location':{'directory':str(Path.cwd())}}
 before_import=counts()
 imported=request(url+'/api/experimental/session/import',body=payload)
 assert imported['data']['id']==clone_id
 readback=request(url+'/api/experimental/session/'+clone_id+'/export')['data']
 assert readback['messages']==transferred['messages'] and counts()==before_import
 try:request(url+'/api/experimental/session/import',body=payload)
 except urllib.error.HTTPError as error:assert error.code==409
 else:raise AssertionError('existing native session was overwritten')
 assert request(url+'/api/experimental/session/'+clone_id+'/export')['data']['messages']==readback['messages']
 assert request(url+'/api/experimental/session/'+native_id+'/export')['data']['messages']==original_export['messages']
 assert counts()==before_import
 (out/'native-transfer-before.json').write_text(json.dumps(readback,indent=2)+'\n')
 continued=subprocess.run([sys.executable,'/tmp/pty-tui-controller.py',client,'--server',url,'--session',clone_id,'--prompt','TASK013_IMPORTED_CONTINUATION'],env=env,timeout=45)
 report['native_child_commands'].append('TUI --server --session imported-ID --prompt')
 continued_state=json.loads((out/'tui-controller.json').read_text())
 assert continued.returncode==0 and continued_state['exit']==0 and not continued_state['forced_kill']
 after=request(url+'/api/experimental/session/'+clone_id+'/export')['data']
 assert after['info']['id']==clone_id and after['messages'][:len(readback['messages'])]==readback['messages']
 assert 'TASK013_IMPORTED_CONTINUATION' in json.dumps(after) and len(after['messages'])>len(readback['messages'])
 (out/'native-transfer-after.json').write_text(json.dumps(after,indent=2)+'\n')
 report['transfer']={'source_id':native_id,'imported_id':clone_id,'source_messages':len(original_export['messages']),'readback_messages':len(readback['messages']),'after_messages':len(after['messages']),'same_id_prefix_retained':True,'existing_id_conflict409_unchanged':True,'no_model_calls_for_import_export':before_import,'continued_view':continued_state}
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
