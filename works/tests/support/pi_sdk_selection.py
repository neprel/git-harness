"""Execute the actual SDK guard functions with synthetic SDK data, never Pi."""

import json
import os
import subprocess
from pathlib import Path

from git_harness.harnesses.pi import configuration


def verify(node: str, tmp_path: Path):
    """Use the already selected Node fixture; never import Pi or owner configuration."""
    os.mkfifo(tmp_path / "selected.fifo", 0o600)
    source = Path(configuration.__file__).with_name("extension.ts").read_text()
    snapshot = source.split("  const snapshot = ", 1)[1].split("  const close = ", 1)[0]
    guards = source.split("  const matchesOrigin = ", 1)[1].split("  const listen = ", 1)[0]
    functions = "const snapshot = " + snapshot + "const matchesOrigin = " + guards
    # Strip only these known declarations, not arbitrary TypeScript or SDK code.
    for before, after in (
        ("(scope: Scope): Native | undefined", "(scope)"),
        ("(scope: Scope, native: Native | undefined)", "(scope, native)"),
        ("(scope: Scope, request: any)", "(scope, request)"),
        ("(scope: Scope, socket: Socket, request: any)", "(scope, socket, request)"),
        ("let fd: number | undefined", "let fd"),
        ("(native as any)", "native"),
        ("(before as any)", "before"),
        ("(after as any)", "after"),
        ("(path as any)", "path"),
        ("process.getuid!()", "process.getuid()"),
    ):
        functions = functions.replace(before, after)
    script = r"""
const fs = require('node:fs'), path = require('node:path')
const resolve = path.resolve
const {closeSync, constants, fstatSync, lstatSync, openSync, readSync, realpathSync} = fs
const root = ROOT
fs.mkdirSync(path.join(root, 'profile'))
fs.mkdirSync(path.join(root, 'sessions'))
const canonicalPath = value => realpathSync(value), canonicalFile = value => path.resolve(value)
const getAgentDir = () => path.join(root, 'profile')
const clientVersion = 'synthetic', clientEntry = '/synthetic/pi'
const clientExecutable = process.execPath
const explicitExtension = true, sid = '10000000-0000-4000-8000-000000000000'
let actualSid = sid, failSubmission = false
const calls = [], results = []
const pi = {getSessionName: () => 'synthetic', sendUserMessage: (text, options) => {
  calls.push({text, options})
  if (failSubmission) throw Error('controlled possible submission')
}}
const scope = {active:true, closing:false, sid, launch:root,
  file:path.join(root, 'sessions/native.jsonl'), endpoint:'/synthetic/own-native.sock',
  target:path.join(root, 'agent.json'), ctx: {cwd:root, mode:'tui',
    sessionManager: {getSessionId:()=>actualSid, getSessionFile:()=>scope.file,
      getSessionDir:()=>path.join(root, 'sessions'), getLeafId:()=>null},
    isIdle:()=>true, hasPendingMessages:()=>false}}
let current = scope
FUNCTIONS
scope.origin = snapshot(scope)
const good = {agent_id:'selected-logical',harness:'pi',pi:{session_id:sid,socket:scope.endpoint}}
const publish = data => fs.writeFileSync(scope.target, JSON.stringify(data), {mode:0o600})
const probe = {version:1,operation:'probe'}
const send = {version:1,operation:'send',agent_id:good.agent_id,session_id:sid,message:'literal'}
function run(name, request) {
  let response
  const before = calls.length
  respond(scope, {end:raw=>response=JSON.parse(raw)}, request)
  results.push({name,status:response.status,writes:calls.length-before,
    sid:response.native?.session_id??null})
}
run('unpublished-probe', probe)
run('probe-did-not-grant-send', send)
publish(good)
run('published-without-enable', send)
run('readonly-before-switch', probe)
publish({...good,pi:{...good.pi,session_id:'successor'}})
run('switch-between-probe-and-send', send)
for (const [name,data] of [
  ['wrong-agent',{...good,agent_id:'another'}],
  ['wrong-harness',{...good,harness:'other'}],
  ['wrong-socket',{...good,pi:{...good.pi,socket:'/other/native.sock'}}]
]) {publish(data);run(name,send)}
fs.writeFileSync(scope.target, '{invalid private descriptor')
run('malformed-file',send)
publish(good)
const actualTarget = scope.target
scope.target = path.join(root, 'selected.fifo')
run('nonregular-fifo',send)
scope.target = actualTarget
actualSid = '20000000-0000-4000-8000-000000000000'
run('sdk-changed-sid',send)
actualSid = sid
current = {...scope}
run('old-scope',send)
current = scope
scope.origin = {...scope.origin,session_file:'/other/native.jsonl'}
run('changed-origin',send)
scope.origin = snapshot(scope)
run('wrong-logical-request',{...send,agent_id:'arbitrary-probe-sender'})
failSubmission = true
run('possible-submission',send)
console.log(JSON.stringify(results))
""".replace("ROOT", json.dumps(str(tmp_path.resolve()))).replace("FUNCTIONS", functions)
    completed = subprocess.run(
        [node, "--input-type=commonjs"],
        input=script,
        capture_output=True,
        text=True,
        timeout=3,
        env={"HOME": str(tmp_path), "LANG": "C.UTF-8"},
    )
    assert completed.returncode == 0, completed.stderr
    assert completed.stderr == ""
    results = {row["name"]: row for row in json.loads(completed.stdout)}
    for name in ("unpublished-probe", "readonly-before-switch"):
        assert results[name]["status"] == "current" and results[name]["writes"] == 0, results[name]
        assert results[name]["sid"] == "10000000-0000-4000-8000-000000000000"
    assert results["published-without-enable"]["status"] == "submitted"
    assert results["published-without-enable"]["writes"] == 1
    assert results["possible-submission"]["status"] == "uncertain"
    assert results["possible-submission"]["writes"] == 1
    for name, row in results.items():
        if name not in {
            "unpublished-probe",
            "readonly-before-switch",
            "published-without-enable",
            "possible-submission",
        }:
            assert row["status"] in {"unknown", "revoked"} and row["writes"] == 0, name


def verify_listener(node: str, tmp_path: Path):
    """Real Python producer and actual Node listener; SDK callbacks are synthetic."""
    import socket
    import tempfile
    from contextlib import suppress

    import psutil

    from git_harness.harnesses.pi import protocol
    from git_harness.processes import ProcessIdentity
    from git_harness.session import NativeSession, RuntimeOwner

    source = Path(configuration.__file__).with_name("extension.ts").read_text()
    listener = source.split("  const listen = ", 1)[1].split('  pi.on("session_start"', 1)[0]
    listener = "const listen = " + listener.replace(
        "(scope: Scope) => new Promise<void>", "(scope) => new Promise"
    )
    with tempfile.TemporaryDirectory(prefix="gh-pi-listen-", dir="/tmp") as directory:
        root = Path(directory).resolve()
        root.chmod(0o700)
        endpoint = root / "rpc.sock"
        script = tmp_path / "listener.cjs"
        script.write_text(
            r"""const {createServer} = require('node:net')
const {chmodSync,lstatSync} = require('node:fs')
const {TextDecoder} = require('node:util')
const MAX_FRAME = 65536, FRAME_MS = 2000
let calls = 0
const respond = (scope,socket,request) => {
  calls++
  const base = Object.fromEntries(Object.entries(request).filter(([k])=>k!=='message'))
  socket.end(JSON.stringify({...base,status:request.operation==='send'?'submitted':'current',
    native:{pid:process.pid,calls}})+'\n')
}
LISTENER
const scope = {server:createServer(),endpoint:ENDPOINT,connections:new Set()}
listen(scope).then(()=>console.log('ready'))
""".replace("LISTENER", listener).replace("ENDPOINT", json.dumps(str(endpoint)))
        )
        process = subprocess.Popen(
            [node, str(script)],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env={"HOME": str(tmp_path), "LANG": "C.UTF-8"},
        )
        try:
            import selectors

            with selectors.DefaultSelector() as selector:
                selector.register(process.stdout, selectors.EVENT_READ)
                assert selector.select(3), "Node listener did not start"
                assert process.stdout.readline() == b"ready\n"
            identity = ProcessIdentity(process.pid, psutil.Process(process.pid).create_time())
            native = NativeSession(
                "pi",
                "10000000-0000-4000-8000-000000000000",
                root,
                {"socket": str(endpoint)},
                owner=RuntimeOwner("selected-logical", identity),
            )
            reply = protocol.inspect(str(endpoint), identity, 2)
            assert reply["status"] == "current" and reply["native"]["calls"] == 1
            reply = protocol.exchange(native, "probe", 2)
            assert reply["status"] == "current" and reply["native"]["calls"] == 2
            reply = protocol.exchange(native, "send", 2, message="literal \u03bb")
            assert reply["status"] == "submitted" and reply["native"]["calls"] == 3
            invalid = [
                b'{"version":1,"operation":"probe","extra":true}\n',
                b'{"operation":"probe","version":1}\n',
                b'{"version":1,"version":1,"operation":"probe"}\n',
                b'{"version":1}\n',
                b'{"version":2,"operation":"probe"}\n',
                b'{"version":1,"operation":"unknown"}\n',
                b'{"version":1,"operation":"send","agent_id":"a","session_id":"s"}\n',
                b'{"version":1,"operation":"probe","agent_id":null,"session_id":"s"}\n',
                b'{"version":1, "operation":"probe"}\n',
                b"not-json\n",
                b'{"version":1,"operation":"probe"}\n{}\n',
                b"\xff\n",
                b"x" * 65537 + b"\n",
            ]
            for raw in invalid:
                with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
                    connection.settimeout(3)
                    connection.connect(str(endpoint))
                    connection.sendall(raw)
                    with suppress(ConnectionResetError):
                        assert connection.recv(4096) == b""
            reply = protocol.exchange(native, "probe", 2)
            assert reply["native"]["calls"] == 4, "invalid frame reached SDK callback"
        finally:
            process.terminate()
            _, errors = process.communicate(timeout=3)
            assert errors == b"", errors


def verify_resource_reload(node: str, tmp_path: Path):
    """Actual Node resources and Python registration; synthetic SDK facts only."""
    import selectors
    from unittest.mock import patch

    import psutil

    from git_harness.harnesses.pi import native, protocol, registration
    from git_harness.harnesses.pi.adapter import Adapter
    from git_harness.processes import ProcessIdentity, WorkerSession, WorkerSpec
    from git_harness.runtime import Budget
    from git_harness.session import (
        NativeSession,
        RuntimeOwner,
        read_registration,
        same_native_recipient,
    )

    source = Path(configuration.__file__).with_name("extension.ts").read_text()
    allocation = source.split("function privateDirectory", 1)[1].split("const canonicalFile", 1)[0]
    allocation = "function privateDirectory" + allocation.replace(
        "(value: unknown): string", "(value)"
    )
    close = source.split("  const close = ", 1)[1].split("  const matchesOrigin", 1)[0]
    close = "const close = " + close.replace("(scope: Scope)", "(scope)").replace(
        "new Promise<void>", "new Promise"
    )
    listen = source.split("  const listen = ", 1)[1].split('  pi.on("session_start"', 1)[0]
    listen = "const listen = " + listen.replace(
        "(scope: Scope) => new Promise<void>", "(scope) => new Promise"
    )
    functions = (allocation + close + listen).replace("process.getuid!()", "process.getuid()")
    script = tmp_path / "resource.cjs"
    script.write_text(
        r"""
const fs=require('node:fs'), {createServer}=require('node:net')
const {mkdirSync,lstatSync,realpathSync,rmdirSync,chmodSync}=fs
const {TextDecoder}=require('node:util')
const MAX_FRAME=65536, FRAME_MS=2000
const warnings=[], warn=text=>warnings.push(text)
let calls=0, scope, old
const respond=(scope,socket,request)=>{
  calls++
  const base=Object.fromEntries(Object.entries(request).filter(([key])=>key!=='message'))
  socket.end(JSON.stringify({...base,status:'current',native:{pid:process.pid,calls}})+'\n')
}
FUNCTIONS
const make=directory=>({directory:privateDirectory(directory),endpoint:directory+'/native.sock',
  active:true,server:createServer(),connections:new Set()})
const rl=require('node:readline').createInterface({input:process.stdin})
rl.on('line',async line=>{
 try {
  const request=JSON.parse(line)
  if(request.op==='start'){scope=make(request.directory);await listen(scope)}
  if(request.op==='collision'){
    const other=make(scope.directory)
    let refused=false
    try{await listen(other)}catch{refused=true}
    if(!refused)throw Error('active listener adopted')
    await close(other)
    if(!scope.server.listening)throw Error('original listener changed')
  }
  if(request.op==='close-only'){old=scope;await close(old)}
  if(request.op==='rebind'){scope=make(old.directory);await listen(scope)}
  if(request.op==='late-close'){
    await close(old);if(!scope.server.listening)throw Error('new listener lost')
  }
  if(request.op==='unsafe'){
    const modes=[['bad-mode',()=>{
      fs.mkdirSync(request.directory,{mode:0o755});fs.chmodSync(request.directory,0o755)
    }],
      ['alias',()=>{fs.symlinkSync(scope.directory,request.directory)}]]
    for(const [name,create]of modes){
      create();let refused=false
      try{privateDirectory(request.directory)}catch{refused=true}
      if(!refused)throw Error(name+' accepted')
      if(name==='alias')fs.unlinkSync(request.directory);else fs.rmdirSync(request.directory)
    }
  }
  if(request.op==='exit'){await close(scope)}
  console.log(JSON.stringify({ok:true,warnings:warnings.length}))
  if(request.op==='exit')rl.close()
 }catch(error){console.log(JSON.stringify({error:String(error)}));process.exitCode=1;rl.close()}
})
console.log('ready')
""".replace("FUNCTIONS", functions)
    )
    process = subprocess.Popen(
        [node, str(script)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=tmp_path,
        env={"HOME": str(tmp_path), "LANG": "C.UTF-8"},
    )

    def receive():
        with selectors.DefaultSelector() as selector:
            selector.register(process.stdout, selectors.EVENT_READ)
            assert selector.select(3), "resource control timed out"
            return process.stdout.readline()

    def command(**value):
        process.stdin.write(json.dumps(value).encode() + b"\n")
        process.stdin.flush()
        result = json.loads(receive())
        assert result.get("ok") is True, result

    identity = ProcessIdentity(process.pid, psutil.Process(process.pid).create_time())
    profile = tmp_path / "profile"
    folder = profile / "sessions"
    folder.mkdir(parents=True)
    context = {
        "client_version": "synthetic",
        "client_entry": str(script),
        "client_executable": node,
        "explicit_extension": True,
        "mode": "tui",
        "pid": process.pid,
        "session_id": "10000000-0000-4000-8000-000000000000",
        "launch_directory": str(tmp_path),
        "agent_directory": str(profile),
        "session_directory": str(folder),
        "session_file": str(folder / "native.jsonl"),
        "leaf_id": None,
        "idle": True,
        "pending": False,
        "closing": False,
    }
    environment = {"HOME": str(tmp_path), native.REGISTRATION: str(tmp_path / "agent.json")}
    endpoint = None
    try:
        assert receive() == b"ready\n"
        with patch.object(native, "verify", return_value=(identity, environment)):
            prepared = registration.handle(
                "prepare", {"extension": "/synthetic", "native": context}, Budget(2), {}
            )
            directory = prepared["directory"]
            command(op="start", directory=directory)
            endpoint = Path(directory) / "native.sock"
            target = registration.target_for(context, environment)
            request = {
                "extension": "/synthetic",
                "native": context,
                "target": str(target.path),
                "socket": str(endpoint),
            }
            first = registration.handle("register", request, Budget(2), {"pi": Adapter()})
            selected = read_registration(target)
            captured = NativeSession(
                "pi",
                context["session_id"],
                tmp_path,
                {"socket": str(endpoint)},
                owner=RuntimeOwner(first["agent_id"], identity),
            )
            assert protocol.exchange(captured, "probe", 2)["status"] == "current"
            command(op="collision")
            command(op="unsafe", directory=directory + "1")
            spec = WorkerSpec(
                target,
                "timers",
                captured.owner,
                {"every": 3600},
                ("synthetic-worker",),
                native=captured,
            )
            worker = WorkerSession(spec, {}, 2, None)
            worker.check_owner()
            command(op="close-only")
            # The real cheap worker guard retains this exact recipient while
            # SDK availability is temporarily unknown; it does not adopt one.
            worker.check_owner()
            command(op="rebind")
            second = registration.handle("register", request, Budget(2), {"pi": Adapter()})
            assert second["agent_id"] == first["agent_id"] and read_registration(target) == selected
            assert same_native_recipient(
                captured,
                NativeSession(
                    "pi",
                    context["session_id"],
                    tmp_path,
                    {"socket": str(endpoint)},
                    owner=RuntimeOwner(second["agent_id"], identity),
                ),
            )
            worker.check_owner()
            command(op="late-close")
            assert protocol.exchange(captured, "probe", 2)["status"] == "current"
            command(op="exit")
            assert not endpoint.exists() and not endpoint.parent.exists()
        process.wait(timeout=3)
        assert process.returncode == 0
    finally:
        if process.poll() is None:
            process.terminate()
        _, errors = process.communicate(timeout=3)
        assert errors == b"", errors
