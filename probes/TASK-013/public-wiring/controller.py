"""Installed public CLI/config/plugin checks; empty native sessions, no inference."""
import base64,errno,fcntl,json,os,pty,select,signal,socket,struct,subprocess,sys,termios,time,urllib.request
from pathlib import Path

out=Path('/evidence');client=sys.argv[1];server=None;pid=None;master=None;status=None
report={'forced_tui':False,'forced_server':False,'cases':[]}
def request(url,body=None):
    auth=base64.b64encode(b'opencode:local-dummy').decode()
    with urllib.request.urlopen(urllib.request.Request(url,data=None if body is None else json.dumps(body).encode(),headers={'Authorization':'Basic '+auth,'Content-Type':'application/json'}),timeout=5) as response:return json.load(response)
def cli(args,cwd,environment):
    result=subprocess.run([sys.executable,'-I','-m','git_harness',*args],cwd=cwd,env=environment,capture_output=True,text=True,timeout=15)
    return result
try:
    import git_harness
    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.base import Capability
    assert Path(git_harness.__file__).is_relative_to('/tmp/task013-installed/')
    assert HARNESSES['opencode'].capabilities.supported==frozenset({Capability.CONFIGURE,Capability.PROBE})
    report['installed_origin']=git_harness.__file__
    root=Path.cwd();env=dict(os.environ);env['OPENCODE_PASSWORD']='local-dummy'
    subprocess.run(['git','init','-q',str(root)],env=env,check=True,capture_output=True)
    first=cli(['config','--harness','opencode'],root,env)
    assert first.returncode==0,(first.stdout,first.stderr)
    plugin=root/'.opencode/plugins/git-harness/tui.ts'
    assert plugin.is_file() and 'native plugin trust is required' in first.stderr
    before={str(p): (p.read_bytes(),p.stat().st_mtime_ns) for p in root.rglob('*') if p.is_file() and '.git' not in p.parts}
    repeated=cli(['config','--harness','opencode'],root,env)
    assert repeated.returncode==0,(repeated.stdout,repeated.stderr)
    assert before=={str(p): (p.read_bytes(),p.stat().st_mtime_ns) for p in root.rglob('*') if p.is_file() and '.git' not in p.parts}
    report['public_config_first_repeat']=True
    with socket.socket() as reserve:reserve.bind(('127.0.0.1',0));port=reserve.getsockname()[1]
    url=f'http://127.0.0.1:{port}'
    server=subprocess.Popen([client,'serve','--stdio','--hostname','127.0.0.1','--port',str(port)],env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    assert select.select([server.stdout],[],[],20)[0],'backend readiness absent'
    assert json.loads(server.stdout.readline())['url']==url
    report['backend_pid']=server.pid;report['backend_url']=url
    assert request(url+'/api/info')['version']=='2.0.23'
    labels=[]
    for name,relative,folder,filename in [('regular','.', '.harness','agent.json'),('nested-one','agents/role/1','state','record'),('nested-two','agents/role/2','state','record')]:
        launch=(root/relative).resolve();launch.mkdir(parents=True,exist_ok=True)
        childenv={**env,'GIT_HARNESS_DIR':folder,'GIT_HARNESS_FILE':filename}
        sid=request(url+'/api/session',{'title':name,'location':{'directory':str(launch)}})['data']['id']
        target=launch/folder/filename
        pid,master=pty.fork();status=None
        if pid==0:
            os.chdir(launch);os.execve(client,[client,'--server',url,'--session',sid],childenv)
        native_pid=pid
        fcntl.ioctl(master,termios.TIOCSWINSZ,struct.pack('HHHH',40,120,0,0))
        transcript=bytearray();start=time.monotonic();exit_typed=None;entered=False;checked=False;closed=False
        case={'name':name,'session_id':sid,'launch_directory':str(launch),'target':str(target),'tui_pid':pid}
        while time.monotonic()-start<35:
            if not checked and target.is_file():
                data=json.loads(target.read_text());assert data['opencode']['session_id']==sid,data
                labels.append(data['agent_id'])
                original=target.read_bytes(),(target.parent/f'.{filename}.runtime/owners.json').read_bytes()
                checkenv={**childenv,'OPENCODE_PASSWORD':'different-caller-context'}
                checks=[]
                for reference in (launch,target.parent,target):
                    result=cli(['check','--target',str(reference),'--json'],root,checkenv)
                    assert result.returncode==0,(result.stdout,result.stderr)
                    value=json.loads(result.stdout)
                    assert value['available'] is True and value['status']=='idle' and value['target']==str(target),value
                    assert value['session_id']==sid and value['agent_id']==data['agent_id']
                    checks.append({'reference':str(reference),'exit':result.returncode,'report':value})
                assert original==(target.read_bytes(),(target.parent/f'.{filename}.runtime/owners.json').read_bytes())
                case['checks']=checks;case['readonly_registration_unchanged']=True;checked=True
                os.write(master,b'/exit');exit_typed=time.monotonic()
            if exit_typed is not None and time.monotonic()-exit_typed>.5 and not entered:
                os.write(master,b'\r');entered=True
            if not closed and select.select([master],[],[],.05)[0]:
                try:chunk=os.read(master,65536)
                except OSError as exc:
                    if exc.errno!=errno.EIO:raise
                    chunk=b''
                if not chunk:closed=True
                transcript.extend(chunk)
                if b'\x1b[6n' in chunk:os.write(master,b'\x1b[1;1R')
            if closed:time.sleep(.02)
            waited,value=os.waitpid(pid,os.WNOHANG)
            if waited:status=value;break
        assert status is not None and checked and entered,'TUI readiness/normal exit missing'
        case['tui_exit']=os.waitstatus_to_exitcode(status);assert case['tui_exit']==0
        case['backend_alive_after_view']=server.poll() is None;assert case['backend_alive_after_view']
        after=cli(['check','--target',str(target),'--json'],root,childenv)
        assert after.returncode==5 and json.loads(after.stdout)['available'] is None,(after.stdout,after.stderr)
        case['dead_view_check_exit']=after.returncode
        stopped=cli(['stop','--target',str(target)],root,childenv)
        assert stopped.returncode==0,(stopped.stdout,stopped.stderr)
        case['explicit_stop_exit']=stopped.returncode
        assert original==(target.read_bytes(),(target.parent/f'.{filename}.runtime/owners.json').read_bytes())
        (out/(name+'-tui.bin')).write_bytes(transcript)
        os.close(master);master=None;pid=None
        report['cases'].append(case)
    assert len(set(labels))==3 and not (root/'state/record').exists()
    assert not list(root.glob('agents/**/.opencode/plugins/git-harness/tui.ts'))
    report['no_nested_plugin_copies']=True;report['result']='passed'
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
print(json.dumps(report,indent=2));raise SystemExit(0 if report['result']=='passed' and not report['forced_tui'] and not report['forced_server'] else 1)
