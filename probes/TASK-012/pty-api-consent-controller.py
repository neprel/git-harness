"""Observe fresh private native onboarding, then interrupt; no trust-state writes."""
import errno,fcntl,json,os,pty,re,select,signal,struct,sys,termios,time
from pathlib import Path
client=sys.argv[1];arguments=sys.argv[2:];pid,master=pty.fork()
if pid==0:os.execv(client,[client,*arguments])
fcntl.ioctl(master,termios.TIOCSWINSZ,struct.pack('HHHH',40,120,0,0))
transcript=bytearray();started=time.monotonic();status=None;interrupted=False;theme_seen=None;theme_selected=False;api_seen=None;api_selected=None;api_confirmed=False
try:
 while time.monotonic()-started<12:
  if theme_seen is not None and not theme_selected and time.monotonic()-theme_seen>.4:
   os.write(master,b'\r');theme_selected=True
  if api_seen is not None and api_selected is None and time.monotonic()-api_seen>.4:
   os.write(master,b'\x1b[A');api_selected=time.monotonic()
  if api_selected is not None and not api_confirmed and time.monotonic()-api_selected>.4:
   os.write(master,b'\r');api_confirmed=True
  if time.monotonic()-started>6 and not interrupted:
   os.write(master,b'\x03');interrupted=True
  if select.select([master],[],[],.1)[0]:
   try:chunk=os.read(master,65536)
   except OSError as error:
    if error.errno==errno.EIO:break
    raise
   if not chunk:break
   transcript.extend(chunk)
   plain=re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]','',transcript.decode('utf8','replace'))
   compact=re.sub(r'\s+','',plain)
   if 'DoyouwanttousethisAPIkey?' in compact and api_seen is None:api_seen=time.monotonic()
   if 'Choosethetextstyle' in compact and theme_seen is None:theme_seen=time.monotonic()
   if b'\x1b[6n' in chunk:os.write(master,b'\x1b[1;1R')
  waited,value=os.waitpid(pid,os.WNOHANG)
  if waited:status=value;break
finally:
 if status is None:
  try:os.killpg(pid,signal.SIGKILL)
  except ProcessLookupError:pass
  _,status=os.waitpid(pid,0)
 os.close(master)
 Path('/evidence/tui-output.bin').write_bytes(transcript)
 Path('/evidence/tui-controller.json').write_text(json.dumps({'pid':pid,'arguments':arguments,'exit':os.waitstatus_to_exitcode(status),'interrupted_after_initial_observation':interrupted,'normal_default_theme_selected':theme_selected,'normal_own_test_api_key_confirmed':api_confirmed},indent=2)+'\n')
