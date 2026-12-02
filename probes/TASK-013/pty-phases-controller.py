"""Actual /new plus public test-plugin commands drive same-process native routes."""
import errno,fcntl,json,os,pty,select,signal,struct,sys,termios,time
from pathlib import Path
client=sys.argv[1];args=sys.argv[2:];pid,master=pty.fork()
if pid==0:os.execv(client,[client,*args])
fcntl.ioctl(master,termios.TIOCSWINSZ,struct.pack('HHHH',40,120,0,0))
out=Path('/evidence');transcript=bytearray();start=time.monotonic();status=None;command_at=None;command_text=None
report={'pid':pid,'arguments':args,'forced_kill':False,'actions':[]};stage='first';original=None;second=None;ready_at=None

def events():
 p=out/'plugin.jsonl'
 return [r for line in p.read_bytes().splitlines(keepends=True) if line.endswith(b'\n') and (r:=json.loads(line))['pid']==pid] if p.exists() else []
def issue(text):
 global command_at,command_text,ready_at
 os.write(master,text.encode());command_at=time.monotonic();command_text=text;ready_at=None;report['actions'].append('type '+text)
def ready(condition):
 global ready_at
 if not condition:ready_at=None;return False
 ready_at=ready_at or time.monotonic();return time.monotonic()-ready_at>.5

try:
 while time.monotonic()-start<45:
  now=time.monotonic();rows=events();routes=[r['route'] for r in rows if r['kind']=='route'];current=routes[-1] if routes else {}
  starts=[r['activation'] for r in rows if r['kind']=='activation-start'];success=[r['sessionID'] for r in rows if r['kind']=='succeeded']
  if command_at is not None and now-command_at>.4:
   os.write(master,b'\r');report['actions'].append('submit '+command_text);command_at=None
  if command_at is None:
   if stage=='first' and ready(bool(starts and starts[0]['sessionID'] in success)):
    original=starts[0]['sessionID'];issue('/new');stage='home'
   elif stage=='home' and ready(current.get('type')=='home'):
    issue('TASK013_SECOND_SYNTHETIC_PROMPT');stage='second'
   elif stage=='second' and ready(bool(current.get('type')=='session' and current.get('sessionID')!=original and current.get('sessionID') in success)):
    second=current['sessionID'];issue('/task013-return');stage='returned'
   elif stage=='returned' and ready(current.get('sessionID')==original and len([x for x in starts if x['sessionID']==original])==2):
    issue('/task013-release');stage='released'
   elif stage=='released' and ready(any(r['kind']=='delayed-old-end' and r['expected']['sessionID']==original and r.get('current',{}).get('sessionID')==original and r['expected']['token']!=r['current']['token'] for r in rows)):
    issue('/exit');stage='exit'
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
 if status is None:
  waited,value=os.waitpid(pid,os.WNOHANG)
  if waited:status=value
  else:
   report['forced_kill']=True
   try:os.kill(pid,signal.SIGKILL)
   except ProcessLookupError:pass
   _,status=os.waitpid(pid,0)
 os.close(master)
 report.update(exit=os.waitstatus_to_exitcode(status),stage=stage,original=original,second=second,events=events())
 (out/'tui-output.bin').write_bytes(transcript);(out/'tui-controller.json').write_text(json.dumps(report,indent=2)+'\n')
raise SystemExit(0 if report['exit']==0 and not report['forced_kill'] and stage=='exit' else 1)
