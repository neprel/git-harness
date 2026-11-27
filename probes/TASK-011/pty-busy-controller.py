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
        headers = dict(line.lower().split(': ', 1) for line in lines[1:] if ': ' in line)
        expected = base64.b64encode(hashlib.sha1((key + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').encode()).digest()).decode().lower()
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
queue_sent = False
queue_at = None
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
            if queue_sent and time.monotonic() - queue_at > 15 and not sent_exit:
                report['queue_wake_timeout'] = True
                sent_exit = True
                exit_typed_at = time.monotonic()
                os.write(master, b'/quit')
            if Path('/evidence/busy-provider-entered').exists() and not queue_sent:
                rollouts = list(Path(os.environ['CODEX_HOME']).glob('sessions/**/*.jsonl'))
                assert len(rollouts) == 1
                session_id = json.loads(rollouts[0].read_text().splitlines()[0])['payload']['session_id']
                rpc = NativeRPC(Path(os.environ['CODEX_HOME']) / 'app-server-control/app-server-control.sock')
                try:
                    initialized = rpc.request('initialize', {'clientInfo': {'name': 'task011_fixture', 'version': '0.0.0'}, 'capabilities': {'experimentalApi': True}})
                    rpc.send({'method': 'initialized'})
                    thread_read = rpc.request('thread/read', {'threadId': session_id, 'includeTurns': False})
                    loaded = rpc.request('thread/loaded/list', {})
                    report['api'] = {'initialize': initialized, 'thread_read': thread_read, 'loaded': loaded, 'peer_credentials': rpc.peer}
                    assert thread_read['result']['thread']['id'] == session_id
                    assert thread_read['result']['thread']['status']['type'] == 'active'
                    assert session_id in loaded['result']['data']
                except BaseException:
                    rpc.close()
                    raise
                queued = subprocess.run([client, 'queue', '--thread', session_id, '--message', 'TASK011_IDLE_QUEUE_PROMPT'], capture_output=True, text=True, timeout=10)
                report['queue'] = {'exit': queued.returncode, 'stdout': queued.stdout, 'stderr': queued.stderr, 'session_id': session_id}
                try:
                    pending = rpc.request('thread/queue/list', {'threadId': session_id})
                    still_active = rpc.request('thread/read', {'threadId': session_id, 'includeTurns': False})
                    report['busy_queue'] = {'pending': pending, 'thread_after_queue': still_active}
                    assert still_active['result']['thread']['status']['type'] == 'active'
                    assert len(pending['result']['data']) == 1
                    assert 'TASK011_IDLE_QUEUE_PROMPT' in json.dumps(pending['result']['data'][0]['input'])
                    Path('/evidence/release-busy').write_text('release fixed response')
                finally:
                    rpc.close()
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
