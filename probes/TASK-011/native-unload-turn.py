"""First real pinned Codex launch: confined version then fixed loopback response."""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import shutil
import sys
from pathlib import Path

sys.path.insert(0, '/workspace/works')
from tests.support.native_isolation import enable_loopback, run_audited_client, verify_audit, verify_isolation
from tests.support.offline_provider import offline_provider, Step
from tests.support.workspace import Workspace

output = Path('/evidence')
output.mkdir()
report = {'audited_root_invocations': 0}
controller = '"""Small fixture-only WebSocket client for pinned native UDS metadata probes."""\nimport base64\nimport hashlib\nimport json\nimport os\nimport socket\nimport struct\nimport time\nfrom pathlib import Path\n\n\nclass NativeRPC:\n    def __init__(self, path):\n        self.socket = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)\n        self.socket.settimeout(5)\n        self.socket.connect(str(path))\n        self.peer = struct.unpack(\'3i\', self.socket.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, 12))\n        key = base64.b64encode(os.urandom(16)).decode()\n        self.socket.sendall((\'GET /rpc HTTP/1.1\\r\\nHost: localhost\\r\\nUpgrade: websocket\\r\\nConnection: Upgrade\\r\\nSec-WebSocket-Key: \' + key + \'\\r\\nSec-WebSocket-Version: 13\\r\\n\\r\\n\').encode())\n        raw = bytearray()\n        while not raw.endswith(b\'\\r\\n\\r\\n\'):\n            raw.extend(self.socket.recv(1))\n            if len(raw) > 16384:\n                raise ValueError(\'oversized native handshake\')\n        lines = raw.decode().split(\'\\r\\n\')\n        assert lines[0].split()[1] == \'101\', lines\n        headers = dict(line.lower().split(\': \', 1) for line in lines[1:] if \': \' in line)\n        expected = base64.b64encode(hashlib.sha1((key + \'258EAFA5-E914-47DA-95CA-C5AB0DC85B11\').encode()).digest()).decode().lower()\n        assert headers[\'sec-websocket-accept\'] == expected\n        self.sequence = 0\n\n    def send(self, value, opcode=1):\n        data = value if isinstance(value, bytes) else json.dumps(value).encode()\n        mask = os.urandom(4)\n        length = len(data)\n        size = bytes([128 | length]) if length < 126 else b\'\\xfe\' + struct.pack(\'>H\', length) if length < 65536 else b\'\\xff\' + struct.pack(\'>Q\', length)\n        self.socket.sendall(bytes([128 | opcode]) + size + mask + bytes(value ^ mask[index % 4] for index, value in enumerate(data)))\n\n    def exact(self, count):\n        result = bytearray()\n        while len(result) < count:\n            data = self.socket.recv(count - len(result))\n            if not data:\n                raise ConnectionError(\'native socket closed\')\n            result.extend(data)\n        return bytes(result)\n\n    def receive(self):\n        content = bytearray()\n        while True:\n            first, second = self.exact(2)\n            assert not second & 128 and not first & 112\n            length = second & 127\n            if length == 126:\n                length = struct.unpack(\'>H\', self.exact(2))[0]\n            elif length == 127:\n                length = struct.unpack(\'>Q\', self.exact(8))[0]\n            assert length <= 8 * 1024**2\n            data = self.exact(length)\n            opcode = first & 15\n            if opcode == 9:\n                self.send(data, opcode=10)\n                continue\n            if opcode == 8:\n                raise ConnectionError(\'native server sent close\')\n            assert opcode in {0, 1}\n            content.extend(data)\n            if first & 128:\n                return json.loads(content)\n\n    def request(self, method, params):\n        self.sequence += 1\n        sequence = self.sequence\n        self.send({\'id\': sequence, \'method\': method, \'params\': params})\n        deadline = time.monotonic() + 5\n        while time.monotonic() < deadline:\n            value = self.receive()\n            if value.get(\'id\') == sequence:\n                return value\n        raise TimeoutError(\'native RPC request budget\')\n\n    def close(self):\n        self.socket.close()\n\n"""Observe two native views of one saved ID before stopping its shared daemon."""\nimport errno\nimport fcntl\nimport hashlib\nimport json\nimport os\nimport pty\nimport select\nimport signal\nimport struct\nimport subprocess\nimport sys\nimport termios\nimport time\nfrom pathlib import Path\n\nclient = sys.argv[1]\nreport = {}\n\n\ndef hooks():\n    path = Path(\'/evidence/native-hooks.jsonl\')\n    return [json.loads(line)[\'payload\'] for line in path.read_text().splitlines()] if path.exists() else []\n\n\ndef view(arguments, name, new_turn):\n    pid, master = pty.fork()\n    if pid == 0:\n        os.execv(client, [client, *arguments])\n    fcntl.ioctl(master, termios.TIOCSWINSZ, struct.pack(\'HHHH\', 40, 120, 0, 0))\n    transcript = bytearray()\n    state = {\'pid\': pid, \'arguments\': arguments}\n    status = None\n    trust_seen = trust_selected = quit_at = None\n    trust_confirmed = quit_sent = False\n    started = time.monotonic()\n    reply_at = None\n    try:\n        while time.monotonic() - started < 18:\n            now = time.monotonic()\n            if trust_seen is not None and trust_selected is None and now - trust_seen > .3:\n                os.write(master, b\'2\')\n                trust_selected = now\n            if trust_selected is not None and not trust_confirmed and now - trust_selected > .3:\n                os.write(master, b\'\\r\')\n                trust_confirmed = True\n                state[\'normal_native_fixture_trust\'] = True\n            if not new_turn and reply_at is not None and now - reply_at > .5 and quit_at is None:\n                os.write(master, b\'/quit\')\n                quit_at = now\n            if quit_at is not None and not quit_sent and now - quit_at > .3:\n                os.write(master, b\'\\r\')\n                quit_sent = True\n            if select.select([master], [], [], .1)[0]:\n                try:\n                    chunk = os.read(master, 65536)\n                except OSError as error:\n                    if error.errno == errno.EIO:\n                        break\n                    raise\n                if not chunk:\n                    break\n                transcript.extend(chunk)\n                if b\'\\x1b[6n\' in chunk:\n                    os.write(master, b\'\\x1b[1;1R\')\n                if b\'Trust all and continue\' in transcript and trust_seen is None:\n                    trust_seen = now\n                if b\'TASK011_TUI_FIXED_REPLY\' in transcript and reply_at is None:\n                    reply_at = now\n                completed = new_turn and b\'7501;state=done:app=codex\' in chunk\n                replayed = not new_turn and reply_at is not None and now - reply_at > .5\n                if reply_at is not None and (completed or replayed) and quit_at is None:\n                    os.write(master, b\'/quit\')\n                    quit_at = now\n            waited, value = os.waitpid(pid, os.WNOHANG)\n            if waited:\n                status = value\n                break\n        if status is None:\n            for _ in range(20):\n                waited, value = os.waitpid(pid, os.WNOHANG)\n                if waited:\n                    status = value\n                    break\n                time.sleep(.05)\n        state[\'exit\'] = os.waitstatus_to_exitcode(status) if status is not None else None\n        state[\'reply_or_replay_observed\'] = reply_at is not None\n        state[\'hooks_after_view\'] = hooks()\n        return state\n    finally:\n        if status is None:\n            try:\n                os.killpg(pid, signal.SIGKILL)\n            except ProcessLookupError:\n                pass\n            os.waitpid(pid, 0)\n        os.close(master)\n        Path(f\'/evidence/{name}-output.bin\').write_bytes(transcript)\n        Path(f\'/evidence/{name}-view.json\').write_text(json.dumps(state, indent=2) + \'\\n\')\n\n\ndef metadata(native_id):\n    rpc = NativeRPC(Path(os.environ[\'CODEX_HOME\']) / \'app-server-control/app-server-control.sock\')\n    try:\n        initialize = rpc.request(\'initialize\', {\'clientInfo\': {\'name\': \'task011_resume_fixture\', \'version\': \'0.0.0\'}, \'capabilities\': {\'experimentalApi\': True}})\n        rpc.send({\'method\': \'initialized\'})\n        return {\'initialize\': initialize, \'peer\': rpc.peer, \'thread\': rpc.request(\'thread/read\', {\'threadId\': native_id, \'includeTurns\': False}), \'loaded\': rpc.request(\'thread/loaded/list\', {})}\n    finally:\n        rpc.close()\n\n\ntry:\n    report[\'first_view\'] = view([\'--no-alt-screen\', \'TASK011_TUI_SYNTHETIC_PROMPT\'], \'first\', True)\n    assert report[\'first_view\'][\'exit\'] == 0\n    rollouts = list(Path(os.environ[\'CODEX_HOME\']).glob(\'sessions/**/*.jsonl\'))\n    assert len(rollouts) == 1\n    native_id = json.loads(rollouts[0].read_text().splitlines()[0])[\'payload\'][\'session_id\']\n    report[\'before_resume\'] = metadata(native_id)\n    rpc = NativeRPC(Path(os.environ[\'CODEX_HOME\']) / \'app-server-control/app-server-control.sock\')\n    try:\n        rpc.request(\'initialize\', {\'clientInfo\': {\'name\': \'task011_unload_fixture\', \'version\': \'0.0.0\'}, \'capabilities\': {\'experimentalApi\': True}})\n        rpc.send({\'method\': \'initialized\'})\n        archived = rpc.request(\'thread/archive\', {\'threadId\': native_id})\n        after_archive = rpc.request(\'thread/loaded/list\', {})\n        unarchived = rpc.request(\'thread/unarchive\', {\'threadId\': native_id})\n        report[\'unload\'] = {\'archive\': archived, \'loaded_after_archive\': after_archive, \'unarchive\': unarchived, \'peer\': rpc.peer, \'hooks_after_archive\': hooks()}\n        assert \'result\' in archived and \'result\' in unarchived\n        assert native_id not in after_archive[\'result\'][\'data\']\n    finally:\n        rpc.close()\n    report[\'second_view\'] = view([\'resume\', native_id, \'--no-alt-screen\', \'TASK011_AFTER_RESUME\'], \'second\', True)\n    assert report[\'second_view\'][\'exit\'] == 0\n    report[\'after_resume\'] = metadata(native_id)\n    assert report[\'after_resume\'][\'thread\'][\'result\'][\'thread\'][\'id\'] == native_id\n    current_rollouts = list(Path(os.environ[\'CODEX_HOME\']).glob(\'sessions/**/*.jsonl\'))\n    assert len(current_rollouts) == 1\n    native_records = [json.loads(line) for line in current_rollouts[0].read_text().splitlines()]\n    assert sum(record.get(\'payload\', {}).get(\'type\') == \'task_complete\' for record in native_records) == 2\n    assert \'TASK011_AFTER_RESUME\' in json.dumps(native_records)\n    assert report[\'before_resume\'][\'peer\'] == report[\'after_resume\'][\'peer\']\nfinally:\n    stopped = subprocess.run([client, \'app-server\', \'daemon\', \'stop\'], capture_output=True, text=True, timeout=10)\n    report[\'daemon_stop\'] = {\'exit\': stopped.returncode, \'stdout\': stopped.stdout, \'stderr\': stopped.stderr}\n    report[\'hooks_after_stop\'] = hooks()\n    report[\'remaining_owned_native\'] = []\n    expected = hashlib.sha256(Path(client).read_bytes()).hexdigest()\n    for path in Path(\'/proc\').iterdir():\n        if not path.name.isdigit():\n            continue\n        try:\n            executable = Path(os.readlink(path / \'exe\'))\n            if executable != Path(client) and not executable.is_relative_to(Path(os.environ[\'CODEX_HOME\']) / \'packages\'):\n                continue\n            assert hashlib.sha256(executable.read_bytes()).hexdigest() == expected\n            item = {\'pid\': int(path.name), \'executable\': str(executable), \'argv\': (path / \'cmdline\').read_bytes().decode().split(\'\\0\'), \'start_ticks\': (path / \'stat\').read_text().rsplit(\')\', 1)[1].split()[19]}\n            descriptor = os.pidfd_open(int(path.name))\n            try:\n                signal.pidfd_send_signal(descriptor, signal.SIGTERM)\n                if not select.select([descriptor], [], [], 2)[0]:\n                    signal.pidfd_send_signal(descriptor, signal.SIGKILL)\n                    assert select.select([descriptor], [], [], 2)[0]\n                item[\'terminated\'] = True\n            finally:\n                os.close(descriptor)\n            report[\'remaining_owned_native\'].append(item)\n        except (FileNotFoundError, ProcessLookupError):\n            continue\n    Path(\'/evidence/resume-controller.json\').write_text(json.dumps(report, indent=2) + \'\\n\')\nprint(json.dumps(report))\n'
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
    with offline_provider(steps=(Step(text='TASK011_TUI_FIXED_REPLY'),)) as provider:
        config = Path(environment['CODEX_HOME']) / 'config.toml'
        config.write_text('model = "fixture-model"\nmodel_provider = "fixture"\n'
            'check_for_update_on_startup = false\n'
            '[analytics]\nenabled = false\n[feedback]\nenabled = false\n'
            '[otel]\nexporter = "none"\ntrace_exporter = "none"\nmetrics_exporter = "none"\n'
            '[features]\nhooks = true\nremote_models = false\nplugins = false\nremote_plugin = false\nrecommended_plugins = false\n'
            '[model_providers.fixture]\nname = "TASK011 loopback"\n'
            f'base_url = "{provider.url}/v1"\nenv_key = "FIXTURE_API_KEY"\n'
            'wire_api = "responses"\nrequires_openai_auth = false\n')
        Path('/tmp/hook-recorder.py').write_text("import json,os,sys,time\nfrom pathlib import Path\npayload=json.load(sys.stdin)\nancestors=[]\npid=os.getpid()\nfor _ in range(12):\n p=Path('/proc')/str(pid)\n try:\n  stat=p.joinpath('stat').read_text().rsplit(')',1)[1].split()\n  ancestors.append({'pid':pid,'ppid':int(stat[1]),'start_ticks':stat[19],'exe':os.readlink(p/'exe'),'argv':p.joinpath('cmdline').read_bytes().decode().split('\\0')})\n  pid=int(stat[1])\n except (OSError,ValueError):break\n if pid<1:break\nrecord={'payload':payload,'ancestors':ancestors,'identity_environment':{key:os.environ.get(key) for key in ['CODEX_THREAD_ID','CODEX_HOME']},'monotonic_ns':time.monotonic_ns()}\nwith Path('/evidence/native-hooks.jsonl').open('a') as stream:stream.write(json.dumps(record)+'\\n')\n")
        hooks = {'hooks': {event: [{'hooks': [{'type': 'command', 'command': '/usr/local/bin/python /tmp/hook-recorder.py', 'timeout': 3}]}] for event in ['SessionStart', 'SessionEnd']}}
        (Path(environment['CODEX_HOME']) / 'hooks.json').write_text(json.dumps(hooks))
        result = invoke('exec', ['exec', '--skip-git-repo-check', '--json', 'TASK011_FIRST_SYNTHETIC_PROMPT'])
        (output / 'provider-requests.json').write_text(json.dumps(provider.requests, indent=2) + '\n')
        report['provider_rejections'] = provider.rejections
        report['provider_requests'] = len(provider.requests)
        provider.assert_clean()
        assert result.returncode == 0
        controller_result = json.loads((output / 'resume-controller.json').read_text())
        assert controller_result['first_view']['exit'] == 0 and controller_result['second_view']['exit'] == 0, controller_result
        assert len(provider.requests) == 4
        assert any('TASK011_AFTER_RESUME' in json.dumps(body.get('input')) for _, body in provider.requests)
        assert controller_result['daemon_stop']['exit'] == 0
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
    hook_events = [json.loads(line) for line in (output / 'native-hooks.jsonl').read_text().splitlines()]
    report['hook_names'] = [event['payload']['hook_event_name'] for event in hook_events]
    report['same_id_hook_phase_observation'] = controller_result
    assert controller_result['first_view'].get('normal_native_fixture_trust')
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
