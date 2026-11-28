"""Own native PTY only: A->B->A->reload->normal quit, frozen stale API calls."""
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
 while time.monotonic()-start<70:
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
  if typed is None:
   if stage=='first' and ready(bool(starts and starts[0]['epoch'] in ended)):
    original=starts[0]['native']['sessionID'];first_epoch=starts[0]['epoch'];issue('/gh-new');stage='new'
   elif stage=='new' and ready(any(r['reason']=='new' and r['native']['sessionID']!=original for r in starts)):
    second_epoch=next(r['epoch'] for r in starts if r['reason']=='new');issue('TASK014_SECOND_SYNTHETIC_PROMPT');stage='second'
   elif stage=='second' and ready(second_epoch in ended):issue('/gh-return');stage='return'
   elif stage=='return' and ready(any(r['reason']=='resume' and r['native']['sessionID']==original for r in starts)):
    returned_epoch=next(r['epoch'] for r in starts if r['reason']=='resume');release(rows,{first_epoch,second_epoch});stage='old-guards';ready_at=None
   elif stage=='old-guards' and ready(len([r for r in rows if r['kind']=='old-probe-result' and r['epoch'] in {first_epoch,second_epoch}])==2):
    issue('/reload');stage='reload'
   elif stage=='reload' and ready(any(r['reason']=='reload' and r['native']['sessionID']==original and r['epoch']!=returned_epoch for r in starts)):
    release(rows,{returned_epoch});stage='reload-guard';ready_at=None
   elif stage=='reload-guard' and ready(any(r['kind']=='old-probe-result' and r['epoch']==returned_epoch for r in rows)):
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
 (out/'tui-output.bin').write_bytes(transcript);(out/'tui-controller.json').write_text(json.dumps(report,indent=2)+'\n')
raise SystemExit(0 if report['exit']==0 and not report['forced_kill'] and stage=='quit' else 1)
