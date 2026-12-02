from pathlib import Path
import ast
root=Path(__file__).parent;c=(root/'server-views-controller.py').read_text()
c=c.replace("def request(url,token='local-dummy'):","def request(url,token='local-dummy',body=None):",1)
c=c.replace("with urllib.request.urlopen(urllib.request.Request(url,headers={'Authorization':'Basic '+header}),timeout=5) as response:return json.load(response)","with urllib.request.urlopen(urllib.request.Request(url,data=None if body is None else json.dumps(body).encode(),headers={'Authorization':'Basic '+header,'Content-Type':'application/json'}),timeout=5) as response:return json.load(response)",1)
needle=" first=subprocess.run([sys.executable,'/tmp/pty-tui-controller.py',client,'--server',url,'--prompt','TASK013_FIRST_SYNTHETIC_PROMPT'],env=env,timeout=45)"
replacement=""" first=subprocess.Popen([sys.executable,'/tmp/pty-tui-controller.py',client,'--server',url,'--prompt','TASK013_FIRST_SYNTHETIC_PROMPT'],env=env)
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
 (out/'queue-admission.json').write_text(json.dumps(admitted,indent=2)+'\\n')
 Path('/tmp/task013-release').write_text('release fixed first main response')
 first.wait(timeout=45)
"""
assert needle in c;c=c.replace(needle,replacement,1)
needle=" before=counts();info=request(url+'/api/info');session=request(url+'/api/session/'+native_id)"
replacement=""" deadline=time.monotonic()+15
 exported=None
 while time.monotonic()<deadline:
  active=request(url+'/api/session/active')
  exported=request(url+'/api/experimental/session/'+native_id+'/export')['data']
  assistants=[m for m in exported['messages'] if m.get('type')=='assistant']
  if native_id not in active['data'] and 'TASK013_QUEUED_FOLLOWUP' in json.dumps(exported) and len(assistants)>=2:break
  time.sleep(.1)
 assert exported and native_id not in active['data'] and len(assistants)>=2
 assert 'TASK013_QUEUED_FOLLOWUP' in json.dumps(exported)
 (out/'native-queued-export.json').write_text(json.dumps(exported,indent=2)+'\\n')
 report['busy_queue']['followup_completed_after_release']=True
 report['busy_queue']['final_exported_messages']=len(exported['messages'])
 before=counts();info=request(url+'/api/info');session=request(url+'/api/session/'+native_id)
"""
assert needle in c;c=c.replace(needle,replacement,1)
ast.parse(c);(root/'server-queue-controller.py').write_text(c)
s=(root/'native-server-views.py').read_text();tree=ast.parse(s)
for n in ast.walk(tree):
 if isinstance(n,ast.Constant) and isinstance(n.value,str) and 'one explicitly' in n.value.lower() and 'subprocess.Popen' in n.value and 'serve' in n.value:
  s=s.replace(ast.get_source_segment(s,n),repr(c),1);break
else:raise RuntimeError('server controller absent')
needle="  def counted_chat(self,request,step,sequence):\n   (out/'provider-count.json').write_text(json.dumps({'requests':len(self.server.requests)}))"
addition="""
   if request.get('tools') and 'TASK013_FIRST_SYNTHETIC_PROMPT' in json.dumps(request.get('messages',[])) and not (out/'provider-held').exists():
    import time
    (out/'provider-held').write_text('main request held before fixed response')
    deadline=time.monotonic()+20
    while not Path('/tmp/task013-release').exists() and time.monotonic()<deadline:time.sleep(.05)
    assert Path('/tmp/task013-release').exists(),'main request never released'
"""
assert needle in s;s=s.replace(needle,needle+addition,1)
ast.parse(s);(root/'native-busy-queue.py').write_text(s)
