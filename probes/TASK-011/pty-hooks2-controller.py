"""Private PTY for pinned mock-provider native client, with bounded owned cleanup."""
import errno
import hashlib
import fcntl
import json
import os
import pty
import select
import signal
import subprocess
import struct
import sys
import termios
import time
from pathlib import Path

client = sys.argv[1]
report = {}
pid, master = pty.fork()
if pid == 0:
    os.execv(client, [client, '--no-alt-screen', 'TASK011_TUI_SYNTHETIC_PROMPT'])
fcntl.ioctl(master, termios.TIOCSWINSZ, struct.pack('HHHH', 40, 120, 0, 0))
transcript = bytearray()
status = None
sent_exit = False
exit_submitted = False
exit_typed_at = None
trust_seen_at = None
trust_selected_at = None
trust_confirmed = False
queue_sent = False
queue_at = None
started = time.monotonic()
try:
    while time.monotonic() - started < 35:
        if trust_seen_at is not None and trust_selected_at is None and time.monotonic() - trust_seen_at > .3:
            os.write(master, b'2')
            trust_selected_at = time.monotonic()
        if trust_selected_at is not None and not trust_confirmed and time.monotonic() - trust_selected_at > .3:
            os.write(master, b'\r')
            trust_confirmed = True
            report['fixture_hook_trust_via_native_ui'] = True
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
            if b'Trust all and continue' in transcript and trust_seen_at is None:
                trust_seen_at = time.monotonic()
            if b'\x1b[6n' in chunk:
                os.write(master, b'\x1b[1;1R')
            if queue_sent and time.monotonic() - queue_at > 15 and not sent_exit:
                report['queue_wake_timeout'] = True
                sent_exit = True
                exit_typed_at = time.monotonic()
                os.write(master, b'/quit')
            if b'TASK011_TUI_FIXED_REPLY' in transcript and b'7501;state=done:app=codex' in chunk and not queue_sent:
                rollouts = list(Path(os.environ['CODEX_HOME']).glob('sessions/**/*.jsonl'))
                assert len(rollouts) == 1
                session_id = json.loads(rollouts[0].read_text().splitlines()[0])['payload']['session_id']
                queued = subprocess.run([client, 'queue', '--thread', session_id, '--message', 'TASK011_IDLE_QUEUE_PROMPT'], capture_output=True, text=True, timeout=10)
                report['queue'] = {'exit': queued.returncode, 'stdout': queued.stdout, 'stderr': queued.stderr, 'session_id': session_id}
                queue_sent = True
                queue_at = time.monotonic()
            if queue_sent and b'SYNTHETIC_FIXED_REPLY' in transcript and b'7501;state=done:app=codex' in chunk and not sent_exit:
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
    stopped = subprocess.run([client, 'app-server', 'daemon', 'stop'], capture_output=True, text=True, timeout=10)
    report['daemon_stop'] = {'exit': stopped.returncode, 'stdout': stopped.stdout, 'stderr': stopped.stderr}
    report['remaining_owned_native'] = []
    executable_hash = hashlib.sha256(Path(client).read_bytes()).hexdigest()
    for candidate in Path('/proc').iterdir():
        if not candidate.name.isdigit() or int(candidate.name) == os.getpid():
            continue
        try:
            executable = Path(os.readlink(candidate / 'exe'))
            if executable != Path(client) and not executable.is_relative_to(Path(os.environ['CODEX_HOME']) / 'packages'):
                continue
            if hashlib.sha256(executable.read_bytes()).hexdigest() != executable_hash:
                raise RuntimeError('unexpected private native executable identity')
            identity = {'pid': int(candidate.name), 'executable': str(executable), 'argv': (candidate / 'cmdline').read_bytes().decode().split('\0'), 'start_ticks': (candidate / 'stat').read_text().rsplit(')', 1)[1].split()[19]}
            descriptor = os.pidfd_open(int(candidate.name))
            try:
                signal.pidfd_send_signal(descriptor, signal.SIGTERM)
                if not select.select([descriptor], [], [], 2)[0]:
                    signal.pidfd_send_signal(descriptor, signal.SIGKILL)
                    assert select.select([descriptor], [], [], 2)[0]
                identity['terminated'] = True
            finally:
                os.close(descriptor)
            report['remaining_owned_native'].append(identity)
        except (FileNotFoundError, ProcessLookupError):
            continue
    os.close(master)
    Path('/evidence/tui-output.bin').write_bytes(transcript)
    Path('/evidence/tui-controller.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report))
