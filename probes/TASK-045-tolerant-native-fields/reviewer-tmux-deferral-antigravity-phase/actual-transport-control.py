"""Real product tmux send with existing command standin and actual fixture helper."""
import json
import subprocess
from pathlib import Path

import pytest

from tests.conftest import workspace, isolated_environment, fake_clock
from tests.unit.test_tmux import transport, state
from tests.unit.test_claude_message_capture import positive_message
from git_harness.delivery import DeliveryStatus
from git_harness.harnesses.base import ProbeResult, Activity


@pytest.mark.parametrize('postpaste', [False, True])
def test_actual_transport_and_fixture_no_uncertain_resend(positive_message, transport, monkeypatch, postpaste):
    f = positive_message
    tmux, commands = transport
    original = tmux._run
    socket, pane = f.native.endpoints['tmux_socket'], f.native.endpoints['tmux_pane_id']

    def run(sock, args, timeout, data=None, environment=None):
        raw = original(sock, args, timeout, data, environment)
        if args[0] == 'display-message':
            return f'{pane}\t101\t0\t0\t0\t/dev/tty-test\t{socket}\n'
        return raw

    monkeypatch.setattr(tmux, '_run', run)
    cli_calls, results, expected_inputs = [], [], []

    def cli(*args):
        cli_calls.append(args)
        sequence = ([state(), state(), ProbeResult(None, Activity.UNKNOWN, 'controlled postpaste')]
                    if postpaste else
                    [state(), ProbeResult(None, Activity.UNKNOWN, 'controlled prepaste')]
                    if len(cli_calls) == 1 else [state(), state(), state()])
        observations = iter(sequence)

        def verify(expected=None):
            expected_inputs.append(expected)
            return next(observations)

        result = tmux.send(f.native, args[1], 15, verify)
        code = 0 if result.status == DeliveryStatus.ACCEPTED else 3 if result.status == DeliveryStatus.DEFERRED else 5
        response = subprocess.CompletedProcess([], code, 'tmux accepted' if code == 0 else '',
            '' if code == 0 else f'{result.status.value}: {f.case.target.path} via {result.transport}: {result.reason}\n')
        f.case.state['cli'].append(dict(argv=args, exit=code, stdout=response.stdout, stderr=response.stderr))
        results.append(result.status.value)
        if code:
            raise RuntimeError('actual common CLI result differs')
        return response

    f.case.cli = cli
    if postpaste:
        with pytest.raises(RuntimeError):
            f.case.message_when_ready(f.native, 'PAYLOAD')
    else:
        assert f.case.message_when_ready(f.native, 'PAYLOAD').returncode == 0
    operations = [args[0] for _, args, _ in commands]
    assert len(cli_calls) == (1 if postpaste else 2)
    assert operations.count('paste-buffer') == 1
    assert operations.count('send-keys') == (0 if postpaste else 1)
    assert operations.count('load-buffer') == operations.count('delete-buffer') == len(cli_calls)
    assert expected_inputs == ([None, None, 'PAYLOAD'] if postpaste else [None, None, None, None, 'PAYLOAD'])
    Path(__file__).with_name('postpaste.json' if postpaste else 'prepaste.json').write_text(json.dumps(
        {'postpaste_uncertain': postpaste, 'cli_invocations': len(cli_calls), 'results': results,
         'operations': operations, 'expected_input_checks': expected_inputs, 'native': 0,
         'actual_fixture_helper_and_product_transport': True}, indent=2) + '\n')
