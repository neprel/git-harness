"""Review-only ordinary data controls; no native coding clients."""
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path.cwd()))
from git_harness.harnesses.codex import api
from git_harness.harnesses.antigravity import history, wire
from git_harness.history import HistoryConflict
from tests.unit.test_antigravity_history import candidate, edited, SID


def queue_client(extra=False, missing_id=False):
    client = object.__new__(api.Client)
    client.sequence = 0
    client.thread = lambda *args: SimpleNamespace(
        loaded=True, direct_input=True, parent_id=None, ephemeral=False, status='idle'
    )
    client._current = lambda: None
    calls = []
    def request(method, params):
        calls.append(method)
        row = {'id':'controlled-receipt','input':params['input'],
               'clientUserMessageId':params['clientUserMessageId']}
        if extra:
            row['futureReceiptField'] = 'PRIVATE_NATIVE_VALUE'
        if missing_id:
            del row['id']
        return {'queuedSubmission':row}
    client._request = request
    return client, calls


def nested_extra():
    import sqlite3
    raw = candidate()
    with sqlite3.connect(':memory:') as db:
        db.deserialize(raw)
        payload = db.execute('SELECT step_payload FROM steps WHERE idx=0').fetchone()[0]
    parts = []
    for number, kind, value in wire.fields(payload):
        if (number, kind) == (19, 2):
            value += wire.text_field(255, 'PRIVATE_NATIVE_VALUE')
        parts.append(wire.integer_field(number, value) if kind == 0 else wire.bytes_field(number, value))
    return raw, edited(raw, 'UPDATE steps SET step_payload=? WHERE idx=0', (b''.join(parts),))


def test_codex_queue_extra_warns_without_blocking_exact_admission(capsys):
    client, calls = queue_client(extra=True)
    receipt = client.queue('01900000-0000-7000-8000-000000000001', Path.cwd(), 'fixed input', 'fixed-id')
    assert receipt == api.QueueReceipt('controlled-receipt', 'fixed-id')
    assert calls == ['thread/queue/add']
    out = capsys.readouterr()
    assert out.out == '' and 'PRIVATE_NATIVE_VALUE' not in out.err
    assert 'futureReceiptField' in out.err and 'Codex' in out.err and 'queue' in out.err


def test_agy_nested_extra_warns_without_changing_required_content(capsys):
    raw, changed = nested_extra()
    before = history.decode(raw, SID)
    capsys.readouterr()
    after = history.decode(changed, SID)
    assert after.events == before.events
    out = capsys.readouterr()
    assert out.out == '' and 'PRIVATE_NATIVE_VALUE' not in out.err
    assert '255' in out.err and 'Antigravity' in out.err and 'read_history' in out.err


def test_missing_queue_identity_stays_uncertain_without_retry():
    client, calls = queue_client(missing_id=True)
    with pytest.raises(api.AdmissionUncertain):
        client.queue('01900000-0000-7000-8000-000000000001', Path.cwd(), 'fixed input', 'fixed-id')
    assert calls == ['thread/queue/add']


def test_nested_addition_cannot_mutate_a_sealed_prefix():
    raw, changed = nested_extra()
    cursor = history.decode(raw, SID).cursor
    with pytest.raises(HistoryConflict, match='prefix'):
        history.decode(changed, SID, cursor)


@pytest.mark.parametrize('name', ['codex', 'pi', 'opencode'])
def test_native_text_block_addition_is_visible(name, capsys):
    from tests.unit import test_codex_history as c, test_pi_history as p, test_opencode_history as o
    import json
    if name == 'codex':
        data, sid, cwd = c.load('legacy.jsonl')
        rows = [json.loads(x) for x in data.splitlines()]
        read = lambda: c.decode(c.pack(rows), sid, cwd)
        blocks = [b for v in rows for b in v.get('payload', {}).get('content', [])
                  if isinstance(b, dict) and b.get('type') in ('input_text','output_text','text')]
    elif name == 'pi':
        rows = [json.loads(x) for x in (p.FIXTURES/'pi-0.80.6.jsonl').read_bytes().splitlines()]
        read = lambda: p.read(rows)
        blocks = [b for v in rows for b in v.get('message', {}).get('content', [])
                  if isinstance(b, dict) and b.get('type') == 'text']
    else:
        rows = json.loads(o.FIXTURE.read_text())
        read = lambda: o.read(rows)
        blocks = [b for v in rows['messages'] for b in v.get('content', [])
                  if isinstance(b, dict) and b.get('type') == 'text']
    before = read()
    assert blocks
    capsys.readouterr()
    blocks[0]['futureBlockField'] = 'PRIVATE_NATIVE_VALUE'
    after = read()
    assert [v.content for v in after.events] == [v.content for v in before.events]
    out = capsys.readouterr()
    assert not out.out and 'PRIVATE_NATIVE_VALUE' not in out.err
    assert 'futureBlockField' in out.err and name.lower() in out.err.lower()
