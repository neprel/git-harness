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
    transcript=bytearray();start=time.monotonic();exit_typed=None;entered=False
    while time.monotonic()-start<40:
        events=rows()
        assert not any(row['event']=='scenario-error' for row in events),events
        assert not (any(row['event']=='refused' for row in events) and not any(row['event']=='init' for row in events)),events
        done=any(row['event']=='done' for row in events)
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
    report['core_native_lifecycle']='registration/reinit/route switch/delayed callback verified'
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
