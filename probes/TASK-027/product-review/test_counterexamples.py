"""Reviewer-only source counterexamples. No native client."""
import pytest
from git_harness.harnesses.claude import channel_binding, channel_wire


def test_response_partial_write_poisons_subsequent_channel_output():
    writes=[]
    def output(raw, timeout):
        writes.append(raw)
        if len(writes)==2:
            raise BrokenPipeError("synthetic partial ping response")
    wire=channel_wire.Wire(output)
    wire.receive(channel_wire.frame({"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":channel_wire.VERSION,"capabilities":{},"clientInfo":{"name":"fixture","version":"1"}}}),1)
    wire.receive(channel_wire.frame({"jsonrpc":"2.0","method":"notifications/initialized"}),1)
    with pytest.raises(BrokenPipeError):
        wire.receive(channel_wire.frame({"jsonrpc":"2.0","id":2,"method":"ping"}),1)
    try:
        wire.channel("must not follow a partial JSON frame",1)
    except (OSError,ValueError):
        pass
    assert len(writes)==2,"channel output followed a failed response frame"
    assert wire.failed and not wire.ready.is_set()


def test_prompt_after_native_option_terminator_is_not_channel_selection():
    assert not channel_binding.opted_in(["/claude","--",channel_binding.DEVELOPMENT_FLAG+"=server:git-harness"])
