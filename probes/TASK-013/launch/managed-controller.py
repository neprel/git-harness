"""Observe one actual installed Core run with the native default managed service."""
import errno,fcntl,json,os,pty,select,signal,struct,subprocess,sys,termios,threading,time
from pathlib import Path

out=Path('/evidence');client=sys.argv[1];pid=None;master=None;status=None;drainer=None
report={'forced_tui':False};transcript=bytearray();closed=False;stop_io=threading.Event()
def cli(args):return subprocess.run([sys.executable,'-I','-m','git_harness',*args],env=env,input='',capture_output=True,text=True,timeout=15)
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
def wait_for(fn,timeout=20):
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        value=fn()
        if value:return value
        time.sleep(.02)
    raise AssertionError('bounded native startup observation timed out')
def exit_tui():
    global status
    if pid is None or status is not None:return
    os.write(master,b'/exit');time.sleep(.5);os.write(master,b'\r')
    deadline=time.monotonic()+8
    while time.monotonic()<deadline:
        waited,value=os.waitpid(pid,os.WNOHANG)
        if waited:status=value;report['run_exit']=os.waitstatus_to_exitcode(status);return
        time.sleep(.02)
    raise AssertionError('normal Core/native TUI exit missing')
try:
    import git_harness,psutil
    from git_harness.activation import binding
    from git_harness.harnesses.opencode.launch import REGISTRATION
    from git_harness.session import Target,read_registration
    assert Path(git_harness.__file__).is_relative_to('/tmp/task013-installed/')
    bin_dir=Path('/tmp/task013/bin');(bin_dir/'opencode').symlink_to(client)
    env={**os.environ,'PATH':str(bin_dir)+':'+os.environ['PATH'],REGISTRATION:'/inherited/conflict.json'}
    env.pop('OPENCODE_PASSWORD',None);env.pop('OPENCODE_SERVER_PASSWORD',None)
    original=dict(env)
    configured=cli(['config','--harness','opencode']);assert configured.returncode==0,(configured.stdout,configured.stderr)
    ready=Path.cwd()/'.opencode/plugins/aaa-launch-fixture/tui.ts';ready.parent.mkdir(parents=True)
    ready.write_text(r'''import { Plugin } from "@opencode/plugin/tui"; import { appendFileSync } from "node:fs";
export default Plugin.define({id:"git-harness-launch-fixture",setup(context){
 const record=(value:any)=>appendFileSync("/evidence/ready.jsonl",JSON.stringify(value)+"\n");
 record({pid:process.pid,directory:context.location.directory});
 const original=console.error;
 console.error=(...args)=>{if(args.some(x=>String(x).includes("git-harness")))record({error:args.map(String).join(" ")});original(...args)};
 let previous="";
 const timer=setInterval(()=>{const route=context.ui.router.current(); const sid=route.type==="session"?route.sessionID:undefined;const info=sid?context.data.session.get(sid):undefined;const value={route:{type:route.type,sessionID:sid},info:info?{id:info.id,parentID:info.parentID}:null};const encoded=JSON.stringify(value);if(encoded!==previous){previous=encoded;record(value)}},20);
 return ()=>{clearInterval(timer);console.error=original};
}})
''')
    target=Target(Path.cwd()/'one.json',Path.cwd())
    preview=cli(['run','--target',str(target.path),'--harness','opencode','--print'])
    assert preview.returncode==0,(preview.stdout,preview.stderr)
    assert not target.path.exists() and not target.runtime_directory.exists()
    report['preview_no_target_mutation']=True
    pid,master=pty.fork()
    if pid==0:os.execve(sys.executable,[sys.executable,'-I','-m','git_harness','run','--target',str(target.path),'--harness','opencode'],env)
    report['launcher_pid']=pid
    fcntl.ioctl(master,termios.TIOCSWINSZ,struct.pack('HHHH',40,120,0,0))
    drainer=threading.Thread(target=drain);drainer.start()
    ready_file=out/'ready.jsonl';wait_for(lambda:ready_file.is_file())
    native=next(json.loads(line) for line in ready_file.read_text().splitlines() if 'pid' in json.loads(line));report['native_pid']=native['pid']
    assert native['directory']==str(Path.cwd()) and psutil.Process(native['pid']).ppid()==pid
    assert psutil.Process(native['pid']).environ()[REGISTRATION]==str(target.path)
    service_path=Path(env['XDG_STATE_HOME'])/'opencode/service.json'
    wait_for(lambda:service_path.is_file())
    info=json.loads(service_path.read_text())
    report['service']={k:info[k] for k in ('pid','url','version')}
    report['backend_initial_password_present']='OPENCODE_PASSWORD' in psutil.Process(info['pid']).environ()
    report['native_service_password_present']=bool(info.get('password'))
    wait_for(lambda:b'Ask anything' in transcript and b'Build' in transcript)
    os.write(master,b'NATIVE_LAUNCH_FIXED_INPUT')
    wait_for(lambda:b'NATIVE_LAUNCH_FIXED_INPUT' in transcript)
    os.write(master,b'\r')
    wait_for(lambda:target.path.is_file())
    data=read_registration(target);enrolled=binding(target,data)
    assert enrolled.owner.key.process.pid==native['pid']
    assert enrolled.owner.key.target==str(target.path) and enrolled.owner.key.launch_directory==str(Path.cwd())
    service_path=Path(env['XDG_STATE_HOME'])/'opencode/service.json'
    info=json.loads(service_path.read_text());reference=json.loads(enrolled.responder.identity)
    assert info['pid']==reference['backend']['pid'] and info['url']==reference['url'] and info['version']=='2.0.23'
    report['service']={k:info[k] for k in ('pid','url','version')}
    report['backend_initial_password_present']='OPENCODE_PASSWORD' in psutil.Process(info['pid']).environ()
    report['native_service_password_present']=bool(info.get('password'))
    report['exact_file_handoff_and_native_parent_verified']=True
    checked=cli(['check','--target',str(target.path),'--json'])
    report['public_check_exit']=checked.returncode
    report['public_check']=json.loads(checked.stdout) if checked.stdout else {'stderr':checked.stderr}
    assert env==original and not (Path.cwd()/'.harness/agent.json').exists()
    exit_tui();assert report['run_exit']==0
    report['backend_alive_after_view']=psutil.Process(info['pid']).is_running()
    assert checked.returncode==0,('managed backend public check failed',report['public_check'])
    report['result']='passed'
except Exception as error:
    import traceback
    report['result']='failed';report['error']=repr(error);report['traceback']=traceback.format_exc()
    password=locals().get('info',{}).get('password','')
    lines=[]
    for path in sorted((Path(env['XDG_DATA_HOME'])/'opencode/log').glob('*.log'))[-5:]:
        for line in path.read_text(errors='replace').splitlines():
            if 'git-harness' in line or ('plugin' in line and 'fail' in line):
                if password:line=line.replace(password,'[native credential redacted]')
                lines.append(line[:3000])
    report['native_plugin_diagnostics']=lines[-30:]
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
    stopped=subprocess.run([client,'service','stop'],env=env,capture_output=True,text=True,timeout=15)
    report['native_service_stop_exit']=stopped.returncode
    (out/'controller.json').write_text(json.dumps(report,indent=2)+'\n')
    (out/'tui.bin').write_bytes(transcript)
print(json.dumps(report,indent=2));raise SystemExit(0 if report['result']=='passed' and not report['forced_tui'] and report['native_service_stop_exit']==0 else 1)
