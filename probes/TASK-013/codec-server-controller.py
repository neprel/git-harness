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
  imported=request(url+'/api/experimental/session/import',body={**body,'location':{'directory':str(Path.cwd())}})
  assert imported['data']['id']==clone_id
  readback=request(url+'/api/experimental/session/'+clone_id+'/export')['data']
  (out/('codec-'+name+'-payload.json')).write_text(json.dumps(body,indent=2)+'\n')
  (out/('codec-'+name+'-readback.json')).write_text(json.dumps(readback,indent=2)+'\n')
  assert readback['messages']==body['messages'] and counts()==before_import
  initial=decode(json.dumps(readback).encode(),clone_id,Path.cwd(),native_version=VERSION)
  assert len(initial.events)==len(selected)
  try:request(url+'/api/experimental/session/import',body={**body,'location':{'directory':str(Path.cwd())}})
  except urllib.error.HTTPError as error:assert error.code==409
  else:raise AssertionError('existing session replaced')
  assert counts()==before_import
  marker='TASK013_CODEC_'+name.upper()+'_CONTINUATION'
  view=subprocess.run([sys.executable,'/tmp/pty-tui-controller.py',client,'--server',url,'--session',clone_id,'--prompt',marker],env=env,timeout=40)
  state=json.loads((out/'tui-controller.json').read_text())
  assert view.returncode==0 and state['exit']==0 and not state['forced_kill']
  after=request(url+'/api/experimental/session/'+clone_id+'/export')['data']
  assert after['messages'][:len(readback['messages'])]==readback['messages']
  delta=decode(json.dumps(after).encode(),clone_id,Path.cwd(),native_version=VERSION,cursor=initial.cursor)
  assert any(e.kind==EventKind.MESSAGE and e.content.text==marker for e in delta.events)
  assert not decode(json.dumps(after).encode(),clone_id,Path.cwd(),native_version=VERSION,cursor=delta.cursor).events
  (out/('codec-'+name+'-before.json')).write_text(json.dumps(readback,indent=2)+'\n')
  (out/('codec-'+name+'-after.json')).write_text(json.dumps(after,indent=2)+'\n')
  report['codec_cases'].append({'name':name,'session_id':clone_id,'imported_events':len(initial.events),'delta_events':len(delta.events),'native_prefix_unchanged':True,'duplicate409':True,'provider_count_before_import':before_import,'provider_count_after_resume':counts(),'losses':[{'reason':x.reason,'count':x.count} for x in losses],'view':state})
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
 (out/'server-views.json').write_text(json.dumps(report,indent=2)+'\n')
raise SystemExit(0 if report['result']=='passed' and not report['force_server_termination'] else 1)
