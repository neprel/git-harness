"""One data-only observation of tmux's EXISTING report for the original query."""
import hashlib
import json
import os
import sys
import tempfile
import termios
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[3] / 'works'))
from tests.native.claude.channel_controller import Renderer

pytestmark = pytest.mark.unit
OUT = Path(__file__).parent / 'renderer-dsr-reply'


def test_existing_private_renderer_report_is_the_position_at_original_query():
    OUT.mkdir(exist_ok=True)
    chunk = b'\x1b[2J\x1b[HAB\x1b[6n\x1b[10;20HZ'
    with tempfile.TemporaryDirectory(prefix='task045-private-dsr-home-') as home:
        environment = {'PATH': os.environ['PATH'], 'HOME': home,
                       'LANG': 'C.UTF-8', 'TERM': 'xterm-256color'}
        renderer = Renderer(environment)
        descriptor = None
        saved = None
        try:
            tty = renderer.tmux('display-message', '-p', '-t', 'render', '#{pane_tty}').strip()
            descriptor = os.open(tty, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
            saved = termios.tcgetattr(descriptor)
            assert not saved[1] & termios.OPOST
            assert not saved[3] & (termios.ECHO | termios.ECHONL)
            attrs = termios.tcgetattr(descriptor)
            attrs[3] &= ~termios.ICANON
            attrs[6][termios.VMIN] = 0
            attrs[6][termios.VTIME] = 0
            termios.tcsetattr(descriptor, termios.TCSANOW, attrs)
            renderer.feed(chunk)  # Exactly ONE original query, no extra terminal input.
            frame = renderer.capture()  # Observation, not a fabricated consumed-prefix ACK.
            external_cursor = renderer.cursor()
            try:
                existing_reply = os.read(descriptor, 256)
                read_status = 'available' if existing_reply else 'empty'
            except BlockingIOError:
                existing_reply, read_status = b'', 'not_ready'
            current_attrs = termios.tcgetattr(descriptor)
            assert not current_attrs[1] & termios.OPOST
            assert not current_attrs[3] & (termios.ECHO | termios.ECHONL | termios.ICANON)
            report = {
                'scope': 'ONE private existing Renderer data control, ZERO Native',
                'input_sha256': hashlib.sha256(chunk).hexdigest(),
                'input_hex': chunk.hex(),
                'original_queries': chunk.count(b'\x1b[6n'),
                'extra_queries_or_tty_writes': 0,
                'read_status': read_status,
                'existing_tmux_reply_hex': existing_reply.hex(),
                'expected_query_reply_hex': b'\x1b[1;3R'.hex(),
                'report_matches_position_at_query': existing_reply == b'\x1b[1;3R',
                'external_cursor_zero_based': external_cursor,
                'expected_post_chunk_cursor_zero_based': [20, 9],
                'echo_echonl_opost_protections_kept': True,
                'private_tty_noncanonical_nonblocking': True,
                'sleep_deadline_poll_loop_or_new_emulator': False,
                'native_invocations': 0,
                'historical_phase1_dsr_or_hosted_cause': 'UNPROVED',
                'frame_sha256': hashlib.sha256(frame.encode()).hexdigest(),
            }
            (OUT / 'result.json').write_text(json.dumps(report, indent=2) + '\n')
            (OUT / 'input.bin').write_bytes(chunk)
            (OUT / 'existing-reply.bin').write_bytes(existing_reply)
            (OUT / 'frame.txt').write_text(frame)
            assert existing_reply == b'\x1b[1;3R', 'Report unavailable/wrong; do not invent an ACK'
            assert external_cursor == (20, 9)
        finally:
            if descriptor is not None:
                if saved is not None:
                    termios.tcsetattr(descriptor, termios.TCSANOW, saved)
                os.close(descriptor)
            renderer.close()
