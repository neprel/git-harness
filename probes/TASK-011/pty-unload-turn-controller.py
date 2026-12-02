"""Observe two native views of one saved ID before stopping its shared daemon."""
import errno
import fcntl
import hashlib
import json
import os
import pty
import select
import signal
import struct
import subprocess
import sys
import termios
import time
from pathlib import Path

client = sys.argv[1]
report = {}


def hooks():
    path = Path('/evidence/native-hooks.jsonl')
    return [json.loads(line)['payload'] for line in path.read_text().splitlines()] if path.exists() else []


def view(arguments, name, new_turn):
    pid, master = pty.fork()
    if pid == 0:
        os.execv(client, [client, *arguments])
    fcntl.ioctl(master, termios.TIOCSWINSZ, struct.pack('HHHH', 40, 120, 0, 0))
    transcript = bytearray()
    state = {'pid': pid, 'arguments': arguments}
    status = None
    trust_seen = trust_selected = quit_at = None
    trust_confirmed = quit_sent = False
    started = time.monotonic()
    reply_at = None
    try:
        while time.monotonic() - started < 18:
            now = time.monotonic()
            if trust_seen is not None and trust_selected is None and now - trust_seen > .3:
                os.write(master, b'2')
                trust_selected = now
            if trust_selected is not None and not trust_confirmed and now - trust_selected > .3:
                os.write(master, b'\r')
                trust_confirmed = True
                state['normal_native_fixture_trust'] = True
            if not new_turn and reply_at is not None and now - reply_at > .5 and quit_at is None:
                os.write(master, b'/quit')
                quit_at = now
            if quit_at is not None and not quit_sent and now - quit_at > .3:
                os.write(master, b'\r')
                quit_sent = True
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
                if b'Trust all and continue' in transcript and trust_seen is None:
                    trust_seen = now
                if b'TASK011_TUI_FIXED_REPLY' in transcript and reply_at is None:
                    reply_at = now
                completed = new_turn and b'7501;state=done:app=codex' in chunk
                replayed = not new_turn and reply_at is not None and now - reply_at > .5
                if reply_at is not None and (completed or replayed) and quit_at is None:
                    os.write(master, b'/quit')
                    quit_at = now
            waited, value = os.waitpid(pid, os.WNOHANG)
            if waited:
                status = value
                break
        if status is None:
            for _ in range(20):
                waited, value = os.waitpid(pid, os.WNOHANG)
                if waited:
                    status = value
                    break
                time.sleep(.05)
        state['exit'] = os.waitstatus_to_exitcode(status) if status is not None else None
        state['reply_or_replay_observed'] = reply_at is not None
        state['hooks_after_view'] = hooks()
        return state
    finally:
        if status is None:
            try:
                os.killpg(pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            os.waitpid(pid, 0)
        os.close(master)
        Path(f'/evidence/{name}-output.bin').write_bytes(transcript)
        Path(f'/evidence/{name}-view.json').write_text(json.dumps(state, indent=2) + '\n')


def metadata(native_id):
    rpc = NativeRPC(Path(os.environ['CODEX_HOME']) / 'app-server-control/app-server-control.sock')
    try:
        initialize = rpc.request('initialize', {'clientInfo': {'name': 'task011_resume_fixture', 'version': '0.0.0'}, 'capabilities': {'experimentalApi': True}})
        rpc.send({'method': 'initialized'})
        return {'initialize': initialize, 'peer': rpc.peer, 'thread': rpc.request('thread/read', {'threadId': native_id, 'includeTurns': False}), 'loaded': rpc.request('thread/loaded/list', {})}
    finally:
        rpc.close()


try:
    report['first_view'] = view(['--no-alt-screen', 'TASK011_TUI_SYNTHETIC_PROMPT'], 'first', True)
    assert report['first_view']['exit'] == 0
    rollouts = list(Path(os.environ['CODEX_HOME']).glob('sessions/**/*.jsonl'))
    assert len(rollouts) == 1
    native_id = json.loads(rollouts[0].read_text().splitlines()[0])['payload']['session_id']
    report['before_resume'] = metadata(native_id)
    rpc = NativeRPC(Path(os.environ['CODEX_HOME']) / 'app-server-control/app-server-control.sock')
    try:
        rpc.request('initialize', {'clientInfo': {'name': 'task011_unload_fixture', 'version': '0.0.0'}, 'capabilities': {'experimentalApi': True}})
        rpc.send({'method': 'initialized'})
        archived = rpc.request('thread/archive', {'threadId': native_id})
        after_archive = rpc.request('thread/loaded/list', {})
        unarchived = rpc.request('thread/unarchive', {'threadId': native_id})
        report['unload'] = {'archive': archived, 'loaded_after_archive': after_archive, 'unarchive': unarchived, 'peer': rpc.peer, 'hooks_after_archive': hooks()}
        assert 'result' in archived and 'result' in unarchived
        assert native_id not in after_archive['result']['data']
    finally:
        rpc.close()
    report['second_view'] = view(['resume', native_id, '--no-alt-screen', 'TASK011_AFTER_RESUME'], 'second', True)
    assert report['second_view']['exit'] == 0
    report['after_resume'] = metadata(native_id)
    assert report['after_resume']['thread']['result']['thread']['id'] == native_id
    current_rollouts = list(Path(os.environ['CODEX_HOME']).glob('sessions/**/*.jsonl'))
    assert len(current_rollouts) == 1
    native_records = [json.loads(line) for line in current_rollouts[0].read_text().splitlines()]
    assert sum(record.get('payload', {}).get('type') == 'task_complete' for record in native_records) == 2
    assert 'TASK011_AFTER_RESUME' in json.dumps(native_records)
    assert report['before_resume']['peer'] == report['after_resume']['peer']
finally:
    stopped = subprocess.run([client, 'app-server', 'daemon', 'stop'], capture_output=True, text=True, timeout=10)
    report['daemon_stop'] = {'exit': stopped.returncode, 'stdout': stopped.stdout, 'stderr': stopped.stderr}
    report['hooks_after_stop'] = hooks()
    report['remaining_owned_native'] = []
    expected = hashlib.sha256(Path(client).read_bytes()).hexdigest()
    for path in Path('/proc').iterdir():
        if not path.name.isdigit():
            continue
        try:
            executable = Path(os.readlink(path / 'exe'))
            if executable != Path(client) and not executable.is_relative_to(Path(os.environ['CODEX_HOME']) / 'packages'):
                continue
            assert hashlib.sha256(executable.read_bytes()).hexdigest() == expected
            item = {'pid': int(path.name), 'executable': str(executable), 'argv': (path / 'cmdline').read_bytes().decode().split('\0'), 'start_ticks': (path / 'stat').read_text().rsplit(')', 1)[1].split()[19]}
            descriptor = os.pidfd_open(int(path.name))
            try:
                signal.pidfd_send_signal(descriptor, signal.SIGTERM)
                if not select.select([descriptor], [], [], 2)[0]:
                    signal.pidfd_send_signal(descriptor, signal.SIGKILL)
                    assert select.select([descriptor], [], [], 2)[0]
                item['terminated'] = True
            finally:
                os.close(descriptor)
            report['remaining_owned_native'].append(item)
        except (FileNotFoundError, ProcessLookupError):
            continue
    Path('/evidence/resume-controller.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report))
