"""One synthetic source-correctness control; no coding client or historical replay."""
import hashlib
import json
import os
import socket
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[3] / 'works'))
from tests.native.claude.channel_controller import Renderer, View

pytestmark = pytest.mark.unit
OUT = Path(__file__).parent / 'dsr-source-control'


def test_original_pump_reports_cursor_at_query_not_after_same_chunk():
    OUT.mkdir(exist_ok=True)
    # Fixed ordinary ANSI semantics, not a new terminal emulator:
    # clear/home, two ASCII cells => query at row1,col3;
    # subsequent explicit CUP10,20 plus Z => final row10,col21.
    chunk = b'\x1b[2J\x1b[HAB\x1b[6n\x1b[10;20HZ'
    expected = b'\x1b[1;3R'
    post_chunk = b'\x1b[10;21R'
    calls = []
    with tempfile.TemporaryDirectory(prefix='task045-dsr-home-') as home:
        environment = {'PATH': os.environ['PATH'], 'HOME': home,
                       'LANG': 'C.UTF-8', 'TERM': 'xterm-256color'}
        renderer = Renderer(environment)
        left, right = socket.socketpair()
        try:
            # Use the actual original pump, bypass only Native-launching __init__.
            view = View.__new__(View)
            view.master, view.output, view.answered_dsr = left.fileno(), bytearray(), 0
            view.status = 0  # No child exists; omit only unrelated waitpid branch.
            view.renderer = renderer
            feed, cursor = renderer.feed, renderer.cursor

            def feed_observed(raw):
                calls.append({'method': 'feed', 'raw_sha256': hashlib.sha256(raw).hexdigest()})
                return feed(raw)

            def cursor_observed():
                result = cursor()
                calls.append({'method': 'cursor', 'position_zero_based': result})
                return result

            renderer.feed, renderer.cursor = feed_observed, cursor_observed
            right.sendall(chunk)
            View.pump(view)
            assert bytes(view.output) == chunk  # The original read saw ONE full chunk.
            assert view.answered_dsr == 1 and chunk.count(b'\x1b[6n') == 1
            os.set_blocking(right.fileno(), False)
            reply = os.read(right.fileno(), 256)
            screen = renderer.capture()
            final_cursor = cursor()
            source = Path(__import__(View.__module__, fromlist=['__file__']).__file__)
            report = {
                'scope': 'ONE synthetic ordinary source-correctness control, ZERO Native',
                'historical_phase1_query_count': 'UNAVAILABLE; this is NOT that stream',
                'historical_or_hosted_cause': 'UNPROVED',
                'source': str(source),
                'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
                'chunk_hex': chunk.hex(),
                'chunk_sha256': hashlib.sha256(chunk).hexdigest(),
                'queries_in_synthetic_chunk': 1,
                'expected_position_at_query_one_based': [1, 3],
                'expected_reply_hex': expected.hex(),
                'post_chunk_position_one_based': [10, 21],
                'post_chunk_reply_hex': post_chunk.hex(),
                'actual_reply_hex': reply.hex(),
                'reply_correct_at_query': reply == expected,
                'reply_equals_post_chunk_cursor': reply == post_chunk,
                'original_pump_calls': calls,
                'final_renderer_cursor_zero_based': final_cursor,
                'native_invocations': 0,
                'extra_wait_deadline_or_delay': False,
                'frame_sha256': hashlib.sha256(screen.encode()).hexdigest(),
            }
            (OUT / 'input.bin').write_bytes(chunk)
            (OUT / 'reply.bin').write_bytes(reply)
            (OUT / 'frame.txt').write_text(screen)
            (OUT / 'result.json').write_text(json.dumps(report, indent=2) + '\n')
            assert [v['method'] for v in calls] == ['feed', 'cursor']
            assert reply == expected, 'Original pump must answer the position AT the query'
        finally:
            left.close()
            right.close()
            renderer.close()
