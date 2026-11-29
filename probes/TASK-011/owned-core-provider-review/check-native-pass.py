"""Verify committed finite native evidence offline. No native replay."""
import hashlib
import json
import runpy
import subprocess
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'works'))
from tests.support.native_isolation import audit_network

root = Path(__file__).resolve().parents[3]
folder = root / 'probes/TASK-011'
p = folder / 'owned-core-imported-native'
manifest = json.loads((folder / 'owned-core-imported-native-files.json').read_text())
for path, digest in manifest.items():
    data = (root / path).read_bytes()
    assert hashlib.sha256(data).hexdigest() == digest
    assert data == subprocess.check_output(['git', 'show', '8f1c09e:' + path], cwd=root)
assert len(manifest) == 367
c = json.loads((p / 'owned-core-observed-controller.json').read_text())
r = json.loads((p / 'report.json').read_text())
d = json.loads((p / 'driver.json').read_text())
assert r['result'] == c['result'] == 'passed'
assert d['script_sha256'] == '9a9de3c133ffdf6e94a0c84b59a2610aebd9456acc87ac9ccf3d021784ee360a'
assert d['exit'] == d['evidence_copy_exit'] == 0 and d['container_removed']
assert d['mounts'] == [] and d['network'] == 'none'
assert r['wheel_sha256'] == '5ecc9dd6418c71438fdcd4951a1609d6f6ae43dc9e72ad2ca05be9e786e4c69e'
audit_network((p / 'owned-core.trace').read_text())
assert c['forced_cleanup'] == c['remaining_known_native'] == c['private_exceptions'] == []
for export in [r['final_state_export'], c['before_cleanup_export'], c['after_cleanup_export']]:
    assert export['complete_regular_files']
assert len(c['views']) == 4
assert [v['exit'] for v in c['views']] == [0, 5, 0, 0]
assert all(v['loaded_root_before_inference'] and v['known_native_writer_fd'] and v['normal_exit_and_original_worker_stopped'] for v in c['views'])
for key in ['cold_context_ignores_caller_home', 'failed_sync_index_isolated_from_A', 'zero_turn_B_cold_history_absent_context_retained', 'late_original_receipt_refused_without_stopping_successor', 'A_C_same_native_cwd_intentionally_shared_canonical_distinct_descriptors', 'native_import_config_no_provider_HTTP']:
    assert c[key]
assert c['uncertainty']['queue_attempts'] == 1 and c['uncertainty']['status'] == 'uncertain'
assert len(c['both_pending_during_busy']['data']) == 2
assert len(c['native_import_config_children']) == 1
child = c['native_import_config_children'][0]
assert child['exit'] == 0 and child['known_gone']
assert len(r['native_provider_HTTP_attempts']) == r['provider_requests'] == 8
assert r['provider_rejections'] == r['recognized_requests']['unknown'] == []
assert len(r['recognized_requests']['main']) == 6 and len(r['recognized_requests']['title']) == 2
protocol = runpy.run_path(str(folder / 'owned-core-imported-protocol.py'))
context = {}
sid = c['import_setup']['fresh_sid']
for row in r['recognized_requests']['main']:
    marker = row['marker']
    body = json.loads((p / 'provider-final' / f"{row['sequence']:02d}.json").read_text())
    selected = {'sid': row['sid']}
    if marker == 'TASK011_CORE_IMPORTED':
        assert row['sid'] == sid
        selected['sealed_import_sid'] = sid
    assert protocol['recognize'](body, selected)['marker'] == marker
    if marker in ['TASK011_CORE_RESUME', 'TASK011_CORE_IMPORTED']:
        count = 4 if marker == 'TASK011_CORE_RESUME' else 5
        for old in protocol['MARKERS'][:count]:
            for role, text in [('user', old), ('assistant', protocol['REPLIES'][old])]:
                assert any(i.get('role') == role and any(b.get('text') == text for b in i.get('content', []) if isinstance(b, dict)) for i in body['input'])
        context[marker] = count
final = p / 'before-cleanup'
rollout = next((final / 'native/sessions').rglob('*' + sid + '.jsonl'))
data = rollout.read_bytes()
seal = c['import_setup']['seal']
assert len(data) > seal['byte_offset']
assert hashlib.sha256(data[:seal['byte_offset']]).hexdigest() == seal['prefix_sha256']
assert json.loads(data.splitlines()[0])['payload']['model_provider'] == 'fixture'
canonical = next((final / 'core/history').glob('*.jsonl'))
messages = [json.loads(line) for line in canonical.read_text().splitlines()]
assert len(messages) == 12
for marker in protocol['MARKERS']:
    assert sum(m['role'] == 'user' and m['content']['text'] == marker for m in messages) == 1
    assert sum(m['role'] == 'assistant' and m['content']['text'] == protocol['REPLIES'][marker] for m in messages) == 1
assert c['views'][0]['descriptor']['codex']['session_id'] == c['views'][2]['descriptor']['codex']['session_id']
assert c['views'][0]['original_owner'] != c['views'][2]['original_owner']
assert c['views'][3]['sealed_import_prefix_verified']
sample = [s for s in c['completion_samples'] if s['view'] == 'imported-c'][-1]
assert sample['counts']['TASK011_CORE_IMPORTED'] == {'users': 1, 'replies': 1}
assert sample['probe']['status'] == 'idle' and sample['pending']['data'] == []
print(json.dumps({'result': 'passed', 'revision': '8f1c09e', 'raw_SHA_Git_files': len(manifest), 'actual_HTTP': 8, 'MAIN': 6, 'TITLE': 2, 'normal_Core_exits': [0, 5, 0, 0], 'prior_model_context_pairs': context, 'C_completed_idle_empty_queue': True, 'C_native_prefix_preserved_appended': True, 'canonical_events': len(messages), 'forced_cleanup': [], 'known_remaining': [], 'copied_trace_audit': 'passed', 'complete_exports': 3, 'reviewer_native_Docker': 0}, indent=2))
