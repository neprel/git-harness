import ast
from pathlib import Path
root=Path(__file__).parent;c=(root/'server-queue-controller.py').read_text().replace('import base64,json,','import copy,uuid,base64,json,',1)
needle=" report['result']='passed'"
addition=""" original_export=request(url+'/api/experimental/session/'+native_id+'/export')['data']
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
 (out/'native-transfer-before.json').write_text(json.dumps(readback,indent=2)+'\\n')
 continued=subprocess.run([sys.executable,'/tmp/pty-tui-controller.py',client,'--server',url,'--session',clone_id,'--prompt','TASK013_IMPORTED_CONTINUATION'],env=env,timeout=45)
 report['native_child_commands'].append('TUI --server --session imported-ID --prompt')
 continued_state=json.loads((out/'tui-controller.json').read_text())
 assert continued.returncode==0 and continued_state['exit']==0 and not continued_state['forced_kill']
 after=request(url+'/api/experimental/session/'+clone_id+'/export')['data']
 assert after['info']['id']==clone_id and after['messages'][:len(readback['messages'])]==readback['messages']
 assert 'TASK013_IMPORTED_CONTINUATION' in json.dumps(after) and len(after['messages'])>len(readback['messages'])
 (out/'native-transfer-after.json').write_text(json.dumps(after,indent=2)+'\\n')
 report['transfer']={'source_id':native_id,'imported_id':clone_id,'source_messages':len(original_export['messages']),'readback_messages':len(readback['messages']),'after_messages':len(after['messages']),'same_id_prefix_retained':True,'existing_id_conflict409_unchanged':True,'no_model_calls_for_import_export':before_import,'continued_view':continued_state}
"""
assert needle in c;c=c.replace(needle,addition+needle,1);ast.parse(c);(root/'server-transfer-controller.py').write_text(c)
s=(root/'native-busy-queue.py').read_text();tree=ast.parse(s)
for n in ast.walk(tree):
 if isinstance(n,ast.Constant) and isinstance(n.value,str) and 'one explicitly' in n.value.lower() and 'subprocess.Popen' in n.value and 'serve' in n.value:
  s=s.replace(ast.get_source_segment(s,n),repr(c),1);break
else:raise RuntimeError('controller absent')
needle="  assert provider.requests and all(path.endswith('/chat/completions') for path,_ in provider.requests)"
addition="""
  context=json.dumps(provider.requests[-1][1]['messages'])
  assert all(text in context for text in ['TASK013_FIRST_SYNTHETIC_PROMPT','TASK013_QUEUED_FOLLOWUP','TASK013_IMPORTED_CONTINUATION'])
  report['native_transfer_context_verified']=True
"""
assert needle in s;s=s.replace(needle,needle+addition,1);ast.parse(s);(root/'native-transfer.py').write_text(s)
