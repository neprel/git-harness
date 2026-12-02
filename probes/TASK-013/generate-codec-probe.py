"""Embed exact private codec; exercise public import/export and ordinary resume."""
import ast
import hashlib
from pathlib import Path

root = Path(__file__).parent
product = root.parents[1] / 'works'
codec = product / 'src/git_harness/harnesses/opencode/history.py'
fixture = product / 'tests/fixtures/v1/opencode-2.0.23.json'
base = (root / 'server-transfer-controller.py').read_text()
c = base[:base.index(" before=counts();request(url+'/api/info')")]
c = c.replace('import copy,uuid,base64,json,', 'import copy,uuid,base64,json,')
c += ''' from git_harness.harnesses.opencode.history import decode,serialize,VERSION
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
  (out/('codec-'+name+'-payload.json')).write_text(json.dumps(body,indent=2)+'\\n')
  (out/('codec-'+name+'-readback.json')).write_text(json.dumps(readback,indent=2)+'\\n')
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
  (out/('codec-'+name+'-before.json')).write_text(json.dumps(readback,indent=2)+'\\n')
  (out/('codec-'+name+'-after.json')).write_text(json.dumps(after,indent=2)+'\\n')
  report['codec_cases'].append({'name':name,'session_id':clone_id,'imported_events':len(initial.events),'delta_events':len(delta.events),'native_prefix_unchanged':True,'duplicate409':True,'provider_count_before_import':before_import,'provider_count_after_resume':counts(),'losses':[{'reason':x.reason,'count':x.count} for x in losses],'view':state})
 report['result']='passed'
'''
c += base[base.index('except Exception as error:'):]
c=c.replace("except Exception as error:report['result']='failed';report['error']=repr(error)", "except Exception as error:\n import traceback\n report['result']='failed';report['error']=repr(error);report['traceback']=traceback.format_exc()")
ast.parse(c)
(root / 'codec-server-controller.py').write_text(c)
s=(root/'native-transfer.py').read_text()
for n in ast.walk(ast.parse(s)):
 if isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value.startswith('"""One explicitly'):
  s=s.replace(ast.get_source_segment(s,n),repr(c),1);break
else:raise RuntimeError('controller missing')
needle='from tests.support.native_isolation import'
inject="Path('/workspace/works/src/git_harness/harnesses/opencode/history.py').write_text("+repr(codec.read_text())+")\nPath('/tmp/codec-fixture.json').write_bytes("+repr(fixture.read_bytes())+")\n"
s=s.replace(needle,inject+needle,1)
s=s.replace("Step(text='TASK013_FIXED_REPLY'),)*8", "Step(text='TASK013_FIXED_REPLY'),)*16")
s=s.replace("assert all(text in context for text in ['TASK013_FIRST_SYNTHETIC_PROMPT','TASK013_QUEUED_FOLLOWUP','TASK013_IMPORTED_CONTINUATION'])", "assert 'TASK013_CODEC_SUMMARY_CONTINUATION' in context")
s=s.replace("  report['native_transfer_context_verified']=True", """  rich_messages=provider.requests[0][1]['messages']
  assert sum(m.get('content')=='TASK013_REPEATED_TEXT' for m in rich_messages)==2
  calls=[t['id'] for m in rich_messages for t in m.get('tool_calls',[])]
  results=[m['tool_call_id'] for m in rich_messages if m.get('role')=='tool']
  assert len(calls)==2 and len(set(calls))==2 and calls==results
  rich_context=json.dumps(rich_messages)
  assert rich_context.count('data:image/png;base64,')==3
  assert 'Remember synthetic migrator nonce BETA-2048.' in rich_context
  assert 'Synthetic summary: remember nonce BETA-2048' in context
  assert 'Remember synthetic migrator nonce BETA-2048.' not in context
  report['rich_native_provider_context_verified']=True
  report['compaction_context_boundary_verified']=True
  report['native_transfer_context_verified']=True""")
s=s.replace("report['client']={k:record[k]", "report['codec_sha256']="+repr(hashlib.sha256(codec.read_bytes()).hexdigest())+"\n report['client']={k:record[k]",1)
ast.parse(s)
(root/'native-codec.py').write_text(s)
print({'codec_sha256':hashlib.sha256(codec.read_bytes()).hexdigest(),'probe_sha256':hashlib.sha256(s.encode()).hexdigest()})
