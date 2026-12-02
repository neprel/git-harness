"""Readonly fixture recorder; only two explicitly approved environment keys."""
import hashlib,json,os,sys,time
from pathlib import Path

value=json.load(sys.stdin)
allowed=('session_id','cwd','transcript_path','hook_event_name','source','reason')
payload={key:value[key] for key in allowed if key in value}
assert payload['hook_event_name'] in {'SessionStart','SessionEnd'}
ancestors=[]
pid=os.getppid()
for _ in range(4):
 try:
  root=Path('/proc')/str(pid)
  fields=(root/'stat').read_text().rsplit(')',1)[1].split()
  executable=Path(os.readlink(root/'exe'))
  ancestors.append({'pid':pid,'ppid':int(fields[1]),'start_ticks':fields[19],'executable':str(executable),'sha256':hashlib.sha256(executable.read_bytes()).hexdigest()})
  pid=int(fields[1])
 except (OSError,ValueError):break
 if pid<1:break
record={'payload':payload,'ancestors':ancestors,'environment':{key:os.environ.get(key) for key in ('_GIT_HARNESS_CODEX_REGISTRATION','GIT_HARNESS_DIR','GIT_HARNESS_FILE')},'boot_id':Path('/proc/sys/kernel/random/boot_id').read_text().strip(),'monotonic_ns':time.monotonic_ns()}
with Path('/evidence/registration-hooks.jsonl').open('a') as stream:
 stream.write(json.dumps(record)+'\n');stream.flush();os.fsync(stream.fileno())
