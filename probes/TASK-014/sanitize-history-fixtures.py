"""Copy native SDK/CLI proof exports; normalize generated cwd only."""
import hashlib,json
from pathlib import Path
root=Path.cwd().parent;source=root/'probes/TASK-014/native-history';out=Path('tests/fixtures/pi-0.80.6');records=[]
for name in ['rich','summary']:
 for phase in ['before','after']:
  original=source/('codec-'+name+'-'+phase+'.jsonl');rows=[json.loads(line) for line in original.read_bytes().splitlines()]
  assert rows[0]['cwd']=='/tmp/task014/work';rows[0]['cwd']='/fixture/work'
  target=out/(name+'-'+phase+'.jsonl');target.write_text(''.join(json.dumps(row,separators=(',',':'))+'\n' for row in rows))
  sdk=json.loads((source/('sdk-'+name+'-'+phase+'.stdout')).read_bytes())
  records.append({'file':target.name,'source':str(original.relative_to(root)),'source_sha256':hashlib.sha256(original.read_bytes()).hexdigest(),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'session_id':sdk['id'],'leaf_id':sdk['leaf'],'transforms':['normalize generated header.cwd to /fixture/work; compact JSONL encoding'],'native_message_values_unchanged':True})
(out/'history-manifest.json').write_text(json.dumps({'version':'0.80.6','codec_sha256':'fceed824558784a5c7657eb497556191cb2953045bc55c3ac8ffa4e5c0527e6f','leaf_qualification':'actual public SessionManager.open/getLeafId cold reads before and after completed native CLI; no tested transcript mutation/inference during SDK reads','files':records},indent=2)+'\n')
