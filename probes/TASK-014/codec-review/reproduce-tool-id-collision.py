"""Portable-only reproduction against the exact codec; no native files/clients."""
import hashlib,json
from dataclasses import replace
from pathlib import Path
from git_harness.harnesses.pi.history import VERSION,decode,serialize
from git_harness.history import HistoryConflict,encode_event

rows=Path('tests/fixtures/v1/pi-0.80.6.jsonl').read_bytes()
sid=json.loads(rows.splitlines()[0])['id'];cwd=Path(json.loads(rows.splitlines()[0])['cwd'])
snapshot=decode(rows,sid,cwd,native_version=VERSION,leaf_id='00000005')
call,result=snapshot.events[2:4]
def pair(label,call_id):
 return tuple(replace(e,event_id=e.event_id+'-'+label,provenance=replace(e.provenance,session_id=label),content=replace(e.content,call_id=call_id)) for e in (call,result))
a=pair('source-a','shared');b=pair('source-b','shared')
key=[a[0].provenance.harness,a[0].provenance.session_id,'shared']
generated='call_gh_'+hashlib.sha256(json.dumps(key,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()[:48]
c=pair('source-c',generated)
events=(a[0],b[0],c[0],a[1],b[1],c[1])
for event in events:encode_event(event)
projection=serialize(events,'33333333-3333-4333-8333-333333333333',cwd)
records=[json.loads(line) for line in projection.data.splitlines()]
ids=[r['message']['content'][0]['id'] for r in records[1:] if r['message']['role']=='assistant']
print(json.dumps({'valid_portable_events':len(events),'emitted_native_tool_ids':ids,'unique_ids':len(set(ids))},indent=2))
try:
 decode(projection.data,'33333333-3333-4333-8333-333333333333',cwd,native_version=VERSION,leaf_id=projection.leaf_id)
except HistoryConflict as error:
 print('SERIALIZED_OUTPUT_REFUSED_BY_OWN_DECODER:',error)
else:
 print('roundtrip accepted')
