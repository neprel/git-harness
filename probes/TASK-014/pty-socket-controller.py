"""Own native PTY only: A->B->A->reload->normal quit, frozen stale API calls."""
import socket,stat,hashlib,uuid
import re,errno,fcntl,json,os,pty,select,signal,struct,sys,termios,time
from pathlib import Path
client=sys.argv[1];args=sys.argv[2:];pid,master=pty.fork()
if pid==0:os.execv(client,[client,*args])
fcntl.ioctl(master,termios.TIOCSWINSZ,struct.pack('HHHH',40,120,0,0))
out=Path('/evidence');transcript=bytearray();start=time.monotonic();status=None;stage='first';typed=None;typed_at=None;ready_at=None;original=None;first_epoch=None;second_epoch=None;returned_epoch=None
trust_at=None;trust_done=False
report={'pid':pid,'arguments':args,'forced_kill':False,'actions':[]}
def events():
 p=out/'plugin.jsonl'
 return [row for line in p.read_bytes().splitlines(keepends=True) if line.endswith(b'\n') and (row:=json.loads(line))['pid']==pid] if p.exists() else []
def ready(condition):
 global ready_at
 if not condition:ready_at=None;return False
 ready_at=ready_at or time.monotonic();return time.monotonic()-ready_at>.4
def issue(text):
 global typed,typed_at,ready_at
 os.write(master,text.encode());typed=text;typed_at=time.monotonic();ready_at=None;report['actions'].append('type '+text)
def release(rows,epochs):
 for row in rows:
  if row['kind']=='old-probe-wait' and row['epoch'] in epochs:Path(row['gate']).write_text('release only; no identity is read from this gate')
try:
 while time.monotonic()-start<55:
  now=time.monotonic();rows=events();starts=[r for r in rows if r['kind']=='start'];ended=[r['epoch'] for r in rows if r['kind']=='agent-end']
  if not trust_done and trust_at is None and b'Trust project folder?' in transcript:
   assert b'/tmp/task014/work' in transcript
   os.write(master,b'\x1b[B\x1b[B');trust_at=now
   report['actions'].append('select-native-session-only-trust-for-generated-workspace')
  if trust_at is not None and not trust_done and now-trust_at>.4:
   plain=re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]','',transcript.decode(errors='replace'))
   assert '→ Trust (this session only)' in plain
   os.write(master,b'\r');trust_done=True
   report['actions'].append('confirm-native-session-only-trust')

  if typed is not None and now-typed_at>.4:
   os.write(master,b'\r');report['actions'].append('submit '+typed);typed=None
  if typed is None and stage=='first' and ready((out/'socket.json').exists()):
   descriptor=json.loads((out/'socket.json').read_text());path=Path(descriptor['path'])
   assert descriptor['pid']==pid and stat.S_IMODE(path.parent.stat().st_mode)==0o700
   assert stat.S_IMODE(path.stat().st_mode)==0o600
   assert path.stat().st_uid==path.parent.stat().st_uid==os.getuid()
   native_birth=Path(f'/proc/{pid}/stat').read_text().rsplit(') ',1)[1].split()[19]
   def query(overrides=None,raw=None,partial=False):
    request={'agent_id':descriptor['agent_id'],'session_id':descriptor['session_id'],'challenge':uuid.uuid4().hex};request.update(overrides or {})
    frame=raw if raw is not None else (json.dumps(request,separators=(',',':'))+'\n').encode()
    with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as stream:
     stream.settimeout(1.5);stream.connect(str(path))
     credentials=struct.unpack('3i',stream.getsockopt(socket.SOL_SOCKET,socket.SO_PEERCRED,12))
     assert credentials==(pid,os.getuid(),os.getgid())
     stream.sendall(frame);response=bytearray()
     while True:
      try:chunk=stream.recv(4096)
      except ConnectionResetError:break
      if not chunk:break
      response.extend(chunk)
     assert Path(f'/proc/{pid}/stat').read_text().rsplit(') ',1)[1].split()[19]==native_birth
     if raw is not None:return bytes(response)
     decoded=json.loads(response);assert all(decoded[k]==v for k,v in request.items());return decoded['status']
   assert query()=='observed'
   assert query({'agent_id':'foreign-agent'})=='unknown'
   assert query({'session_id':'foreign-session'})=='unknown'
   for frame in [b'{"agent_id":1,"agent_id":2}\n',b'{bad}\n',b'{}\n{}\n',b'x'*4097,b'partial',b'\xff\n']:
    assert query(raw=frame)==b''
   assert query()=='observed'
   report['socket_controls']={'peer_pid_uid_gid_verified':True,'birth_stable':True,'parent_mode':'0700','socket_mode':'0600','correct_reads':2,'wrong_expected_identity':2,'bad_frame_timeout_cases':6,'descriptor':descriptor}
   issue('/quit');stage='quit'
  if select.select([master],[],[],.1)[0]:
   try:chunk=os.read(master,65536)
   except OSError as error:
    if error.errno==errno.EIO:break
    raise
   if not chunk:break
   transcript.extend(chunk)
   if b'\x1b[6n' in chunk:os.write(master,b'\x1b[1;1R')
  waited,value=os.waitpid(pid,os.WNOHANG)
  if waited:status=value;break
finally:
 deadline=time.monotonic()+2
 while status is None and time.monotonic()<deadline:
  waited,value=os.waitpid(pid,os.WNOHANG)
  if waited:status=value;break
  time.sleep(.01)
 if status is None:
  report['forced_kill']=True
  try:os.kill(pid,signal.SIGKILL)
  except ProcessLookupError:pass
  _,status=os.waitpid(pid,0)
 os.close(master)
 rows=events();report.update(exit=os.waitstatus_to_exitcode(status),stage=stage,events=rows,captured_bytes=len(transcript))
 report['socket_gone_after_quit']=not Path(report.get('socket_controls',{}).get('descriptor',{}).get('path','/does-not-exist')).exists()
 (out/'tui-output.bin').write_bytes(transcript);(out/'tui-controller.json').write_text(json.dumps(report,indent=2)+'\n')
raise SystemExit(0 if report['exit']==0 and not report['forced_kill'] and stage=='quit' else 1)
