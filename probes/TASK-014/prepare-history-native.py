"""Exact private codec -> native SDK cold tree -> real print resume/context proof."""
import ast,hashlib
from pathlib import Path
root=Path(__file__).parent;product=root.parents[1]/'works'
s=(root/'native-initial.py').read_text()
codec=product/'src/git_harness/harnesses/pi/history.py'
fixtures={'rich':(product/'tests/fixtures/v1/pi-0.80.6.jsonl').read_bytes(),'summary':(product/'tests/fixtures/v1/pi-0.80.6-branch-compaction.jsonl').read_bytes()}
needle='from tests.support.native_isolation import'
inject="Path('/workspace/works/src/git_harness/harnesses/pi/history.py').write_text("+repr(codec.read_text())+")\n"
for name,data in fixtures.items():inject+="Path('/tmp/fixture-"+name+".jsonl').write_bytes("+repr(data)+")\n"
s=s.replace(needle,inject+needle,1)
s=s.replace("def invoke(name,args):", "def invoke(name,args,executable=client):",1).replace("report['native_root_commands'].append([client,*args])", "report['native_root_commands'].append([executable,*args])",1).replace("run_audited_client([client,*args]", "run_audited_client([executable,*args]",1)
s=s.replace("'version/help and fresh completed fixed print turn only'", "'private codec and native SDK/cold print resume only; no lifecycle/receipt/adapter acceptance'",1)
s=s.replace(" report['client']=record", " report['codec_sha256']="+repr(hashlib.sha256(codec.read_bytes()).hexdigest())+"\n report['client']=record",1)
s=s.replace(" with offline_provider(steps=(Step(text='TASK014_FIXED_REPLY'),)*3) as provider:"," with offline_provider(steps=(Step(text='TASK014_FIXED_REPLY'),)*4) as provider:\n  report['provider_port']=provider.server_port",1)
a=s.index("  try:result=invoke('fixed-print'");b=s.index(" report['result']='passed'",a)
replacement='''  from dataclasses import replace
  import uuid
  from git_harness.harnesses.pi.history import decode,serialize,VERSION
  from git_harness.history import EventKind,Image,MessageContent
  image=Image('image/png','iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=')
  sdk_source="import {SessionManager} from "+json.dumps((package/'dist/index.js').as_uri())+";const s=SessionManager.open(process.argv[1]);console.log(JSON.stringify({id:s.getSessionId(),leaf:s.getLeafId(),branch:s.getBranch().map(e=>e.id),toolArguments:s.getBranch().flatMap(e=>e.type==='message'&&e.message.role==='assistant'?e.message.content:[]).filter(b=>b.type==='toolCall').map(b=>b.arguments)}))"
  report['history_cases']=[]
  try:
   for name in ['rich','summary']:
    fixture=Path('/tmp/fixture-'+name+'.jsonl').read_bytes();rows=[json.loads(line) for line in fixture.splitlines()]
    source=decode(fixture,rows[0]['id'],Path(rows[0]['cwd']),native_version=VERSION,leaf_id=rows[-1]['id'])
    selected=tuple(replace(e,content=replace(e.content,images=(image,))) if e.kind in (EventKind.MESSAGE,EventKind.TOOL_RESULT) and e.content.images else e for e in source.events)
    selected=tuple(replace(e,content=replace(e.content,arguments={**e.content.arguments,'_safe_max':9007199254740991,'_safe_min':-9007199254740991})) if e.kind==EventKind.TOOL_CALL else e for e in selected)
    if name=='rich':
     repeated=tuple(replace(selected[0],event_id='repeated-'+str(i),provenance=replace(selected[0].provenance,record_index=100+i),content=MessageContent('TASK014_REPEATED_TEXT')) for i in range(2))
     pair=tuple(replace(e,event_id=e.event_id+'copy',provenance=replace(e.provenance,session_id='second-synthetic-source')) for e in selected[2:4])
     selected=(*selected,*repeated,*pair)
    target_id=str(uuid.uuid4());projected=serialize(selected,target_id,workspace.work,timestamp='2026-11-28T00:00:00Z')
    native=workspace.work/('imported-'+name+'.jsonl')
    with native.open('xb') as stream:stream.write(projected.data)
    native.chmod(0o600)
    before_count=len(provider.requests);before_hash=hashlib.sha256(native.read_bytes()).hexdigest()
    sdk=invoke('sdk-'+name+'-before',['--input-type=module','-e',sdk_source,str(native)],executable=str(node));assert sdk.returncode==0
    state=json.loads(sdk.stdout);assert state['id']==target_id and state['leaf']==projected.leaf_id
    assert state['branch']==[row['id'] for row in [json.loads(line) for line in projected.data.splitlines()][1:]]
    expected_args=[block['arguments'] for row in [json.loads(line) for line in projected.data.splitlines()] if row.get('type')=='message' and row.get('message',{}).get('role')=='assistant' for block in row['message']['content'] if block['type']=='toolCall']
    assert state['toolArguments']==expected_args

    assert hashlib.sha256(native.read_bytes()).hexdigest()==before_hash and len(provider.requests)==before_count
    initial=decode(native.read_bytes(),target_id,workspace.work,native_version=VERSION,leaf_id=state['leaf']);assert len(initial.events)==len(selected)
    marker='TASK014_CODEC_'+name.upper()+'_CONTINUATION'
    result=invoke('resume-'+name,['--offline','--print','--provider','fixture','--model','test','--session',str(native),marker])
    assert result.returncode==0 and b'TASK014_FIXED_REPLY' in result.stdout
    after_raw=native.read_bytes();assert after_raw.startswith(projected.data)
    stable_count=len(provider.requests)
    sdk=invoke('sdk-'+name+'-after',['--input-type=module','-e',sdk_source,str(native)],executable=str(node));assert sdk.returncode==0
    state=json.loads(sdk.stdout);assert state['id']==target_id and len(provider.requests)==stable_count and native.read_bytes()==after_raw
    delta=decode(after_raw,target_id,workspace.work,native_version=VERSION,leaf_id=state['leaf'],cursor=initial.cursor)
    assert [e.content.text for e in delta.events]==[marker,'TASK014_FIXED_REPLY']
    assert not decode(after_raw,target_id,workspace.work,native_version=VERSION,leaf_id=state['leaf'],cursor=delta.cursor).events
    context=json.dumps(provider.requests[-1][1]['messages'])
    assert marker in context
    if name=='rich':
     assert all(json.loads(tool['function']['arguments'])['_safe_max']==9007199254740991 and json.loads(tool['function']['arguments'])['_safe_min']==-9007199254740991 for m in provider.requests[-1][1]['messages'] for tool in m.get('tool_calls',[]))
    if name=='rich':
     assert context.count('TASK014_REPEATED_TEXT')==2 and context.count('data:image/png;base64,')==3
     messages=provider.requests[-1][1]['messages'];calls=[tool['id'] for m in messages for tool in m.get('tool_calls',[])]
     results=[m['tool_call_id'] for m in messages if m.get('role')=='tool'];assert len(calls)==2 and len(set(calls))==2 and calls==results
     assert 'SYNTHETIC_USER_MARKER' in context
    else:
     assert 'SYNTHETIC_COMPACTION' in context and 'SYNTHETIC_ACTIVE_BRANCH' in context and 'SYNTHETIC_USER_MARKER' not in context
    (out/('codec-'+name+'-before.jsonl')).write_bytes(projected.data);(out/('codec-'+name+'-after.jsonl')).write_bytes(after_raw)
    report['history_cases'].append({'name':name,'session_id':target_id,'source_events':len(selected),'imported_events':len(initial.events),'delta_events':len(delta.events),'native_prefix_unchanged':True,'sdk_reads_no_inference_or_file_mutation':True,'provider_context_verified':True,'losses':[{'reason':x.reason,'count':x.count} for x in projected.losses]})
  finally:
   (out/'provider-requests.json').write_text(json.dumps(provider.requests,indent=2)+'\\n')
   report['provider_requests']=len(provider.requests);report['provider_rejections']=provider.rejections;provider.assert_clean()
  assert len(provider.requests)==2 and all(path.endswith('/chat/completions') for path,_ in provider.requests)
  traces=''.join((out/('resume-'+name+'.trace')).read_text() for name in ['rich','summary'])
  assert '127.0.0.1' in traces and f'htons({provider.server_port})' in traces
'''
s=s[:a]+replacement+s[b:];ast.parse(s);(root/'native-history.py').write_text(s);print('Native codec script SHA256',hashlib.sha256(s.encode()).hexdigest())
