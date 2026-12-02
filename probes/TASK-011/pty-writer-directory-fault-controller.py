"""Small fixture-only WebSocket client for pinned native UDS metadata probes."""
import base64
import hashlib
import json
import os
import socket
import struct
import time
from pathlib import Path


class NativeRPC:
    def __init__(self, path):
        self.socket = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.socket.settimeout(5)
        self.socket.connect(str(path))
        self.peer = struct.unpack('3i', self.socket.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))
        key = base64.b64encode(os.urandom(16)).decode()
        self.socket.sendall(('GET /rpc HTTP/1.1\r\nHost: localhost\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: ' + key + '\r\nSec-WebSocket-Version: 13\r\n\r\n').encode())
        raw = bytearray()
        while not raw.endswith(b'\r\n\r\n'):
            raw.extend(self.socket.recv(1))
            if len(raw) > 16384:
                raise ValueError('oversized native handshake')
        lines = raw.decode().split('\r\n')
        assert lines[0].split()[1] == '101', lines
        headers = {key.lower(): value for line in lines[1:] if ': ' in line for key, value in [line.split(': ', 1)]}
        expected = base64.b64encode(hashlib.sha1((key + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').encode()).digest()).decode()
        assert headers['sec-websocket-accept'] == expected
        self.sequence = 0

    def send(self, value, opcode=1):
        data = value if isinstance(value, bytes) else json.dumps(value).encode()
        mask = os.urandom(4)
        length = len(data)
        size = bytes([128 | length]) if length < 126 else b'\xfe' + struct.pack('>H', length) if length < 65536 else b'\xff' + struct.pack('>Q', length)
        self.socket.sendall(bytes([128 | opcode]) + size + mask + bytes(value ^ mask[index % 4] for index, value in enumerate(data)))

    def exact(self, count):
        result = bytearray()
        while len(result) < count:
            data = self.socket.recv(count - len(result))
            if not data:
                raise ConnectionError('native socket closed')
            result.extend(data)
        return bytes(result)

    def receive(self):
        content = bytearray()
        while True:
            first, second = self.exact(2)
            assert not second & 128 and not first & 112
            length = second & 127
            if length == 126:
                length = struct.unpack('>H', self.exact(2))[0]
            elif length == 127:
                length = struct.unpack('>Q', self.exact(8))[0]
            assert length <= 8 * 1024**2
            data = self.exact(length)
            opcode = first & 15
            if opcode == 9:
                self.send(data, opcode=10)
                continue
            if opcode == 8:
                raise ConnectionError('native server sent close')
            assert opcode in {0, 1}
            content.extend(data)
            if first & 128:
                return json.loads(content)

    def request(self, method, params):
        self.sequence += 1
        sequence = self.sequence
        self.send({'id': sequence, 'method': method, 'params': params})
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            value = self.receive()
            if value.get('id') == sequence:
                return value
        raise TimeoutError('native RPC request budget')

    def close(self):
        self.socket.close()

"""Linux-only experimental witness. Never product authority; native bytes untouched."""
import fcntl
import hashlib
import os
import stat
import uuid
from contextlib import contextmanager
from pathlib import Path


def process_identity(pid):
    root = Path('/proc') / str(pid)
    value = root.joinpath('stat').read_text().rsplit(')', 1)[1].split()
    return {
        'pid': pid,
        'boot': Path('/proc/sys/kernel/random/boot_id').read_text().strip(),
        'start': value[19],
        'exe_sha256': hashlib.sha256(root.joinpath('exe').read_bytes()).hexdigest(),
    }


@contextmanager
def regular(path):
    descriptor = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    try:
        info = os.fstat(descriptor)
        if not stat.S_ISREG(info.st_mode) or info.st_size != 0:
            raise ValueError('not an empty native lock object')
        yield descriptor, info
    finally:
        os.close(descriptor)


def object_id(info):
    return [info.st_dev, info.st_ino]


@contextmanager
def coordinator(home, expected=None):
    with regular(home / 'thread-writer-locks/.coordination.lock') as (fd, info):
        if expected is not None and object_id(info) != expected:
            raise ValueError('coordinator changed')
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield object_id(info)
        finally:
            fcntl.flock(fd, fcntl.LOCK_UN)


def holders(info):
    key = f'{os.major(info.st_dev):02x}:{os.minor(info.st_dev):02x}:{info.st_ino}'
    rows = []
    for line in Path('/proc/locks').read_text().splitlines():
        parts = line.split()
        if key in parts:
            rows.append(parts)
    return rows


def held_by(info, peer):
    """Require both global kernel lock ownership and the exact peer's matching FD."""
    rows = holders(info)
    matching = [r for r in rows if len(r) == 8 and r[1:5] == ['FLOCK', 'ADVISORY', 'WRITE', str(peer['pid'])] and r[6:] == ['0', 'EOF']]
    if len(rows) != 1 or len(matching) != 1 or process_identity(peer['pid']) != peer:
        return False
    for path in (Path('/proc') / str(peer['pid']) / 'fd').iterdir():
        try:
            if object_id(path.stat()) != object_id(info):
                continue
            lines = (path.parent.parent / 'fdinfo' / path.name).read_text().splitlines()
            if any(line.startswith('lock:') and line.split()[2:] == matching[0][1:] for line in lines):
                return process_identity(peer['pid']) == peer
        except FileNotFoundError:
            continue
    return False


def capture_writer(native_id, peer_pid, label):
    """Explicit configured-operation publication only. Check/inspect never calls this."""
    assert str(uuid.UUID(native_id)) == native_id
    home = Path(os.environ['CODEX_HOME']).resolve(strict=True)
    path = home / 'thread-writer-locks' / (native_id + '.lock')
    peer = process_identity(peer_pid)
    with coordinator(home) as coord:
        with regular(path) as (_, info):
            if not held_by(info, peer):
                raise ValueError('native writer not held by exact peer')
            folder = Path('/evidence/writer-proof')
            folder.mkdir(mode=0o700, exist_ok=True)
            witness = folder / (label + '-' + uuid.uuid4().hex)
            os.link(path, witness, follow_symlinks=False)
            after = path.stat()
            assert (object_id(after), after.st_size, after.st_mode, after.st_mtime_ns) == (object_id(info), 0, info.st_mode, info.st_mtime_ns)
            with regular(witness) as (_, pinned):
                assert object_id(pinned) == object_id(info) and held_by(pinned, peer)
            return {'home': str(home), 'native_id': native_id, 'native_path': str(path), 'coordinator': coord, 'peer': peer, 'object': object_id(info), 'witness': str(witness)}


def inspect_writer(record):
    """Read-only files plus temporary advisory coordinator lock; unknown on ambiguity."""
    try:
        home = Path(record['home'])
        witness = Path(record['witness'])
        if witness.parent != Path('/evidence/writer-proof') or not witness.name:
            raise ValueError('foreign witness path')
        if witness.parent.is_symlink() or witness.parent.stat().st_mode & 0o777 != 0o700:
            raise ValueError('unsafe witness directory')
        if str(uuid.UUID(record['native_id'])) != record['native_id']:
            raise ValueError('invalid native id')
        path = home / 'thread-writer-locks' / (record['native_id'] + '.lock')
        if str(path) != record['native_path']:
            raise ValueError('native path mismatch')
        with coordinator(home, record['coordinator']):
            with regular(witness) as (_, info):
                if object_id(info) != record['object']:
                    raise ValueError('witness object changed')
                try:
                    with regular(path) as (_, current):
                        same = object_id(current) == object_id(info)
                except FileNotFoundError:
                    same = False
                if same:
                    return 'current' if held_by(info, record['peer']) else 'unknown'
                # A pinned, now-unlinked native object cannot be recycled while
                # this witness remains. An unexpected extra link/lock is ambiguous.
                if info.st_nlink == 1 and not holders(info):
                    return 'revoked'
                return 'unknown'
    except (OSError, ValueError, KeyError, TypeError):
        return 'unknown'

def writer_snapshot(native_id, peer_pid=None, label=None):
    result = capture_writer(native_id, peer_pid, label)
    result['device'], result['inode'] = result['object']
    return result

def witness_state(record):
    result = inspect_writer(record)
    return {'writer_lock_held': result == 'current', 'classification': result}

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
                quit_at = time.monotonic()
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
                    quit_at = time.monotonic()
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
    report['old_writer'] = writer_snapshot(native_id, report['before_resume']['peer'][0], 'before-unload')
    report['old_writer_before_unload'] = witness_state(report['old_writer'])
    assert report['old_writer_before_unload']['classification'] == 'current'
    report['negative_proof_checks'] = {}
    import copy
    for key, change in [
        ('wrong_boot', lambda r: r['peer'].__setitem__('boot', 'not-this-boot')),
        ('wrong_birth', lambda r: r['peer'].__setitem__('start', '0')),
        ('wrong_executable', lambda r: r['peer'].__setitem__('exe_sha256', '0' * 64)),
        ('wrong_object', lambda r: r.__setitem__('object', [86, 1])),
        ('wrong_coordinator', lambda r: r.__setitem__('coordinator', [86, 1])),
        ('foreign_witness', lambda r: r.__setitem__('witness', '/tmp/unrelated.lock')),
    ]:
        altered = copy.deepcopy(report['old_writer']); change(altered)
        report['negative_proof_checks'][key] = inspect_writer(altered)
        assert report['negative_proof_checks'][key] == 'unknown'
    symlink = Path('/evidence/writer-proof/symlink-negative')
    symlink.symlink_to(report['old_writer']['witness'])
    altered = copy.deepcopy(report['old_writer']); altered['witness'] = str(symlink)
    report['negative_proof_checks']['symlink_witness'] = inspect_writer(altered)
    assert report['negative_proof_checks']['symlink_witness'] == 'unknown'
    unrelated = Path('/evidence/writer-proof/unrelated-empty'); unrelated.touch(mode=0o600)
    altered['witness'] = str(unrelated)
    report['negative_proof_checks']['replaced_witness'] = inspect_writer(altered)
    assert report['negative_proof_checks']['replaced_witness'] == 'unknown'

    assert report['old_writer_before_unload']['writer_lock_held']

    import errno, stat
    lock_directory = Path(os.environ['CODEX_HOME']) / 'thread-writer-locks'
    original_directory_mode = stat.S_IMODE(lock_directory.stat().st_mode)
    canary = lock_directory / ('.task011-permission-canary-' + uuid.uuid4().hex)
    canary.write_bytes(b'private directory permission control')
    def security(pid):
        fields = dict(line.split(':', 1) for line in (Path('/proc') / str(pid) / 'status').read_text().splitlines() if ':' in line)
        return {key: fields[key].strip() for key in ['Uid', 'Gid', 'CapEff', 'CapPrm', 'CapBnd', 'NoNewPrivs']}
    report['directory_fault'] = {
        'controller': security(os.getpid()),
        'native_peer': security(report['before_resume']['peer'][0]),
        'native_task_ids_before': sorted(int(p.name) for p in (Path('/proc') / str(report['before_resume']['peer'][0]) / 'task').iterdir()),
        'original_mode': oct(original_directory_mode),
        'fault_mode': '0o500',
    }
    for identity in ['controller', 'native_peer']:
        effective = int(report['directory_fault'][identity]['CapEff'], 16)
        assert effective & ((1 << 1) | (1 << 2) | (1 << 3)) == 0
        assert report['directory_fault'][identity]['Uid'].split()[1] == str(os.geteuid())
    lock_directory.chmod(0o500)
    assert stat.S_IMODE(lock_directory.stat().st_mode) == 0o500
    try:
        canary.unlink()
    except OSError as error:
        report['directory_fault']['effective_unlink_denial_errno'] = error.errno
        assert error.errno in {errno.EACCES, errno.EPERM}
    else:
        raise AssertionError('directory fault ineffective: unlink succeeded')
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
        report['old_writer_after_unload'] = witness_state(report['old_writer'])
        report['old_object_after_unload'] = {'path_exists': Path(report['old_writer']['native_path']).exists(), 'kernel_locks': holders(Path(report['old_writer']['witness']).stat()), 'link_count': Path(report['old_writer']['witness']).stat().st_nlink}
        assert not report['old_writer_after_unload']['writer_lock_held']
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
    report['new_writer'] = writer_snapshot(native_id, report['after_resume']['peer'][0], 'after-reload')
    report['new_writer_state'] = witness_state(report['new_writer'])
    assert report['new_writer_state']['writer_lock_held']
    report['old_proof_after_reload'] = witness_state(report['old_writer'])
    report['same_pinned_object_reacquired'] = report['old_writer']['object'] == report['new_writer']['object']
    report['candidate_reports_old_current_after_observed_unload'] = report['old_proof_after_reload']['classification'] == 'current'
    report['directory_fault']['native_task_ids_after'] = sorted(int(p.name) for p in (Path('/proc') / str(report['after_resume']['peer'][0]) / 'task').iterdir())
    report['native_lock_size_after_reload'] = Path(report['old_writer']['native_path']).stat().st_size
    assert report['native_lock_size_after_reload'] == 0

finally:
    if 'original_directory_mode' in globals():
        lock_directory.chmod(original_directory_mode)
        report.setdefault('directory_fault', {})['restored_mode'] = oct(stat.S_IMODE(lock_directory.stat().st_mode))
        assert stat.S_IMODE(lock_directory.stat().st_mode) == original_directory_mode
        canary.unlink(missing_ok=True)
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
