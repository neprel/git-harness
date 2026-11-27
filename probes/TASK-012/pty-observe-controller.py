"""Observe fresh private native onboarding, then interrupt; no trust-state writes."""
import errno,fcntl,json,os,pty,select,signal,struct,sys,termios,time
from pathlib import Path
client=sys.argv[1];arguments=sys.argv[2:];pid,master=pty.fork()
if pid==0:os.execv(client,[client,*arguments])
fcntl.ioctl(master,termios.TIOCSWINSZ,struct.pack('HHHH',40,120,0,0))
transcript=bytearray();started=time.monotonic();status=None;interrupted=False
try:
 while time.monotonic()-started<10:
  if time.monotonic()-started>4 and not interrupted:
   os.write(master,b'\x03');interrupted=True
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
  try:os.killpg(pid,signal.SIGKILL)
  except ProcessLookupError:pass
  _,status=os.waitpid(pid,0)
 os.close(master)
 Path('/evidence/tui-output.bin').write_bytes(transcript)
 Path('/evidence/tui-controller.json').write_text(json.dumps({'pid':pid,'arguments':arguments,'exit':os.waitstatus_to_exitcode(status),'interrupted_after_initial_observation':interrupted},indent=2)+'\n')
