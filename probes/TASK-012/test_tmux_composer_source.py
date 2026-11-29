"""Controller policy fakes. No subprocess, tmux or native client is executed."""
import ast
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

SOURCE = Path(__file__).with_name('tmux-composer-controller.py')


def exercise(tmp_path, *, unexpected=False):
    evidence = tmp_path / 'evidence'
    evidence.mkdir()
    clock = [0.0]
    calls = []
    count = [0]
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

    def run(argv, **kwargs):
        calls.append((argv, kwargs.get('input')))
        args = argv[3:]
        if args[0] == 'capture-pane':
            text = screens[min(count[0], len(screens) - 1)]
            count[0] += 1
            return SimpleNamespace(stdout=text)
        if args[0] == 'display-message':
            dead = int(count[0] >= 9)
            return SimpleNamespace(stdout=f'55\t{dead}\t0\t1\t2\t30\t120\t40\t0\n')
        if unexpected and args[0] == 'send-keys' and 'TASK012_UNSENT' in args:
            (evidence / 'unexpected-model').touch()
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
    assert [data for _, data in inputs if data is not None] == ['TASK012_UNSENT_世界\nsecond line']
    assert not any('--version' in argv or '--help' in argv for argv, _ in calls)


def test_first_unexpected_model_request_stops_before_paste_or_exit_submission(tmp_path):
    state, calls, code = exercise(tmp_path, unexpected=True)
    assert code == 1 and state['result'] == 'failed' and state['forced_cleanup']
    assert 'unexpected model POST' in state['error']
    assert not any(argv[3] in {'load-buffer', 'paste-buffer'} for argv, _ in calls)
    assert state['actions'][-1] == 'type-without-submit'
    assert calls[-1][0][3:] == ['kill-server']
