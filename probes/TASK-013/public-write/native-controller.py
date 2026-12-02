"""Four installed public launches; selected files, cwd, names and actual delivery."""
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


def count():
    path=out/'provider-count.json'
    return json.loads(path.read_text())['requests'] if path.exists() else 0

def child(mode,target,source_root,environment):
    result=subprocess.run([sys.executable,'-I','/tmp/public-write-child.py',mode,str(target.path),str(target.launch_directory),str(source_root)],env=environment,cwd=root,capture_output=True,text=True,timeout=15)
    (out/('child-'+mode+'.json')).write_text(json.dumps({'exit':result.returncode,'stdout':result.stdout,'stderr':result.stderr})+'\n')
    assert result.returncode==(5 if mode=='import' else 0),(mode,result.returncode,result.stdout,result.stderr)
    return json.loads(result.stdout) if result.stdout.strip() else None

try:
    import git_harness,psutil,base64,urllib.request
    from git_harness.activation import binding,EnrollmentRequest,ActivationState
    from git_harness.harnesses.opencode import origin,read_context,read
    from git_harness.harnesses.opencode.api import Client,Endpoint
    from git_harness.harnesses.opencode.launch import REGISTRATION
    from git_harness.harnesses.opencode.witness import verify
    from git_harness.harnesses.base import ReadHistoryRequest
    from git_harness.history import HistoryStore,EventKind,Role,SourceIdentity,PortableEvent,Provenance,MessageContent
    from git_harness.processes import ProcessIdentity
    from git_harness.session import Target,NativeSession,read_registration,process_alive,register
    assert Path(git_harness.__file__).is_relative_to('/tmp/task013-installed/')
    sys.path.insert(0,'/workspace/works')
    from tests.support.history_harness import HistoryHarness
    bin_dir=Path('/tmp/task013/bin');(bin_dir/'opencode').symlink_to(client)
    base={**os.environ,'PATH':str(bin_dir)+':'+os.environ['PATH'],'OPENCODE_PASSWORD':'irrelevant-service-startup-env','TASK013_LAUNCH_CASE':'receiving-public-import'}
    subprocess.run(['git','init','-q',str(root)],env=base,check=True,capture_output=True)
    configured=cli(['config','--harness','opencode'],base,root);assert configured.returncode==0,(configured.stdout,configured.stderr)
    fixture=root/'.opencode/plugins/aaa-public-write/tui.ts';fixture.parent.mkdir(parents=True)
    fixture.write_bytes(Path('/tmp/public-write-observer.ts').read_bytes())
    launch=root/'agents/import/1';launch.mkdir(parents=True)
    # Explicit owned fixture service setup; product writer must not start it.
    started=subprocess.run([client,'service','start'],env=base,cwd=root,capture_output=True,text=True,timeout=15)
    assert started.returncode==0,(started.returncode,started.stderr)
    service_file=Path(base['XDG_STATE_HOME'])/'opencode/service.json'
    info=json.loads(service_file.read_text())
    backend=ProcessIdentity(info['pid'],psutil.Process(info['pid']).create_time())
    auth='Basic '+base64.b64encode(('opencode:'+info['password']).encode()).decode()
    request=urllib.request.Request(info['url']+'/api/session',data=json.dumps({'title':'empty-public-write-fixture','location':{'directory':str(launch)}}).encode(),headers={'Authorization':auth,'Content-Type':'application/json'})
    with urllib.request.urlopen(request,timeout=5) as response:empty_sid=json.load(response)['data']['id']
    api=Client(Endpoint(info['url'],password=info['password']),info['pid'])
    assert api.export(empty_sid,launch,3).events==()
    selected=origin.capture(backend,info['url'])
    assert count()==0
    target=Target(launch/'source.json',launch);source_root=root/'synthetic-source'
    source=HistoryHarness('fixture',source_root)
    source.create('A',tuple(PortableEvent(str(i),Provenance('fixture','A',i),EventKind.MESSAGE,MessageContent(text),role) for i,(text,role) in enumerate([('PUBLIC_WRITE_IMPORTED_INPUT',Role.USER),('PUBLIC_WRITE_IMPORTED_REPLY',Role.ASSISTANT)])))
    register(target,NativeSession('fixture','A',launch),source,3)
    source_bytes=source.path('A').read_bytes();proof=target.path.read_bytes()
    child('import',target,source_root,base)
    store=HistoryStore(target);pending=json.loads(store.import_path.read_text());candidate=pending['candidate'];sid=candidate['source']['session_id']
    attempt=json.loads((out/'import-attempt.json').read_text());assert attempt=={'attempts':1,'session_id':sid}
    context=read_context.parse(candidate['history_context'],sid)
    assert context.origin==selected and context.projection.event_count==2 and context.imported_cursor.record_count==2
    assert candidate['losses']==[{'reason':'opencode.added_timestamp','count':2}]
    original=api.export(sid,launch,5)
    assert [event.content.text for event in original.events]==['PUBLIC_WRITE_IMPORTED_INPUT','PUBLIC_WRITE_IMPORTED_REPLY']
    # Observe the untouched native defaults, rather than injecting a fixture model.
    exported=api._request('/api/experimental/session/'+sid+'/export',time.monotonic()+3)['data']
    assistant=next(message for message in exported['messages'] if message['type']=='assistant')
    assert assistant['model']=={'id':'unknown','providerID':'unknown'}
    before=store.snapshot().events
    wrong={**base,'HOME':'/tmp/unrelated-home','XDG_STATE_HOME':'/tmp/unrelated-state','OPENCODE_DB':'/tmp/unrelated-db','OPENCODE_PASSWORD':'unrelated-caller'}
    recovered=child('recover',Target(target.path,launch.parent),source_root,wrong)
    assert recovered['direction']=='recover' and recovered['target_session_id']==sid
    saved=store.snapshot().sessions[SourceIdentity('opencode',sid).key]
    assert saved.history_context==candidate['history_context'] and store.snapshot().events==before
    assert not store.import_path.exists()
    index=store.index_path.read_bytes()
    reused=child('reuse',target,source_root,wrong);assert reused['target_session_id']==sid
    assert index==store.index_path.read_bytes() and target.path.read_bytes()==proof and source.path('A').read_bytes()==source_bytes
    assert json.loads((out/'import-attempt.json').read_text())==attempt and count()==0
    report['public_cli_real_writer_candidate_recovery_once']=True
    report['native_default_unknown_model_preserved']=True
    report['timestamp_loss_count']=2;report['infrastructure_provider_requests']=0
    # Separate storage parent, same exact imported native launch directory.
    receiving_parent=root/'receiving-store';receiving_parent.mkdir()
    receiving=Target(receiving_parent/'receiving.json',launch)
    assert HistoryStore(receiving).index_path!=store.index_path
    env={**base,REGISTRATION:str(receiving.path)}
    pid,master=pty.fork()
    if pid==0:
        os.chdir(launch)
        os.execve(client,[client,'--session',sid],env)
    fcntl.ioctl(master,termios.TIOCSWINSZ,struct.pack('HHHH',40,120,0,0))
    drainer=threading.Thread(target=drain);drainer.start()
    wait_for(lambda:b'PUBLIC_WRITE_IMPORTED_INPUT' in transcript and b'Build' in transcript and receiving.path.is_file())
    data=read_registration(receiving);enrolled=binding(receiving,data)
    assert data['harness']=='opencode' and data['opencode']['session_id']==sid
    assert enrolled.owner.key.process.pid==pid and enrolled.owner.key.launch_directory==str(launch)
    assert enrolled.owner.key.target==str(receiving.path)
    from git_harness.session import native_session,resolve_target
    from git_harness.defaults import Environment
    selected_receiving=resolve_target(str(receiving.path),root,Environment.from_environ(base))
    assert selected_receiving.launch_directory==receiving_parent
    assert native_session(selected_receiving,data).launch_directory==launch
    assert verify(EnrollmentRequest(enrolled,'receiving-public-import',3)).state==ActivationState.CURRENT
    assert count()==0
    text='PUBLIC_WRITE_NEW_TURN'
    os.write(master,text.encode());wait_for(lambda:text.encode() in transcript);os.write(master,b'\r')
    wait_for(lambda:len(api.export(sid,launch,3).events)>=4 and not api.busy(sid,launch,3),12)
    after=api.export(sid,launch,5);assert after.events[:2]==original.events
    assert len(api.export(sid,launch,3,cursor=original.cursor).events)==2
    receipt=read.read(ReadHistoryRequest(NativeSession('opencode',sid,launch,history_context=saved.history_context),5))
    assert receipt.projection==context.projection and receipt.events[:2]==original.events
    # First checkpoint on this separate real receiving target includes all four native events.
    synced=cli(['sync','--target',str(receiving.path),'--json'],base,launch)
    assert synced.returncode==0,(synced.stdout,synced.stderr)
    assert json.loads(synced.stdout)['added_count']==4
    record=json.loads((out/'provider-count.json').read_text())
    assert record['new_turn_has_imported_context'] and record['unrelated_requests']==0
    report['receiving_same_sid_exact_file_cwd_native_proof']=True
    report['rendered_imported_context_then_real_model_turn']=True
    report['old_prefix_and_import_receipt_preserved']=True
    exit_tui();assert os.waitstatus_to_exitcode(status)==0
    report['receiving_tui_exit']=0
    stop_io.set();drainer.join(timeout=2);os.close(master);master=None;pid=None;drainer=None
    (out/'receiving.tui.bin').write_bytes(transcript)
    assert process_alive(backend) is True
    assert source.path('A').read_bytes()==source_bytes and target.path.read_bytes()==proof
    assert json.loads((out/'import-attempt.json').read_text())==attempt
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
    (out/'controller.json').write_text(json.dumps(report,indent=2)+'\n')
    if master is not None:(out/'failed-case.tui.bin').write_bytes(transcript)
print(json.dumps(report,indent=2));raise SystemExit(0 if report['result']=='passed' and not report['forced_tui'] and report['native_service_stop_exit']==0 else 1)
