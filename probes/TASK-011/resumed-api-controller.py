"""One owned native TUI baseline, then installed read-only product RPC and quit."""
import errno,json,os,pty,select,signal,socket,struct,sys,termios,threading,time,hashlib
from pathlib import Path
import psutil
from git_harness.harnesses.codex import api
from git_harness.processes import ProcessIdentity

out=Path('/evidence');client=sys.argv[1]
assert Path(api.__file__).is_relative_to('/tmp/task011-installed')
report={'forced_tui':False,'api_sha256':hashlib.sha256(Path(api.__file__).read_bytes()).hexdigest()}
pid=None;master=None;status=None;ready=False;drainer=None
stop_io=threading.Event();transcript=bytearray()

def drain():
    while not stop_io.is_set():
        if not select.select([master],[],[],.02)[0]:continue
        try:chunk=os.read(master,65536)
        except OSError as error:
            if error.errno==errno.EIO:return
            raise
        if not chunk:return
        transcript.extend(chunk)
        if b'\x1b[6n' in chunk:os.write(master,b'\x1b[1;1R')

def wait_for(fn,timeout=20):
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        value=fn()
        if value:return value
        time.sleep(.02)
    raise AssertionError('bounded native API fixture observation timed out')

def provider_count():return json.loads((out/'api-provider-count.json').read_text())['requests']

def quit_tui():
    global status
    os.write(master,b'/quit');time.sleep(.5);os.write(master,b'\r')
    def exited():
        global status
        waited,value=os.waitpid(pid,os.WNOHANG)
        if waited:status=value;return True
        return False
    wait_for(exited,10)
    assert os.waitstatus_to_exitcode(status)==0

try:
    pid,master=pty.fork()
    if pid==0:os.execve(client,[client,'--no-alt-screen','TASK011_RPC_INITIAL_CONTEXT'],dict(os.environ))
    fcntl=__import__('fcntl')
    fcntl.ioctl(master,termios.TIOCSWINSZ,struct.pack('HHHH',40,120,0,0))
    drainer=threading.Thread(target=drain);drainer.start()
    wait_for(lambda:b'TASK011_RPC_FIXED_REPLY' in transcript and b'7501;state=done:app=codex' in transcript)
    wait_for(lambda:provider_count()>=2)
    ready=True
    home=Path(os.environ['CODEX_HOME'])
    rollouts=list(home.glob('sessions/**/*.jsonl'));assert len(rollouts)==1
    meta=json.loads(rollouts[0].read_text().splitlines()[0])['payload']
    sid=meta['session_id'];assert meta['cli_version']=='0.165.0'
    endpoint=home/'app-server-control/app-server-control.sock'
    # Fixture-created native daemon only: verify its actual peer executable and
    # pinned binary before passing an explicit expected identity to product code.
    with socket.socket(socket.AF_UNIX) as discovery:
        discovery.connect(str(endpoint))
        peer=struct.unpack('3i',discovery.getsockopt(socket.SOL_SOCKET,socket.SO_PEERCRED,12))
    daemon=psutil.Process(peer[0]);backend=ProcessIdentity(daemon.pid,daemon.create_time())
    executable=Path(daemon.exe())
    assert peer[1]==os.getuid() and executable.is_relative_to(home/'packages')
    assert hashlib.sha256(executable.read_bytes()).hexdigest()==hashlib.sha256(Path(client).read_bytes()).hexdigest()
    assert 'app-server' in daemon.cmdline() and '--managed-daemon' in daemon.cmdline()
    before=provider_count();calls=[];original=api.Client._send
    def observed(self,value,*args,**kwargs):
        if isinstance(value,dict):calls.append(value.get('method'))
        return original(self,value,*args,**kwargs)
    api.Client._send=observed
    try:
        with api.Client(endpoint,backend,home,5) as native:row=native.thread(sid,Path.cwd())
    finally:api.Client._send=original
    assert calls==['initialize','initialized','thread/read','thread/loaded/list']
    assert row.session_id==sid and row.cwd==Path.cwd() and row.path==rollouts[0].resolve()
    assert row.loaded and row.status=='idle' and row.direct_input
    assert row.parent_id is None and row.ephemeral is False
    assert provider_count()==before
    report['read_only_methods']=calls;report['rpc_provider_delta']=0
    report['provider_baseline']=before;report['session_id']=sid
    report['daemon_pid']=backend.pid;report['peer_uid']=peer[1]
    report['thread']={'cwd':str(row.cwd),'status':row.status,'loaded':row.loaded,'direct_input':row.direct_input,'parent_id':row.parent_id,'ephemeral':row.ephemeral}
    quit_tui();report['tui_exit']=0
    report['result']='passed'
except Exception as error:
    import traceback
    report['result']='failed';report['error']=repr(error);report['traceback']=traceback.format_exc()
finally:
    if pid and status is None:
        if ready:
            try:quit_tui()
            except Exception:pass
        if status is None:
            report['forced_tui']=True
            try:os.kill(pid,signal.SIGKILL)
            except ProcessLookupError:pass
            try:os.waitpid(pid,0)
            except ChildProcessError:pass
    stop_io.set()
    if drainer:drainer.join(timeout=2)
    if master is not None:os.close(master)
    try:
        import subprocess
        stopped=subprocess.run([client,'app-server','daemon','stop'],env=dict(os.environ),capture_output=True,text=True,timeout=10)
        report['daemon_stop_exit']=stopped.returncode
        # Retain the previously verified exact-owned pid-update-loop cleanup. This
        # never selects another binary or a host process; all processes are isolated.
        report['owned_native_cleanup']=[]
        expected=hashlib.sha256(Path(client).read_bytes()).hexdigest()
        home=Path(os.environ['CODEX_HOME'])
        for process in psutil.process_iter():
            try:
                executable=Path(process.exe())
                if executable!=Path(client) and not executable.is_relative_to(home/'packages'):continue
                assert hashlib.sha256(executable.read_bytes()).hexdigest()==expected
                born=process.create_time();descriptor=os.pidfd_open(process.pid)
                try:
                    assert psutil.Process(process.pid).create_time()==born
                    signal.pidfd_send_signal(descriptor,signal.SIGTERM)
                    if not select.select([descriptor],[],[],2)[0]:
                        signal.pidfd_send_signal(descriptor,signal.SIGKILL)
                        assert select.select([descriptor],[],[],2)[0]
                    report['owned_native_cleanup'].append({'pid':process.pid,'created_at':born,'terminated':True})
                finally:os.close(descriptor)
            except (psutil.NoSuchProcess,FileNotFoundError,ProcessLookupError):pass
    except Exception as error:
        report['cleanup_error']=repr(error)
    (out/'api-tui.bin').write_bytes(transcript)
    (out/'api-controller.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
raise SystemExit(0 if report['result']=='passed' and not report['forced_tui'] and report.get('daemon_stop_exit')==0 and 'cleanup_error' not in report else 1)
