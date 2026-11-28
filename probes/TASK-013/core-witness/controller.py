"""Two zero-inference native sessions and one real TUI; own processes only."""
import base64, errno, fcntl, json, os, pty, select, signal, socket, struct, subprocess, sys, termios, time, urllib.request
from pathlib import Path

out=Path('/evidence');client=sys.argv[1];server=None;pid=None;master=None;status=None
report={'forced_tui':False,'forced_server':False}
def request(url,body=None):
    auth=base64.b64encode(b'opencode:local-dummy').decode()
    with urllib.request.urlopen(urllib.request.Request(url,data=None if body is None else json.dumps(body).encode(),headers={'Authorization':'Basic '+auth,'Content-Type':'application/json'}),timeout=5) as response:return json.load(response)
def rows():
    path=out/'bridge.jsonl'
    return [json.loads(line) for line in path.read_bytes().splitlines(keepends=True) if line.endswith(b'\n')] if path.exists() else []

def exercise_external():
    import contextlib,io
    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.opencode.witness import WitnessAdapter
    from git_harness.cli import main
    from git_harness.session import Target,read_registration,registered_owner
    from git_harness.activation import binding
    from git_harness.errors import GitHarnessError
    from git_harness.processes import WorkerSpec,WorkerSession,worker,read_workers,public_invocation
    target=Target(Path.cwd()/'.harness/agent.json',Path.cwd())
    adapter=WitnessAdapter();HARNESSES['opencode']=adapter
    os.environ['OPENCODE_PASSWORD']='different-caller-context'
    def check():
        output,error=io.StringIO(),io.StringIO()
        with contextlib.redirect_stdout(output),contextlib.redirect_stderr(error):
            # Use the approved directory-target launch identity; file alias
            # semantics are under manager review, not changed by this fixture.
            status=main(['check','--target',str(Path.cwd()),'--json'])
        assert not error.getvalue(),error.getvalue()
        return status,json.loads(output.getvalue())
    before=target.path.read_bytes(),(target.runtime_directory/'owners.json').read_bytes()
    status,active=check();assert status==0 and active['available'] is True,active
    report['external_check']={'exit':status,'report':active}
    data=read_registration(target);owner,alive=registered_owner(target,data);assert alive is True
    enrolled=binding(target,data)
    spec=WorkerSpec(target,'timers',owner,{'every':3600},public_invocation(tuple(sys.orig_argv)),enrollment=enrolled)
    session=WorkerSession(spec,{'opencode':adapter},5,60)
    with worker(spec,lambda:session.check(),adapters={'opencode':adapter}) as (record,duplicate):
        assert not duplicate and read_workers(target,'timers')[0]['status']=='running'
        report['published_worker']=record.identifier
        Path('/tmp/task013-old-cleanup').write_text('run captured old callback')
        deadline=time.monotonic()+6
        while not any(row['event']=='done' for row in rows()) and time.monotonic()<deadline:time.sleep(.02)
        assert any(row['event']=='done' for row in rows()),rows()
        assert read_workers(target,'timers')[0]['status']=='running'
        assert read_registration(target)==data
        report['old_callback_preserved_new_worker']=True
        Path('/tmp/task013-close-witness').write_text('owned integration disposes its own endpoint')
        deadline=time.monotonic()+5
        while not any(row['event']=='witness-closed' for row in rows()) and time.monotonic()<deadline:time.sleep(.02)
        assert any(row['event']=='witness-closed' for row in rows()),rows()
        status,unknown=check();assert status==5 and unknown['available'] is None,unknown
        report['lost_witness_check']={'exit':status,'report':unknown}
        initialized=[]
        try:
            with worker(spec,lambda:initialized.append(True),adapters={'opencode':adapter}):raise AssertionError('lost witness published a worker')
        except GitHarnessError:pass
        assert not initialized
        state=session.check()
        assert state.available is None and state.status.value=='unknown'
        assert session.send('NOT_ADMITTED_AFTER_WITNESS_LOSS').status.value=='deferred'
        report['worker_unknown_and_delivery_deferred_after_loss']=True
        assert read_workers(target,'timers')[0]['status']=='running'
        assert before==(target.path.read_bytes(),(target.runtime_directory/'owners.json').read_bytes())
    assert not read_workers(target,'timers')
    report['read_only_registration_bytes_unchanged']=True
try:
    env=dict(os.environ);env['OPENCODE_PASSWORD']='local-dummy';env['PYTHONPATH']='/workspace/works/src'
    with socket.socket() as reserve:reserve.bind(('127.0.0.1',0));port=reserve.getsockname()[1]
    url=f'http://127.0.0.1:{port}'
    server=subprocess.Popen([client,'serve','--stdio','--hostname','127.0.0.1','--port',str(port)],env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    assert select.select([server.stdout],[],[],20)[0],'backend readiness absent'
    assert json.loads(server.stdout.readline())['url']==url
    report['backend_pid']=server.pid;report['backend_url']=url
    assert request(url+'/api/info')['version']=='2.0.23'
    ids=[request(url+'/api/session',{'title':'bridge-'+name,'location':{'directory':str(Path.cwd())}})['data']['id'] for name in ['first','second']]
    env['TASK013_SECOND']=ids[1];report['sessions']=ids
    pid,master=pty.fork()
    if pid==0:os.execve(client,[client,'--server',url,'--session',ids[0]],env)
    report['tui_pid']=pid
    fcntl.ioctl(master,termios.TIOCSWINSZ,struct.pack('HHHH',40,120,0,0))
    transcript=bytearray();start=time.monotonic();exit_typed=None;entered=False;exercised=False
    while time.monotonic()-start<40:
        events=rows()
        assert not any(row['event']=='scenario-error' for row in events),events
        assert not (any(row['event']=='refused' for row in events) and not any(row['event']=='init' for row in events)),events
        if not exercised and any(row['event']=='ready-B' for row in events):
            exercise_external();exercised=True
        done=exercised and any(row['event']=='witness-closed' for row in rows())
        if done and exit_typed is None:
            os.write(master,b'/exit');exit_typed=time.monotonic()
        if exit_typed is not None and time.monotonic()-exit_typed>.5 and not entered:
            os.write(master,b'\r');entered=True
        if select.select([master],[],[],.05)[0]:
            try:chunk=os.read(master,65536)
            except OSError as exc:
                if exc.errno==errno.EIO:break
                raise
            if not chunk:break
            transcript.extend(chunk)
            if b'\x1b[6n' in chunk:os.write(master,b'\x1b[1;1R')
        waited,value=os.waitpid(pid,os.WNOHANG)
        if waited:status=value;break
    if status is None:
        waited,value=os.waitpid(pid,os.WNOHANG)
        if waited:status=value
    assert status is not None,'TUI did not exit normally'
    report['tui_exit']=os.waitstatus_to_exitcode(status)
    assert report['tui_exit']==0 and entered
    events=rows();assert any(row['event']=='done' for row in events)
    assert any(row['event']=='repeat-ok' and row['deeplyFrozen'] for row in events)
    report['cleanup_callback_dispose_observed']=any(row['event']=='disposed' for row in events)
    report['backend_alive_after_view']=server.poll() is None
    assert report['backend_alive_after_view']
    report['core_native_lifecycle']='registration/reinit/switch/external check/worker/lost witness verified'
    report['result']='passed'
except Exception as exc:
    import traceback
    report['result']='failed';report['error']=repr(exc);report['traceback']=traceback.format_exc()
finally:
    if pid and status is None:
        report['forced_tui']=True
        try:os.kill(pid,signal.SIGKILL)
        except ProcessLookupError:pass
        try:os.waitpid(pid,0)
        except ChildProcessError:pass
    if master is not None:os.close(master)
    if server:
        server.stdin.close()
        try:report['server_exit']=server.wait(timeout=8)
        except subprocess.TimeoutExpired:
            report['forced_server']=True;server.terminate()
            try:server.wait(timeout=2)
            except subprocess.TimeoutExpired:server.kill();server.wait()
        server.stdout.close()
    (out/'controller.json').write_text(json.dumps(report,indent=2)+'\n')
    if 'transcript' in globals():(out/'tui-output.bin').write_bytes(transcript)
print(json.dumps(report,indent=2));raise SystemExit(0 if report['result']=='passed' and not report['forced_tui'] and not report['forced_server'] else 1)
