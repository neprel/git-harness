"""One explicitly started private backend, two real TUI views; no product authority."""
import uuid,base64,json,os,select,socket,subprocess,sys,time,urllib.error,urllib.request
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
 from git_harness.harnesses.opencode.api import Client,Endpoint,APIError
 api=Client(Endpoint(url,password='local-dummy'),server.pid)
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
 assert api.busy(busy_id,Path.cwd(),5)
 wrong=Client(Endpoint(url,password='deliberately-wrong-local-token'),server.pid)
 assert wrong.queue(busy_id,Path.cwd(),'MUST_NOT_BE_ADMITTED',5).status.value=='uncertain'
 before_queue=counts();started=time.monotonic()
 admitted=api.queue(busy_id,Path.cwd(),'TASK013_QUEUED_FOLLOWUP',5)
 duration=time.monotonic()-started
 assert admitted.status.value=='accepted'
 time.sleep(.15);assert counts()==before_queue,'queue admission started another model request before release'
 report['busy_queue']={'session_id':busy_id,'client_ack_status':admitted.status.value,'admission_seconds':duration,'provider_counts_before_release':[before_queue,counts()],'active_before':active}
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
 assert not api.busy(native_id,Path.cwd(),5)
 source_snapshot=api.export(native_id,Path.cwd(),5)
 assert len(source_snapshot.events)==4 and not api.export(native_id,Path.cwd(),5,cursor=source_snapshot.cursor).events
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
 from git_harness.harnesses.opencode.history import decode,serialize,VERSION
 from git_harness.history import EventKind,MessageContent
 from dataclasses import replace
 fixture=json.loads(Path('/tmp/codec-fixture.json').read_bytes())
 source=decode(json.dumps(fixture).encode(),fixture['info']['id'],Path(fixture['info']['location']['directory']),native_version=VERSION)
 report['codec_cases']=[]
 rich=tuple(e for e in source.events if e.kind != EventKind.COMPACTION)
 repeated=tuple(replace(source.events[0],event_id='repeat'+str(i),provenance=replace(source.events[0].provenance,record_index=20+i),content=MessageContent('TASK013_REPEATED_TEXT')) for i in range(2))
 copied=tuple(replace(e,event_id=e.event_id+'copy',provenance=replace(e.provenance,session_id='second-synthetic-source')) for e in source.events[2:4])
 rich=(*rich,*repeated,*copied)
 for name,selected in [('rich',rich),('summary',source.events)]:
  clone_id='ses_'+uuid.uuid4().hex
  payload,losses=serialize(selected,clone_id,Path.cwd(),timestamp='2026-11-28T00:00:00Z')
  body=json.loads(payload)
  assert 'model' not in body['info']
  before_import=counts()
  imported=api.import_history(payload,Path.cwd(),5)
  assert len(imported.events)==len(selected)
  readback=request(url+'/api/experimental/session/'+clone_id+'/export')['data']
  (out/('codec-'+name+'-payload.json')).write_text(json.dumps(body,indent=2)+'\n')
  (out/('codec-'+name+'-readback.json')).write_text(json.dumps(readback,indent=2)+'\n')
  assert readback['messages']==body['messages'] and counts()==before_import
  initial=decode(json.dumps(readback).encode(),clone_id,Path.cwd(),native_version=VERSION)
  assert len(initial.events)==len(selected)
  try:api.import_history(payload,Path.cwd(),5)
  except APIError as error:assert error.status==409 and error.ambiguous
  else:raise AssertionError('existing session replaced')
  assert counts()==before_import
  marker='TASK013_CODEC_'+name.upper()+'_CONTINUATION'
  view=subprocess.run([sys.executable,'/tmp/pty-tui-controller.py',client,'--server',url,'--session',clone_id,'--prompt',marker],env=env,timeout=40)
  state=json.loads((out/'tui-controller.json').read_text())
  assert view.returncode==0 and state['exit']==0 and not state['forced_kill']
  after=request(url+'/api/experimental/session/'+clone_id+'/export')['data']
  assert after['messages'][:len(readback['messages'])]==readback['messages']
  delta=api.export(clone_id,Path.cwd(),5,cursor=initial.cursor)
  assert any(e.kind==EventKind.MESSAGE and e.content.text==marker for e in delta.events)
  assert not decode(json.dumps(after).encode(),clone_id,Path.cwd(),native_version=VERSION,cursor=delta.cursor).events
  (out/('codec-'+name+'-before.json')).write_text(json.dumps(readback,indent=2)+'\n')
  (out/('codec-'+name+'-after.json')).write_text(json.dumps(after,indent=2)+'\n')
  report['codec_cases'].append({'name':name,'session_id':clone_id,'imported_events':len(initial.events),'delta_events':len(delta.events),'native_prefix_unchanged':True,'duplicate409':True,'provider_count_before_import':before_import,'provider_count_after_resume':counts(),'losses':[{'reason':x.reason,'count':x.count} for x in losses],'view':state})
 report['private_api_protocol_checked']=True
 report['result']='passed'
except Exception as error:
 import traceback
 report['result']='failed';report['error']=repr(error);report['traceback']=traceback.format_exc()
finally:
 if server:
  server.stdin.close()
  try:report['server_exit']=server.wait(timeout=8)
  except subprocess.TimeoutExpired:
   report['force_server_termination']=True;server.terminate()
   try:report['server_exit']=server.wait(timeout=3)
   except subprocess.TimeoutExpired:server.kill();report['server_exit']=server.wait()
  server.stdout.close()
  if report.get('result')=='passed':
   try:api.busy(native_id,Path.cwd(),1)
   except APIError:report['closed_endpoint_unknown_without_autostart']=True
   else:report['result']='failed';report['error']='closed endpoint unexpectedly answered'
 (out/'server-views.json').write_text(json.dumps(report,indent=2)+'\n')
raise SystemExit(0 if report['result']=='passed' and not report['force_server_termination'] else 1)
