"""Copy fixed-provider official exports, normalizing only generated location paths."""
import hashlib,json
from pathlib import Path
root=Path(__file__).parent
out=root.parents[1]/'works/tests/fixtures/opencode-2.0.23'
out.mkdir(exist_ok=True)
records=[]
for case in ['rich','summary']:
 for phase in ['before','after']:
  source=root/'native-codec4'/f'codec-{case}-{phase}.json'
  value=json.loads(source.read_bytes())
  assert set(value)=={'info','messages'}
  assert set(value['info']) <= {'id','projectID','title','agent','model','location','cost','tokens','time','outcome'}
  # These are generated fixture paths and identifiers, not native user state.
  original=value['info']['location']
  assert original['directory']=='/tmp/task013/work'
  value['info']['location']={'directory':'/fixture/work'}
  value['info']['projectID']='global'
  target=out/f'{case}-{phase}.json'
  target.write_text(json.dumps(value,indent=2)+'\n')
  records.append({'file':target.name,'source':'probes/TASK-013/native-codec4/'+source.name,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'transforms':['replace info.location with generated /fixture/work directory','replace generated info.projectID with global'],'message_records_unchanged':True})
(out/'manifest.json').write_text(json.dumps({'version':'2.0.23','native_binary_sha256':'371820cf2721c90459f9a7c36a3d64ede2250d94af4d1bed3cad37849e200671','codec_sha256':'ba51c2874654fd293f939e0dc84ff0564f566b7a2fd791fe509b11079865e3df','source':'fixed local mock provider; official import/export and real TUI resume; no native database writes','files':records},indent=2)+'\n')
