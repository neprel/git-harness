"""Exact private protocol module against official pinned API; no owner authority."""
import ast,hashlib
from pathlib import Path
root=Path(__file__).parent;product=root.parents[1]/'works'
c=(root/'server-queue-controller.py').read_text().replace('import base64,','import uuid,base64,',1)
needle=" info=request(url+'/api/info');assert info['pid']==server.pid and info['version']=='2.0.23'"
c=c.replace(needle,needle+"\n from git_harness.harnesses.opencode.api import Client,Endpoint,APIError\n api=Client(Endpoint(url,password='local-dummy'),server.pid)",1)
c=c.replace(" active=request(url+'/api/session/active');assert active['data'][busy_id]['type']=='running'", " active=request(url+'/api/session/active');assert active['data'][busy_id]['type']=='running'\n assert api.busy(busy_id,Path.cwd(),5)\n wrong=Client(Endpoint(url,password='deliberately-wrong-local-token'),server.pid)\n assert wrong.queue(busy_id,Path.cwd(),'MUST_NOT_BE_ADMITTED',5).status.value=='uncertain'",1)
c=c.replace(" admitted=request(url+'/api/session/'+busy_id+'/prompt',body={'text':'TASK013_QUEUED_FOLLOWUP','delivery':'queue'})", " admitted=api.queue(busy_id,Path.cwd(),'TASK013_QUEUED_FOLLOWUP',5)",1)
c=c.replace(" assert admitted['data']['sessionID']==busy_id and admitted['data']['delivery']=='queue' and admitted['data']['id']", " assert admitted.status.value=='accepted'",1)
c=c.replace("'admitted_id':admitted['data']['id'],'delivery':admitted['data']['delivery']", "'client_ack_status':admitted.status.value",1)
c=c.replace(" (out/'queue-admission.json').write_text(json.dumps(admitted,indent=2)+'\\n')\n",'')
c=c.replace(" assert exported and native_id not in active['data'] and len(assistants)>=2", " assert exported and native_id not in active['data'] and len(assistants)>=2\n assert not api.busy(native_id,Path.cwd(),5)\n source_snapshot=api.export(native_id,Path.cwd(),5)\n assert len(source_snapshot.events)==4 and not api.export(native_id,Path.cwd(),5,cursor=source_snapshot.cursor).events",1)
addition=(root/'codec-server-controller.py').read_text()
addition=addition[addition.index(' from git_harness.harnesses.opencode.history'):addition.index(" report['result']='passed'")]
addition=addition.replace("  imported=request(url+'/api/experimental/session/import',body={**body,'location':{'directory':str(Path.cwd())}})\n  assert imported['data']['id']==clone_id", "  imported=api.import_history(payload,Path.cwd(),5)\n  assert len(imported.events)==len(selected)")
addition=addition.replace("  try:request(url+'/api/experimental/session/import',body={**body,'location':{'directory':str(Path.cwd())}})\n  except urllib.error.HTTPError as error:assert error.code==409", "  try:api.import_history(payload,Path.cwd(),5)\n  except APIError as error:assert error.status==409 and error.ambiguous")
addition=addition.replace("  delta=decode(json.dumps(after).encode(),clone_id,Path.cwd(),native_version=VERSION,cursor=initial.cursor)", "  delta=api.export(clone_id,Path.cwd(),5,cursor=initial.cursor)")
c=c.replace(" report['result']='passed'",addition+" report['private_api_protocol_checked']=True\n report['result']='passed'",1)
c=c.replace("  server.stdout.close()", "  server.stdout.close()\n  if report.get('result')=='passed':\n   try:api.busy(native_id,Path.cwd(),1)\n   except APIError:report['closed_endpoint_unknown_without_autostart']=True\n   else:report['result']='failed';report['error']='closed endpoint unexpectedly answered'",1)
c=c.replace("except Exception as error:report['result']='failed';report['error']=repr(error)", "except Exception as error:\n import traceback\n report['result']='failed';report['error']=repr(error);report['traceback']=traceback.format_exc()")
ast.parse(c);(root/'api-server-controller.py').write_text(c)
s=(root/'native-codec5-exact.py').read_text()
for n in ast.walk(ast.parse(s)):
 if isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value.startswith('"""One explicitly'):
  s=s.replace(ast.get_source_segment(s,n),repr(c),1);break
else:raise RuntimeError('controller missing')
needle='from tests.support.native_isolation import'
module=product/'src/git_harness/harnesses/opencode/api.py'
s=s.replace(needle,"Path('/workspace/works/src/git_harness/harnesses/opencode/api.py').write_text("+repr(module.read_text())+")\n"+needle,1)
s=s.replace(" rich_messages=provider.requests[0][1]['messages']", " rich_messages=next(body['messages'] for _,body in provider.requests if 'TASK013_CODEC_RICH_CONTINUATION' in json.dumps(body['messages']))")
s=s.replace(" report['codec_sha256']=", " report['api_sha256']="+repr(hashlib.sha256(module.read_bytes()).hexdigest())+"\n report['codec_sha256']=",1)
for n in ast.walk(ast.parse(s)):
 if isinstance(n,ast.Constant) and isinstance(n.value,str) and 'pid,master=pty.fork()' in n.value:
  needle='finally:\n if status is None:'
  changed=n.value.replace(needle, 'finally:\n reap_deadline=time.monotonic()+2\n while status is None and time.monotonic()<reap_deadline:\n  waited,value=os.waitpid(pid,os.WNOHANG)\n  if waited:status=value;break\n  time.sleep(.01)\n if status is None:',1)
  assert changed!=n.value
  s=s.replace(ast.get_source_segment(s,n),repr(changed),1);break
else:raise RuntimeError('PTY missing')
ast.parse(s);(root/'native-api.py').write_text(s)
print({'api_sha256':hashlib.sha256(module.read_bytes()).hexdigest(),'probe_sha256':hashlib.sha256(s.encode()).hexdigest()})
