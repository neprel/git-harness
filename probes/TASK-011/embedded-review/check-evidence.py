"""Read-only assessment: python3 probes/TASK-011/embedded-review/check-evidence.py."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parents[3]
p = root / 'probes/TASK-011/embedded-native-first'
v = json.loads((p / 'verification.json').read_text())
c = json.loads((p / 'embedded-controller.json').read_text())
r = json.loads((p / 'report.json').read_text())
d = json.loads((p / 'driver.json').read_text())
for name, expected in v['artifacts'].items():
    assert hashlib.sha256((p / name).read_bytes()).hexdigest() == expected, name
assert r['controller'] == c == json.loads((p / 'embedded.stdout').read_text())
hooks = [json.loads(line) for line in (p / 'embedded-hooks.jsonl').read_text().splitlines()]
assert hooks == [h for view in c['views'] for h in view['hook_records']]
assert len(c['views']) == 2 and len(hooks) == 4
assert len({view['pid'] for view in c['views']}) == 2
assert [h['monotonic_ns'] for h in hooks] == sorted(h['monotonic_ns'] for h in hooks)
assert len({h['boot_id'] for h in hooks}) == 1
assert len({h['payload']['transcript_path'] for h in hooks}) == 1
for index, view in enumerate(c['views']):
    assert view['exit'] == 0 and not view['forced'] and not view['control_socket_exists']
    assert not any(n['managed_daemon'] for n in view['native_before_quit'])
    assert [h['payload']['hook_event_name'] for h in view['hook_records']] == ['SessionStart', 'SessionEnd']
    assert view['hook_records'][0]['payload']['source'] == ('startup', 'resume')[index]
    assert view['hook_records'][1]['payload']['reason'] == 'other'
    for h in view['hook_records']:
        parent = h['ancestors'][0]
        assert parent['pid'] == view['pid'] and parent['start_ticks'] == view['start_ticks']
        assert parent['sha256'] == r['client']['sha256']
        assert parent['executable'] == view['native_before_quit'][0]['executable']
        assert h['payload']['session_id'] == c['session_id']
        assert h['payload']['cwd'] == '/tmp/task011-api/work'
        assert h['environment'] == {'TASK011_DUMMY_SENTINEL': view['sentinel'], 'TASK011_SELECTED_TARGET': view['selected_target']}
    marker = ('TASK011_EMBED_NEW_REPLY', 'TASK011_EMBED_RESUME_REPLY')[index]
    assert marker.encode() in (p / ('new-terminal.bin', 'resume-terminal.bin')[index]).read_bytes()
assert c['result'] == r['result'] == v['result'] == 'passed'
assert not c['forced_cleanup'] and not c['remaining_native']
assert c['same_id_native_prefix_preserved']
assert r['provider_requests'] == 4 and not r['provider_rejections']
assert any(all(x[k] for k in ('old_prompt', 'old_reply', 'resume_prompt')) for x in r['provider_context_observations'])
assert r['isolation'] == {'loopback': 'connected', 'child_denials': {'ipv4': 101, 'ipv6': 101, 'dns': 101}}
assert r['audit_control']['child_loopback_connect'] == 'captured'
assert d['exit'] == 0 and d['container_removed'] and not d['mounts'] and d['network'] == 'none'
assert d['script_sha256'] == v['capsule_sha256']
trace = (p / 'embedded.trace').read_text()
inet = [line for line in trace.splitlines() if 'sa_family=AF_INET' in line]
assert inet and all('inet_addr("127.0.0.1")' in line for line in inet)
assert all(x == {'destination': 'raw.githubusercontent.com:443', 'action': 'rejected_without_tunnel'} for x in r['proxy_requests'])
print(json.dumps({'result': 'passed', 'hashed_artifacts': len(v['artifacts']), 'hook_records': len(hooks), 'views': 2, 'inet_trace_records': len(inet), 'native_replays': 0}))
