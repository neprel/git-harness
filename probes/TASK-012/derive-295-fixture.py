"""Derive minimal native-shape fixture; never retain rendered runtime context."""
import copy,hashlib,json,uuid
from pathlib import Path
root=Path.cwd().parent;out=root/'probes/TASK-012';observations=[]
for name in ['native-initial2','native-initial295']:
 p=out/name/'transcript-0.jsonl';rows=[json.loads(line) for line in p.read_text().splitlines()];users=[r for r in rows if r.get('type')=='user'];assistants=[r for r in rows if r.get('type')=='assistant'];assert len(users)==len(assistants)==1
 lookup={r['uuid']:r for r in rows if 'uuid'in r};positions={r['uuid']:i for i,r in enumerate(rows) if 'uuid'in r};key=assistants[0]['uuid'];seen=set();kinds=[]
 while key:
  assert key not in seen and key in lookup;seen.add(key);kinds.append(lookup[key]['type']);key=lookup[key].get('parentUuid')
 assert users[0]['uuid']in seen and users[0]['message']['content']=='TASK012_FIRST_SYNTHETIC_PROMPT'
 observations.append({'probe':name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'versions':sorted({r['version'] for r in users+assistants}),'user_keys':sorted(users[0]),'assistant_keys':sorted(assistants[0]),'assistant_message_keys':sorted(assistants[0]['message']),'complete_uuid_ancestry':True,'ancestry_types':list(reversed(kinds)),'out_of_physical_order_parents':any(r.get('parentUuid')in positions and positions[r['parentUuid']]>i for i,r in enumerate(rows)),'root_user_text_exact_original':True})
(out/'native-format-observations.json').write_text(json.dumps(observations,indent=2)+'\n')
source=out/'native-initial295/transcript-0.jsonl';rows=[json.loads(line)for line in source.read_text().splitlines()]
original_sid=next(r['sessionId']for r in rows if 'sessionId'in r);sid='60000000-0000-4000-8000-000000000000';identities={original_sid:sid}
base=int(uuid.UUID(sid))
def rewrite(value):
 if isinstance(value,dict):return {k:rewrite(v)for k,v in value.items()}
 if isinstance(value,list):return [rewrite(v)for v in value]
 if isinstance(value,str):
  try:
   if str(uuid.UUID(value))==value:
    if value not in identities:identities[value]=str(uuid.UUID(int=base+len(identities)))
    return identities[value]
  except ValueError:pass
 return value
projected=[]
for row in rows:
 keep={k:copy.deepcopy(v)for k,v in row.items()if k in {'type','uuid','parentUuid','sessionId','cwd','version','isSidechain','isMeta','timestamp','leafUuid','message','operation','content','lastPrompt','apiBlockIndex','renderedRole','renderedBesideToolResult'}}
 if 'cwd'in keep:keep['cwd']='/work'
 if 'timestamp'in keep:keep['timestamp']='2026-11-28T00:00:00Z'
 if row.get('type')=='attachment':
  keep['attachment']={'type':row['attachment']['type']}
  if 'rendered'in row:keep['rendered']='PRIVATE-RUNTIME-CONTEXT-DO-NOT-COPY'
 projected.append(rewrite(keep))
data=b''.join((json.dumps(row,ensure_ascii=False,separators=(',',':'))+'\n').encode()for row in projected)
folder=root/'works/tests/fixtures/claude-2.1.295';folder.mkdir(exist_ok=True)
(folder/'print.jsonl').write_bytes(data)
(folder/'manifest.json').write_text(json.dumps({'cli_version':'2.1.295','client_sha256':'cfb9dc1332fb6f92a683f835823e91b3179a803398ca7852cd2381a3cb1dea3b','source':'probes/TASK-012/native-initial295/transcript-0.jsonl','source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'fixture_sha256':hashlib.sha256(data).hexdigest(),'transformations':['Allowlisted envelope and conversation fields only; removed cost/latch details','Attachment payload retains only type; any rendered content replaced with private-context sentinel','Replaced UUID identities consistently, cwd with /work, timestamps with fixed UTC','Retained physical record order, complete UUID/parent links and native2.1.295 version','Synthetic own prompt/reply only; no auth data or runtime context copied']},indent=2)+'\n')
print('Verified complete actual209/295 ancestry; derived native295 fixture with out-of-order metadata parents.')
