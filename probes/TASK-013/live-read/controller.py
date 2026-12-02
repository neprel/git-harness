"""Live captured-backend public checkpoint and former-source read proof."""
import errno,fcntl,json,os,pty,select,signal,struct,subprocess,sys,termios,threading,time
from pathlib import Path

out=Path('/evidence');client=sys.argv[1];root=Path.cwd();pid=None;master=None;status=None;drainer=None
report={'forced_tui':False,'cases':[]};transcript=bytearray();closed=False;stop_io=threading.Event();base=dict(os.environ)
def cli(args,environment,cwd):
    return subprocess.run([sys.executable,'-I','-m','git_harness',*args],env=environment,cwd=cwd,input='',capture_output=True,text=True,timeout=12)
def drain():
    global closed
    while not stop_io.is_set():
        if closed:stop_io.wait(.02);continue
        if not select.select([master],[],[],.02)[0]:continue
        try:chunk=os.read(master,65536)
        except OSError as error:
            if error.errno!=errno.EIO:raise
            chunk=b''
        if not chunk:closed=True
        transcript.extend(chunk)
        if b'\x1b[6n' in chunk:os.write(master,b'\x1b[1;1R')
def wait_for(fn,timeout=15):
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        value=fn()
        if value:return value
        time.sleep(.02)
    raise AssertionError('bounded launch-case observation timed out')
def exit_tui():
    global status
    if pid is None or status is not None:return
    os.write(master,b'/exit');time.sleep(.5);os.write(master,b'\r')
    deadline=time.monotonic()+8
    while time.monotonic()<deadline:
        waited,value=os.waitpid(pid,os.WNOHANG)
        if waited:status=value;return
        time.sleep(.02)
    raise AssertionError('normal Core/native TUI exit missing')

try:
    import base64,git_harness,psutil,urllib.request
    from git_harness.activation import binding
    from git_harness.defaults import Environment
    from git_harness.harnesses.opencode.api import Client,Endpoint
    from git_harness.harnesses.opencode.launch import REGISTRATION
    from git_harness.history import HistoryStore,SourceIdentity,SyncRequest,_Synchronization,event_record
    from git_harness.session import Target,read_registration
    assert Path(git_harness.__file__).is_relative_to('/tmp/task013-installed/')
    bin_dir=Path('/tmp/task013/bin');(bin_dir/'opencode').symlink_to(client)
    base={**os.environ,'PATH':str(bin_dir)+':'+os.environ['PATH'],'OPENCODE_PASSWORD':'inherited-env-is-not-managed-auth','GIT_HARNESS_DIR':'state','GIT_HARNESS_FILE':'record','TASK013_FAMILY_IDS':'{"initial":[]}'}
    subprocess.run(['git','init','-q',str(root)],env=base,check=True,capture_output=True)
    configured=cli(['config','--harness','opencode'],base,root);assert configured.returncode==0,(configured.stdout,configured.stderr)
    fixture=root/'.opencode/plugins/aaa-live-read-fixture/tui.ts';fixture.parent.mkdir(parents=True)
    fixture.write_bytes(Path('/tmp/live-read-fixture.ts').read_bytes())
    launch=root/'agents/reader/1';launch.mkdir(parents=True)
    target=Target(launch/'state/record',launch)
    store=HistoryStore(target,Environment.from_environ(base));assert not store.index_path.exists()
    env={**base,REGISTRATION:'/inherited/wrong.json'}
    pid,master=pty.fork()
    if pid==0:
        os.chdir(launch)
        os.execve(sys.executable,[sys.executable,'-I','-m','git_harness','run','--harness','opencode'],env)
    fcntl.ioctl(master,termios.TIOCSWINSZ,struct.pack('HHHH',40,120,0,0))
    drainer=threading.Thread(target=drain);drainer.start()
    wait_for(lambda:(out/'routes.jsonl').is_file())
    wait_for(lambda:b'Ask anything' in transcript and b'Build' in transcript)
    text='LIVE_HISTORY_FIRST_INPUT'
    os.write(master,text.encode());wait_for(lambda:text.encode() in transcript);os.write(master,b'\r')
    wait_for(lambda:target.path.is_file())
    data=read_registration(target);enrolled=binding(target,data);sid=data['opencode']['session_id']
    assert psutil.Process(enrolled.owner.key.process.pid).ppid()==pid
    assert enrolled.owner.key.target==str(target.path) and enrolled.owner.key.launch_directory==str(launch)
    report['selected_file']=str(target.path);report['launch_directory']=str(launch);report['session_id']=sid
    info=json.loads((Path(env['XDG_STATE_HOME'])/'opencode/service.json').read_text())
    reference=json.loads(enrolled.responder.identity)
    assert info['pid']==reference['backend']['pid'] and info['url']==reference['url'] and info['version']=='2.0.23'
    api=Client(Endpoint(info['url'],password=info['password']),info['pid'])
    wait_for(lambda:not api.busy(sid,launch,3),8)
    caller={**env,'OPENCODE_PASSWORD':'unrelated-caller','XDG_STATE_HOME':'/tmp/unrelated-native-state','HOME':'/tmp/unrelated-home'}
    message='LIVE_HISTORY_CORE_MESSAGE'
    sent=cli(['message','--target',str(target.path),message],caller,root);assert sent.returncode==0,(sent.stdout,sent.stderr)
    wait_for(lambda:not api.busy(sid,launch,3),8)
    expected=api.export(sid,launch,5)
    assert len(expected.events)>=4 and not store.index_path.exists()
    before=(target.path.read_bytes(),(target.runtime_directory/'owners.json').read_bytes())
    count_before=json.loads((out/'provider-count.json').read_text())['requests']
    first=cli(['sync','--target',str(target.path),'--json'],caller,root)
    assert first.returncode==0,(first.stdout,first.stderr)
    value=json.loads(first.stdout);report['first_sync']=value
    assert value['direction']=='checkpoint' and value['added_count']==len(expected.events)
    snapshot=store.snapshot()
    assert [event_record(value) for value in snapshot.events]==[event_record(value) for value in expected.events]
    assert before==(target.path.read_bytes(),(target.runtime_directory/'owners.json').read_bytes())
    index_before=store.index_path.read_bytes()
    again=cli(['sync','--target',str(target.path),'--json'],caller,root)
    assert again.returncode==0,(again.stdout,again.stderr)
    repeated=json.loads(again.stdout);assert repeated['added_count']==0 and repeated['changed'] is False,repeated
    assert store.index_path.read_bytes()==index_before
    assert json.loads((out/'provider-count.json').read_text())['requests']==count_before
    report['repeat_noop_and_infrastructure_inference_zero']=True
    report['descriptor_and_proof_unchanged']=True
    report['captured_alias_context_and_backend_profile_used']=True
    authorization='Basic '+base64.b64encode(('opencode:'+info['password']).encode()).decode()
    request=urllib.request.Request(info['url']+'/api/session',data=json.dumps({'title':'unrelated-view','location':{'directory':str(launch)}}).encode(),headers={'Authorization':authorization,'Content-Type':'application/json'})
    with urllib.request.urlopen(request,timeout=5) as response:b=json.load(response)['data']['id']
    Path('/tmp/task013-family-route').write_text(json.dumps({'phase':'former-source','sid':b,'hydrate':[b]}))
    wait_for(lambda:read_registration(target)['opencode']['session_id']==b)
    current=read_registration(target);alias=Target(target.path,target.path.parent)
    from git_harness.harnesses import HARNESSES
    source=SourceIdentity('opencode',sid);cursor=snapshot.sessions[source.key].cursor
    with HistoryStore(alias).preview() as writer:
        operation=_Synchronization(HistoryStore(alias),writer,HARNESSES,caller,SyncRequest(5,dry_run=True),current,None,True,None)
        former=operation.read(source,cursor)
    assert former.session.enrollment==enrolled and former.session.launch_directory==launch
    assert former.events==() and former.cursor==cursor
    assert store.index_path.read_bytes()==index_before
    assert json.loads((out/'provider-count.json').read_text())['requests']==count_before
    report['former_source_real_common_read_without_current_revived']=True
    report['canonical_events']=len(snapshot.events);report['canonical_revision']=snapshot.revision
    exit_tui();report['run_exit']=os.waitstatus_to_exitcode(status);assert report['run_exit']==0
    report['backend_alive_after_view']=psutil.Process(info['pid']).is_running();assert report['backend_alive_after_view']
    report['result']='passed'
except Exception as error:
    import traceback
    report['result']='failed';report['error']=repr(error);report['traceback']=traceback.format_exc()
finally:
    if pid and status is None:
        try:exit_tui()
        except Exception:
            report['forced_tui']=True
            try:os.kill(pid,signal.SIGKILL)
            except ProcessLookupError:pass
            try:os.waitpid(pid,0)
            except ChildProcessError:pass
    stop_io.set()
    if drainer:drainer.join(timeout=2)
    if master is not None:os.close(master)
    stopped=subprocess.run([client,'service','stop'],env=base,capture_output=True,text=True,timeout=15)
    report['native_service_stop_exit']=stopped.returncode
    (out/'controller.json').write_text(json.dumps(report,indent=2)+'\n');(out/'tui.bin').write_bytes(transcript)
print(json.dumps(report,indent=2));raise SystemExit(0 if report['result']=='passed' and not report['forced_tui'] and report['native_service_stop_exit']==0 else 1)
