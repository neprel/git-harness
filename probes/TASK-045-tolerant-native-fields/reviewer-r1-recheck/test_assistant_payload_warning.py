"""Read-only ordinary control for the existing assistant-step consumer."""
import sys
import sqlite3
from pathlib import Path
from contextlib import closing

sys.path.insert(0, str(Path.cwd()))
from git_harness.harnesses.antigravity import history, wire
from tests.unit.test_antigravity_history import candidate, edited, SID


def test_existing_assistant_payload_addition_warns_and_preserves_content(capsys):
    raw = candidate()
    before = history.decode(raw, SID)
    with closing(sqlite3.connect(':memory:')) as db:
        db.deserialize(raw)
        index, payload = db.execute('SELECT idx,step_payload FROM steps WHERE step_type=15').fetchone()
    parts = []
    for number, kind, value in wire.fields(payload):
        if (number, kind) == (20, 2):
            value += wire.text_field(255, 'PRIVATE_NATIVE_VALUE')
        parts.append(wire.integer_field(number, value) if kind == 0 else wire.bytes_field(number, value))
    changed = edited(raw, 'UPDATE steps SET step_payload=? WHERE idx=?', (b''.join(parts), index))
    capsys.readouterr()
    after = history.decode(changed, SID)
    assert after.events == before.events
    assert history.decode(changed, SID, after.cursor).events == ()
    captured = capsys.readouterr()
    assert captured.out == '' and 'PRIVATE_NATIVE_VALUE' not in captured.err
    assert '255' in captured.err and 'Antigravity' in captured.err and 'read_history' in captured.err
