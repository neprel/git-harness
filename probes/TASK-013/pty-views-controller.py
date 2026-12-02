"""Private native PTY: recorder success -> ordinary /exit; no coordination input."""
import errno,fcntl,json,os,pty,select,signal,struct,sys,termios,time
from pathlib import Path
client=sys.argv[1];args=sys.argv[2:];pid,master=pty.fork()
if pid==0:os.execv(client,[client,*args])
fcntl.ioctl(master,termios.TIOCSWINSZ,struct.pack('HHHH',40,120,0,0))
out=Path('/evidence');transcript=bytearray();start=time.monotonic();status=None;quit_at=None
report={'pid':pid,'arguments':args,'forced_kill':False,'actions':[]}
def records():
 path=out/'plugin.jsonl'
 if not path.exists():return []
 return [row for line in path.read_bytes().splitlines(keepends=True) if line.endswith(b'\n') and (row:=json.loads(line))['pid']==pid]
try:
 while time.monotonic()-start<35:
  now=time.monotonic();events=records()
  routes=[r['route']['sessionID'] for r in events if r['kind']=='route' and r['route'].get('type')=='session']
  completed=bool(routes) if '--session' in args and '--prompt' not in args else bool(routes and any(r['kind']=='succeeded' and r['sessionID']==routes[-1] for r in events))
  if completed and b'TASK013_FIXED_REPLY' in transcript and quit_at is None:
   os.write(master,b'/exit');quit_at=now;report['actions'].append('type-native-exit')
  if quit_at is not None and now-quit_at>.4 and 'submit-native-exit' not in report['actions']:
   os.write(master,b'\r');report['actions'].append('submit-native-exit')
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
 report['exit']=os.waitstatus_to_exitcode(status)
 report['events']=records()
 report['captured_bytes']=len(transcript)
 (out/'tui-output.bin').write_bytes(transcript)
 (out/'tui-controller.json').write_text(json.dumps(report,indent=2)+'\n')
raise SystemExit(0 if report['exit']==0 and not report['forced_kill'] and 'submit-native-exit' in report['actions'] else 1)
