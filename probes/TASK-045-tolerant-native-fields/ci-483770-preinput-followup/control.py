"""Existing mocked transport verifies exact first-safe no-input boundary."""
from tests.conftest import workspace, isolated_environment
from tests.unit.test_tmux import transport, native
from git_harness.delivery import DeliveryStatus


def test_first_safe_refusal_precedes_all_buffer_and_pane_input(workspace, transport):
    tmux, calls = transport
    checked = []
    def verify(expected_input=None):
        checked.append(expected_input)
        return None
    result = tmux.send(native(workspace), 'CONTROLLED_PAYLOAD', 15, verify)
    assert result.status == DeliveryStatus.DEFERRED
    assert result.transport == 'tmux' and result.reason == 'safe foreground pane is unverified'
    assert calls == [] and checked == [None]
