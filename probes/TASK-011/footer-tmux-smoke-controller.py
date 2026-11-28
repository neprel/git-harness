"""Verify private tmux argv/capture/Unicode/normal server shutdown with a fake."""
import hashlib,json,os,select,subprocess,sys,time
from pathlib import Path
out=Path('/evidence');socket=Path('/tmp/task011-tmux-smoke/socket')
socket.parent.mkdir(mode=0o700);report={'native_invocations':0,'commands':[]};serverfd=None

def tmux(*argv,check=True):
 result=subprocess.run(['/usr/bin/tmux','-u','-S',str(socket),'-f','/dev/null',*argv],capture_output=True,text=True,timeout=3)
 report['commands'].append({'argv':list(argv),'exit':result.returncode})
 if check:assert result.returncode==0,result.stderr
 return result

def wait(fn,timeout=3):
 deadline=time.monotonic()+timeout
 while time.monotonic()<deadline:
  value=fn()
  if value:return value
  time.sleep(.02)
 raise AssertionError('bounded fake tmux smoke timed out')

try:
 assert not socket.exists()
 report['version']=tmux('-V').stdout.strip();assert report['version']=='tmux 3.3a'
 tmux('new-session','-d','-s','task011-smoke','-x','120','-y','40',sys.executable,'-I','/tmp/footer-tmux-smoke-client.py')
 pane,pid,server=tmux('list-panes','-t','task011-smoke','-F','#{pane_id} #{pane_pid} #{pid}').stdout.strip().split()
 report.update(pane=pane,pane_pid=int(pid),server_pid=int(server))
 serverfd=os.pidfd_open(int(server))
 tmux('set-window-option','-t',pane,'remain-on-exit','on')
 capture=lambda:tmux('capture-pane','-p','-t',pane).stdout
 initial=wait(lambda:(value if 'TASK011_TMUX_SMOKE_READY' in (value:=capture()) else None))
 (out/'fake-ready.txt').write_text(initial)
 assert Path('/proc/'+pid+'/exe').resolve()==Path(sys.executable).resolve()
 tmux('send-keys','-t',pane,'-l','--','smoke Ω')
 draft=wait(lambda:(value if 'SMOKE_INPUT:smoke Ω' in (value:=capture()) else None))
 (out/'fake-unicode.txt').write_text(draft)
 Path('/tmp/task011-smoke-exit').touch()
 wait(lambda:tmux('list-panes','-t','task011-smoke','-F','#{pane_dead}:#{pane_dead_status}').stdout.strip()=='1:0')
 report['fake_exit']=0
 tmux('kill-server');assert select.select([serverfd],[],[],3)[0]
 report['server_exit_verified']=True;report['result']='passed'
except Exception as error:
 import traceback
 report.update(result='failed',error=repr(error),traceback=traceback.format_exc())
finally:
 if serverfd is not None:
  if not select.select([serverfd],[],[],0)[0]:tmux('kill-server',check=False)
  report['server_exited']=bool(select.select([serverfd],[],[],3)[0]);os.close(serverfd)
 (out/'tmux-smoke.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
raise SystemExit(0 if report['result']=='passed' and report.get('server_exited') else 1)
