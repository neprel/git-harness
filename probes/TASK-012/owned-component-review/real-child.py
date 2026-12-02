"""Private supervisor with a real short-lived Python child, synthetic native facts."""
import json
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

import psutil
from git_harness.harnesses.claude import supervisor, read_context
from git_harness.harnesses.claude.metadata import Observation
from git_harness.session import RegistrationReceipt, Target
from types import SimpleNamespace

sid = '10000000-0000-4000-8000-000000000000'
events = []
with tempfile.TemporaryDirectory(prefix='review-task012-child-') as directory:
    folder = Path(directory).resolve()
    client = folder / 'literal-python-child'
    client.write_text('#!' + sys.executable + '\nimport time\ntime.sleep(.25)\n')
    client.chmod(0o700)
    target = Target(folder / 'agent.json', folder)
    environment = {'HOME': str(folder), 'CLAUDE_CONFIG_DIR': str(folder / 'private-native'), 'PATH': os.defpath}
    adapter = SimpleNamespace(name='claude')
    child_pid = []
    def observed(home, pid, selected, cwd, timeout):
        assert home == folder / 'private-native' and selected == sid and cwd == folder
        assert psutil.Process(pid).ppid() == os.getpid()
        child_pid[:] = [pid]
        return Observation(pid, 'synthetic-native-start', 'synthetic', 'synthetic', cwd, sid, 'idle')
    def register(selected, native, actual, timeout, **kwargs):
        assert selected == target and kwargs['return_receipt']
        assert read_context.home(native) == folder / 'private-native'
        events.append('register')
        return RegistrationReceipt({'agent_id': 'original', 'harness': 'claude', 'claude': {'session_id': sid}}, None)
    def synchronize(store, adapters, env, request):
        assert not psutil.pid_exists(child_pid[0])
        assert request.expected_owner.agent_id == 'original' and request.expected_source.session_id == sid
        events.append('sync-after-reap')
    def stop(selected, timeout, **kwargs):
        assert selected == target and not psutil.pid_exists(child_pid[0])
        assert kwargs['expected_owner'].agent_id == 'original' and kwargs['session_id'] == sid
        events.append('stop-after-reap')
    with patch.object(supervisor, 'verify_client', lambda path, timeout: client), patch.object(supervisor, 'local_boot', lambda: 'synthetic-boot'), patch.object(supervisor.metadata, 'observe', observed), patch.object(supervisor.TmuxTransport, 'discover_current', lambda *args: {}), patch.object(supervisor, 'register', register), patch.object(supervisor, 'synchronize', synchronize), patch.object(supervisor, 'stop_workers', stop):
        code = supervisor.supervise(target, folder, environment, client, sid, False, adapter, {'claude': adapter})
    assert code == 0 and events == ['register', 'sync-after-reap', 'stop-after-reap']
    print(json.dumps({'result': 'passed', 'real_literal_Python_children': 1, 'native_harnesses': 0, 'native_metadata_and_registration': 'synthetic', 'events': events, 'child_reaped': True, 'exit': code}, indent=2))
