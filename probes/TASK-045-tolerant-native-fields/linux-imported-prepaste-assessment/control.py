"""Read-only existing tmux/composer fixtures; no live pane or input."""
from tests.conftest import workspace, isolated_environment, fake_clock
from tests.unit.test_tmux import transport, native, state
from tests.unit.test_claude_observation import view
from git_harness.delivery import DeliveryStatus
from git_harness.harnesses.base import ProbeResult, Activity
from git_harness.harnesses.claude.composer import match_visible
from git_harness.harnesses.claude.observation import capture_visible


def test_exact_deferred_reason_proves_no_paste_or_enter(workspace, transport):
    tmux, calls = transport
    observations = iter([state(), ProbeResult(None, Activity.UNKNOWN, 'controlled fresh unknown')])
    checked = []
    def verify(expected_input=None):
        checked.append(expected_input)
        return next(observations)
    result = tmux.send(native(workspace), 'CONTROLLED_PAYLOAD', 1, verify)
    assert result.status == DeliveryStatus.DEFERRED
    assert result.reason == 'pane or input state changed' and result.transport == 'tmux'
    commands = [call[1][0] for call in calls]
    assert commands.count('load-buffer') == 1 and commands[-1] == 'delete-buffer'
    assert 'paste-buffer' not in commands and 'send-keys' not in commands
    assert checked == [None, None]


def test_noncomposer_render_difference_is_stricter_than_exact_composer(view):
    first = view.transport.frames[0].splitlines()
    second = first.copy()
    first[0], second[0] = 'CONTROLLED_HEADER_A', 'CONTROLLED_HEADER_B'
    texts = ['\n'.join(first), '\n'.join(second)]
    visible = [match_visible(text, 120, 40, 2, 37) for text in texts]
    assert all(result is not None and result.text == '' for result in visible)
    view.transport.frames = texts
    assert capture_visible(view.request, view.transport) is None
    assert len(view.reads) == 2
    assert [call[0] for call in view.transport.calls] == [
        'display-message', 'capture-pane', 'capture-pane', 'display-message']
