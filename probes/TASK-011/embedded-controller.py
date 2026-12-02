"""Exactly two explicit embedded TUI observations; no integration mutation."""
import errno,fcntl,hashlib,json,os,pty,select,signal,struct,sys,termios,time
from pathlib import Path
import psutil

client=sys.argv[1];out=Path('/evidence');home=Path(os.environ['CODEX_HOME'])
expected=hashlib.sha256(Path(client).read_bytes()).hexdigest()
report={'views':[],'forced_cleanup':[]};native_ids=[]

def hooks():
 path=out/'embedded-hooks.jsonl'
 return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []

def start_ticks(pid):return (Path('/proc')/str(pid)/'stat').read_text().rsplit(')',1)[1].split()[19]

def native_processes():
 result=[]
 for process in psutil.process_iter():
  try:
   executable=Path(process.exe())
   if executable==Path(client) or executable.is_relative_to(home/'packages'):
    assert hashlib.sha256(executable.read_bytes()).hexdigest()==expected
    result.append({'pid':process.pid,'created_at':process.create_time(),'executable':str(executable),'managed_daemon':'--managed-daemon' in process.cmdline()})
  except (psutil.NoSuchProcess,FileNotFoundError,ProcessLookupError):pass
 return result

def view(arguments,name,sentinel,target):
 before=len(hooks());transcript=bytearray();status=None
 reply=('TASK011_EMBED_NEW_REPLY' if name=='new' else 'TASK011_EMBED_RESUME_REPLY').encode()
 pid,master=pty.fork()
 if pid==0:
  child=dict(os.environ);child.update(TASK011_DUMMY_SENTINEL=sentinel,TASK011_SELECTED_TARGET=str(target))
  os.execve(client,[client,*arguments],child)
 state={'pid':pid,'start_ticks':start_ticks(pid),'arguments':arguments,'sentinel':sentinel,'selected_target':str(target),'forced':False}
 report['views'].append(state)
 fcntl.ioctl(master,termios.TIOCSWINSZ,struct.pack('HHHH',40,120,0,0))
 trust_seen=trust_selected=quit_at=None;trust_confirmed=quit_sent=False
 try:
  deadline=time.monotonic()+18
  while time.monotonic()<deadline:
   now=time.monotonic()
   if trust_seen is not None and trust_selected is None and now-trust_seen>.3:
    os.write(master,b'2');trust_selected=now
   if trust_selected is not None and not trust_confirmed and now-trust_selected>.3:
    os.write(master,b'\r');trust_confirmed=True;state['normal_native_fixture_trust']=True
   if quit_at is not None and not quit_sent and now-quit_at>.5:
    os.write(master,b'\r');quit_sent=True
   if select.select([master],[],[],.05)[0]:
    try:chunk=os.read(master,65536)
    except OSError as error:
     if error.errno==errno.EIO:break
     raise
    if not chunk:break
    transcript.extend(chunk)
    if b'\x1b[6n' in chunk:os.write(master,b'\x1b[1;1R')
    if b'Trust all and continue' in transcript and trust_seen is None:trust_seen=now
    if reply in transcript and b'7501;state=done:app=codex' in chunk and quit_at is None:
     state['native_before_quit']=native_processes()
     assert pid in [item['pid'] for item in state['native_before_quit']]
     assert not any(item['managed_daemon'] for item in state['native_before_quit'])
     state['control_socket_exists']=(home/'app-server-control/app-server-control.sock').exists()
     os.write(master,b'/quit');quit_at=now
   waited,value=os.waitpid(pid,os.WNOHANG)
   if waited:status=value;break
  if status is None:
   for _ in range(20):
    waited,value=os.waitpid(pid,os.WNOHANG)
    if waited:status=value;break
    time.sleep(.05)
  state['exit']=os.waitstatus_to_exitcode(status) if status is not None else None
  assert state['exit']==0 and quit_sent
  records=hooks()[before:];state['hook_records']=records
  assert len(records)==2 and [r['payload']['hook_event_name'] for r in records]==['SessionStart','SessionEnd']
  sid=records[0]['payload']['session_id'];native_ids.append(sid)
  for record in records:
   assert record['payload']['session_id']==sid and Path(record['payload']['cwd'])==Path.cwd()
   assert record['environment']=={'TASK011_DUMMY_SENTINEL':sentinel,'TASK011_SELECTED_TARGET':str(target)}
   parent=record['ancestors'][0]
   assert parent['pid']==pid and parent['start_ticks']==state['start_ticks'] and parent['sha256']==expected
   assert Path(parent['executable'])==Path(client)
  assert records[0]['payload']['source']==('startup' if name=='new' else 'resume')
  assert records[1]['payload']['reason']=='other'
  assert not native_processes()
  return sid
 finally:
  if status is None:
   state['forced']=True
   try:os.killpg(pid,signal.SIGKILL)
   except ProcessLookupError:pass
   try:os.waitpid(pid,0)
   except ChildProcessError:pass
  os.close(master)
  (out/(name+'-terminal.bin')).write_bytes(transcript)

try:
 assert native_processes()==[] and hooks()==[]
 sid=view(['--no-daemon','--no-alt-screen','TASK011_EMBED_NEW'],'new','TASK011_SENTINEL_NEW',Path.cwd()/'first-selected.json')
 rollouts=list(home.glob('sessions/**/*.jsonl'));assert len(rollouts)==1
 path=rollouts[0];prefix=path.read_bytes();meta=json.loads(prefix.splitlines()[0])['payload']
 assert meta['session_id']==sid and meta['cli_version']=='0.165.0' and meta['source']=='cli'
 report['session_id']=sid;report['prefix_sha256']=hashlib.sha256(prefix).hexdigest()
 second=view(['--no-daemon','resume',sid,'--no-alt-screen','TASK011_EMBED_RESUME'],'resume','TASK011_SENTINEL_RESUME',Path.cwd()/'second-selected.json')
 assert second==sid and path.read_bytes().startswith(prefix)
 assert len(list(home.glob('sessions/**/*.jsonl')))==1
 assert report['views'][0]['pid']!=report['views'][1]['pid']
 report['same_id_native_prefix_preserved']=True;report['result']='passed'
except Exception as error:
 import traceback
 report.update(result='failed',error=repr(error),traceback=traceback.format_exc())
finally:
 # Exact pinned processes in the isolated container only; never start a daemon to stop it.
 for row in native_processes():
  descriptor=os.pidfd_open(row['pid'])
  try:
   assert psutil.Process(row['pid']).create_time()==row['created_at']
   signal.pidfd_send_signal(descriptor,signal.SIGTERM)
   if not select.select([descriptor],[],[],2)[0]:
    signal.pidfd_send_signal(descriptor,signal.SIGKILL);assert select.select([descriptor],[],[],2)[0]
   report['forced_cleanup'].append(row)
  finally:os.close(descriptor)
 report['remaining_native']=native_processes()
 (out/'embedded-controller.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
raise SystemExit(0 if report['result']=='passed' and not report['forced_cleanup'] and not any(v['forced'] for v in report['views']) else 1)
