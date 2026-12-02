"""Controller policy fakes. No subprocess, tmux or native client is executed."""
import ast
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

SOURCE = Path(__file__).with_name('tmux-composer-controller.py')


def exercise(tmp_path, *, unexpected=False, uncleared=False, bad_exit=False, residual=None, leaked=False, corrupt_buffer=False, wrong_cursor=False):
    evidence = tmp_path / 'evidence'
    evidence.mkdir()
    for pid in (55, 99):
        path = tmp_path / 'proc' / str(pid) / 'stat'
        path.parent.mkdir(parents=True)
        path.write_text(str(pid) + ' (fake) S ' + ' '.join(['0'] * 18 + ['123']))
    clock = [0.0]
    calls = []
    count = [0]
    buffer = ['']
    screens = [
        'Accessing workspace: ' + str(Path.cwd()) + '\n❯ Yes, I trust this folder',
        '❯ \n? for shortcuts', '❯ \n? for shortcuts',
        '❯ TASK012_UNSENT\n? for shortcuts', '❯ \n? for shortcuts',
        '❯ TASK012_UNSENT_世界\n  second line\n? for shortcuts',
        '❯ \n? for shortcuts', '❯ /exit\n? for shortcuts', 'done', 'done',
    ]

    def routed(value):
        path = Path(value)
        return tmp_path / str(path).lstrip('/') if path.is_absolute() else path

    routed.cwd = Path.cwd

    if uncleared:
        screens[4] = '❯ TASK012_UNSENT\n? for shortcuts'

    if bad_exit:
        screens[7] = '❯ /exit appended\n? for shortcuts'

    if residual == 'multiline':
        screens[6] = '❯ second line\n? for shortcuts'
    if residual == 'before-exit':
        screens[7] = '❯ /exit\nTASK012_UNSENT'

    def run(argv, **kwargs):
        calls.append((argv, kwargs.get('input')))
        args = argv[3:]
        if args[0] == 'capture-pane':
            text = screens[min(count[0], len(screens) - 1)]
            count[0] += 1
            return SimpleNamespace(stdout=text)
        if args[0] == 'display-message':
            dead = int(count[0] >= 9)
            x, y = {4: (16, 0), 6: (13, 1)}.get(count[0], (2, 0))
            if wrong_cursor and count[0] == 4:
                x += 1
            return SimpleNamespace(stdout=f'55\t{dead}\t0\t\t{x}\t{y}\t120\t40\t0\t99\n')
        if args[0] == 'load-buffer':
            buffer[0] = kwargs['input']
        if args[0] == 'save-buffer':
            return SimpleNamespace(stdout=buffer[0] + ('wrong' if corrupt_buffer else ''))
        if unexpected and args[0] == 'paste-buffer':
            (evidence / 'unexpected-model').touch()
        if args[0] == 'kill-server':
            for pid in (55, 99):
                if not (leaked and pid == 99):
                    (tmp_path / 'proc' / str(pid) / 'stat').unlink()
        return SimpleNamespace(stdout='')

    tree = ast.parse(SOURCE.read_text())
    tree.body = [node for node in tree.body if not (
        isinstance(node, ast.Import) and node.names[0].name in {'subprocess', 'time', 'sys', 'os'}
        or isinstance(node, ast.ImportFrom) and node.module == 'pathlib'
    )]

    def sleep(seconds):
        clock[0] += seconds

    namespace = {
        '__name__': '__main__', 'Path': routed,
        'sys': SimpleNamespace(argv=['controller', '/verified/claude', '--session-id', 'fixture']),
        'os': SimpleNamespace(environ={'CLAUDE_CONFIG_DIR': '/private/home'}),
        'subprocess': SimpleNamespace(run=run),
        'time': SimpleNamespace(monotonic=lambda: clock[0], sleep=sleep),
    }
    with pytest.raises(SystemExit) as exit:
        exec(compile(tree, str(SOURCE), 'exec'), namespace)
    state = json.loads((evidence / 'tui-controller.json').read_text())
    return state, calls, exit.value.code


def test_unsent_text_is_never_submitted_and_only_private_socket_used(tmp_path):
    state, calls, code = exercise(tmp_path)
    assert code == 0 and state['native_exit_observed'] and not state['forced_cleanup']
    assert len(state['snapshots']) == 6
    assert all(argv[:3] == ['tmux', '-S', '/tmp/task012-composer.sock'] for argv, _ in calls)
    inputs = [(argv[3:], data) for argv, data in calls if argv[3] in {'send-keys', 'paste-buffer', 'load-buffer'}]
    assert [args[-1] for args, _ in inputs if args[-1] == 'Enter'] == ['Enter', 'Enter']
    assert state['actions'][-2:] == ['type-native-exit', 'submit-native-exit']
    assert [data for _, data in inputs if data is not None] == ['\x1b[200~TASK012_UNSENT\x1b[201~', '\x1b[200~TASK012_UNSENT_世界\nsecond line\x1b[201~']
    assert not any('--version' in argv or '--help' in argv for argv, _ in calls)
    pastes = [argv[3:] for argv, _ in calls if argv[3] == 'paste-buffer']
    assert len(pastes) == 2 and all('-r' in args and '-p' not in args for args in pastes)
    assert [bytes.fromhex(row['utf8_hex']).decode('utf8') for row in state['frames']] == [data for _, data in inputs if data is not None]


def test_first_unexpected_model_request_stops_before_paste_or_exit_submission(tmp_path):
    state, calls, code = exercise(tmp_path, unexpected=True)
    assert code == 1 and state['result'] == 'failed' and state['forced_cleanup']
    assert 'unexpected model POST' in state['error']
    assert sum(argv[3] == 'paste-buffer' for argv, _ in calls) == 1
    assert state['actions'][-1] == 'type-without-submit'
    assert calls[-1][0][3:] == ['kill-server']


def test_failed_clear_aborts_without_paste_or_exit_enter(tmp_path):
    state, calls, code = exercise(tmp_path, uncleared=True)
    assert code == 1 and 'ASCII probe was not cleared' in state['error']
    assert sum(argv[3] == 'paste-buffer' for argv, _ in calls) == 1
    assert state['actions'][-1] == 'clear-unsent-ascii'
    assert state['known_remaining'] == []


def test_nonexact_exit_never_gets_enter(tmp_path):
    state, calls, code = exercise(tmp_path, bad_exit=True)
    assert code == 1 and 'exact native exit composer' in state['error']
    assert state['actions'][-1] == 'type-native-exit'
    assert 'submit-native-exit' not in state['actions']


def parent_contract(tmp_path):
    tree = ast.parse(SOURCE.with_name('native-tmux-composer295.py').read_text())
    nodes = None
    for node in ast.walk(tree):
        if isinstance(node, (ast.Try, ast.With)):
            for i, statement in enumerate(node.body):
                if isinstance(statement, ast.Assign) and ast.unparse(statement.targets[0]) == "report['onboarding']":
                    nodes = node.body[i:i+2]
                    break
    assert nodes and isinstance(nodes[-1], ast.Assert)
    namespace = {'json': json, 'output': tmp_path / 'evidence', 'report': {}}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), '<actual parent contract>', 'exec'), namespace)


def test_actual_parent_accepts_actual_controller_success_schema(tmp_path):
    state, _, code = exercise(tmp_path)
    assert code == 0
    parent_contract(tmp_path)
    assert state['native_exit_status'] == '0' and state['known_remaining'] == []


def test_actual_parent_refuses_failed_controller_schema(tmp_path):
    exercise(tmp_path, uncleared=True)
    with pytest.raises(AssertionError):
        parent_contract(tmp_path)


@pytest.mark.parametrize('residual', ['multiline', 'before-exit'])
def test_late_probe_residue_never_gets_exit_enter(tmp_path, residual):
    state, _, code = exercise(tmp_path, residual=residual)
    assert code == 1 and 'submit-native-exit' not in state['actions']
    assert 'probe' in state['error']


def test_known_remaining_child_fails_controller_and_parent(tmp_path):
    state, _, code = exercise(tmp_path, leaked=True)
    assert code == 1 and state['known_remaining'][0]['label'] == 'tmux'
    with pytest.raises(AssertionError):
        parent_contract(tmp_path)


def actual_final_assertion(report):
    tree = ast.parse(SOURCE.with_name('native-tmux-composer295.py').read_text())
    nodes = [node for node in ast.walk(tree) if isinstance(node, ast.Assert) and "report['provider_rejections']" in ast.unparse(node)]
    assert len(nodes) == 1
    namespace = {'report': report, 'all_http': report['all_http']}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), '<actual final assertion>', 'exec'), namespace)


def test_corrected_final_assertion_accepts_stored_raw_zero_requests_without_relabel(tmp_path):
    path = SOURCE.with_name('native-tmux-composer295') / 'report.json'
    before = path.read_bytes()
    report = json.loads(before)
    assert report['result'] == 'failed'
    actual_final_assertion(report)
    assert path.read_bytes() == before and report['result'] == 'failed'


@pytest.mark.parametrize('patch', [
    {'provider_rejections': ['unexpected']}, {'provider_requests': 1},
    {'all_http': [{'method': 'POST', 'path': '/v1/messages'}]},
])
def test_actual_final_assertion_refuses_nonzero_observation(patch):
    report = {'provider_rejections': [], 'provider_requests': 0, 'all_http': []}
    report.update(patch)
    with pytest.raises(AssertionError):
        actual_final_assertion(report)


def test_wrong_stored_raw_buffer_never_pastes_or_submits(tmp_path):
    state, calls, code = exercise(tmp_path, corrupt_buffer=True)
    assert code == 1 and 'stored raw frame differs' in state['error']
    assert not any(argv[3] == 'paste-buffer' for argv, _ in calls)
    assert 'submit-native-exit' not in state['actions']


def test_nonexact_cursor_stops_without_exit_enter(tmp_path):
    state, _, code = exercise(tmp_path, wrong_cursor=True)
    assert code == 1 and 'cursor not at exact fixed input end' in state['error']
    assert 'submit-native-exit' not in state['actions']


def test_payload_escape_refused_before_any_tmux_call():
    tree = ast.parse(SOURCE.read_text())
    function = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'frame')
    calls = []
    namespace = {'tmux': lambda *args, **kwargs: calls.append((args, kwargs)), 'state': {}}
    exec(compile(ast.Module(body=[function], type_ignores=[]), '<actual frame>', 'exec'), namespace)
    with pytest.raises(AssertionError, match='unsupported payload controls'):
        namespace['frame']('prefix\x1b[201~suffix', 'invalid')
    assert calls == []
