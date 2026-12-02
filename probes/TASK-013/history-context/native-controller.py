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


def finish_tui():
    global pid,master,drainer
    exit_tui();code=os.waitstatus_to_exitcode(status);assert code==0
    stop_io.set();drainer.join(timeout=2);os.close(master)
    (out/'initial.tui.bin').write_bytes(transcript)
    pid=None;master=None;drainer=None
    return code

def count():
    return json.loads((out/'provider-count.json').read_text())['requests']

def service(environment,operation):
    result=subprocess.run([client,'service',operation],env=environment,cwd=root,capture_output=True,text=True,timeout=15)
    assert result.returncode==0,(operation,result.returncode,result.stderr)
    return json.loads((Path(environment['XDG_STATE_HOME'])/'opencode/service.json').read_text()) if operation=='start' else None

def child(mode,target,source_root,environment):
    result=subprocess.run([sys.executable,'-I','/tmp/context-recovery-child.py',mode,str(target.path),str(target.launch_directory),str(source_root)],env=environment,cwd=root,capture_output=True,text=True,timeout=15)
    (out/('child-'+mode+'.json')).write_text(result.stdout)
    assert result.returncode==(5 if mode=='import' else 0),(mode,result.returncode,result.stdout,result.stderr)
    return json.loads(result.stdout)

try:
    import git_harness,psutil,socket,urllib.request,base64
    from dataclasses import replace
    from git_harness.activation import binding,EnrollmentRequest,ActivationState
    from git_harness.errors import GitHarnessError
    from git_harness.harnesses.base import ReadHistoryRequest,ProbeRequest
    from git_harness.harnesses.opencode import origin,read_context,read
    from git_harness.harnesses.opencode.api import Client,Endpoint
    from git_harness.harnesses.opencode.adapter import Adapter
    from git_harness.launch import guard
    from git_harness.harnesses.opencode.witness import verify
    from git_harness.history import HistoryStore,EventKind,Role,SourceIdentity
    from git_harness.processes import ProcessIdentity
    from git_harness.session import Target,read_registration,process_alive,register,atomic_json
    assert Path(git_harness.__file__).is_relative_to('/tmp/task013-installed/')
    sys.path.insert(0,'/workspace/works')
    from tests.support.history_harness import HistoryHarness
    bin_dir=Path('/tmp/task013/bin');(bin_dir/'opencode').symlink_to(client)
    base={**os.environ,'PATH':str(bin_dir)+':'+os.environ['PATH'],'OPENCODE_PASSWORD':'unrelated-native-startup-env','TASK013_LAUNCH_CASE':'origin-initial'}
    subprocess.run(['git','init','-q',str(root)],env=base,check=True,capture_output=True)
    configured=cli(['config','--harness','opencode'],base,root);assert configured.returncode==0,(configured.stdout,configured.stderr)
    fixture=root/'.opencode/plugins/aaa-origin-context/tui.ts';fixture.parent.mkdir(parents=True)
    fixture.write_bytes(Path('/tmp/context-observer.ts').read_bytes())
    launch=root/'agents/origin/1';launch.mkdir(parents=True)
    target=Target(launch/'origin.json',launch)
    pid,master=pty.fork()
    if pid==0:
        os.chdir(launch)
        os.execve(sys.executable,[sys.executable,'-I','-m','git_harness','run','--target',str(target.path),'--harness','opencode'],base)
    fcntl.ioctl(master,termios.TIOCSWINSZ,struct.pack('HHHH',40,120,0,0))
    drainer=threading.Thread(target=drain);drainer.start()
    wait_for(lambda:b'Ask anything' in transcript and b'Build' in transcript)
    original_text='ORIGIN_CONTEXT_INPUT'
    os.write(master,original_text.encode());wait_for(lambda:original_text.encode() in transcript);os.write(master,b'\r')
    wait_for(lambda:target.path.is_file())
    data=read_registration(target);enrolled=binding(target,data);sid=data['opencode']['session_id']
    private=json.loads(enrolled.responder.identity);assert private['version']==2
    selected=origin.validate(private['origin'])
    assert selected['service_file']==str((Path(base['XDG_STATE_HOME'])/'opencode/service.json').resolve())
    assert selected['database']==str((Path(base['XDG_DATA_HOME'])/'opencode/opencode.db').resolve())
    assert psutil.Process(enrolled.owner.key.process.pid).ppid()==pid
    info=json.loads(Path(selected['service_file']).read_text())
    original_backend=ProcessIdentity(info['pid'],psutil.Process(info['pid']).create_time())
    api=Client(Endpoint(info['url'],password=info['password']),info['pid'])
    wait_for(lambda:len(api.export(sid,launch,3).events)>=2 and not api.busy(sid,launch,3) and count()>=2,10)
    captured=api.export(sid,launch,5)
    wrong={**base,'HOME':'/tmp/unrelated-caller','XDG_STATE_HOME':'/tmp/unrelated-state','OPENCODE_DB':'/tmp/unrelated-database.sqlite','OPENCODE_PASSWORD':'unrelated-caller'}
    synced=cli(['sync','--target',str(target.path),'--json'],wrong,root);assert synced.returncode==0,(synced.stdout,synced.stderr)
    store=HistoryStore(target);snapshot=store.snapshot();entry=snapshot.sessions[SourceIdentity('opencode',sid).key]
    assert entry.history_context and read_context.parse(entry.history_context,sid).origin==selected
    saved=(target.path.read_bytes(),(target.runtime_directory/'owners.json').read_bytes(),store.index_path.read_bytes())
    report['initial_v2_enrollment_and_checkpoint']=True
    report['initial_core_exit']=finish_tui()
    assert process_alive(enrolled.owner.key.process) is False
    assert process_alive(original_backend) is True
    baseline=count()
    service(base,'stop');wait_for(lambda:process_alive(original_backend) is False)
    replacement=service(base,'start')
    replacement_backend=ProcessIdentity(replacement['pid'],psutil.Process(replacement['pid']).create_time())
    assert replacement_backend!=original_backend and replacement['pid']!=original_backend.pid
    repeated=cli(['sync','--target',str(target.path),'--json'],wrong,root)
    assert repeated.returncode==0,(repeated.stdout,repeated.stderr)
    value=json.loads(repeated.stdout);assert value['added_count']==0 and value['changed'] is False
    assert saved==(target.path.read_bytes(),(target.runtime_directory/'owners.json').read_bytes(),store.index_path.read_bytes())
    assert binding(target,read_registration(target))==enrolled
    assert verify(EnrollmentRequest(enrolled,'after-native-restart',2)).state==ActivationState.UNKNOWN
    assert count()==baseline
    report['actual_changed_pid_same_saved_origin_prefix_noop']=True
    report['caller_profile_ignored_without_owner_revival']=True
    # Wrong provided origins fail without creating caller/default databases.
    for field,path in [('database','/tmp/not-the-native-database.sqlite'),('service_file','/tmp/no-native-service.json')]:
        context=json.loads(entry.history_context);context['origin'][field]=path
        native=__import__('git_harness.session',fromlist=['NativeSession']).NativeSession('opencode',sid,root,history_context=json.dumps(context))
        try:read.read(ReadHistoryRequest(native,3))
        except GitHarnessError as error:assert error.exit_code==5
        else:raise AssertionError('wrong origin was accepted')
        assert not Path(path).exists()
    report['wrong_origins_uncertain_no_start_or_default_files']=True
    # Fresh process import/candidate, then fresh process recovery from an alias.
    import_launch=root/'agents/import/1';import_launch.mkdir(parents=True)
    imported_target=Target(import_launch/'import.json',import_launch)
    source_root=root/'synthetic-source'
    source=HistoryHarness('fixture',source_root);source.create('A',captured.events)
    register(imported_target,__import__('git_harness.session',fromlist=['NativeSession']).NativeSession('fixture','A',import_launch),source,3)
    source_before=source.path('A').read_bytes()
    child('import',imported_target,source_root,base)
    imported_store=HistoryStore(imported_target)
    pending=json.loads(imported_store.import_path.read_text());candidate=pending['candidate'];imported_sid=candidate['source']['session_id']
    attempt=json.loads((out/'import-attempt.json').read_text());assert attempt=={'attempts':1,'session_id':imported_sid}
    parsed=read_context.parse(candidate['history_context'],imported_sid)
    assert parsed.origin==selected and parsed.imported_cursor is not None and parsed.projection is not None
    canonical=imported_store.snapshot();before_events=canonical.events
    alias=Target(imported_target.path,import_launch.parent)
    recovered=child('recover',alias,source_root,wrong)
    assert recovered['result']['direction']=='recover'
    after=imported_store.snapshot();checkpoint=after.sessions[SourceIdentity('opencode',imported_sid).key]
    assert checkpoint.history_context==candidate['history_context'] and after.events==before_events
    assert not imported_store.import_path.exists() and source.path('A').read_bytes()==source_before
    assert json.loads((out/'import-attempt.json').read_text())==attempt
    assert count()==baseline
    report['native_import_candidate_recovered_fresh_process_alias_once']=True
    api=Client(Endpoint(replacement['url'],password=replacement['password']),replacement['pid'])
    new_text='ORIGIN_CONTEXT_NEW_TURN'
    admitted=api.queue(imported_sid,import_launch,new_text,5)
    assert admitted.status.value=='accepted'
    wait_for(lambda:(out/'provider-busy.json').exists() and api.busy(imported_sid,import_launch,3),8)
    imported_native=__import__('git_harness.session',fromlist=['NativeSession']).NativeSession('opencode',imported_sid,import_launch,history_context=checkpoint.history_context)
    try:
        assert Adapter().probe(ProbeRequest(imported_native,3)).available is True
        proof=(imported_target.path.read_bytes(),(imported_target.runtime_directory/'owners.json').read_bytes(),imported_store.index_path.read_bytes())
        try:guard(imported_target,read_registration(imported_target),{'fixture':source,'opencode':Adapter()},5,store=imported_store)
        except GitHarnessError as error:assert error.exit_code==6
        else:raise AssertionError('native writer must block launch')
        assert proof==(imported_target.path.read_bytes(),(imported_target.runtime_directory/'owners.json').read_bytes(),imported_store.index_path.read_bytes())
        assert json.loads((out/'provider-count.json').read_text())['unrelated_requests']==baseline
        report['fresh_native_busy_origin_blocks_launch']=True
    finally:Path('/tmp/context-release').write_text('release fixed explicit new-turn response')
    wait_for(lambda:len(api.export(imported_sid,import_launch,3).events)>=len(before_events)+2 and not api.busy(imported_sid,import_launch,3),10)
    updated=child('checkpoint',alias,source_root,wrong)
    assert updated['result']['added_count']==2
    latest=imported_store.snapshot();assert len(latest.events)==len(before_events)+2
    assert latest.events[:len(before_events)]==before_events
    assert latest.sessions[SourceIdentity('opencode',imported_sid).key].history_context==candidate['history_context']
    assert json.loads((out/'import-attempt.json').read_text())==attempt
    after_turn=count();report['import_prefix_projection_preserved_after_new_turn']=True
    # Actual in-memory service replacement cannot reuse its saved instance.
    memory=root/'memory-profile';memory.mkdir()
    memory_env={**base,'OPENCODE_DB':':memory:'}
    for name,folder in [('XDG_STATE_HOME','state'),('XDG_DATA_HOME','data'),('XDG_CONFIG_HOME','config')]:
        path=memory/folder;path.mkdir(mode=0o700);memory_env[name]=str(path)
    memory_env.pop('OPENCODE_CONFIG_DIR',None)
    with socket.socket() as port_socket:
        port_socket.bind(('127.0.0.1',0));port=port_socket.getsockname()[1]
    config=Path(memory_env['XDG_CONFIG_HOME'])/'opencode';config.mkdir(mode=0o700)
    atomic_json(config/'service.json',{'port':port})
    memory_info=service(memory_env,'start')
    memory_backend=ProcessIdentity(memory_info['pid'],psutil.Process(memory_info['pid']).create_time())
    memory_origin=origin.capture(memory_backend,memory_info['url']);assert memory_origin['database']==':memory:'
    auth='Basic '+base64.b64encode(('opencode:'+memory_info['password']).encode()).decode()
    request=urllib.request.Request(memory_info['url']+'/api/session',data=json.dumps({'title':'memory-origin','location':{'directory':str(launch)}}).encode(),headers={'Authorization':auth,'Content-Type':'application/json'})
    with urllib.request.urlopen(request,timeout=5) as response:memory_sid=json.load(response)['data']['id']
    memory_context=read_context.encode(memory_origin,launch,backend=memory_backend)
    memory_native=__import__('git_harness.session',fromlist=['NativeSession']).NativeSession('opencode',memory_sid,launch,history_context=memory_context)
    assert read.read(ReadHistoryRequest(memory_native,3)).events==()
    service(memory_env,'stop');wait_for(lambda:process_alive(memory_backend) is False)
    memory_replacement=service(memory_env,'start');assert memory_replacement['pid']!=memory_backend.pid
    try:read.read(ReadHistoryRequest(memory_native,3))
    except GitHarnessError as error:assert error.exit_code==5
    else:raise AssertionError('in-memory replacement was accepted')
    assert Adapter().probe(ProbeRequest(memory_native,3)).available is None
    provider_record=json.loads((out/'provider-count.json').read_text())
    assert provider_record['unrelated_requests']==baseline
    report['actual_memory_live_read_and_replacement_refusal']=True
    report['infrastructure_inference_delta']=provider_record['unrelated_requests']-baseline
    report['provider_baseline']=baseline;report['provider_after_explicit_new_turn']=count()
    report['result']='passed'
except Exception as error:
    import traceback
    report['result']='failed';report['error']=repr(error);report['traceback']=traceback.format_exc()
finally:
    Path('/tmp/context-release').write_text('always release owned fixed response during cleanup')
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
    if 'memory_env' in globals():
        stopped=subprocess.run([client,'service','stop'],env=memory_env,capture_output=True,text=True,timeout=15)
        report['memory_service_stop_exit']=stopped.returncode
    stopped=subprocess.run([client,'service','stop'],env=base,capture_output=True,text=True,timeout=15)
    report['native_service_stop_exit']=stopped.returncode
    (out/'controller.json').write_text(json.dumps(report,indent=2)+'\n')
    if master is not None:(out/'failed-case.tui.bin').write_bytes(transcript)
print(json.dumps(report,indent=2));raise SystemExit(0 if report['result']=='passed' and not report['forced_tui'] and report['native_service_stop_exit']==0 and report.get('memory_service_stop_exit')==0 else 1)
