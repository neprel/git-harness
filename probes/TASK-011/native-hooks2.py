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
controller = '"""Private PTY for pinned mock-provider native client, with bounded owned cleanup."""\nimport errno\nimport hashlib\nimport fcntl\nimport json\nimport os\nimport pty\nimport select\nimport signal\nimport subprocess\nimport struct\nimport sys\nimport termios\nimport time\nfrom pathlib import Path\n\nclient = sys.argv[1]\nreport = {}\npid, master = pty.fork()\nif pid == 0:\n    os.execv(client, [client, \'--no-alt-screen\', \'TASK011_TUI_SYNTHETIC_PROMPT\'])\nfcntl.ioctl(master, termios.TIOCSWINSZ, struct.pack(\'HHHH\', 40, 120, 0, 0))\ntranscript = bytearray()\nstatus = None\nsent_exit = False\nexit_submitted = False\nexit_typed_at = None\ntrust_seen_at = None\ntrust_selected_at = None\ntrust_confirmed = False\nqueue_sent = False\nqueue_at = None\nstarted = time.monotonic()\ntry:\n    while time.monotonic() - started < 35:\n        if trust_seen_at is not None and trust_selected_at is None and time.monotonic() - trust_seen_at > .3:\n            os.write(master, b\'2\')\n            trust_selected_at = time.monotonic()\n        if trust_selected_at is not None and not trust_confirmed and time.monotonic() - trust_selected_at > .3:\n            os.write(master, b\'\\r\')\n            trust_confirmed = True\n            report[\'fixture_hook_trust_via_native_ui\'] = True\n        if sent_exit and not exit_submitted and time.monotonic() - exit_typed_at > .3:\n            os.write(master, b\'\\r\')\n            exit_submitted = True\n        if select.select([master], [], [], .1)[0]:\n            try:\n                chunk = os.read(master, 65536)\n            except OSError as error:\n                if error.errno == errno.EIO:\n                    break\n                raise\n            if not chunk:\n                break\n            transcript.extend(chunk)\n            if b\'Trust all and continue\' in transcript and trust_seen_at is None:\n                trust_seen_at = time.monotonic()\n            if b\'\\x1b[6n\' in chunk:\n                os.write(master, b\'\\x1b[1;1R\')\n            if queue_sent and time.monotonic() - queue_at > 15 and not sent_exit:\n                report[\'queue_wake_timeout\'] = True\n                sent_exit = True\n                exit_typed_at = time.monotonic()\n                os.write(master, b\'/quit\')\n            if b\'TASK011_TUI_FIXED_REPLY\' in transcript and b\'7501;state=done:app=codex\' in chunk and not queue_sent:\n                rollouts = list(Path(os.environ[\'CODEX_HOME\']).glob(\'sessions/**/*.jsonl\'))\n                assert len(rollouts) == 1\n                session_id = json.loads(rollouts[0].read_text().splitlines()[0])[\'payload\'][\'session_id\']\n                queued = subprocess.run([client, \'queue\', \'--thread\', session_id, \'--message\', \'TASK011_IDLE_QUEUE_PROMPT\'], capture_output=True, text=True, timeout=10)\n                report[\'queue\'] = {\'exit\': queued.returncode, \'stdout\': queued.stdout, \'stderr\': queued.stderr, \'session_id\': session_id}\n                queue_sent = True\n                queue_at = time.monotonic()\n            if queue_sent and b\'SYNTHETIC_FIXED_REPLY\' in transcript and b\'7501;state=done:app=codex\' in chunk and not sent_exit:\n                os.write(master, b\'/quit\')\n                exit_typed_at = time.monotonic()\n                sent_exit = True\n                report[\'reply_observed\'] = True\n        waited, status_value = os.waitpid(pid, os.WNOHANG)\n        if waited:\n            status = status_value\n            break\n    if status is None:\n        waited, status_value = os.waitpid(pid, os.WNOHANG)\n        if waited:\n            status = status_value\n    if status is None and sent_exit:\n        for _ in range(20):\n            waited, status_value = os.waitpid(pid, os.WNOHANG)\n            if waited:\n                status = status_value\n                break\n            time.sleep(.05)\n    report[\'status\'] = os.waitstatus_to_exitcode(status) if status is not None else None\n    report[\'sent_exit\'] = sent_exit\nfinally:\n    if status is None:\n        try:\n            os.killpg(pid, signal.SIGKILL)\n        except ProcessLookupError:\n            pass\n        os.waitpid(pid, 0)\n    stopped = subprocess.run([client, \'app-server\', \'daemon\', \'stop\'], capture_output=True, text=True, timeout=10)\n    report[\'daemon_stop\'] = {\'exit\': stopped.returncode, \'stdout\': stopped.stdout, \'stderr\': stopped.stderr}\n    report[\'remaining_owned_native\'] = []\n    executable_hash = hashlib.sha256(Path(client).read_bytes()).hexdigest()\n    for candidate in Path(\'/proc\').iterdir():\n        if not candidate.name.isdigit() or int(candidate.name) == os.getpid():\n            continue\n        try:\n            executable = Path(os.readlink(candidate / \'exe\'))\n            if executable != Path(client) and not executable.is_relative_to(Path(os.environ[\'CODEX_HOME\']) / \'packages\'):\n                continue\n            if hashlib.sha256(executable.read_bytes()).hexdigest() != executable_hash:\n                raise RuntimeError(\'unexpected private native executable identity\')\n            identity = {\'pid\': int(candidate.name), \'executable\': str(executable), \'argv\': (candidate / \'cmdline\').read_bytes().decode().split(\'\\0\'), \'start_ticks\': (candidate / \'stat\').read_text().rsplit(\')\', 1)[1].split()[19]}\n            descriptor = os.pidfd_open(int(candidate.name))\n            try:\n                signal.pidfd_send_signal(descriptor, signal.SIGTERM)\n                if not select.select([descriptor], [], [], 2)[0]:\n                    signal.pidfd_send_signal(descriptor, signal.SIGKILL)\n                    assert select.select([descriptor], [], [], 2)[0]\n                identity[\'terminated\'] = True\n            finally:\n                os.close(descriptor)\n            report[\'remaining_owned_native\'].append(identity)\n        except (FileNotFoundError, ProcessLookupError):\n            continue\n    os.close(master)\n    Path(\'/evidence/tui-output.bin\').write_bytes(transcript)\n    Path(\'/evidence/tui-controller.json\').write_text(json.dumps(report, indent=2) + \'\\n\')\nprint(json.dumps(report))\n'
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
    hook_events = [json.loads(line) for line in (output / 'native-hooks.jsonl').read_text().splitlines()]
    report['hook_names'] = [event['payload']['hook_event_name'] for event in hook_events]
    assert report['hook_names'] == ['SessionStart', 'SessionEnd'], report['hook_names']
    assert controller_result.get('fixture_hook_trust_via_native_ui')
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
