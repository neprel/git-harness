"""First real pinned Codex launch: confined version then fixed loopback response."""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import shutil
import sys
from pathlib import Path

sys.path.insert(0, '/workspace/works')
from tests.support.native_isolation import enable_loopback, run_audited_client, verify_audit, verify_isolation
from tests.support.offline_provider import offline_provider, Step, Handler
import time
from tests.support.workspace import Workspace

output = Path('/evidence')
output.mkdir()
report = {'audited_root_invocations': 0}
controller = '"""Small fixture-only WebSocket client for pinned native UDS metadata probes."""\nimport base64\nimport hashlib\nimport json\nimport os\nimport socket\nimport struct\nimport time\nfrom pathlib import Path\n\n\nclass NativeRPC:\n    def __init__(self, path):\n        self.socket = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)\n        self.socket.settimeout(5)\n        self.socket.connect(str(path))\n        self.peer = struct.unpack(\'3i\', self.socket.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))\n        key = base64.b64encode(os.urandom(16)).decode()\n        self.socket.sendall((\'GET /rpc HTTP/1.1\\r\\nHost: localhost\\r\\nUpgrade: websocket\\r\\nConnection: Upgrade\\r\\nSec-WebSocket-Key: \' + key + \'\\r\\nSec-WebSocket-Version: 13\\r\\n\\r\\n\').encode())\n        raw = bytearray()\n        while not raw.endswith(b\'\\r\\n\\r\\n\'):\n            raw.extend(self.socket.recv(1))\n            if len(raw) > 16384:\n                raise ValueError(\'oversized native handshake\')\n        lines = raw.decode().split(\'\\r\\n\')\n        assert lines[0].split()[1] == \'101\', lines\n        headers = dict(line.lower().split(\': \', 1) for line in lines[1:] if \': \' in line)\n        expected = base64.b64encode(hashlib.sha1((key + \'258EAFA5-E914-47DA-95CA-C5AB0DC85B11\').encode()).digest()).decode().lower()\n        assert headers[\'sec-websocket-accept\'] == expected\n        self.sequence = 0\n\n    def send(self, value, opcode=1):\n        data = value if isinstance(value, bytes) else json.dumps(value).encode()\n        mask = os.urandom(4)\n        length = len(data)\n        size = bytes([128 | length]) if length < 126 else b\'\\xfe\' + struct.pack(\'>H\', length) if length < 65536 else b\'\\xff\' + struct.pack(\'>Q\', length)\n        self.socket.sendall(bytes([128 | opcode]) + size + mask + bytes(value ^ mask[index % 4] for index, value in enumerate(data)))\n\n    def exact(self, count):\n        result = bytearray()\n        while len(result) < count:\n            data = self.socket.recv(count - len(result))\n            if not data:\n                raise ConnectionError(\'native socket closed\')\n            result.extend(data)\n        return bytes(result)\n\n    def receive(self):\n        content = bytearray()\n        while True:\n            first, second = self.exact(2)\n            assert not second & 128 and not first & 112\n            length = second & 127\n            if length == 126:\n                length = struct.unpack(\'>H\', self.exact(2))[0]\n            elif length == 127:\n                length = struct.unpack(\'>Q\', self.exact(8))[0]\n            assert length <= 8 * 1024**2\n            data = self.exact(length)\n            opcode = first & 15\n            if opcode == 9:\n                self.send(data, opcode=10)\n                continue\n            if opcode == 8:\n                raise ConnectionError(\'native server sent close\')\n            assert opcode in {0, 1}\n            content.extend(data)\n            if first & 128:\n                return json.loads(content)\n\n    def request(self, method, params):\n        self.sequence += 1\n        sequence = self.sequence\n        self.send({\'id\': sequence, \'method\': method, \'params\': params})\n        deadline = time.monotonic() + 5\n        while time.monotonic() < deadline:\n            value = self.receive()\n            if value.get(\'id\') == sequence:\n                return value\n        raise TimeoutError(\'native RPC request budget\')\n\n    def close(self):\n        self.socket.close()\n\n"""Private PTY for pinned mock-provider native client, with bounded owned cleanup."""\nimport errno\nimport hashlib\nimport fcntl\nimport json\nimport os\nimport pty\nimport select\nimport signal\nimport subprocess\nimport struct\nimport sys\nimport termios\nimport time\nfrom pathlib import Path\n\nclient = sys.argv[1]\nreport = {}\npid, master = pty.fork()\nif pid == 0:\n    os.execv(client, [client, \'--no-alt-screen\', \'TASK011_TUI_SYNTHETIC_PROMPT\'])\nfcntl.ioctl(master, termios.TIOCSWINSZ, struct.pack(\'HHHH\', 40, 120, 0, 0))\ntranscript = bytearray()\nstatus = None\nsent_exit = False\nexit_submitted = False\nexit_typed_at = None\nqueue_sent = False\nqueue_at = None\nstarted = time.monotonic()\ntry:\n    while time.monotonic() - started < 35:\n        if sent_exit and not exit_submitted and time.monotonic() - exit_typed_at > .3:\n            os.write(master, b\'\\r\')\n            exit_submitted = True\n        if select.select([master], [], [], .1)[0]:\n            try:\n                chunk = os.read(master, 65536)\n            except OSError as error:\n                if error.errno == errno.EIO:\n                    break\n                raise\n            if not chunk:\n                break\n            transcript.extend(chunk)\n            if b\'\\x1b[6n\' in chunk:\n                os.write(master, b\'\\x1b[1;1R\')\n            if queue_sent and time.monotonic() - queue_at > 15 and not sent_exit:\n                report[\'queue_wake_timeout\'] = True\n                sent_exit = True\n                exit_typed_at = time.monotonic()\n                os.write(master, b\'/quit\')\n            if Path(\'/evidence/busy-provider-entered\').exists() and not queue_sent:\n                rollouts = list(Path(os.environ[\'CODEX_HOME\']).glob(\'sessions/**/*.jsonl\'))\n                assert len(rollouts) == 1\n                session_id = json.loads(rollouts[0].read_text().splitlines()[0])[\'payload\'][\'session_id\']\n                rpc = NativeRPC(Path(os.environ[\'CODEX_HOME\']) / \'app-server-control/app-server-control.sock\')\n                try:\n                    initialized = rpc.request(\'initialize\', {\'clientInfo\': {\'name\': \'task011_fixture\', \'version\': \'0.0.0\'}, \'capabilities\': {\'experimentalApi\': True}})\n                    rpc.send({\'method\': \'initialized\'})\n                    thread_read = rpc.request(\'thread/read\', {\'threadId\': session_id, \'includeTurns\': False})\n                    loaded = rpc.request(\'thread/loaded/list\', {})\n                    report[\'api\'] = {\'initialize\': initialized, \'thread_read\': thread_read, \'loaded\': loaded, \'peer_credentials\': rpc.peer}\n                    assert thread_read[\'result\'][\'thread\'][\'id\'] == session_id\n                    assert thread_read[\'result\'][\'thread\'][\'status\'][\'type\'] == \'active\'\n                    assert session_id in loaded[\'result\'][\'data\']\n                except BaseException:\n                    rpc.close()\n                    raise\n                queued = subprocess.run([client, \'queue\', \'--thread\', session_id, \'--message\', \'TASK011_IDLE_QUEUE_PROMPT\'], capture_output=True, text=True, timeout=10)\n                report[\'queue\'] = {\'exit\': queued.returncode, \'stdout\': queued.stdout, \'stderr\': queued.stderr, \'session_id\': session_id}\n                try:\n                    pending = rpc.request(\'thread/queue/list\', {\'threadId\': session_id})\n                    still_active = rpc.request(\'thread/read\', {\'threadId\': session_id, \'includeTurns\': False})\n                    report[\'busy_queue\'] = {\'pending\': pending, \'thread_after_queue\': still_active}\n                    assert still_active[\'result\'][\'thread\'][\'status\'][\'type\'] == \'active\'\n                    assert len(pending[\'result\'][\'data\']) == 1\n                    assert \'TASK011_IDLE_QUEUE_PROMPT\' in json.dumps(pending[\'result\'][\'data\'][0][\'input\'])\n                    Path(\'/evidence/release-busy\').write_text(\'release fixed response\')\n                finally:\n                    rpc.close()\n                queue_sent = True\n                queue_at = time.monotonic()\n            if queue_sent and b\'SYNTHETIC_FIXED_REPLY\' in transcript and b\'7501;state=done:app=codex\' in chunk and not sent_exit:\n                os.write(master, b\'/quit\')\n                exit_typed_at = time.monotonic()\n                sent_exit = True\n                report[\'reply_observed\'] = True\n        waited, status_value = os.waitpid(pid, os.WNOHANG)\n        if waited:\n            status = status_value\n            break\n    if status is None:\n        waited, status_value = os.waitpid(pid, os.WNOHANG)\n        if waited:\n            status = status_value\n    if status is None and sent_exit:\n        for _ in range(20):\n            waited, status_value = os.waitpid(pid, os.WNOHANG)\n            if waited:\n                status = status_value\n                break\n            time.sleep(.05)\n    report[\'status\'] = os.waitstatus_to_exitcode(status) if status is not None else None\n    report[\'sent_exit\'] = sent_exit\nfinally:\n    if status is None:\n        try:\n            os.killpg(pid, signal.SIGKILL)\n        except ProcessLookupError:\n            pass\n        os.waitpid(pid, 0)\n    stopped = subprocess.run([client, \'app-server\', \'daemon\', \'stop\'], capture_output=True, text=True, timeout=10)\n    report[\'daemon_stop\'] = {\'exit\': stopped.returncode, \'stdout\': stopped.stdout, \'stderr\': stopped.stderr}\n    report[\'remaining_owned_native\'] = []\n    executable_hash = hashlib.sha256(Path(client).read_bytes()).hexdigest()\n    for candidate in Path(\'/proc\').iterdir():\n        if not candidate.name.isdigit() or int(candidate.name) == os.getpid():\n            continue\n        try:\n            executable = Path(os.readlink(candidate / \'exe\'))\n            if executable != Path(client) and not executable.is_relative_to(Path(os.environ[\'CODEX_HOME\']) / \'packages\'):\n                continue\n            if hashlib.sha256(executable.read_bytes()).hexdigest() != executable_hash:\n                raise RuntimeError(\'unexpected private native executable identity\')\n            identity = {\'pid\': int(candidate.name), \'executable\': str(executable), \'argv\': (candidate / \'cmdline\').read_bytes().decode().split(\'\\0\'), \'start_ticks\': (candidate / \'stat\').read_text().rsplit(\')\', 1)[1].split()[19]}\n            descriptor = os.pidfd_open(int(candidate.name))\n            try:\n                signal.pidfd_send_signal(descriptor, signal.SIGTERM)\n                if not select.select([descriptor], [], [], 2)[0]:\n                    signal.pidfd_send_signal(descriptor, signal.SIGKILL)\n                    assert select.select([descriptor], [], [], 2)[0]\n                identity[\'terminated\'] = True\n            finally:\n                os.close(descriptor)\n            report[\'remaining_owned_native\'].append(identity)\n        except (FileNotFoundError, ProcessLookupError):\n            continue\n    os.close(master)\n    Path(\'/evidence/tui-output.bin\').write_bytes(transcript)\n    Path(\'/evidence/tui-controller.json\').write_text(json.dumps(report, indent=2) + \'\\n\')\nprint(json.dumps(report))\n'
Path('/tmp/pty-controller.py').write_text(controller)
try:
    enable_loopback()
    report['isolation'] = verify_isolation()
    manifest = json.loads(Path('/opt/native/manifest.json').read_text())
    client = manifest['clients']['codex']['executable']
    root = Path('/tmp/first-codex')
    root.mkdir()
    workspace = Workspace(root)
    environment = workspace.environment
    environment['PATH'] = manifest['node']['directory'] + '/bin:/usr/local/bin:/usr/bin:/bin'
    environment['FIXTURE_API_KEY'] = 'local-dummy'
    environment['TERM'] = 'xterm-256color'
    report['audit_control'] = verify_audit(environment=environment, cwd=workspace.work, strace='/usr/bin/strace')
    def invoke(name, argv):
        report['audited_root_invocations'] += 1
        result = run_audited_client(([sys.executable, '/tmp/pty-controller.py', client] if name == 'exec' else [client, *argv]), environment=environment, cwd=workspace.work, trace=output / (name + '.trace'), strace='/usr/bin/strace', timeout=55)
        (output / (name + '.stdout')).write_bytes(result.stdout)
        (output / (name + '.stderr')).write_bytes(result.stderr)
        report[name] = {'exit': result.returncode}
        return result
    version = invoke('version', ['--version'])
    assert version.returncode == 0 and version.stdout.strip() == b'codex-cli 0.165.0', version.stdout
    proxy_requests = []
    class RejectProxy(BaseHTTPRequestHandler):
        def log_message(self, *args): pass
        def do_CONNECT(self):
            proxy_requests.append({'method': 'CONNECT', 'destination': self.path, 'action': 'rejected_without_tunnel'})
            self.send_error(503, 'offline fixture: no upstream route')
    proxy = ThreadingHTTPServer(('127.0.0.1', 0), RejectProxy)
    proxy_thread = threading.Thread(target=proxy.serve_forever, daemon=True)
    proxy_thread.start()
    environment['HTTPS_PROXY'] = f'http://127.0.0.1:{proxy.server_port}'
    environment['HTTP_PROXY'] = environment['HTTPS_PROXY']
    environment['NO_PROXY'] = '127.0.0.1,localhost,::1'
    original_responses = Handler._responses
    def controlled_response(handler, request, step, sequence):
        text = json.dumps(request.get('input'))
        entered = output / 'busy-provider-entered'
        if 'TASK011_TUI_SYNTHETIC_PROMPT' in text and 'Generate a concise' not in text and not entered.exists():
            entered.write_text('model request is held by loopback fixture')
            deadline = time.monotonic() + 8
            while not (output / 'release-busy').exists() and time.monotonic() < deadline:
                time.sleep(.01)
            assert (output / 'release-busy').exists(), 'controller did not verify and release busy queue'
        return original_responses(handler, request, step, sequence)
    Handler._responses = controlled_response
    with offline_provider(steps=(Step(text='TASK011_TUI_FIXED_REPLY'),)) as provider:
        config = Path(environment['CODEX_HOME']) / 'config.toml'
        config.write_text('model = "fixture-model"\nmodel_provider = "fixture"\n'
            'check_for_update_on_startup = false\n'
            '[analytics]\nenabled = false\n[feedback]\nenabled = false\n'
            '[otel]\nexporter = "none"\ntrace_exporter = "none"\nmetrics_exporter = "none"\n'
            '[features]\nremote_models = false\nplugins = false\nremote_plugin = false\nrecommended_plugins = false\n'
            '[model_providers.fixture]\nname = "TASK011 loopback"\n'
            f'base_url = "{provider.url}/v1"\nenv_key = "FIXTURE_API_KEY"\n'
            'wire_api = "responses"\nrequires_openai_auth = false\n')
        result = invoke('exec', ['exec', '--skip-git-repo-check', '--json', 'TASK011_FIRST_SYNTHETIC_PROMPT'])
        (output / 'provider-requests.json').write_text(json.dumps(provider.requests, indent=2) + '\n')
        report['provider_rejections'] = provider.rejections
        report['provider_requests'] = len(provider.requests)
        provider.assert_clean()
        assert result.returncode == 0
        controller_result = json.loads((output / 'tui-controller.json').read_text())
        assert controller_result.get('reply_observed') and controller_result.get('status') == 0, controller_result
        assert len(provider.requests) >= 3
        assert any('TASK011_IDLE_QUEUE_PROMPT' in json.dumps(body.get('input')) for _, body in provider.requests)
        assert controller_result['queue']['exit'] == 0
        assert not controller_result.get('queue_wake_timeout')
        assert controller_result['daemon_stop']['exit'] == 0
        assert 'Generate a concise' in json.dumps(provider.requests[1][1]['input'])
    report['proxy_requests'] = proxy_requests
    proxy.shutdown()
    proxy.server_close()
    proxy_thread.join(3)
    assert not proxy_thread.is_alive()
    assert proxy_requests and all(item['destination'] == 'raw.githubusercontent.com:443' for item in proxy_requests), proxy_requests
    codex_home = Path(environment['CODEX_HOME'])
    rollouts = list(codex_home.glob('sessions/**/*.jsonl'))
    report['rollouts'] = [str(path.relative_to(codex_home)) for path in rollouts]
    for number, path in enumerate(rollouts):
        shutil.copyfile(path, output / f'rollout-{number}.jsonl')
    assert rollouts
    records = [json.loads(line) for line in rollouts[0].read_text().splitlines()]
    report['completed_turns'] = sum(record.get('payload', {}).get('type') == 'task_complete' for record in records)
    assert report['completed_turns'] == 2
    assert any(record.get('payload', {}).get('item', {}).get('type') == 'UserMessage' and 'TASK011_IDLE_QUEUE_PROMPT' in json.dumps(record['payload']['item']) for record in records)
    report['result'] = 'passed'
except Exception as error:
    report['result'] = 'failed'
    report['error'] = repr(error)
finally:
    if 'proxy_requests' in globals():
        (output / 'proxy-requests.json').write_text(json.dumps(proxy_requests, indent=2) + '\n')
    (output / 'report.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
raise SystemExit(0 if report['result'] == 'passed' else 1)
