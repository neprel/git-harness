import ast,hashlib
from pathlib import Path
root=Path(__file__).parent;repo=root.parents[1]
source=(root/'native-initial295.py').read_text()
module=(repo/'works/src/git_harness/harnesses/claude/history.py').read_text()
needle="try:\n enable_loopback()"
assert needle in source
source=source.replace(needle,"Path('/workspace/works/src/git_harness/harnesses/claude/history.py').write_text("+repr(module)+")\nfrom git_harness.harnesses.claude.history import decode,serialize,project_directory_name\nfrom git_harness.history import EventKind,Image,PortableEvent,Provenance,MessageContent,Role,canonical_event_id\nfrom dataclasses import replace,asdict\nreport['product_modules']={'history.py':"+repr(hashlib.sha256(module.encode()).hexdigest())+"}\nreport['image_source']='99734144bb25431b519d618c33941ef75c8129e1'\nreport['product_module_source']='working tree checkpoint exact hash, private codec only'\n"+needle,1)
needle=" native_id=str(uuid.uuid4());report['session_id']=native_id"
assert needle in source
source=source.replace(needle,needle+'''
 fixture=Path('/workspace/works/tests/fixtures/v1/claude-2.1.209.jsonl')
 decoded=decode(fixture.read_bytes(),'10000000-0000-4000-8000-000000000000',Path('/work'))
 events=[event for event in decoded.events if event.kind != EventKind.COMPACTION]
 # Explicit synthetic canonical extension; do not relabel native fixture provenance.
 for index,role in enumerate([Role.USER,Role.ASSISTANT]):
  provenance=Provenance('fixture','repeated-source',index)
  events.append(PortableEvent(canonical_event_id(provenance),provenance,EventKind.MESSAGE,MessageContent('TASK012_REPEATED_TEXT'),role))
 pair=[event for event in decoded.events if event.kind in {EventKind.TOOL_CALL,EventKind.TOOL_RESULT}]
 for event in pair:
  provenance=replace(event.provenance,harness='fixture',session_id='second-tool-source')
  events.append(replace(event,event_id=canonical_event_id(provenance),provenance=provenance))
 # Generate a valid tiny RGB PNG through stdlib; no image editing or model use.
 import base64,struct,zlib,binascii
 def chunk(kind,data):
  return struct.pack('>I',len(data))+kind+data+struct.pack('>I',binascii.crc32(kind+data)&0xffffffff)
 png=b'\\x89PNG\\r\\n\\x1a\\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',2,2,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b'\\x00'+b'\\xff\\x00\\x00'*2+b'\\x00'+b'\\x00\\xff\\x00'*2))+chunk(b'IEND',b'')
 image=Image('image/png',base64.b64encode(png).decode())
 events=[replace(event,content=replace(event.content,images=(image,))) if getattr(event.content,'images',()) else event for event in events]
 before,losses=serialize(events,native_id,workspace.work,timestamp='2026-11-28T00:00:00Z')
 path=Path(environment['CLAUDE_CONFIG_DIR'])/'projects'/project_directory_name(workspace.work)/(native_id+'.jsonl')
 path.parent.mkdir(parents=True,mode=0o700)
 with path.open('xb') as stream:stream.write(before)
 path.chmod(0o600)
 imported=decode(before,native_id,workspace.work)
 report['import']={'canonical_count':len(events),'native_event_count':len(imported.events),'losses':[asdict(loss) for loss in losses],'fresh_native_mode':oct(path.stat().st_mode&0o777),'native_prefix_sha256':hashlib.sha256(before).hexdigest(),'native_bytes':len(before),'native_file_publication':'fixture-only, not product storage'}
 (output/'imported-before.jsonl').write_bytes(before)
''',1)
source=source.replace("'--session-id',native_id", "'--resume',native_id",1)
needle="  assert len(provider.requests)>=1"
assert needle in source
source=source.replace(needle,needle+'''
  context=json.dumps(provider.requests[-1][1]['messages'])
  assert context.count('TASK012_REPEATED_TEXT')==2
  assert 'Remember synthetic migrator nonce ALPHA-1042.' in context
  assert 'Synthetic fixture output.' in context
  assert image.data_base64 in context
  uses=[block['id'] for message in provider.requests[-1][1]['messages'] for block in message.get('content',[]) if isinstance(block,dict) and block.get('type')=='tool_use']
  results=[block['tool_use_id'] for message in provider.requests[-1][1]['messages'] for block in message.get('content',[]) if isinstance(block,dict) and block.get('type')=='tool_result']
  assert len(uses)==2 and uses==results and len(set(uses))==2
  report['import']['native_provider_context_tools_linked_and_distinct']=True
  report['import']['repeated_text_and_image_loaded']=True
''',1)
needle=" report['result']='passed'"
assert needle in source
source=source.replace(needle,""" after=path.read_bytes()
 assert after.startswith(before) and len(after)>len(before)
 delta=decode(after,native_id,workspace.work,imported.cursor)
 assert len(delta.events)==2 and all(event.kind==EventKind.MESSAGE for event in delta.events)
 assert delta.events[0].content.text=='TASK012_FIRST_SYNTHETIC_PROMPT' and delta.events[1].content.text=='TASK012_FIXED_REPLY'
 report['import']['same_native_id_prefix_retained_and_two_new_events']=True
 report['result']='passed'""",1)
ast.parse(source);(root/'native-product-codec295.py').write_text(source)
