"""ONE ordinary TUI: footer UUID, known unsent Unicode draft, resize and quit."""
import hashlib,json,os,re,select,signal,subprocess,sys,time
from pathlib import Path
import psutil

out=Path('/evidence');client=sys.argv[1];home=Path(os.environ['CODEX_HOME'])
socket=Path('/tmp/task011-footer/socket');socket.parent.mkdir(mode=0o700)
DRAFT='TASK011_UNSENT_Ω_你好'
assert '\n' not in DRAFT and '\r' not in DRAFT
report={'native_tui_launches':0,'commands':[],'query_count':0,'forced_tui':False,'no_safe_terminal_claim':True}
serverfd=None;pane=None;tui=None;deadline=time.monotonic()+32
expected=hashlib.sha256(Path(client).read_bytes()).hexdigest()

def tmux(*argv,check=True):
 result=subprocess.run(['/usr/bin/tmux','-u','-S',str(socket),'-f','/dev/null',*argv],capture_output=True,text=True,timeout=3)
 if argv[0] in {'capture-pane','display-message','list-panes'}:report['query_count']+=1
 else:report['commands'].append({'argv':list(argv),'exit':result.returncode})
 if check:assert result.returncode==0,result.stderr
 return result

def wait(fn,seconds=8):
 until=min(deadline,time.monotonic()+seconds)
 while time.monotonic()<until:
  value=fn()
  if value:return value
  time.sleep(.05)
 raise AssertionError('bounded footer observation timed out')

def capture(styled=False):
 args=['capture-pane','-p','-t',pane]
 if styled:args.append('-e')
 return tmux(*args).stdout

def metadata():
 keys=['pane_pid','pane_tty','cursor_x','cursor_y','cursor_flag','pane_width','pane_height','pane_in_mode','pane_input_off','pane_dead','alternate_on']
 values=tmux('display-message','-p','-t',pane,'|'.join('#{'+k+'}' for k in keys)).stdout.strip().split('|')
 return dict(zip(keys,values,strict=True))

def footer(screen,sid):
 for line in screen.rstrip().splitlines()[-8:]:
  if sid in line and re.search(r'\bReady\b',line):return line
 return None

def snapshot(name):
 plain=capture();(out/(name+'.txt')).write_text(plain)
 (out/(name+'-styled.txt')).write_text(capture(True))
 report.setdefault('snapshots',{})[name]=metadata()
 return plain

def provider_count():return json.loads((out/'footer-provider-count.json').read_text())['requests']

def hooks():
 file=out/'embedded-hooks.jsonl'
 return [json.loads(line) for line in file.read_text().splitlines()] if file.exists() else []

try:
 assert not socket.exists()
 assert tmux('-V').stdout.strip()=='tmux 3.3a'
 report['native_tui_launches']+=1
 tmux('new-session','-d','-s','task011-footer','-x','120','-y','40',client,'--no-alt-screen','TASK011_FOOTER_PROMPT')
 pane,pid,server=tmux('list-panes','-t','task011-footer','-F','#{pane_id} #{pane_pid} #{pid}').stdout.strip().split()
 serverfd=os.pidfd_open(int(server));tui=psutil.Process(int(pid))
 born=tui.create_time();wait(lambda:Path(tui.exe())==Path(client) and tui.create_time()==born,3)
 report['tui']={'pid':tui.pid,'created_at':tui.create_time(),'executable':tui.exe(),'sha256':hashlib.sha256(Path(tui.exe()).read_bytes()).hexdigest()}
 assert Path(tui.exe())==Path(client) and report['tui']['sha256']==expected
 report['tmux_server_pid']=int(server);report['pane']=pane
 tmux('set-window-option','-t',pane,'remain-on-exit','on')
 trust_seen=trust_selected=None;trust_confirmed=False
 def initial_ready():
  global trust_seen,trust_selected,trust_confirmed
  screen=capture();now=time.monotonic()
  if 'Trust all and continue' in screen and trust_seen is None:trust_seen=now
  if trust_seen is not None and trust_selected is None and now-trust_seen>.3:
   tmux('send-keys','-t',pane,'-l','--','2');trust_selected=now
  if trust_selected is not None and not trust_confirmed and now-trust_selected>.3:
   tmux('send-keys','-t',pane,'Enter');trust_confirmed=True;report['normal_native_fixture_trust']=True
  rows=list(home.glob('sessions/**/*.jsonl'))
  if len(rows)!=1:return None
  meta=json.loads(rows[0].read_text().splitlines()[0])['payload']
  if 'TASK011_FOOTER_REPLY' not in screen or not footer(screen,meta['session_id']):return None
  return rows[0],meta
 path,meta=wait(initial_ready,18)
 assert meta['cli_version']=='0.165.0'
 sid=meta['session_id'];report['session_id']=sid
 (out/'native-rollout-metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
 starts=wait(lambda:[r for r in hooks() if r['payload']['hook_event_name']=='SessionStart'])
 assert len(starts)==1 and starts[0]['payload']['session_id']==sid
 assert starts[0]['payload']['cwd']==str(Path.cwd()) and starts[0]['payload']['transcript_path']==str(path)
 parent=starts[0]['ancestors'][0]
 assert parent['sha256']==expected and Path(parent['executable']).is_relative_to(home/'packages')
 assert starts[0]['environment']=={'TASK011_DUMMY_SENTINEL':'TASK011_FOOTER_ENV','TASK011_SELECTED_TARGET':str(Path.cwd()/'footer-selected.json')}
 report['startup_hook_reference']=starts[0]
 wait(lambda:provider_count()>=2)
 baseline=provider_count();report['provider_baseline']=baseline
 wide=snapshot('wide-empty');assert footer(wide,sid) and DRAFT not in wide
 tmux('send-keys','-t',pane,'-l','--',DRAFT)
 wait(lambda:DRAFT in capture())
 draft=snapshot('wide-unsent-draft');assert DRAFT in draft
 report['known_unicode_draft_visible']=True
 report['ready_label_present_with_nonempty_draft']=bool(footer(draft,sid))
 report['candidate_nonempty_refusal']='known draft is present; no empty-input or safe-terminal attestation'
 assert provider_count()==baseline
 tmux('send-keys','-t',pane,*(['BSpace']*len(DRAFT)))
 wait(lambda:DRAFT not in capture() and footer(capture(),sid))
 cleared=snapshot('wide-cleared');assert DRAFT not in cleared and footer(cleared,sid)
 assert provider_count()==baseline
 tmux('resize-window','-t','task011-footer','-x','28','-y','40')
 wait(lambda:metadata()['pane_width']=='28' and footer(capture(),sid) is None)
 narrow=snapshot('narrow');assert footer(narrow,sid) is None
 report['narrow_classification']='unknown: exact full SID+Ready footer not observable'
 tmux('resize-window','-t','task011-footer','-x','120','-y','40')
 wait(lambda:metadata()['pane_width']=='120' and footer(capture(),sid))
 restored=snapshot('wide-restored');assert footer(restored,sid) and DRAFT not in restored
 assert provider_count()==baseline
 report['unsent_draft_and_resize_provider_delta']=0
 # The only Enter after readiness is normal /quit, after clearing the known fixture draft.
 tmux('send-keys','-t',pane,'-l','--','/quit');time.sleep(.5);tmux('send-keys','-t',pane,'Enter')
 wait(lambda:tmux('list-panes','-t','task011-footer','-F','#{pane_dead}:#{pane_dead_status}').stdout.strip()=='1:0')
 report['tui_exit']=0;assert provider_count()==baseline
 report['result']='passed'
except Exception as error:
 import traceback
 report.update(result='failed',error=repr(error),traceback=traceback.format_exc())
finally:
 try:
  if pane is not None:
   try:
    if tmux('list-panes','-t','task011-footer','-F','#{pane_dead}').stdout.strip()!='1':report['forced_tui']=True
    snapshot('final')
   except Exception as error:report['final_capture_error']=repr(error)
  stopped=subprocess.run([client,'app-server','daemon','stop'],env=dict(os.environ),capture_output=True,text=True,timeout=10)
  report['daemon_stop_exit']=stopped.returncode
  report['owned_native_cleanup']=[]
  for process in psutil.process_iter():
   try:
    executable=Path(process.exe())
    if executable!=Path(client) and not executable.is_relative_to(home/'packages'):continue
    assert hashlib.sha256(executable.read_bytes()).hexdigest()==expected
    born=process.create_time();fd=os.pidfd_open(process.pid)
    try:
     assert psutil.Process(process.pid).create_time()==born
     signal.pidfd_send_signal(fd,signal.SIGTERM)
     if not select.select([fd],[],[],2)[0]:signal.pidfd_send_signal(fd,signal.SIGKILL);assert select.select([fd],[],[],2)[0]
     report['owned_native_cleanup'].append({'pid':process.pid,'created_at':born,'terminated':True})
    finally:os.close(fd)
   except (psutil.NoSuchProcess,FileNotFoundError,ProcessLookupError):pass
  report['hook_records']=hooks()
  assert [r['payload']['hook_event_name'] for r in report['hook_records']]==['SessionStart','SessionEnd']
  hook_sid=report['hook_records'][0]['payload']['session_id']
  assert hook_sid and all(r['payload']['session_id']==hook_sid for r in report['hook_records'])
  if report.get('session_id') is not None:assert hook_sid==report['session_id']
  report['cleanup_hook_sid']=hook_sid
 except Exception as error:report['cleanup_error']=repr(error)
 finally:
  if serverfd is not None:
   if not select.select([serverfd],[],[],0)[0]:tmux('kill-server',check=False)
   report['tmux_server_exited']=bool(select.select([serverfd],[],[],3)[0]);os.close(serverfd)
  (out/'footer-controller.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
raise SystemExit(0 if report['result']=='passed' and not report['forced_tui'] and report.get('daemon_stop_exit')==0 and report.get('tmux_server_exited') and 'cleanup_error' not in report else 1)
