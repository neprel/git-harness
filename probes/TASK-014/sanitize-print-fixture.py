"""Retain actual fixed-provider Pi print data, normalizing only generated cwd."""
import hashlib,json
from pathlib import Path
root=Path.cwd().parent;source=root/'probes/TASK-014/native-initial/native-session.jsonl';rows=[json.loads(x) for x in source.read_bytes().splitlines()]
assert rows[0]['type']=='session' and rows[0]['version']==3 and rows[0]['cwd']=='/tmp/task014/work'
rows[0]['cwd']='/fixture/work';out=Path('tests/fixtures/pi-0.80.6');out.mkdir(exist_ok=True)
target=out/'actual-print.jsonl';target.write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in rows))
(out/'manifest.json').write_text(json.dumps({'pin':'@earendil-works/pi-coding-agent@0.80.6','source':'probes/TASK-014/native-initial/native-session.jsonl','source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'fixture_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'transforms':['normalize generated header.cwd to /fixture/work; serialize JSONL compactly'],'message_values_unchanged':True,'leaf_id':rows[-1]['id'],'leaf_qualification':'completed native process exited0; cold SDK load selects last entry (not a live leaf inference)'},indent=2)+'\n')
