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

def start_view(label,target,resume=False):
    global pid,master,status,drainer,transcript,closed,stop_io
    env={**base,'TASK013_LAUNCH_CASE':label}
    args=['run','--target',str(target.path)] + ([] if resume else ['--harness','opencode'])
    transcript=bytearray();closed=False;stop_io=threading.Event();status=None
    pid,master=pty.fork()
    if pid==0:
        os.chdir(target.launch_directory)
        os.execve(sys.executable,[sys.executable,'-I','-m','git_harness',*args],env)
    fcntl.ioctl(master,termios.TIOCSWINSZ,struct.pack('HHHH',40,120,0,0))
    drainer=threading.Thread(target=drain);drainer.start()
    def rows():
        path=out/'cases.jsonl'
        return [json.loads(line) for line in path.read_text().splitlines() if json.loads(line).get('case')==label] if path.exists() else []
    native=wait_for(lambda:next((row for row in rows() if 'pid' in row),None))
    assert native['directory']==str(target.launch_directory)
    assert psutil.Process(native['pid']).ppid()==pid
    if resume:
        wait_for(lambda:any(row.get('route',{}).get('type')=='session' for row in rows()) and b'ABSENCE_RESTORE_OLD_CONTEXT' in transcript and b'Build' in transcript)
    else:
        wait_for(lambda:b'Ask anything' in transcript and b'Build' in transcript)
    return native,rows

def finish_view(label):
    global pid,master,drainer
    exit_tui();code=os.waitstatus_to_exitcode(status);assert code==0
    stop_io.set();drainer.join(timeout=2);os.close(master)
    (out/(label+'.tui.bin')).write_bytes(transcript)
    pid=None;master=None;drainer=None
    return code

try:
    import git_harness,psutil
    from git_harness.activation import binding,EnrollmentRequest,ActivationState
    from git_harness.errors import GitHarnessError
    from git_harness.harnesses import HARNESSES
    from git_harness.harnesses.opencode.api import Client,Endpoint
    from git_harness.harnesses.opencode.adapter import Adapter
    from git_harness.harnesses.base import MissingHistory,ReadHistoryRequest,ProbeRequest
    from git_harness.harnesses.opencode.witness import verify
    from git_harness.history import EventKind,Role,HistoryStore,SourceIdentity
    from git_harness.processes import read_workers,stop_workers
    from git_harness.session import Target,read_registration,process_alive,native_session
    from dataclasses import replace
    import base64,urllib.request
    assert Path(git_harness.__file__).is_relative_to('/tmp/task013-installed/')
    bin_dir=Path('/tmp/task013/bin');(bin_dir/'opencode').symlink_to(client)
    base={**os.environ,'PATH':str(bin_dir)+':'+os.environ['PATH'],'OPENCODE_PASSWORD':'inherited-env-is-not-managed-auth'}
    subprocess.run(['git','init','-q',str(root)],env=base,check=True,capture_output=True)
    configured=cli(['config','--harness','opencode'],base,root);assert configured.returncode==0,(configured.stdout,configured.stderr)
    fixture=root/'.opencode/plugins/aaa-launch-cases/tui.ts';fixture.parent.mkdir(parents=True)
    fixture.write_bytes(Path('/tmp/restore-observer.ts').read_bytes())
    launch=root/'agents/resume/1';launch.mkdir(parents=True)
    target=Target(launch/'resume.json',launch)
    first,first_rows=start_view('initial',target)
    text='ABSENCE_RESTORE_OLD_CONTEXT'
    os.write(master,text.encode());wait_for(lambda:text.encode() in transcript);os.write(master,b'\r')
    wait_for(lambda:target.path.is_file())
    old_data=read_registration(target);old=binding(target,old_data);sid=old_data['opencode']['session_id']
    assert old.owner.key.process.pid==first['pid']
    info=json.loads((Path(base['XDG_STATE_HOME'])/'opencode/service.json').read_text())
    api=Client(Endpoint(info['url'],password=info['password']),info['pid'])
    def messages():
        return [event.content.text for event in api.export(sid,launch,3).events if event.kind==EventKind.MESSAGE and event.role==Role.USER]
    wait_for(lambda:messages()==[text] and len(api.export(sid,launch,3).events)>=2 and not api.busy(sid,launch,3),10)
    original=api.export(sid,launch,5)
    checkpointed=cli(['sync','--target',str(target.path),'--json'],base,launch)
    assert checkpointed.returncode==0,(checkpointed.stdout,checkpointed.stderr)
    store=HistoryStore(target);canonical=store.snapshot().events
    assert len(canonical)==2
    report['first_exit']=finish_view('initial')
    assert process_alive(old.owner.key.process) is False
    assert psutil.Process(info['pid']).is_running()
    native=native_session(target,old_data)
    captured=store.snapshot().sessions[SourceIdentity('opencode',sid).key]
    native=replace(native,history_context=captured.history_context)
    assert Adapter().probe(ProbeRequest(native,3)).available is False
    proof=(target.path.read_bytes(),(target.runtime_directory/'owners.json').read_bytes())
    # Official deletion only of this disposable fixture's own checkpointed idle session.
    auth='Basic '+base64.b64encode(('opencode:'+info['password']).encode()).decode()
    delete=urllib.request.Request(info['url']+'/api/session/'+sid,method='DELETE',headers={'Authorization':auth})
    with urllib.request.urlopen(delete,timeout=5) as response:assert response.status in (200,204)
    assert isinstance(Adapter().read_history(ReadHistoryRequest(native,3)),MissingHistory)
    assert Adapter().probe(ProbeRequest(native,3)).available is False
    before_index=store.index_path.read_bytes()
    before_provider=json.loads((out/'provider-count.json').read_text())['requests']
    preview=cli(['sync','--target',str(target.path),'--harness','opencode','--dry-run','--json'],base,launch)
    assert preview.returncode==0,(preview.stdout,preview.stderr)
    planned=json.loads(preview.stdout);assert planned['would_materialize'] and planned['source_missing']
    assert store.index_path.read_bytes()==before_index
    assert proof==(target.path.read_bytes(),(target.runtime_directory/'owners.json').read_bytes())
    restored=cli(['sync','--target',str(target.path),'--harness','opencode','--json'],base,launch)
    assert restored.returncode==0,(restored.stdout,restored.stderr)
    value=json.loads(restored.stdout);new_sid=value['target_session_id']
    assert value['direction']=='restore' and new_sid!=sid and value['added_count']==0
    assert store.snapshot().events==canonical
    assert proof==(target.path.read_bytes(),(target.runtime_directory/'owners.json').read_bytes())
    imported=api.export(new_sid,launch,3)
    assert [event.content.text for event in imported.events]==[event.content.text for event in original.events]
    restored_index=store.index_path.read_bytes()
    repeat=cli(['sync','--target',str(target.path),'--harness','opencode','--json'],base,launch)
    assert repeat.returncode==0,(repeat.stdout,repeat.stderr)
    repeated=json.loads(repeat.stdout);assert repeated['target_session_id']==new_sid and repeated['changed'] is False
    assert store.index_path.read_bytes()==restored_index
    assert json.loads((out/'provider-count.json').read_text())['requests']==before_provider
    preview=cli(['run','--target',str(target.path),'--print'],base,launch)
    assert preview.returncode==0,(preview.stdout,preview.stderr)
    assert '--session '+new_sid in preview.stdout
    assert store.index_path.read_bytes()==restored_index
    assert proof==(target.path.read_bytes(),(target.runtime_directory/'owners.json').read_bytes())
    report['typed_absence_after_owned_idle_native_delete']=True
    report['public_dry_run_preserves_history_and_proofs']=True
    report['public_restore_fresh_id_then_reuse_no_duplicate']=True
    report['infrastructure_inference_delta']=0
    report['old_sid']=sid;report['restored_sid']=new_sid
    sid=new_sid;original=imported
    second,second_rows=start_view('resumed',target,True)
    wait_for(lambda:read_registration(target)['agent_id']!=old_data['agent_id'])
    current=read_registration(target);new=binding(target,current)
    assert current['opencode']['session_id']==sid and new.owner.key.token!=old.owner.key.token
    assert new.owner.key.process.pid==second['pid'] and second['pid']!=first['pid']
    assert current['opencode']['session_id']==new_sid and new.owner.key.session_id==new_sid
    assert text.encode() in transcript,'old native context was not rendered by resumed TUI'
    appended='ABSENCE_RESTORE_NEW_TURN'
    os.write(master,appended.encode());wait_for(lambda:appended.encode() in transcript);os.write(master,b'\r')
    wait_for(lambda:messages()==[text,appended] and len(api.export(sid,launch,3).events)>=4 and not api.busy(sid,launch,3),10)
    after=api.export(sid,launch,5)
    assert after.events[:len(original.events)]==original.events
    assert len(api.export(sid,launch,5,cursor=original.cursor).events)==2
    assert verify(EnrollmentRequest(old,'old-after-resume',2)).state==ActivationState.UNKNOWN
    current_sync=cli(['sync','--target',str(target.path),'--json'],base,launch)
    assert current_sync.returncode==0,(current_sync.stdout,current_sync.stderr)
    updated=store.snapshot();assert len(updated.events)==len(canonical)+2
    assert updated.events[:len(canonical)]==canonical
    report['restored_core_sid_fresh_activation_old_context_new_turn']=True
    report['old_prefix_preserved_and_one_new_turn']=True
    report['second_exit']=finish_view('resumed')
    assert psutil.Process(info['pid']).is_running();report['same_backend_pid']=info['pid']
    provider=json.loads((out/'provider-count.json').read_text())
    assert provider['new_turn_has_imported_context'] and provider['unrelated_requests']==before_provider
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
