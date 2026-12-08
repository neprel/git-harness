"""Ordinary-data controls for task-only literals; no Core/native entry executes."""

import ast
import json
import re
import runpy
import sys
import textwrap
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

SCRIPT = Path(__file__).with_name('claude_capture_entry.py')
LITERALS = {
    node.targets[0].id: ast.literal_eval(node.value)
    for node in ast.parse(SCRIPT.read_text()).body
    if isinstance(node, ast.Assign)
    and isinstance(node.targets[0], ast.Name)
    and node.targets[0].id in {'FACTS', 'CORE_ENTRY'}
}


@pytest.mark.parametrize('raw,kind,value', [
    ('0', 'numeric', 0), ('1', 'numeric', 1), ('-15', 'numeric', -15),
    ('', 'blank', None), ('PRIVATE_STATUS', 'non_numeric', None),
    ('9999', 'non_numeric', None), (None, 'unavailable', None),
    ('--1', 'non_numeric', None),
])
def test_pane_emits_every_status_before_unchanged_assertion(tmp_path, raw, kind, value):
    target = tmp_path / 'pane.jsonl'
    self = SimpleNamespace(phase='import', known={629: 123.0}, state={}, _failure_native=('import', 640))
    row = {'fields': ['629', '1', raw, '0', '0', '120', '40', '620', ''], 'text': ''}
    source = textwrap.dedent(LITERALS['FACTS']).replace('/tmp/task044-claude-pane.jsonl', str(target))
    exec(source, {'self': self, 'row': row, 'time': time, 'json': json, 'Path': Path, 're': re})
    record = json.loads(target.read_text())
    assert record['pane_exit'] == {'kind': kind, 'value': value}
    assert record['pane_signal'] == {'kind': 'blank', 'value': None}
    assert record['outer_core_pid'] == 629 and record['outer_core_birth'] == 123.0
    assert record['original_pid'] == 640 and record['available']
    assert 'PRIVATE_STATUS' not in target.read_text()
    assert 'if normal_exit_ready(row["fields"]):' in SCRIPT.read_text()


def test_missing_status_and_signal_emit_unavailable(tmp_path):
    target = tmp_path / 'pane.jsonl'
    self = SimpleNamespace(phase='import', state={})
    source = textwrap.dedent(LITERALS['FACTS']).replace('/tmp/task044-claude-pane.jsonl', str(target))
    exec(source, {'self': self, 'row': {'fields': [], 'text': ''}, 'time': time, 'json': json, 'Path': Path})
    record = json.loads(target.read_text())
    assert record['pane_exit']['kind'] == record['pane_signal']['kind'] == 'unavailable'


def test_parse_failure_emits_unavailable(tmp_path):
    target = tmp_path / 'pane.jsonl'
    self = SimpleNamespace(phase='import', state={})
    source = textwrap.dedent(LITERALS['FACTS']).replace('/tmp/task044-claude-pane.jsonl', str(target))
    exec(source, {'self': self, 'row': {'fields': [], 'text': None}, 'time': time, 'json': json, 'Path': Path})
    assert json.loads(target.read_text()) == {'available': False, 'reason': 'parse_failed'}


def test_write_failure_records_unavailable_in_existing_state():
    def unavailable_path(_):
        raise OSError('PRIVATE_FAILURE')
    self = SimpleNamespace(phase='import', state={})
    exec(textwrap.dedent(LITERALS['FACTS']), {
        'self': self, 'row': {'fields': [], 'text': ''}, 'time': time, 'json': json, 'Path': unavailable_path,
    })
    assert self.state['task044_exit_capture'] == {'available': False, 'reason': 'write_failed'}


@pytest.mark.parametrize('error,kind,code', [
    (None, 'numeric', 0), (SystemExit(0), 'numeric', 0), (SystemExit(1), 'numeric', 1),
    (SystemExit(None), 'blank', None), (SystemExit('PRIVATE_EXIT'), 'unavailable', None),
    (ValueError('PRIVATE_ERROR'), 'unavailable', None),
])
def test_outer_boundary_preserves_result_and_records_identity(tmp_path, monkeypatch, error, kind, code):
    target = tmp_path / 'core.jsonl'
    def fake(module):
        assert module == 'git_harness'
        if error is not None:
            raise error
    monkeypatch.setattr(runpy, '_run_module_as_main', fake)
    monkeypatch.setattr(sys, 'argv', ['wrapper', str(tmp_path / 'stderr')])
    source = LITERALS['CORE_ENTRY'].replace('/tmp/task044-claude-core.jsonl', str(target))
    if error is None:
        exec(source, {})
    else:
        with pytest.raises(type(error)) as caught:
            exec(source, {})
        assert caught.value is error
    records = [json.loads(line) for line in target.read_text().splitlines()]
    assert [r['event'] for r in records] == ['outer_start', 'outer_exit']
    assert records[0]['outer_core_pid'] == records[1]['outer_core_pid']
    assert records[0]['outer_core_birth'] == records[1]['outer_core_birth']
    assert records[1]['exit_kind'] == kind and records[1]['exit_code'] == code
    assert 'PRIVATE_EXIT' not in target.read_text() and 'PRIVATE_ERROR' not in target.read_text()


def test_named_signal_and_raw_blank_to_zero_are_retained_once(tmp_path):
    target = tmp_path / 'pane.jsonl'
    self = SimpleNamespace(phase='resume', known={629: 123.0}, state={}, _failure_native=('resume', 640))
    source = textwrap.dedent(LITERALS['FACTS']).replace('/tmp/task044-claude-pane.jsonl', str(target))
    fields = ['629', '1', '', '0', '0', '120', '40', '620', '']
    row = {'fields': fields, 'text': '', 'query_stdout': '\t'.join(fields) + '\n'}
    context = {'self': self, 'row': row, 'time': time, 'json': json, 'Path': Path, 're': re}
    exec(source, context)
    exec(source, context)
    fields[2] = '0'
    row['query_stdout'] = '\t'.join(fields) + '\n'
    exec(source, context)
    fields[2], fields[8] = '', 'TERM'
    row['query_stdout'] = '\t'.join(fields) + '\n'
    exec(source, context)
    records = [json.loads(line) for line in target.read_text().splitlines()]
    assert len(records) == 3
    assert [r['pane_exit']['kind'] for r in records] == ['blank', 'numeric', 'blank']
    assert records[0]['query_stdout'].endswith('\t\n')
    assert records[-1]['pane_signal'] == {'kind': 'named', 'value': 'TERM'}
