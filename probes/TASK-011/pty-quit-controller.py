"""Private PTY for pinned mock-provider native client, with bounded owned cleanup."""
import errno
import fcntl
import json
import os
import pty
import select
import signal
import struct
import sys
import termios
import time
from pathlib import Path

client = sys.argv[1]
report = {}
pid, master = pty.fork()
if pid == 0:
    os.execv(client, [client, '--no-daemon', '--no-alt-screen', 'TASK011_TUI_SYNTHETIC_PROMPT'])
fcntl.ioctl(master, termios.TIOCSWINSZ, struct.pack('HHHH', 40, 120, 0, 0))
transcript = bytearray()
status = None
sent_exit = False
exit_submitted = False
exit_typed_at = None
started = time.monotonic()
try:
    while time.monotonic() - started < 35:
        if sent_exit and not exit_submitted and time.monotonic() - exit_typed_at > .3:
            os.write(master, b'\r')
            exit_submitted = True
        if select.select([master], [], [], .1)[0]:
            try:
                chunk = os.read(master, 65536)
            except OSError as error:
                if error.errno == errno.EIO:
                    break
                raise
            if not chunk:
                break
            transcript.extend(chunk)
            if b'\x1b[6n' in chunk:
                os.write(master, b'\x1b[1;1R')
            if b'TASK011_TUI_FIXED_REPLY' in transcript and b'7501;state=done:app=codex' in chunk and not sent_exit:
                os.write(master, b'/quit')
                exit_typed_at = time.monotonic()
                sent_exit = True
                report['reply_observed'] = True
        waited, status_value = os.waitpid(pid, os.WNOHANG)
        if waited:
            status = status_value
            break
    if status is None:
        waited, status_value = os.waitpid(pid, os.WNOHANG)
        if waited:
            status = status_value
    if status is None and sent_exit:
        for _ in range(20):
            waited, status_value = os.waitpid(pid, os.WNOHANG)
            if waited:
                status = status_value
                break
            time.sleep(.05)
    report['status'] = os.waitstatus_to_exitcode(status) if status is not None else None
    report['sent_exit'] = sent_exit
finally:
    if status is None:
        try:
            os.killpg(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        os.waitpid(pid, 0)
    os.close(master)
    Path('/evidence/tui-output.bin').write_bytes(transcript)
    Path('/evidence/tui-controller.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report))
