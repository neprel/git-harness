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
    script = r'''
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
'''.replace("ROOT", json.dumps(str(tmp_path.resolve()))).replace("FUNCTIONS", functions)
    completed = subprocess.run(
        [node, "--input-type=commonjs"], input=script, capture_output=True, text=True, timeout=3,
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
            "unpublished-probe", "readonly-before-switch",
            "published-without-enable", "possible-submission",
        }:
            assert row["status"] in {"unknown", "revoked"} and row["writes"] == 0, name
