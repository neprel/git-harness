"""Ordinary controls execute the ACTUAL transformed original cycle methods."""
import ast
import json
import runpy
import shutil
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

MODULE = runpy.run_path(str(Path(__file__).with_name('observer.py')))
SOURCE = Path(__file__).parents[3] / 'works/tests/native/cycle_controller.py'
pytestmark = pytest.mark.unit


def transformed():
    source = SOURCE.read_text()
    modified = MODULE['instrument'](source)
    compile(modified, str(SOURCE), 'exec')
    return source, modified


def actual_wait(tmp_path, *, frame='frame', status=None):
    _, modified = transformed()
    tree = ast.parse(modified)
    cycle = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'Cycle')
    wait = next(n for n in cycle.body if isinstance(n, ast.FunctionDef) and n.name == 'wait')
    ns = {'sys': sys, 'hashlib': __import__('hashlib'),
          'closed_cycle_details': lambda report: {'cached_state': True},
          'controlled_view': lambda value, env: value.splitlines()}
    captured = MODULE['install'](ns, tmp_path / 'persisted')
    exec(compile(ast.Module(body=[wait], type_ignores=[]), str(SOURCE), 'exec'), ns)
    case = SimpleNamespace(report={'phases': [{'phase': 1, 'harness': 'claude', 'stage': 'registered'}]},
                           env={}, view=SimpleNamespace(status=status, output=b''),
                           target=SimpleNamespace(runtime_directory=tmp_path / 'selected/.worker.json.runtime'),
                           server=SimpleNamespace(rejections=[]), frame=lambda *a: frame)
    return ns['wait'], case, captured


def test_actual_insertion_reverses_exactly_and_keeps_method_wait_lines():
    source, modified = transformed()
    restored = modified.replace(MODULE['PREFIX'], '', 1)
    for old, new in reversed(MODULE['REPLACEMENTS']):
        assert restored.count(new) == 1
        restored = restored.replace(new, old, 1)
    assert restored == source
    before, after = ast.parse(source), ast.parse(modified)
    def methods(tree):
        node = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'Cycle')
        return {n.name: n.lineno for n in node.body if isinstance(n, ast.FunctionDef)}
    assert methods(before) == methods(after)
    with pytest.raises(ValueError):
        MODULE['instrument'](modified)


def test_actual_single_predicate_preserves_object_return_and_wait_caller_line(tmp_path):
    wait, case, _ = actual_wait(tmp_path)
    marker, calls = object(), []
    def predicate(frame):
        calls.append(frame)
        return marker
    expected_line = sys._getframe().f_lineno + 1
    assert wait(case, 'claude', [], {}, predicate) is marker
    assert case.report['wait_call_line'] == expected_line
    assert calls == ['frame']
    current = json.loads((tmp_path / 'persisted/current.json').read_text())
    assert current['event'] == 'wait-return' and current['original_value_kind'] == 'object'


@pytest.mark.parametrize('failure', [ValueError('PRIVATE_FAILURE'), KeyboardInterrupt(), SystemExit(9)])
def test_actual_predicate_error_or_cancel_is_not_replaced(tmp_path, failure):
    wait, case, _ = actual_wait(tmp_path, frame='')
    calls = []
    def predicate(frame):
        calls.append(frame)
        raise failure
    with pytest.raises(type(failure)) as error:
        wait(case, 'claude', [], {}, predicate)
    assert error.value is failure and calls == ['']
    current = json.loads((tmp_path / 'persisted/current.json').read_text())
    assert current['event'] == 'frame-return' and current['frame_empty']


def test_actual_false_predicate_preserves_foreground_exit_assertion(tmp_path):
    wait, case, _ = actual_wait(tmp_path, frame='', status=3)
    calls = []
    def predicate(frame):
        calls.append(frame)
        return False
    with pytest.raises(AssertionError, match='Core/native exited'):
        wait(case, 'claude', [], {}, predicate)
    assert calls == [''] and case.report['premature_foreground_exit'] == 3
    current = json.loads((tmp_path / 'persisted/current.json').read_text())
    assert current['original_value_bool'] is False


def test_no_extra_truthiness_or_queries_in_snapshot(tmp_path):
    _, case, snapshot = actual_wait(tmp_path)
    class Value:
        def __bool__(self):
            raise AssertionError('extra bool call')
    snapshot(case, 'predicate-return', 'original frame', Value())
    current = json.loads((tmp_path / 'persisted/current.json').read_text())
    assert current['original_value_kind'] == 'Value'
    assert (tmp_path / 'persisted/current-frame.txt').read_text() == 'original frame\n'


def test_precleanup_external_export_survives_original_cleanup(tmp_path):
    wait, case, snapshot = actual_wait(tmp_path)
    temporary = tmp_path / 'original-temporary'
    temporary.mkdir()
    case.out = temporary
    snapshot(case, 'before-cleanup')
    shutil.rmtree(temporary)
    current = json.loads((tmp_path / 'persisted/before-cleanup.json').read_text())
    assert current['phase'] == '1' and current['harness'] == 'claude'
    assert json.loads((tmp_path / 'persisted/original-cycle-report-before-cleanup.json').read_text()) == case.report


def test_actual_main_finally_exports_before_original_view_close(tmp_path):
    _, modified = transformed()
    main = next(n for n in ast.parse(modified).body if isinstance(n, ast.FunctionDef) and n.name == 'main')
    original_try = next(n for n in ast.walk(main) if isinstance(n, ast.Try) and n.finalbody)
    wait, case, snapshot = actual_wait(tmp_path)
    calls = []
    def close():
        assert (tmp_path / 'persisted/before-cleanup.json').is_file()
        calls.append('original-close')
        return False
    case.view.close = close
    server = SimpleNamespace(state=SimpleNamespace(main=[], aux=[], facts=[]),
                             rejections=[], refusal_facts=[], discoveries=[], requests=[])
    ns = {'case': case, 'server': server, 'out': tmp_path, 'json': json,
          'hashlib': __import__('hashlib'), '_task045_cycle_observe': snapshot}
    exec(compile(ast.Module(body=original_try.finalbody, type_ignores=[]), str(SOURCE), 'exec'), ns)
    assert calls == ['original-close'] and case.report['forced_cleanup'] is False
    assert json.loads((tmp_path / 'controller.json').read_text())['forced_cleanup'] is False


def test_diagnostic_write_failure_cannot_change_original_wait_return(tmp_path):
    wait, case, snapshot = actual_wait(tmp_path)
    (tmp_path / 'persisted').write_text('unwritable as directory')
    assert wait(case, 'claude', [], {}, lambda frame: True) is True


def test_phase_close_exports_actual_pty_bytes_before_view_none(tmp_path):
    _, case, snapshot = actual_wait(tmp_path)
    original = b'RAW\x1b[6n\x1b[10;20HZ\r\n'
    case.view.output = bytearray(original)
    snapshot(case, 'predicate-return', 'DIFFERENT RENDERED FRAME', False)
    snapshot(case, 'close-exited')
    case.view.output.clear()
    case.view = None
    snapshot(case, 'before-cleanup')
    root = tmp_path / 'persisted'
    assert (root / 'phase-1-terminal.bin').read_bytes() == original
    assert (root / 'current-frame.txt').read_text() == 'DIFFERENT RENDERED FRAME\n'
    assert json.loads((root / 'before-cleanup.json').read_text())['raw_pty']['result'] == 'view_absent'


def test_actual_main_finally_exports_raw_before_original_cleanup_mutates_output(tmp_path):
    _, modified = transformed()
    main = next(n for n in ast.parse(modified).body if isinstance(n, ast.FunctionDef) and n.name == 'main')
    original_try = next(n for n in ast.walk(main) if isinstance(n, ast.Try) and n.finalbody)
    _, case, snapshot = actual_wait(tmp_path)
    raw = b'ACTUAL-PTY\x1b[6n\r\n'
    case.view.output = bytearray(raw)
    def close():
        assert (tmp_path / 'persisted/before-cleanup-terminal.bin').read_bytes() == raw
        case.view.output.clear()
        return False
    case.view.close = close
    server = SimpleNamespace(state=SimpleNamespace(main=[], aux=[], facts=[]),
                             rejections=[], refusal_facts=[], discoveries=[], requests=[])
    ns = {'case': case, 'server': server, 'out': tmp_path, 'json': json,
          'hashlib': __import__('hashlib'), '_task045_cycle_observe': snapshot}
    exec(compile(ast.Module(body=original_try.finalbody, type_ignores=[]), str(SOURCE), 'exec'), ns)
    assert (tmp_path / 'persisted/before-cleanup-terminal.bin').read_bytes() == raw
    assert not case.view.output


def test_raw_export_keeps_original_two_mib_bound(tmp_path):
    _, case, snapshot = actual_wait(tmp_path)
    case.view.output = bytearray(2 * 1024 * 1024 + 1)
    snapshot(case, 'close-exited')
    root = tmp_path / 'persisted'
    assert not (root / 'phase-1-terminal.bin').exists()
    assert json.loads((root / 'current.json').read_text())['raw_pty']['result'] == 'existing_2MiB_bound_exceeded'


def test_product_diagnostics_copies_only_actual_target_file_and_survives_cleanup(tmp_path):
    _, case, snapshot = actual_wait(tmp_path)
    directory = case.target.runtime_directory
    directory.mkdir(parents=True)
    log = directory / 'diagnostics.log'
    raw = b'warning: Codex field\nwarning: Claude field\n'
    log.write_bytes(raw)
    (directory / 'auth.json').write_text('NOT_FOR_EXPORT')
    snapshot(case, 'close-exited')
    snapshot(case, 'before-cleanup')
    import shutil
    shutil.rmtree(directory)
    root = tmp_path / 'persisted'
    assert (root / 'phase-1-diagnostics.log').read_bytes() == raw
    assert (root / 'before-cleanup-diagnostics.log').read_bytes() == raw
    row = json.loads((root / 'before-cleanup.json').read_text())['product_diagnostics']
    assert row['path'] == str(log) and row['bytes'] == len(raw)
    assert row['sha256'] == __import__('hashlib').sha256(raw).hexdigest()
    assert not list(root.rglob('auth.json'))


def test_missing_or_over_bound_diagnostic_file_is_explicit(tmp_path):
    _, case, snapshot = actual_wait(tmp_path)
    snapshot(case, 'close-exited')
    root = tmp_path / 'persisted'
    assert json.loads((root / 'current.json').read_text())['product_diagnostics']['result'] == 'absent'
    case.target.runtime_directory.mkdir(parents=True)
    (case.target.runtime_directory / 'diagnostics.log').write_bytes(bytes(2 * 1024 * 1024 + 1))
    snapshot(case, 'close-exited')
    assert not (root / 'phase-1-diagnostics.log').exists()
    assert json.loads((root / 'current.json').read_text())['product_diagnostics']['result'] == 'existing_2MiB_bound_exceeded'


def test_unavailable_or_symlink_diagnostic_does_not_lose_actual_raw(tmp_path):
    _, case, snapshot = actual_wait(tmp_path)
    directory = case.target.runtime_directory
    directory.mkdir(parents=True)
    private = tmp_path / 'auth.json'
    private.write_text('NOT_FOR_EXPORT')
    (directory / 'diagnostics.log').symlink_to(private)
    case.view.output = bytearray(b'ACTUAL\x1b[6n')
    snapshot(case, 'before-cleanup')
    root = tmp_path / 'persisted'
    assert (root / 'before-cleanup-terminal.bin').read_bytes() == b'ACTUAL\x1b[6n'
    assert json.loads((root / 'before-cleanup.json').read_text())['product_diagnostics']['result'] == 'unavailable'
    assert not (root / 'before-cleanup-diagnostics.log').exists()
