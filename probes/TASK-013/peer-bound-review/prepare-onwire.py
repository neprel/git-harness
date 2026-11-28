"""Add adversarial responses to the TEST plugin; native client bytes unchanged."""
import ast
import hashlib
import json
import subprocess
from pathlib import Path

base = "probes/TASK-013/"


def source(path):
    return subprocess.check_output(["git", "show", "b433be6:" + base + path]).decode()


plugin = source("peer-bound/peer-plugin.ts")
plugin = plugin.replace("const known = new Map<string, string>()", "const known = new Map<string, string>()\n    let reviewFirstAck: any")
old = '        socket.end(JSON.stringify({ challenge: request.challenge, expected, state }) + "\\n")'
new = '''        const ack = { challenge: request.challenge, expected, state }
        if (request.challenge.startsWith("review-replay-")) { socket.end(JSON.stringify(reviewFirstAck) + "\\n"); return }
        if (request.challenge.startsWith("review-mismatch-")) { socket.end(JSON.stringify({ ...ack, expected: { ...expected, token: "foreign-token" } }) + "\\n"); return }
        if (request.challenge.startsWith("review-old-expected-")) { socket.end(JSON.stringify({ ...ack, expected: reviewFirstAck.expected }) + "\\n"); return }
        if (request.challenge.startsWith("review-duplicate-")) { socket.end('{"challenge":"foreign",' + JSON.stringify(ack).slice(1) + "\\n"); return }
        if (!reviewFirstAck && state === "current") reviewFirstAck = ack
        socket.end(JSON.stringify(ack) + "\\n")'''
assert plugin.count(old) == 1
plugin = plugin.replace(old, new)
phase = source("peer-bound/phase-controller.py")
old = "    first_ack=proofs[-1]['ack']"
new = old + '''
    report['review_onwire_controls']=[]
    for attack in ['review-replay-','review-mismatch-','review-duplicate-']:
     result=exchange(old_witness,attack+uuid.uuid4().hex,timeout=3)
     assert result['state']=='unknown' and result['reason']=='unknown_or_invalid_exchange'
     assert result['kernel_peer']['pid']==pid
     report['review_onwire_controls'].append({'attack':attack,'result':result})'''
assert phase.count(old) == 1
phase = phase.replace(old, new)
old = "    check(old_endpoint,current_witness,'current','same-id-new-current')"
new = old + '''
    result=exchange(current_witness,'review-old-expected-'+uuid.uuid4().hex,timeout=3)
    assert result['state']=='unknown' and result['reason']=='unknown_or_invalid_exchange'
    assert result['kernel_peer']['pid']==pid
    report['review_onwire_controls'].append({'attack':'review-old-expected-','result':result})'''
assert phase.count(old) == 1
phase = phase.replace(old, new)
compile(phase, "review-phase", "exec")
script = source("native-peer-bound-exact.py")
tree = ast.parse(script)
for node in ast.walk(tree):
    if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "write_text"):
        continue
    target = ast.unparse(node.func.value)
    replacement = {"Path('/tmp/pty-tui-controller.py')": phase, "directory / 'tui.ts'": plugin}.get(target)
    if replacement is not None:
        original = ast.get_source_segment(script, node.args[0])
        assert script.count(original) == 1
        script = script.replace(original, repr(replacement))
        tree = ast.parse(script)
        # Node positions from the original tree may change. Replace each literal
        # by its decoded original value for the remaining target below.
        break
tree = ast.parse(script)
for node in ast.walk(tree):
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "write_text" and ast.unparse(node.func.value) == "directory / 'tui.ts'":
        script = script.replace(ast.get_source_segment(script, node.args[0]), repr(plugin))
        break
old_phase = hashlib.sha256(source("peer-bound/phase-controller.py").encode()).hexdigest()
old_plugin = hashlib.sha256(source("peer-bound/peer-plugin.ts").encode()).hexdigest()
script = script.replace(old_phase, hashlib.sha256(phase.encode()).hexdigest()).replace(old_plugin, hashlib.sha256(plugin.encode()).hexdigest())
compile(script, "review-onwire", "exec")
root = Path(__file__).resolve().parent
(root / "onwire-plugin.ts").write_text(plugin)
(root / "onwire-phase.py").write_text(phase)
(root / "native-peer-onwire.py").write_text(script)
(root / "onwire-manifest.json").write_text(json.dumps({"base_revision": "b433be6", "script_sha256": hashlib.sha256(script.encode()).hexdigest(), "phase_sha256": hashlib.sha256(phase.encode()).hexdigest(), "plugin_sha256": hashlib.sha256(plugin.encode()).hexdigest(), "changes": "Test-plugin responses and controller assertions only; native executable and peer helper unchanged"}, indent=2) + "\n")
