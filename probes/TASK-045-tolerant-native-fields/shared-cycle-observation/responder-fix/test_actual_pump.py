"""Actual corrected pump/Renderer ordinary wire check, no Native process."""
import hashlib
import json
import os
import socket
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[4] / 'works'))
from tests.native.claude.channel_controller import Renderer, View

pytestmark = pytest.mark.unit


def test_query_time_report_reaches_original_input_after_same_chunk_movement():
    chunk = b'\x1b[2J\x1b[HAB\x1b[6n\x1b[10;20HZ'
    with tempfile.TemporaryDirectory(prefix='task045-fixed-dsr-') as home:
        env = {'PATH': os.environ['PATH'], 'HOME': home, 'TERM': 'xterm-256color', 'LANG': 'C.UTF-8'}
        renderer = Renderer(env)
        left, right = socket.socketpair()
        try:
            view = View.__new__(View)
            view.master, view.output, view.answered_dsr, view.status = left.fileno(), bytearray(), 0, 0
            view.renderer = renderer
            right.sendall(chunk)
            view.pump()
            # A second EXISTING pump tick drains a delayed report without another
            # native-output chunk. No delay/query/ACK/new polling loop is added.
            view.pump()
            os.set_blocking(right.fileno(), False)
            reply = os.read(right.fileno(), 256)
            cursor = renderer.cursor()
            out = Path(__file__).parent
            report = {'scope': 'actual corrected pump+Renderer, zero Native',
                      'actual_input_chunk_hex': bytes(view.output).hex(),
                      'reply_hex': reply.hex(), 'answered_dsr': view.answered_dsr,
                      'post_chunk_cursor_zero_based': cursor, 'existing_pump_ticks': 2,
                      'native_output_chunks': 1, 'original_queries': 1, 'extra_queries': 0,
                      'source_sha256': hashlib.sha256((Path(__file__).parents[4] / 'works/tests/native/claude/channel_controller.py').read_bytes()).hexdigest(),
                      'historical_or_hosted_cause': 'UNPROVED'}
            (out / 'actual-pump-result.json').write_text(json.dumps(report, indent=2) + '\n')
            assert bytes(view.output) == chunk
            assert reply == b'\x1b[1;3R' and view.answered_dsr == 1
            assert cursor == (20, 9)
        finally:
            left.close()
            right.close()
            renderer.close()
